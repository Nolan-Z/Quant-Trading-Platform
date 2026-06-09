import logging
import time
import traceback
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.data.database import engine
from app.models import Base
from app.core.events import event_bus

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    await event_bus.connect()

    yield

    await event_bus.disconnect()
    await engine.dispose()


app = FastAPI(
    title=settings.APP_NAME,
    lifespan=lifespan,
)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error("Unhandled exception: %s\n%s", exc, traceback.format_exc())
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error", "error": str(exc) if settings.DEBUG else "Internal server error"},
    )


@app.middleware("http")
async def logging_middleware(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    duration = time.time() - start
    if duration > 2.0:
        logger.warning("Slow request: %s %s took %.2fs", request.method, request.url.path, duration)
    return response

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from app.api.v1 import market, trade, strategy, evaluation, backtest, portfolio  # noqa: E402

app.include_router(market.router, prefix=settings.API_V1_PREFIX + "/market", tags=["行情"])
app.include_router(trade.router, prefix=settings.API_V1_PREFIX + "/trades", tags=["交易"])
app.include_router(strategy.router, prefix=settings.API_V1_PREFIX + "/strategies", tags=["策略"])
app.include_router(evaluation.router, prefix=settings.API_V1_PREFIX + "/evaluations", tags=["评价"])
app.include_router(backtest.router, prefix=settings.API_V1_PREFIX + "/backtests", tags=["回测"])
app.include_router(portfolio.router, prefix=settings.API_V1_PREFIX + "/portfolio", tags=["持仓"])

from app.api.websocket import ws_router  # noqa: E402
app.include_router(ws_router)


@app.get("/health")
async def health():
    return {"status": "ok"}
