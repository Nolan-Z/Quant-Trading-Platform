from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.data.database import get_db
from app.models.evaluation import Evaluation
from app.models.trade import Trade
from app.schemas.evaluation import DeepAnalysisRequest, EvaluationOut
from app.services.trading import evaluate_trade
from app.agent.llm.deep_analysis import run_deep_analysis

router = APIRouter()


@router.get("", response_model=list[EvaluationOut])
async def list_evaluations(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Evaluation).order_by(Evaluation.evaluated_at.desc()))
    return result.scalars().all()


@router.get("/{trade_id}", response_model=EvaluationOut)
async def get_evaluation(trade_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Evaluation).where(Evaluation.trade_id == trade_id))
    eval_ = result.scalar_one_or_none()
    if not eval_:
        raise HTTPException(404, "Evaluation not found")
    return eval_


@router.post("/{trade_id}/evaluate", response_model=EvaluationOut)
async def trigger_evaluation(trade_id: int, db: AsyncSession = Depends(get_db)):
    """Run deterministic scoring for a trade."""
    eval_ = await evaluate_trade(db, trade_id)
    if not eval_:
        raise HTTPException(404, "Trade not found")
    return eval_


@router.post("/{trade_id}/deep-analysis", response_model=EvaluationOut)
async def trigger_deep_analysis(trade_id: int, db: AsyncSession = Depends(get_db)):
    """User-triggered LLM deep analysis (natural language only, no scores)."""
    result = await db.execute(select(Evaluation).where(Evaluation.trade_id == trade_id))
    eval_ = result.scalar_one_or_none()
    if not eval_:
        raise HTTPException(404, "Run evaluation first before deep analysis")

    result = await db.execute(select(Trade).where(Trade.id == trade_id))
    trade = result.scalar_one_or_none()

    analysis = await run_deep_analysis(eval_, trade)
    eval_.llm_analysis = analysis
    eval_.llm_model = "claude-sonnet-4-6"
    eval_.llm_analyzed_at = __import__("datetime").datetime.now()
    await db.commit()
    await db.refresh(eval_)
    return eval_
