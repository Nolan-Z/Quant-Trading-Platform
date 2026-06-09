"""Data sync worker: scheduled K-line data ingestion from akshare to QuestDB."""

import asyncio
import logging
from datetime import datetime, timedelta

import akshare as ak
import httpx
import pandas as pd
from sqlalchemy import select

from app.config import settings
from app.data.database import async_session
from app.models.stock import Stock

logger = logging.getLogger(__name__)


class DataSyncWorker:
    """Sync K-line data from akshare to QuestDB via ILP (InfluxDB Line Protocol)."""

    def __init__(self):
        self.ilp_url = f"http://{settings.QUESTDB_HOST}:{settings.QUESTDB_HTTP_PORT}/write"
        self.running = False

    async def sync_stock_klines(self, stock_code: str, frequency: str = "daily", days: int = 365):
        """Sync K-line data for a single stock."""
        try:
            # Fetch from akshare
            if frequency == "daily":
                df = ak.stock_zh_a_hist(
                    symbol=stock_code,
                    period="daily",
                    start_date=(datetime.now() - timedelta(days=days)).strftime("%Y%m%d"),
                    end_date=datetime.now().strftime("%Y%m%d"),
                    adjust="qfq",  # 前复权
                )
            else:
                logger.warning(f"Frequency {frequency} not supported yet")
                return 0

            if df.empty:
                return 0

            # Convert to QuestDB ILP format
            lines = []
            for _, row in df.iterrows():
                ts = pd.Timestamp(row["日期"]).value // 1_000_000_000  # nanoseconds
                line = (
                    f"klines,stock_id={stock_code},frequency={frequency} "
                    f"open={row['开盘']},high={row['最高']},low={row['最低']},"
                    f"close={row['收盘']},volume={int(row['成交量'])},"
                    f"amount={row['成交额']} "
                    f"{ts}"
                )
                lines.append(line)

            # Write to QuestDB via HTTP (ILP over HTTP)
            body = "\n".join(lines)
            async with httpx.AsyncClient() as client:
                resp = await client.post(
                    self.ilp_url,
                    content=body,
                    headers={"Content-Type": "text/plain"},
                    timeout=30,
                )
                if resp.status_code == 200:
                    logger.info(f"Synced {len(lines)} bars for {stock_code}")
                    return len(lines)
                else:
                    logger.error(f"QuestDB ILP error: {resp.status_code} {resp.text}")
                    return 0

        except Exception as e:
            logger.error(f"Failed to sync {stock_code}: {e}")
            return 0

    async def sync_all_active(self, limit: int = 100):
        """Sync K-lines for all active stocks."""
        async with async_session() as db:
            result = await db.execute(
                select(Stock).where(Stock.is_active == True).limit(limit)
            )
            stocks = result.scalars().all()

        total = 0
        for stock in stocks:
            count = await self.sync_stock_klines(stock.code, "daily", 365)
            total += count
            await asyncio.sleep(0.5)  # Rate limit

        logger.info(f"Sync complete: {total} bars for {len(stocks)} stocks")
        return total

    async def sync_index_klines(self):
        """Sync major index K-lines (上证/深证/创业板)."""
        indices = {
            "sh000001": "上证指数",
            "sz399001": "深证成指",
            "sz399006": "创业板指",
        }
        for code, name in indices.items():
            try:
                df = ak.stock_zh_index_daily(symbol=code)
                if df.empty:
                    continue
                lines = []
                for _, row in df.tail(365).iterrows():
                    ts = pd.Timestamp(row["date"]).value // 1_000_000_000
                    line = (
                        f"klines,stock_id={code},frequency=daily "
                        f"open={row['open']},high={row['high']},low={row['low']},"
                        f"close={row['close']},volume={int(row['volume'])},amount=0 "
                        f"{ts}"
                    )
                    lines.append(line)

                body = "\n".join(lines)
                async with httpx.AsyncClient() as client:
                    await client.post(self.ilp_url, content=body, headers={"Content-Type": "text/plain"}, timeout=30)
                logger.info(f"Synced index {name}: {len(lines)} bars")
            except Exception as e:
                logger.error(f"Failed to sync index {code}: {e}")


# CLI entry point
async def main():
    worker = DataSyncWorker()
    await worker.sync_index_klines()
    await worker.sync_all_active(limit=50)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())
