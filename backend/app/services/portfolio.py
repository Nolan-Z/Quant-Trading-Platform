"""Portfolio service: position tracking + P&L calculation."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.portfolio import Position
from app.models.trade import Trade
from app.models.stock import Stock


async def update_position(db: AsyncSession, trade: Trade) -> Position:
    """Update position after a trade (FIFO)."""
    result = await db.execute(
        select(Position).where(
            Position.user_id == trade.user_id,
            Position.stock_id == trade.stock_id,
        )
    )
    position = result.scalar_one_or_none()

    if trade.direction == "BUY":
        if position:
            # Average cost calculation
            total_cost = float(position.avg_cost) * position.quantity + float(trade.price) * trade.quantity
            position.quantity += trade.quantity
            position.avg_cost = total_cost / position.quantity
        else:
            position = Position(
                user_id=trade.user_id,
                stock_id=trade.stock_id,
                strategy_id=trade.strategy_id,
                quantity=trade.quantity,
                avg_cost=float(trade.price),
                current_price=float(trade.price),
            )
            db.add(position)

    elif trade.direction == "SELL":
        if not position:
            raise ValueError(f"No position to sell for stock {trade.stock_id}")

        position.quantity -= trade.quantity
        if position.quantity <= 0:
            await db.delete(position)
            return None

    await db.flush()
    return position


async def get_positions(db: AsyncSession, user_id: int = 1) -> list[dict]:
    """Get all positions with current P&L."""
    result = await db.execute(
        select(Position, Stock).join(Stock, Position.stock_id == Stock.id).where(Position.user_id == user_id)
    )
    rows = result.all()

    positions = []
    for pos, stock in rows:
        unrealized_pnl = (pos.current_price - pos.avg_cost) * pos.quantity if pos.current_price else 0
        unrealized_pnl_pct = ((pos.current_price - pos.avg_cost) / pos.avg_cost * 100) if pos.avg_cost else 0
        positions.append({
            "stock_code": stock.code,
            "stock_name": stock.name,
            "quantity": pos.quantity,
            "avg_cost": float(pos.avg_cost),
            "current_price": float(pos.current_price) if pos.current_price else None,
            "market_value": float(pos.current_price * pos.quantity) if pos.current_price else None,
            "unrealized_pnl": round(float(unrealized_pnl), 2),
            "unrealized_pnl_pct": round(float(unrealized_pnl_pct), 2),
        })
    return positions


async def calculate_total_pnl(db: AsyncSession, user_id: int = 1) -> dict:
    """Calculate total realized + unrealized P&L."""
    # Realized P&L from closed trades
    result = await db.execute(
        select(Trade).where(Trade.user_id == user_id).order_by(Trade.executed_at)
    )
    trades = result.scalars().all()

    realized_pnl = 0
    buy_stack: list[tuple[float, int]] = []  # (price, quantity)

    for t in trades:
        if t.direction == "BUY":
            buy_stack.append((float(t.price), t.quantity))
        elif t.direction == "SELL" and buy_stack:
            sell_qty = t.quantity
            while sell_qty > 0 and buy_stack:
                buy_price, buy_qty = buy_stack[0]
                matched = min(sell_qty, buy_qty)
                realized_pnl += (float(t.price) - buy_price) * matched
                sell_qty -= matched
                if matched >= buy_qty:
                    buy_stack.pop(0)
                else:
                    buy_stack[0] = (buy_price, buy_qty - matched)

    # Unrealized P&L from open positions
    positions = await get_positions(db, user_id)
    unrealized_pnl = sum(p["unrealized_pnl"] for p in positions)

    return {
        "realized_pnl": round(realized_pnl, 2),
        "unrealized_pnl": round(unrealized_pnl, 2),
        "total_pnl": round(realized_pnl + unrealized_pnl, 2),
        "position_count": len(positions),
    }
