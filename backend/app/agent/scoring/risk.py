"""Risk Score: Kelly Criterion deviation."""

import numpy as np
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.agent.scoring import ScoringResult
from app.models.trade import Trade


class RiskScorer:
    async def score(self, db: AsyncSession, trade: Trade) -> ScoringResult:
        # Get strategy historical stats (win rate, profit/loss ratio)
        if not trade.strategy_id:
            return ScoringResult(
                score=50, detail={}, reason="No strategy linked, cannot compute Kelly"
            )

        # Query historical trades for this strategy
        result = await db.execute(
            select(Trade).where(
                Trade.strategy_id == trade.strategy_id,
                Trade.id < trade.id,
            ).order_by(Trade.executed_at.desc()).limit(100)
        )
        historical = result.scalars().all()

        if len(historical) < 10:
            return ScoringResult(
                score=50, detail={}, reason="Insufficient trade history for Kelly calculation"
            )

        # Calculate win rate and profit/loss ratio
        # Group trades into round-trip pairs (BUY then SELL)
        pnl_list = []
        pending_buy = None
        for t in sorted(historical, key=lambda x: x.executed_at):
            if t.direction == "BUY":
                pending_buy = t
            elif t.direction == "SELL" and pending_buy:
                pnl = (float(t.price) - float(pending_buy.price)) / float(pending_buy.price)
                pnl_list.append(pnl)
                pending_buy = None

        if len(pnl_list) < 5:
            return ScoringResult(
                score=50, detail={}, reason="Insufficient round-trip trades for Kelly"
            )

        wins = [p for p in pnl_list if p > 0]
        losses = [abs(p) for p in pnl_list if p <= 0]

        p = len(wins) / len(pnl_list) if pnl_list else 0.5
        avg_win = np.mean(wins) if wins else 0.01
        avg_loss = np.mean(losses) if losses else 0.01
        b = avg_win / avg_loss if avg_loss > 0 else 1.0

        # Kelly formula: f* = (p * b - q) / b
        q = 1 - p
        f_star = (p * b - q) / b
        f_star = max(0, min(f_star, 0.5))  # Half Kelly, cap at 50%

        # Actual position weight
        actual_weight = float(trade.amount) / 1_000_000  # Assume 1M capital

        # Deviation
        if f_star == 0:
            deviation = actual_weight * 2
        else:
            deviation = abs(actual_weight - f_star) / f_star

        # Score: exponential decay
        score = 100 * np.exp(-2 * deviation)

        return ScoringResult(
            score=round(max(0, min(100, float(score))), 2),
            detail={
                "kelly_optimal_pct": round(f_star * 100, 2),
                "actual_position_pct": round(actual_weight * 100, 2),
                "deviation": round(float(deviation), 3),
                "win_rate": round(p, 4),
                "profit_loss_ratio": round(float(b), 3),
                "sample_trades": len(pnl_list),
            },
            reason=f"Kelly optimal {f_star:.1%}, actual {actual_weight:.1%}, deviation {deviation:.1%}",
        )
