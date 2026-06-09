"""Strategy API with param validation."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.data.database import get_db
from app.models.strategy import Strategy, StrategyVersion
from app.schemas.strategy import StrategyCreate, StrategyOut, StrategyVersionOut
from app.strategies.registry import list_strategy_types
from app.strategies.schema import validate_params, get_param_schema

router = APIRouter()


@router.get("/types")
async def get_strategy_types():
    """List available strategy types and their default params."""
    types = list_strategy_types()
    for t in types:
        schema = get_param_schema(t["type"])
        if schema:
            t["default_params"] = schema().model_dump()
            t["param_schema"] = schema.model_json_schema()
    return types


@router.get("", response_model=list[StrategyOut])
async def list_strategies(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Strategy).order_by(Strategy.created_at.desc()))
    return result.scalars().all()


@router.post("", response_model=StrategyOut)
async def create_strategy(req: StrategyCreate, db: AsyncSession = Depends(get_db)):
    # Validate strategy type
    valid_types = [t["type"] for t in list_strategy_types()]
    if req.strategy_type not in valid_types:
        raise HTTPException(400, f"Invalid strategy type. Valid: {valid_types}")

    # Validate params against schema
    try:
        clean_params = validate_params(req.strategy_type, req.params)
    except Exception as e:
        raise HTTPException(400, f"Invalid params: {e}")

    strategy = Strategy(
        name=req.name,
        description=req.description,
        strategy_type=req.strategy_type,
    )
    db.add(strategy)
    await db.flush()

    schema = get_param_schema(req.strategy_type)
    version = StrategyVersion(
        strategy_id=strategy.id,
        version=1,
        params=clean_params,
        param_schema=schema.model_json_schema() if schema else {},
    )
    db.add(version)
    await db.commit()
    await db.refresh(strategy)
    return strategy


@router.get("/{strategy_id}/versions", response_model=list[StrategyVersionOut])
async def list_versions(strategy_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(StrategyVersion)
        .where(StrategyVersion.strategy_id == strategy_id)
        .order_by(StrategyVersion.version.desc())
    )
    return result.scalars().all()
