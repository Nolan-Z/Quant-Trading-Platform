from datetime import datetime

from pydantic import BaseModel


class EvaluationOut(BaseModel):
    id: int
    trade_id: int
    strategy_id: int | None
    technical_score: float | None
    risk_score: float | None
    behavioral_score: float | None
    attribution_score: float | None
    consistency_score: float | None
    overall_score: float | None
    grade: str | None
    technical_detail: dict | None
    risk_detail: dict | None
    behavioral_detail: dict | None
    attribution_detail: dict | None
    consistency_detail: dict | None
    llm_analysis: str | None
    evaluated_at: datetime

    model_config = {"from_attributes": True}


class DeepAnalysisRequest(BaseModel):
    trade_id: int
