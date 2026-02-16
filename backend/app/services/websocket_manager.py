"""
WebSocket Connection Manager
Manages WebSocket connections and broadcasts real-time sensor data.
"""

import asyncio
import json
import logging
from typing import Dict, Set, List
from datetime import datetime

from fastapi import WebSocket, WebSocketDisconnect

logger = logging.getLogger(__name__)


class ConnectionManager:
    """
    Manages WebSocket connections and broadcasts messages.

    Supports subscribing to specific sensors or all sensors.
    """

    def __init__(self):
        # All active connections
        self.active_connections: Set[WebSocket] = set()

        # Connections subscribed to specific sensors
        # Format: {sensor_id: {websocket1, websocket2, ...}}
        self.sensor_subscriptions: Dict[int, Set[WebSocket]] = {}

        # Heartbeat task
        self.heartbeat_task: asyncio.Task = None

    async def connect(self, websocket: WebSocket):
        """
        Accept new WebSocket connection.

        Args:
            websocket: WebSocket connection to accept
        """
        await websocket.accept()
        self.active_connections.add(websocket)
        logger.info(f"WebSocket connected. Total connections: {len(self.active_connections)}")

        # Send welcome message
        await self.send_personal_message(
            {
                "type": "connection",
                "status": "connected",
                "timestamp": datetime.utcnow().isoformat(),
                "message": "Connected to Air Quality Monitoring System",
            },
            websocket,
        )

    def disconnect(self, websocket: WebSocket):
        """
        Remove WebSocket connection.

        Args:
            websocket: WebSocket connection to remove
        """
        self.active_connections.discard(websocket)

        # Remove from all sensor subscriptions
        for sensor_id in list(self.sensor_subscriptions.keys()):
            self.sensor_subscriptions[sensor_id].discard(websocket)
            if not self.sensor_subscriptions[sensor_id]:
                del self.sensor_subscriptions[sensor_id]

        logger.info(f"WebSocket disconnected. Total connections: {len(self.active_connections)}")

    async def send_personal_message(self, message: dict, websocket: WebSocket):
        """
        Send message to specific WebSocket connection.

        Args:
            message: Message to send
            websocket: Target WebSocket connection
        """
        try:
            await websocket.send_json(message)
        except Exception as e:
            logger.error(f"Error sending message to websocket: {e}")
            self.disconnect(websocket)

    async def broadcast(self, message: dict):
        """
        Broadcast message to all connected clients.

        Args:
            message: Message to broadcast
        """
        disconnected = set()

        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except WebSocketDisconnect:
                disconnected.add(connection)
            except Exception as e:
                logger.error(f"Error broadcasting to websocket: {e}")
                disconnected.add(connection)

        # Clean up disconnected clients
        for conn in disconnected:
            self.disconnect(conn)

    async def broadcast_to_sensor(self, sensor_id: int, message: dict):
        """
        Broadcast message to clients subscribed to specific sensor.

        Args:
            sensor_id: Sensor ID
            message: Message to broadcast
        """
        if sensor_id not in self.sensor_subscriptions:
            return

        disconnected = set()

        for connection in self.sensor_subscriptions[sensor_id]:
            try:
                await connection.send_json(message)
            except WebSocketDisconnect:
                disconnected.add(connection)
            except Exception as e:
                logger.error(f"Error broadcasting to sensor {sensor_id} subscriber: {e}")
                disconnected.add(connection)

        # Clean up disconnected clients
        for conn in disconnected:
            self.disconnect(conn)

    def subscribe_to_sensor(self, sensor_id: int, websocket: WebSocket):
        """
        Subscribe WebSocket to specific sensor updates.

        Args:
            sensor_id: Sensor ID to subscribe to
            websocket: WebSocket connection
        """
        if sensor_id not in self.sensor_subscriptions:
            self.sensor_subscriptions[sensor_id] = set()

        self.sensor_subscriptions[sensor_id].add(websocket)
        logger.info(f"WebSocket subscribed to sensor {sensor_id}")

    def unsubscribe_from_sensor(self, sensor_id: int, websocket: WebSocket):
        """
        Unsubscribe WebSocket from specific sensor updates.

        Args:
            sensor_id: Sensor ID to unsubscribe from
            websocket: WebSocket connection
        """
        if sensor_id in self.sensor_subscriptions:
            self.sensor_subscriptions[sensor_id].discard(websocket)

            if not self.sensor_subscriptions[sensor_id]:
                del self.sensor_subscriptions[sensor_id]

            logger.info(f"WebSocket unsubscribed from sensor {sensor_id}")

    async def broadcast_sensor_reading(self, reading_data: dict):
        """
        Broadcast sensor reading to all relevant subscribers.

        Args:
            reading_data: Sensor reading data
        """
        sensor_id = reading_data.get("sensor_id")

        message = {
            "type": "sensor_reading",
            "data": reading_data,
            "timestamp": datetime.utcnow().isoformat(),
        }

        # Broadcast to all connections
        await self.broadcast(message)

        # Also broadcast to specific sensor subscribers
        if sensor_id:
            await self.broadcast_to_sensor(sensor_id, message)

    async def start_heartbeat(self):
        """Start periodic heartbeat to keep connections alive."""
        while True:
            try:
                await asyncio.sleep(30)  # Send heartbeat every 30 seconds
                message = {"type": "heartbeat", "timestamp": datetime.utcnow().isoformat()}
                await self.broadcast(message)
            except Exception as e:
                logger.error(f"Error in heartbeat: {e}")


# Global connection manager instance
connection_manager = ConnectionManager()
