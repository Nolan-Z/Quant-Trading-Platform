"""Strategy registry: maps strategy_type to backtesting.py Strategy class."""

from app.strategies.base import AShareStrategy
from app.strategies.builtin.ma_cross import MACrossStrategy
from app.strategies.builtin.momentum import MomentumStrategy
from app.strategies.builtin.mean_reversion import MeanReversionStrategy


STRATEGY_REGISTRY: dict[str, type[AShareStrategy]] = {
    "ma_cross": MACrossStrategy,
    "momentum": MomentumStrategy,
    "mean_reversion": MeanReversionStrategy,
}


def get_strategy_class(strategy_type: str) -> type[AShareStrategy] | None:
    return STRATEGY_REGISTRY.get(strategy_type)


def list_strategy_types() -> list[dict]:
    return [
        {"type": "ma_cross", "name": "MA Cross", "description": "Golden/death cross of fast and slow moving averages"},
        {"type": "momentum", "name": "Momentum", "description": "Buy strong momentum, sell on reversal"},
        {"type": "mean_reversion", "name": "Mean Reversion", "description": "Buy oversold at lower band, sell at upper band"},
    ]
