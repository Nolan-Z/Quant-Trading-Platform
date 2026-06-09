"""Backtest metrics: additional calculations beyond backtesting.py defaults."""

import numpy as np


def calculate_calmar(annual_return_pct: float, max_drawdown_pct: float) -> float:
    """Calmar ratio = annual return / max drawdown."""
    if max_drawdown_pct == 0:
        return 0.0
    return round(annual_return_pct / abs(max_drawdown_pct), 3)


def calculate_sortino(equity_curve: list[float], risk_free_rate: float = 0.03) -> float:
    """Sortino ratio = excess return / downside deviation."""
    if len(equity_curve) < 2:
        return 0.0
    returns = np.diff(equity_curve) / equity_curve[:-1]
    excess = returns - risk_free_rate / 252
    downside = returns[returns < 0]
    if len(downside) == 0 or np.std(downside) == 0:
        return 0.0
    return round(float(np.mean(excess) / np.std(downside) * np.sqrt(252)), 3)


def calculate_rolling_sharpe(equity_curve: list[float], window: int = 60) -> list[float]:
    """Rolling Sharpe ratio over window days."""
    if len(equity_curve) < window:
        return []
    returns = np.diff(equity_curve) / equity_curve[:-1]
    rolling = []
    for i in range(window, len(returns)):
        window_returns = returns[i - window:i]
        if np.std(window_returns) == 0:
            rolling.append(0.0)
        else:
            sharpe = np.mean(window_returns) / np.std(window_returns) * np.sqrt(252)
            rolling.append(round(float(sharpe), 3))
    return rolling


def format_backtest_summary(result) -> str:
    """Format backtest result as readable text."""
    return f"""
Backtest Summary
================
Total Return:    {result.total_return}%
Annual Return:   {result.annual_return}%
Max Drawdown:    {result.max_drawdown}%
Sharpe Ratio:    {result.sharpe_ratio}
Win Rate:        {result.win_rate}%
Profit Factor:   {result.profit_factor}
Total Trades:    {result.total_trades}
Avg Trade:       {result.avg_trade_return}%
Consecutive W:   {result.max_consecutive_wins}
Consecutive L:   {result.max_consecutive_losses}
""".strip()
