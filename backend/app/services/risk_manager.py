"""Risk Manager: position limits, stop-loss, concentration checks."""

from dataclasses import dataclass
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.trade import Trade
from app.models.portfolio import Position
from app.models.stock import Stock


@dataclass
class RiskCheckResult:
    passed: bool
    violations: list[str]
    warnings: list[str]


class RiskManager:
    """Pre-trade risk checks."""

    # Limits
    MAX_POSITION_PCT = 0.20        # Single stock max 20% of portfolio
    MAX_DAILY_TRADES = 20          # Max 20 trades per day
    MAX_SINGLE_TRADE_PCT = 0.10    # Single trade max 10% of portfolio
    MAX_SECTOR_PCT = 0.40          # Single sector max 40%
    STOP_LOSS_PCT = -0.08          # -8% stop loss warning

    def __init__(self, total_capital: float = 1_000_000):
        self.total_capital = total_capital

    async def check_trade(
        self, db: AsyncSession, user_id: int, stock_id: int, direction: str, price: float, quantity: int
    ) -> RiskCheckResult:
        violations = []
        warnings = []
        trade_amount = price * quantity

        # 1. Single trade size check
        if trade_amount / self.total_capital > self.MAX_SINGLE_TRADE_PCT:
            violations.append(
                f"Single trade {trade_amount/self.total_capital:.1%} exceeds {self.MAX_SINGLE_TRADE_PCT:.0%} limit"
            )

        # 2. Position concentration check (for BUY)
        if direction == "BUY":
            result = await db.execute(
                select(Position).where(Position.user_id == user_id, Position.stock_id == stock_id)
            )
            position = result.scalar_one_or_none()
            existing_value = float(position.quantity * position.avg_cost) if position else 0
            new_total = existing_value + trade_amount
            if new_total / self.total_capital > self.MAX_POSITION_PCT:
                violations.append(
                    f"Position would be {new_total/self.total_capital:.1%}, exceeds {self.MAX_POSITION_PCT:.0%}"
                )

        # 3. Daily trade count check
        from datetime import datetime, timedelta
        today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        result = await db.execute(
            select(func.count()).where(
                Trade.user_id == user_id,
                Trade.created_at >= today_start,
            )
        )
        daily_count = result.scalar() or 0
        if daily_count >= self.MAX_DAILY_TRADES:
            violations.append(f"Daily trade limit ({self.MAX_DAILY_TRADES}) reached")

        # 4. Stop-loss check (for existing positions)
        if direction == "SELL":
            result = await db.execute(
                select(Position).where(Position.user_id == user_id, Position.stock_id == stock_id)
            )
            position = result.scalar_one_or_none()
            if position and position.avg_cost:
                pnl_pct = (price - float(position.avg_cost)) / float(position.avg_cost)
                if pnl_pct < self.STOP_LOSS_PCT:
                    warnings.append(f"Stop-loss triggered: P&L {pnl_pct:.1%}")

        return RiskCheckResult(
            passed=len(violations) == 0,
            violations=violations,
            warnings=warnings,
        )
