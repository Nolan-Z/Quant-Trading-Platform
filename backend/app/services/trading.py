"""Trading service: WAL + risk check + position update + event publish."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.evaluation import Evaluation
from app.models.stock import Stock
from app.models.trade import Trade, TradeWAL
from app.schemas.trade import TradeCreate
from app.services.market_data import get_stock_by_code
from app.services.risk_manager import RiskManager
from app.services.portfolio import update_position
from app.core.events import event_bus, StreamName, Event, EventType


async def record_trade(db: AsyncSession, req: TradeCreate) -> Trade:
    """Record a trade with WAL + risk check + position update + event."""
    # 1. Find stock
    stock = await get_stock_by_code(db, req.stock_code)
    if not stock:
        raise ValueError(f"Stock {req.stock_code} not found, sync market data first")

    # 2. Pre-trade risk check
    risk_mgr = RiskManager()
    risk_result = await risk_mgr.check_trade(
        db, user_id=1, stock_id=stock.id,
        direction=req.direction, price=req.price, quantity=req.quantity,
    )
    if not risk_result.passed:
        raise ValueError(f"Risk check failed: {'; '.join(risk_result.violations)}")

    # 3. Write WAL first
    wal = TradeWAL(trade_data=req.model_dump())
    db.add(wal)
    await db.flush()

    # 4. Calculate A-share fees
    amount = req.price * req.quantity
    commission = max(amount * 0.0003, 5)  # 万三佣金, 最低5元
    tax = amount * 0.001 if req.direction == "SELL" else 0  # 千一印花税(仅卖出)

    # 5. Create trade
    trade = Trade(
        stock_id=stock.id,
        direction=req.direction,
        price=req.price,
        quantity=req.quantity,
        amount=amount,
        commission=commission,
        tax=tax,
        order_type=req.order_type,
        signal_reason=req.signal_reason,
        strategy_id=req.strategy_id,
        executed_at=req.executed_at,
        notes=req.notes,
    )
    db.add(trade)
    await db.flush()

    # 6. Mark WAL committed
    wal.status = "committed"

    # 7. Update position
    await update_position(db, trade)

    # 8. Auto-trigger evaluation
    eval_ = await _auto_evaluate(db, trade)

    await db.commit()
    await db.refresh(trade)

    # 9. Publish events (after commit)
    try:
        await event_bus.publish(StreamName.TRADE_EVENTS, Event(
            type=EventType.TRADE_CREATED,
            data={
                "trade_id": trade.id,
                "stock_code": stock.code,
                "direction": trade.direction,
                "price": float(trade.price),
                "quantity": trade.quantity,
                "grade": eval_.grade if eval_. else None,
                "overall_score": float(eval_.overall_score) if eval_ and eval_.overall_score else None,
            },
        ))

        if risk_result.warnings:
            await event_bus.publish(StreamName.TRADE_EVENTS, Event(
                type=EventType.RISK_ALERT,
                data={"trade_id": trade.id, "warnings": risk_result.warnings},
            ))
    except Exception:
        pass  # Don't fail trade recording if event publish fails

    return trade


async def evaluate_trade(db: AsyncSession, trade_id: int) -> Evaluation | None:
    """Run deterministic scoring for a trade."""
    result = await db.execute(select(Trade).where(Trade.id == trade_id))
    trade = result.scalar_one_or_none()
    if not trade:
        return None
    return await _auto_evaluate(db, trade)


async def _auto_evaluate(db: AsyncSession, trade: Trade) -> Evaluation:
    """Run all 5 deterministic scorers and create evaluation record."""
    from app.agent.evaluator import Evaluator

    evaluator = Evaluator()
    scores = await evaluator.score_trade(db, trade)

    eval_ = Evaluation(
        trade_id=trade.id,
        strategy_id=trade.strategy_id,
        technical_score=scores["technical"],
        risk_score=scores["risk"],
        behavioral_score=scores["behavioral"],
        attribution_score=scores["attribution"],
        consistency_score=scores["consistency"],
        overall_score=scores["overall"],
        grade=scores["grade"],
        technical_detail=scores.get("technical_detail"),
        risk_detail=scores.get("risk_detail"),
        behavioral_detail=scores.get("behavioral_detail"),
        attribution_detail=scores.get("attribution_detail"),
        consistency_detail=scores.get("consistency_detail"),
    )
    db.add(eval_)
    await db.flush()
    return eval_
