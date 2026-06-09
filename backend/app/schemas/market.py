from datetime import date, datetime

from pydantic import BaseModel


class StockOut(BaseModel):
    id: int
    code: str
    name: str
    market: str
    sector: str | None
    is_active: bool

    model_config = {"from_attributes": True}


class KlineOut(BaseModel):
    ts: datetime
    open: float
    high: float
    low: float
    close: float
    volume: int
    amount: float
