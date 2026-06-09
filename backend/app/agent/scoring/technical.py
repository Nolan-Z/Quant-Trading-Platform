"""Technical Score: Z-Score of post-entry N-day returns vs signal history."""

import numpy as np
from scipy import stats
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.agent.scoring import ScoringResult
from app.models.trade import Trade


class TechnicalScorer:
    def __init__(self, lookforward_days: int = 5):
        self.N = lookforward_days

    async def score(self, db: AsyncSession, trade: Trade) -> ScoringResult:
        from app.data.questdb_client import questdb

        # Get stock code
        from app.models.stock import Stock
        result = await db.execute(select(Stock.code).where(Stock.id == trade.stock_id))
        stock_code = result.scalar_one_or_none()
        if not stock_code:
            return ScoringResult(score=50, detail={}, reason="Stock not found")

        # Get K-line data
        df = await questdb.get_klines(stock_code, "daily", 500)
        if df.empty or len(df) < self.N + 10:
            return ScoringResult(score=50, detail={}, reason="Insufficient data")

        # Find trade date index
        trade_ts = trade.executed_at.strftime("%Y-%m-%d")
        trade_idx = df[df["ts"].astype(str).str.startswith(trade_ts)].index
        if len(trade_idx) == 0:
            return ScoringResult(score=50, detail={}, reason="Trade date not found in klines")
        idx = trade_idx[0]

        # Calculate post-entry N-day return
        if idx + self.N >= len(df):
            return ScoringResult(score=50, detail={}, reason="Not enough future data")
        entry_price = float(df.iloc[idx]["close"])
        exit_price = float(df.iloc[idx + self.N]["close"])
        n_day_return = (exit_price - entry_price) / entry_price

        # Calculate historical signal returns (rolling window)
        # Simulate: for each past day, what would the N-day return be?
        signal_returns = []
        for i in range(max(0, idx - 250), idx):
            if i + self.N < len(df):
                p0 = float(df.iloc[i]["close"])
                p1 = float(df.iloc[i + self.N]["close"])
                signal_returns.append((p1 - p0) / p0)

        if len(signal_returns) < 10:
            return ScoringResult(score=50, detail={}, reason="Insufficient signal history")

        mu = float(np.mean(signal_returns))
        sigma = float(np.std(signal_returns))
        if sigma == 0:
            return ScoringResult(score=50, detail={}, reason="Zero variance in signal history")

        z = (n_day_return - mu) / sigma
        score = float(stats.norm.cdf(z) * 100)

        return ScoringResult(
            score=round(max(0, min(100, score)), 2),
            detail={
                "n_day_return": round(n_day_return * 100, 2),
                "signal_mean_return": round(mu * 100, 2),
                "signal_std": round(sigma * 100, 2),
                "z_score": round(z, 3),
                "lookforward_days": self.N,
                "signal_count": len(signal_returns),
            },
            reason=f"Post-entry {self.N}d return {n_day_return:.2%}, Z={z:.2f} (mean {mu:.2%}, std {sigma:.2%})",
        )
