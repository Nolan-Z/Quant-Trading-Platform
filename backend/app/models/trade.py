from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, Numeric, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.data.database import Base


class Trade(Base):
    __tablename__ = "trades"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer, default=1)
    strategy_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("strategies.id"))
    strategy_version: Mapped[int | None] = mapped_column(Integer)
    stock_id: Mapped[int] = mapped_column(Integer, ForeignKey("stocks.id"), nullable=False)
    direction: Mapped[str] = mapped_column(String(10), nullable=False)  # BUY / SELL
    price: Mapped[float] = mapped_column(Numeric(12, 4), nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    amount: Mapped[float] = mapped_column(Numeric(18, 2), nullable=False)
    commission: Mapped[float | None] = mapped_column(Numeric(10, 4))
    tax: Mapped[float | None] = mapped_column(Numeric(10, 4))
    order_type: Mapped[str | None] = mapped_column(String(20))
    signal_reason: Mapped[str | None] = mapped_column(Text)
    strategy_params: Mapped[dict | None] = mapped_column(JSONB)  # 策略参数快照
    executed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    notes: Mapped[str | None] = mapped_column(Text)


class TradeWAL(Base):
    __tablename__ = "trade_wal"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    trade_data: Mapped[dict] = mapped_column(JSONB, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="pending")  # pending/committed/rolled_back
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    committed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
