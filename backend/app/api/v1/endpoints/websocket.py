"""WebSocket endpoint for real-time data streaming."""

import asyncio
import json
import logging
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.services.websocket_manager import connection_manager

logger = logging.getLogger(__name__)
router = APIRouter()


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for real-time sensor data.

    Clients can subscribe to specific sensors or receive all sensor updates.

    Message format:
        Client -> Server:
            {"action": "subscribe", "sensor_id": 123}
            {"action": "unsubscribe", "sensor_id": 123}
            {"action": "ping"}

        Server -> Client:
            {"type": "sensor_reading", "data": {...}}
            {"type": "heartbeat", "timestamp": "..."}
            {"type": "connection", "status": "connected"}
    """
    await connection_manager.connect(websocket)

    try:
        while True:
            # Receive messages from client
            data = await websocket.receive_text()

            try:
                message = json.loads(data)
                action = message.get("action")

                if action == "subscribe":
                    sensor_id = message.get("sensor_id")
                    if sensor_id:
                        connection_manager.subscribe_to_sensor(sensor_id, websocket)
                        await connection_manager.send_personal_message(
                            {
                                "type": "subscription",
                                "status": "subscribed",
                                "sensor_id": sensor_id,
                            },
                            websocket,
                        )

                elif action == "unsubscribe":
                    sensor_id = message.get("sensor_id")
                    if sensor_id:
                        connection_manager.unsubscribe_from_sensor(sensor_id, websocket)
                        await connection_manager.send_personal_message(
                            {
                                "type": "subscription",
                                "status": "unsubscribed",
                                "sensor_id": sensor_id,
                            },
                            websocket,
                        )

                elif action == "ping":
                    await connection_manager.send_personal_message(
                        {"type": "pong"}, websocket
                    )

                else:
                    await connection_manager.send_personal_message(
                        {"type": "error", "message": f"Unknown action: {action}"}, websocket
                    )

            except json.JSONDecodeError:
                await connection_manager.send_personal_message(
                    {"type": "error", "message": "Invalid JSON"}, websocket
                )

    except WebSocketDisconnect:
        connection_manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"WebSocket error: {e}", exc_info=True)
        connection_manager.disconnect(websocket)
