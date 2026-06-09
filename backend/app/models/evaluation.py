from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, Numeric, String, Text, func
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.data.database import Base


class Evaluation(Base):
    __tablename__ = "evaluations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    trade_id: Mapped[int] = mapped_column(Integer, ForeignKey("trades.id"), unique=True, nullable=False)
    strategy_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("strategies.id"))

    # 五维度评分 (确定性规则)
    technical_score: Mapped[float | None] = mapped_column(Numeric(5, 2))
    risk_score: Mapped[float | None] = mapped_column(Numeric(5, 2))
    behavioral_score: Mapped[float | None] = mapped_column(Numeric(5, 2))
    attribution_score: Mapped[float | None] = mapped_column(Numeric(5, 2))
    consistency_score: Mapped[float | None] = mapped_column(Numeric(5, 2))
    overall_score: Mapped[float | None] = mapped_column(Numeric(5, 2))
    grade: Mapped[str | None] = mapped_column(String(5))

    # 评分详情
    technical_detail: Mapped[dict | None] = mapped_column(JSONB)
    risk_detail: Mapped[dict | None] = mapped_column(JSONB)
    behavioral_detail: Mapped[dict | None] = mapped_column(JSONB)
    attribution_detail: Mapped[dict | None] = mapped_column(JSONB)
    consistency_detail: Mapped[dict | None] = mapped_column(JSONB)

    # LLM深度分析 (用户主动触发)
    llm_analysis: Mapped[str | None] = mapped_column(Text)
    llm_model: Mapped[str | None] = mapped_column(String(50))
    llm_analyzed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    evaluated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
