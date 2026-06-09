"""Consistency Score: Cosine similarity between trade params and strategy template."""

import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.agent.scoring import ScoringResult
from app.models.strategy import StrategyVersion
from app.models.trade import Trade


class ConsistencyScorer:
    async def score(self, db: AsyncSession, trade: Trade) -> ScoringResult:
        if not trade.strategy_id or not trade.strategy_params:
            return ScoringResult(
                score=50, detail={}, reason="No strategy or params snapshot"
            )

        # Get strategy template (current version)
        result = await db.execute(
            select(StrategyVersion)
            .where(StrategyVersion.strategy_id == trade.strategy_id)
            .order_by(StrategyVersion.version.desc())
            .limit(1)
        )
        version = result.scalar_one_or_none()
        if not version:
            return ScoringResult(score=50, detail={}, reason="Strategy version not found")

        template = version.params
        trade_params = trade.strategy_params

        # Find common keys
        common_keys = sorted(set(template.keys()) & set(trade_params.keys()))
        if not common_keys:
            return ScoringResult(score=0, detail={}, reason="No common parameter dimensions")

        # Build vectors
        template_vals = []
        trade_vals = []
        for k in common_keys:
            try:
                template_vals.append(float(template[k]))
                trade_vals.append(float(trade_params[k]))
            except (ValueError, TypeError):
                continue

        if not template_vals:
            return ScoringResult(score=0, detail={}, reason="No numeric parameters")

        template_vec = np.array(template_vals).reshape(1, -1)
        trade_vec = np.array(trade_vals).reshape(1, -1)

        # Normalize by template values (so template becomes all-1s)
        norm_factors = np.where(template_vec != 0, template_vec, 1)
        template_norm = template_vec / norm_factors
        trade_norm = trade_vec / norm_factors

        # Cosine similarity
        cos_sim = float(cosine_similarity(template_norm, trade_norm)[0][0])
        score = (cos_sim + 1) / 2 * 100  # Map [-1,1] to [0,100]

        # Find deviations > 10%
        deviations = {}
        for i in range(len(template_vals)):
            key = common_keys[i] if i < len(common_keys) else f"param_{i}"
            t_val = trade_vals[i]
            s_val = template_vals[i]
            if s_val != 0:
                dev_pct = abs(t_val - s_val) / abs(s_val)
                if dev_pct > 0.1:
                    deviations[key] = {
                        "template": s_val,
                        "actual": t_val,
                        "deviation_pct": round(dev_pct * 100, 1),
                    }

        return ScoringResult(
            score=round(max(0, min(100, score)), 2),
            detail={
                "cosine_similarity": round(cos_sim, 4),
                "param_dimensions": len(template_vals),
                "deviations": deviations,
            },
            reason=f"Cosine similarity={cos_sim:.3f}, {len(deviations)} params deviated >10%",
        )
