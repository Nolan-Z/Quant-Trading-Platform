from datetime import datetime

from pydantic import BaseModel


class TradeCreate(BaseModel):
    stock_code: str
    direction: str  # BUY / SELL
    price: float
    quantity: int
    strategy_id: int | None = None
    order_type: str = "LIMIT"
    signal_reason: str | None = None
    notes: str | None = None
    executed_at: datetime


class TradeOut(BaseModel):
    id: int
    stock_id: int
    direction: str
    price: float
    quantity: int
    amount: float
    commission: float | None
    tax: float | None
    order_type: str | None
    signal_reason: str | None
    executed_at: datetime
    created_at: datetime
    notes: str | None

    model_config = {"from_attributes": True}
