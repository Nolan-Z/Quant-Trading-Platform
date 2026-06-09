"""Behavioral Score: Rule-based detection of trading biases."""

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import timedelta

from app.agent.scoring import ScoringResult
from app.models.trade import Trade


class BehavioralScorer:
    async def score(self, db: AsyncSession, trade: Trade) -> ScoringResult:
        score = 100
        issues = []

        # 1. Chasing highs: buy near 20-day high
        if trade.direction == "BUY":
            from app.data.questdb_client import questdb
            from app.models.stock import Stock

            result = await db.execute(select(Stock.code).where(Stock.id == trade.stock_id))
            stock_code = result.scalar_one_or_none()
            if stock_code:
                df = await questdb.get_klines(stock_code, "daily", 30)
                if not df.empty and len(df) >= 20:
                    high_20d = float(df["high"].tail(20).max())
                    if float(trade.price) > high_20d * 0.95:
                        score -= 25
                        issues.append(f"Chasing high: buy price near 20d high ({high_20d:.2f})")

        # 2. Frequent trading: >8 trades in last 5 days
        five_days_ago = trade.executed_at - timedelta(days=7)
        result = await db.execute(
            select(func.count()).where(
                Trade.user_id == trade.user_id,
                Trade.executed_at >= five_days_ago,
                Trade.id < trade.id,
            )
        )
        recent_count = result.scalar() or 0
        if recent_count > 8:
            score -= 20
            issues.append(f"Overtrading: {recent_count} trades in 5 days")

        # 3. Emotional: loss followed by larger position
        result = await db.execute(
            select(Trade)
            .where(Trade.user_id == trade.user_id, Trade.id < trade.id)
            .order_by(Trade.executed_at.desc())
            .limit(1)
        )
        last_trade = result.scalar_one_or_none()
        if last_trade and last_trade.direction == "BUY" and trade.direction == "BUY":
            # Simple heuristic: if last trade was a sell at a loss and this buy is larger
            if last_trade.quantity and trade.quantity > last_trade.quantity * 1.5:
                result2 = await db.execute(
                    select(Trade).where(
                        Trade.stock_id == trade.stock_id,
                        Trade.direction == "SELL",
                        Trade.executed_at < trade.executed_at,
                    ).order_by(Trade.executed_at.desc()).limit(1)
                )
                last_sell = result2.scalar_one_or_none()
                if last_sell and float(last_sell.price) < float(last_trade.price):
                    score -= 15
                    issues.append("Doubling down after loss - emotional trading")

        # 4. Contrarian: buying when market is crashing (simplified)
        # This would need index data, skip for now

        return ScoringResult(
            score=max(0, score),
            detail={"issues": issues, "checks_passed": 4 - len(issues)},
            reason="; ".join(issues) if issues else "Behavioral patterns normal",
        )
