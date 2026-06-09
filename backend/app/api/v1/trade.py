"""Trade API with rate limiting."""

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.data.database import get_db
from app.models.trade import Trade
from app.schemas.trade import TradeCreate, TradeOut
from app.services.trading import record_trade
from app.api.security import trade_limiter, query_limiter

router = APIRouter()


@router.get("", response_model=list[TradeOut])
async def list_trades(
    request: Request,
    direction: str | None = None,
    limit: int = Query(50, ge=1, le=500),
    db: AsyncSession = Depends(get_db),
):
    """List trades with filters."""
    client_ip = request.client.host if request.client else "unknown"
    if not await query_limiter.check(client_ip):
        raise HTTPException(429, "Rate limit exceeded")

    stmt = select(Trade).order_by(Trade.executed_at.desc())
    if direction:
        stmt = stmt.where(Trade.direction == direction)
    result = await db.execute(stmt.limit(limit))
    return result.scalars().all()


@router.post("", response_model=TradeOut)
async def create_trade(
    request: Request,
    req: TradeCreate,
    db: AsyncSession = Depends(get_db),
):
    """Record a new trade (rate limited)."""
    client_ip = request.client.host if request.client else "unknown"
    if not await trade_limiter.check(client_ip):
        raise HTTPException(429, "Trade rate limit exceeded (10/min)")

    try:
        trade = await record_trade(db, req)
        return trade
    except ValueError as e:
        raise HTTPException(400, str(e))


@router.get("/{trade_id}", response_model=TradeOut)
async def get_trade(trade_id: int, db: AsyncSession = Depends(get_db)):
    """Get trade detail."""
    result = await db.execute(select(Trade).where(Trade.id == trade_id))
    trade = result.scalar_one_or_none()
    if not trade:
        raise HTTPException(404, "Trade not found")
    return trade
