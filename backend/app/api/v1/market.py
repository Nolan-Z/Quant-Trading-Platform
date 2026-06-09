from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.data.database import get_db
from app.data.questdb_client import questdb
from app.models.stock import Stock
from app.schemas.market import KlineOut, StockOut
from app.services.market_data import sync_stock_list

router = APIRouter()


@router.get("/stocks", response_model=list[StockOut])
async def list_stocks(
    market: str | None = None,
    keyword: str | None = None,
    db: AsyncSession = Depends(get_db),
):
    """Stock list with optional filters."""
    stmt = select(Stock).where(Stock.is_active == True)
    if market:
        stmt = stmt.where(Stock.market == market)
    if keyword:
        stmt = stmt.where(Stock.name.ilike(f"%{keyword}%") | Stock.code.ilike(f"%{keyword}%"))
    result = await db.execute(stmt.limit(100))
    return result.scalars().all()


@router.get("/klines/{code}", response_model=list[KlineOut])
async def get_klines(
    code: str,
    frequency: str = Query("daily", regex="^(daily|60min|15min|1min)$"),
    limit: int = Query(500, ge=1, le=5000),
):
    """Get K-line data from QuestDB."""
    df = await questdb.get_klines(code, frequency, limit)
    if df.empty:
        return []
    return df.to_dict(orient="records")


@router.post("/sync")
async def trigger_sync(db: AsyncSession = Depends(get_db)):
    """Trigger stock list sync from akshare."""
    count = await sync_stock_list(db)
    return {"synced": count}
