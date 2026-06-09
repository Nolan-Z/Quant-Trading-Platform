"""Strategy parameter schema definitions with Pydantic validation."""

from pydantic import BaseModel, Field


class MACrossParams(BaseModel):
    """MA Cross strategy parameters."""
    fast_period: int = Field(5, ge=2, le=60, description="Short MA period")
    slow_period: int = Field(20, ge=5, le=250, description="Long MA period")
    volume_filter: bool = Field(True, description="Require volume above average")
    volume_multiplier: float = Field(1.5, ge=1.0, le=5.0, description="Volume threshold multiplier")


class MomentumParams(BaseModel):
    """Momentum strategy parameters."""
    lookback_period: int = Field(20, ge=5, le=120, description="Momentum lookback days")
    threshold_pct: float = Field(0.05, ge=0.01, le=0.30, description="Entry threshold")
    exit_threshold_pct: float = Field(-0.03, ge=-0.30, le=0, description="Exit threshold")
    rsi_period: int = Field(14, ge=5, le=30, description="RSI period")
    rsi_overbought: int = Field(70, ge=60, le=90, description="RSI overbought level")


class MeanReversionParams(BaseModel):
    """Mean reversion strategy parameters."""
    bb_period: int = Field(20, ge=5, le=60, description="Bollinger Band period")
    bb_std: float = Field(2.0, ge=1.0, le=3.5, description="Bollinger Band std dev")
    rsi_period: int = Field(14, ge=5, le=30, description="RSI period")
    rsi_oversold: int = Field(30, ge=10, le=40, description="RSI oversold level")
    rsi_overbought: int = Field(70, ge=60, le=90, description="RSI overbought level")


# Registry: strategy_type -> param schema
PARAM_SCHEMAS: dict[str, type[BaseModel]] = {
    "ma_cross": MACrossParams,
    "momentum": MomentumParams,
    "mean_reversion": MeanReversionParams,
}


def get_param_schema(strategy_type: str) -> type[BaseModel] | None:
    return PARAM_SCHEMAS.get(strategy_type)


def validate_params(strategy_type: str, params: dict) -> dict:
    """Validate and return cleaned params."""
    schema = get_param_schema(strategy_type)
    if not schema:
        return params
    return schema(**params).model_dump()
