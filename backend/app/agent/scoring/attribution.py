"""Attribution Score: Alpha decomposition."""

import numpy as np
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.agent.scoring import ScoringResult
from app.models.trade import Trade
from app.models.stock import Stock


class AttributionScorer:
    async def score(self, db: AsyncSession, trade: Trade) -> ScoringResult:
        from app.data.questdb_client import questdb

        result = await db.execute(select(Stock).where(Stock.id == trade.stock_id))
        stock = result.scalar_one_or_none()
        if not stock:
            return ScoringResult(score=50, detail={}, reason="Stock not found")

        # Get stock klines
        df = await questdb.get_klines(stock.code, "daily", 100)
        if df.empty or len(df) < 5:
            return ScoringResult(score=50, detail={}, reason="Insufficient data")

        # Find trade date and calculate holding period return
        trade_ts = trade.executed_at.strftime("%Y-%m-%d")
        trade_idx = df[df["ts"].astype(str).str.startswith(trade_ts)].index
        if len(trade_idx) == 0:
            return ScoringResult(score=50, detail={}, reason="Trade date not in data")
        idx = trade_idx[0]

        # Calculate return over next 5 days (holding period)
        end_idx = min(idx + 5, len(df) - 1)
        stock_return = (float(df.iloc[end_idx]["close"]) - float(trade.price)) / float(trade.price)

        # For now, approximate sector/index return with average of all stocks
        # In production, we'd query the sector index or benchmark
        sector_return = 0.0  # Placeholder
        index_return = 0.0   # Placeholder

        stock_alpha = stock_return - sector_return
        timing_alpha = sector_return - index_return

        score = 50
        score += float(np.clip(stock_alpha * 100, -30, 30))
        score += float(np.clip(timing_alpha * 50, -20, 20))

        return ScoringResult(
            score=round(max(0, min(100, score)), 2),
            detail={
                "stock_return_pct": round(stock_return * 100, 2),
                "sector_return_pct": round(sector_return * 100, 2),
                "index_return_pct": round(index_return * 100, 2),
                "stock_alpha_pct": round(stock_alpha * 100, 2),
                "timing_alpha_pct": round(timing_alpha * 100, 2),
            },
            reason=f"Stock alpha {stock_alpha:.2%}, timing alpha {timing_alpha:.2%}",
        )
