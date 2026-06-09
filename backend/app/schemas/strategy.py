from datetime import datetime

from pydantic import BaseModel


class StrategyCreate(BaseModel):
    name: str
    description: str | None = None
    strategy_type: str
    params: dict
    param_schema: dict


class StrategyOut(BaseModel):
    id: int
    name: str
    description: str | None
    strategy_type: str
    status: str
    current_version: int
    created_at: datetime

    model_config = {"from_attributes": True}


class StrategyVersionOut(BaseModel):
    id: int
    strategy_id: int
    version: int
    params: dict
    param_schema: dict
    changelog: str | None
    created_at: datetime

    model_config = {"from_attributes": True}
