"""Portfolio API: positions + P&L."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.data.database import get_db
from app.services.portfolio import get_positions, calculate_total_pnl

router = APIRouter()


@router.get("/positions")
async def list_positions(db: AsyncSession = Depends(get_db)):
    """Get all open positions with unrealized P&L."""
    return await get_positions(db)


@router.get("/pnl")
async def get_pnl(db: AsyncSession = Depends(get_db)):
    """Get total realized + unrealized P&L."""
    return await calculate_total_pnl(db)
