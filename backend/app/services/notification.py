"""Notification service: WeChat Work webhook + email alerts."""

import httpx
from dataclasses import dataclass
from enum import Enum

from app.config import settings


class NotifyLevel(str, Enum):
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"


@dataclass
class Notification:
    title: str
    content: str
    level: NotifyLevel = NotifyLevel.INFO


class Notifier:
    """Send notifications via WeChat Work webhook."""

    def __init__(self, webhook_url: str = ""):
        self.webhook_url = webhook_url

    async def send(self, notification: Notification) -> bool:
        """Send notification. Returns True if successful."""
        if not self.webhook_url:
            return False

        level_emoji = {"info": "ℹ️", "warning": "⚠️", "critical": "🚨"}
        emoji = level_emoji.get(notification.level.value, "📢")

        payload = {
            "msgtype": "markdown",
            "markdown": {
                "content": f"{emoji} **{notification.title}**\n\n{notification.content}",
            },
        }

        try:
            async with httpx.AsyncClient() as client:
                resp = await client.post(self.webhook_url, json=payload, timeout=10)
                return resp.status_code == 200
        except Exception:
            return False

    async def notify_trade(self, trade_data: dict, grade: str, score: float):
        """Send trade notification."""
        direction = trade_data.get("direction", "BUY")
        color = "🔴" if direction == "BUY" else "🟢"
        await self.send(Notification(
            title=f"{color} Trade: {trade_data.get('stock_code', '')} {direction}",
            content=(
                f"- Price: {trade_data.get('price', 0)}\n"
                f"- Quantity: {trade_data.get('quantity', 0)}\n"
                f"- Grade: **{grade}** ({score:.1f}/100)\n"
                f"- Signal: {trade_data.get('signal_reason', 'N/A')}"
            ),
            level=NotifyLevel.INFO,
        ))

    async def notify_risk_alert(self, warnings: list[str]):
        """Send risk alert notification."""
        await self.send(Notification(
            title="Risk Alert",
            content="\n".join(f"- {w}" for w in warnings),
            level=NotifyLevel.WARNING,
        ))

    async def notify_error(self, title: str, error: str):
        """Send error notification."""
        await self.send(Notification(
            title=title,
            content=f"```\n{error}\n```",
            level=NotifyLevel.CRITICAL,
        ))


# Singleton
notifier = Notifier(webhook_url="")  # Set via env or config
