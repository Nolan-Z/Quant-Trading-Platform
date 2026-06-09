"""Backtest engine: wraps backtesting.py with A-share rules and data adapter."""

from datetime import date, datetime
from dataclasses import dataclass

import numpy as np
import pandas as pd
from backtesting import Backtest

from app.strategies.registry import get_strategy_class
from app.strategies.schema import validate_params


@dataclass
class BacktestResult:
    total_return: float
    annual_return: float
    max_drawdown: float
    sharpe_ratio: float
    win_rate: float
    profit_factor: float
    total_trades: int
    avg_trade_return: float
    max_consecutive_wins: int
    max_consecutive_losses: int
    equity_curve: list[float]
    trades: list[dict]
    params: dict


class BacktestEngine:
    """Run backtests using backtesting.py with A-share rules."""

    def __init__(self, initial_capital: float = 1_000_000, commission: float = 0.0003):
        self.initial_capital = initial_capital
        self.commission = commission

    def run(
        self,
        strategy_type: str,
        params: dict,
        klines_df: pd.DataFrame,
        stock_code: str = "",
    ) -> BacktestResult:
        """
        Run backtest on klines DataFrame.

        klines_df must have columns: ts, open, high, low, close, volume
        """
        # Get strategy class
        strategy_cls = get_strategy_class(strategy_type)
        if not strategy_cls:
            raise ValueError(f"Unknown strategy type: {strategy_type}")

        # Validate and clean params
        clean_params = validate_params(strategy_type, params)

        # Prepare DataFrame for backtesting.py
        df = self._prepare_data(klines_df)
        if df.empty or len(df) < 50:
            raise ValueError("Insufficient data for backtest (need at least 50 bars)")

        # Set strategy params
        for key, value in clean_params.items():
            setattr(strategy_cls, key, value)

        # Run backtest
        bt = Backtest(
            df,
            strategy_cls,
            cash=self.initial_capital,
            commission=self.commission,
            exclusive_orders=True,
        )
        stats = bt.run()

        # Extract results
        equity_curve = list(stats._equity_curve["Equity"].values) if hasattr(stats, "_equity_curve") else []

        trades_list = []
        if hasattr(stats, "_trades") and stats._trades is not None:
            for _, trade in stats._trades.iterrows():
                trades_list.append({
                    "entry_bar": int(trade.get("EntryBar", 0)),
                    "exit_bar": int(trade.get("ExitBar", 0)),
                    "entry_price": round(float(trade.get("EntryPrice", 0)), 2),
                    "exit_price": round(float(trade.get("ExitPrice", 0)), 2),
                    "pnl_pct": round(float(trade.get("PnL", 0)) * 100, 2),
                    "size": int(trade.get("Size", 0)),
                })

        return BacktestResult(
            total_return=round(float(stats.get("Return [%]", 0)), 2),
            annual_return=round(float(stats.get("Return (Ann.) [%]", 0)), 2),
            max_drawdown=round(float(stats.get("Max. Drawdown [%]", 0)), 2),
            sharpe_ratio=round(float(stats.get("Sharpe Ratio", 0)), 3),
            win_rate=round(float(stats.get("Win Rate [%]", 0)), 2),
            profit_factor=round(float(stats.get("Profit Factor", 0)), 3),
            total_trades=int(stats.get("# Trades", 0)),
            avg_trade_return=round(float(stats.get("Avg. Trade [%]", 0)), 2),
            max_consecutive_wins=int(stats.get("Max. # Wins", 0)),
            max_consecutive_losses=int(stats.get("Max. # Losses", 0)),
            equity_curve=equity_curve[::max(1, len(equity_curve) // 500)],  # Downsample
            trades=trades_list,
            params=clean_params,
        )

    def _prepare_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Convert klines DataFrame to backtesting.py format."""
        df = df.copy()

        # Rename columns to backtesting.py format
        col_map = {
            "ts": "Date",
            "open": "Open",
            "high": "High",
            "low": "Low",
            "close": "Close",
            "volume": "Volume",
        }
        df = df.rename(columns=col_map)

        # Ensure required columns exist
        required = ["Open", "High", "Low", "Close", "Volume"]
        for col in required:
            if col not in df.columns:
                raise ValueError(f"Missing column: {col}")

        # Convert to float
        for col in ["Open", "High", "Low", "Close"]:
            df[col] = pd.to_numeric(df[col], errors="coerce")
        df["Volume"] = pd.to_numeric(df["Volume"], errors="coerce").fillna(0).astype(int)

        # Set Date as index if present
        if "Date" in df.columns:
            df["Date"] = pd.to_datetime(df["Date"])
            df = df.set_index("Date")

        # Drop NaN rows
        df = df.dropna(subset=["Open", "High", "Low", "Close"])

        return df
