"""Redis Streams event system: durable, consumer groups, ACK-based."""

import json
from dataclasses import dataclass, asdict
from datetime import datetime
from enum import Enum

import redis.asyncio as redis

from app.config import settings


class StreamName(str, Enum):
    TRADE_EVENTS = "trade_events"
    MARKET_EVENTS = "market_events"
    NOTIFICATION_EVENTS = "notification_events"


class EventType(str, Enum):
    TRADE_CREATED = "trade_created"
    TRADE_EVALUATED = "trade_evaluated"
    POSITION_UPDATED = "position_updated"
    RISK_ALERT = "risk_alert"
    PRICE_UPDATE = "price_update"


@dataclass
class Event:
    type: EventType
    data: dict
    timestamp: str = ""

    def __post_init__(self):
        if not self.timestamp:
            self.timestamp = datetime.utcnow().isoformat()

    def to_json(self) -> str:
        return json.dumps(asdict(self), default=str)


class EventBus:
    """Redis Streams event bus with consumer groups."""

    def __init__(self):
        self._redis: redis.Redis | None = None

    async def connect(self):
        self._redis = redis.from_url(settings.REDIS_URL, decode_responses=True)

    async def disconnect(self):
        if self._redis:
            await self._redis.close()

    @property
    def redis(self) -> redis.Redis:
        if not self._redis:
            raise RuntimeError("EventBus not connected")
        return self._redis

    async def publish(self, stream: StreamName, event: Event) -> str:
        """Publish event to a stream. Returns message ID."""
        return await self.redis.xadd(
            stream.value,
            {"event": event.to_json()},
            maxlen=100_000,  # Cap stream size
        )

    async def create_consumer_group(self, stream: StreamName, group: str):
        """Create consumer group (idempotent)."""
        try:
            await self.redis.xgroup_create(stream.value, group, id="0", mkstream=True)
        except redis.ResponseError as e:
            if "BUSYGROUP" not in str(e):
                raise

    async def consume(
        self,
        stream: StreamName,
        group: str,
        consumer: str,
        count: int = 10,
        block_ms: int = 5000,
    ) -> list[tuple[str, Event]]:
        """Consume events from a consumer group. Returns (message_id, event) pairs."""
        results = await self.redis.xreadgroup(
            groupname=group,
            consumername=consumer,
            streams={stream.value: ">"},
            count=count,
            block=block_ms,
        )
        events = []
        for stream_name, messages in results:
            for msg_id, fields in messages:
                try:
                    event_data = json.loads(fields["event"])
                    event = Event(
                        type=EventType(event_data["type"]),
                        data=event_data["data"],
                        timestamp=event_data.get("timestamp", ""),
                    )
                    events.append((msg_id, event))
                except (json.JSONDecodeError, KeyError, ValueError):
                    continue
        return events

    async def ack(self, stream: StreamName, group: str, msg_id: str):
        """Acknowledge a message."""
        await self.redis.xack(stream.value, group, msg_id)

    async def pending(self, stream: StreamName, group: str, count: int = 100):
        """Get pending (unacknowledged) messages for reprocessing."""
        return await self.redis.xpending_range(
            stream.value, group, min="-", max="+", count=count
        )


# Singleton
event_bus = EventBus()
