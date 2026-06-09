"""WebSocket endpoint with heartbeat + reconnect + event stream."""

import asyncio
import json

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.core.events import event_bus, StreamName

ws_router = APIRouter()


class ConnectionManager:
    """Manages WebSocket connections with heartbeat."""

    def __init__(self):
        self.active: dict[str, WebSocket] = {}

    async def connect(self, ws: WebSocket, client_id: str):
        await ws.accept()
        self.active[client_id] = ws

    def disconnect(self, client_id: str):
        self.active.pop(client_id, None)

    async def broadcast(self, message: dict):
        dead = []
        for client_id, ws in self.active.items():
            try:
                await ws.send_json(message)
            except Exception:
                dead.append(client_id)
        for cid in dead:
            self.active.pop(cid, None)


manager = ConnectionManager()


@ws_router.websocket("/ws/{client_id}")
async def websocket_endpoint(ws: WebSocket, client_id: str):
    await manager.connect(ws, client_id)

    # Start heartbeat task
    async def heartbeat():
        while True:
            try:
                await asyncio.sleep(30)
                await ws.send_json({"type": "ping"})
            except Exception:
                break

    heartbeat_task = asyncio.create_task(heartbeat())

    # Start event stream task
    async def stream_events():
        await event_bus.create_consumer_group(StreamName.TRADE_EVENTS, f"ws_{client_id}")
        while True:
            try:
                events = await event_bus.consume(
                    StreamName.TRADE_EVENTS,
                    group=f"ws_{client_id}",
                    consumer=client_id,
                    count=5,
                    block_ms=2000,
                )
                for msg_id, event in events:
                    await ws.send_json({
                        "type": event.type.value,
                        "data": event.data,
                        "timestamp": event.timestamp,
                    })
                    await event_bus.ack(StreamName.TRADE_EVENTS, f"ws_{client_id}", msg_id)
            except Exception:
                await asyncio.sleep(1)

    stream_task = asyncio.create_task(stream_events())

    try:
        while True:
            data = await ws.receive_text()
            msg = json.loads(data)
            if msg.get("type") == "pong":
                pass  # Heartbeat response received
    except WebSocketDisconnect:
        pass
    finally:
        heartbeat_task.cancel()
        stream_task.cancel()
        manager.disconnect(client_id)
