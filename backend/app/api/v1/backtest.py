"""Backtest API: run backtests and store results."""

from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.data.database import get_db
from app.data.questdb_client import questdb
from app.models.strategy import Strategy, StrategyVersion
from app.backtest.engine import BacktestEngine
from app.backtest.metrics import calculate_calmar, calculate_sortino

router = APIRouter()


class BacktestRequest(BaseModel):
    strategy_id: int
    stock_code: str
    start_date: str  # YYYY-MM-DD
    end_date: str    # YYYY-MM-DD
    initial_capital: float = 1_000_000


@router.post("")
async def run_backtest(req: BacktestRequest, db: AsyncSession = Depends(get_db)):
    """Run backtest using backtesting.py + A-share plugin."""

    # 1. Get strategy and its current version params
    result = await db.execute(select(Strategy).where(Strategy.id == req.strategy_id))
    strategy = result.scalar_one_or_none()
    if not strategy:
        raise HTTPException(404, "Strategy not found")

    result = await db.execute(
        select(StrategyVersion)
        .where(StrategyVersion.strategy_id == strategy.id)
        .order_by(StrategyVersion.version.desc())
        .limit(1)
    )
    version = result.scalar_one_or_none()
    if not version:
        raise HTTPException(404, "Strategy has no versions")

    # 2. Fetch klines from QuestDB
    sql = f"""
    SELECT ts, open, high, low, close, volume
    FROM klines
    WHERE stock_id = '{req.stock_code}'
      AND frequency = 'daily'
      AND ts >= '{req.start_date}' AND ts <= '{req.end_date}'
    ORDER BY ts
    """
    klines_df = await questdb.query(sql)
    if klines_df.empty:
        raise HTTPException(400, f"No kline data for {req.stock_code} in date range")

    # 3. Run backtest
    engine = BacktestEngine(initial_capital=req.initial_capital)
    try:
        bt_result = engine.run(
            strategy_type=strategy.strategy_type,
            params=version.params,
            klines_df=klines_df,
            stock_code=req.stock_code,
        )
    except ValueError as e:
        raise HTTPException(400, str(e))

    # 4. Calculate additional metrics
    calmar = calculate_calmar(bt_result.annual_return, bt_result.max_drawdown)
    sortino = calculate_sortino(bt_result.equity_curve)

    return {
        "strategy_id": strategy.id,
        "strategy_name": strategy.name,
        "stock_code": req.stock_code,
        "period": f"{req.start_date} ~ {req.end_date}",
        "initial_capital": req.initial_capital,
        "results": {
            "total_return": bt_result.total_return,
            "annual_return": bt_result.annual_return,
            "max_drawdown": bt_result.max_drawdown,
            "sharpe_ratio": bt_result.sharpe_ratio,
            "sortino_ratio": sortino,
            "calmar_ratio": calmar,
            "win_rate": bt_result.win_rate,
            "profit_factor": bt_result.profit_factor,
            "total_trades": bt_result.total_trades,
            "avg_trade_return": bt_result.avg_trade_return,
            "max_consecutive_wins": bt_result.max_consecutive_wins,
            "max_consecutive_losses": bt_result.max_consecutive_losses,
        },
        "equity_curve": bt_result.equity_curve,
        "trades": bt_result.trades[:50],  # Limit to first 50 trades
        "params": bt_result.params,
    }


@router.get("/{backtest_id}")
async def get_backtest(backtest_id: int, db: AsyncSession = Depends(get_db)):
    """Placeholder for stored backtest results."""
    return {"status": "not_implemented", "message": "Backtest storage not yet implemented"}
