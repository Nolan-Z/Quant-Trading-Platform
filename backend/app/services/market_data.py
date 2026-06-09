import akshare as ak
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.stock import Stock


async def sync_stock_list(db: AsyncSession) -> int:
    """Sync A-share stock list from akshare."""
    df = ak.stock_info_a_code_name()
    synced = 0
    for _, row in df.iterrows():
        code = str(row["code"]).zfill(6)
        market = "SH" if code.startswith("6") else "SZ"
        result = await db.execute(select(Stock).where(Stock.code == code))
        stock = result.scalar_one_or_none()
        if stock:
            stock.name = row["name"]
            stock.market = market
        else:
            stock = Stock(code=code, name=row["name"], market=market)
            db.add(stock)
        synced += 1
    await db.commit()
    return synced


async def get_stock_by_code(db: AsyncSession, code: str) -> Stock | None:
    result = await db.execute(select(Stock).where(Stock.code == code))
    return result.scalar_one_or_none()
