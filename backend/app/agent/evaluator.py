import asyncio
import logging

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.trade import Trade
from app.agent.scoring import ScoringResult
from app.agent.scoring.technical import TechnicalScorer
from app.agent.scoring.risk import RiskScorer
from app.agent.scoring.behavioral import BehavioralScorer
from app.agent.scoring.attribution import AttributionScorer
from app.agent.scoring.consistency import ConsistencyScorer
from app.agent.scoring.overall import compute_overall

logger = logging.getLogger(__name__)

WEIGHTS = {
    "technical": 0.25,
    "risk": 0.25,
    "behavioral": 0.20,
    "attribution": 0.15,
    "consistency": 0.15,
}

DEFAULT_RESULT = ScoringResult(score=50, detail={}, reason="Scoring failed, using default")


class Evaluator:
    def __init__(self):
        self.technical = TechnicalScorer(lookforward_days=5)
        self.risk = RiskScorer()
        self.behavioral = BehavioralScorer()
        self.attribution = AttributionScorer()
        self.consistency = ConsistencyScorer()

    async def score_trade(self, db: AsyncSession, trade: Trade) -> dict:
        async def safe_score(scorer, name: str) -> ScoringResult:
            try:
                return await scorer.score(db, trade)
            except Exception as e:
                logger.warning("Scorer %s failed: %s", name, e)
                return DEFAULT_RESULT

        tech, risk, behav, attr, cons = await asyncio.gather(
            safe_score(self.technical, "technical"),
            safe_score(self.risk, "risk"),
            safe_score(self.behavioral, "behavioral"),
            safe_score(self.attribution, "attribution"),
            safe_score(self.consistency, "consistency"),
        )

        scores = {
            "technical": tech.score,
            "risk": risk.score,
            "behavioral": behav.score,
            "attribution": attr.score,
            "consistency": cons.score,
        }
        overall, grade = compute_overall(scores, WEIGHTS)

        return {
            **scores,
            "overall": overall,
            "grade": grade,
            "technical_detail": tech.detail,
            "risk_detail": risk.detail,
            "behavioral_detail": behav.detail,
            "attribution_detail": attr.detail,
            "consistency_detail": cons.detail,
        }
