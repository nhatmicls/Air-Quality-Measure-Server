"""
MQTT Client Service
Handles MQTT connection and message processing for sensor data ingestion.
"""

import asyncio
import json
import logging
from datetime import datetime
from typing import Optional, Callable
from contextlib import asynccontextmanager

from aiomqtt import Client, Message
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update

from app.core.config import settings
from app.models.sensor import Sensor
from app.models.sensor_reading import SensorReading
from app.services.aqi_calculator import calculate_aqi
from app.middleware.device_validation import device_validator
from app.schemas.sensor_data import SensorReadingData
from pydantic import ValidationError

logger = logging.getLogger(__name__)


class MQTTService:
    """
    MQTT Service for handling sensor data ingestion.

    Subscribes to sensor MQTT topics and processes incoming sensor readings.
    """

    def __init__(self):
        self.client: Optional[Client] = None
        self.running = False
        self.message_handlers: list[Callable] = []

    @asynccontextmanager
    async def connect(self):
        """
        Connect to MQTT broker with async context manager.

        Yields:
            Client: Connected MQTT client
        """
        async with Client(
            hostname=settings.MQTT_BROKER_HOST,
            port=settings.MQTT_BROKER_PORT,
            username=settings.MQTT_USERNAME,
            password=settings.MQTT_PASSWORD,
            identifier=f"aqms_backend_{datetime.utcnow().timestamp()}",
        ) as client:
            logger.info(
                f"Connected to MQTT broker at {settings.MQTT_BROKER_HOST}:{settings.MQTT_BROKER_PORT}"
            )
            self.client = client
            yield client

    async def subscribe_to_sensors(self, db_session_factory):
        """
        Subscribe to all active sensor MQTT topics.

        Args:
            db_session_factory: Async session factory for database operations
        """
        self.running = True

        async with self.connect() as client:
            # Subscribe to all sensor topics (wildcard)
            await client.subscribe("sensors/#")
            logger.info("Subscribed to sensors/# topic")

            # Process incoming messages
            async for message in client.messages:
                try:
                    await self.process_message(message, db_session_factory)
                except Exception as e:
                    logger.error(f"Error processing MQTT message: {e}", exc_info=True)

    async def process_message(self, message: Message, db_session_factory):
        """
        Process incoming MQTT message and save sensor reading to database.

        Args:
            message: MQTT message
            db_session_factory: Async session factory
        """
        topic = str(message.topic)

        try:
            # Parse message payload
            payload = json.loads(message.payload.decode())

            logger.debug(f"Received message on topic {topic}: {payload}")

            # Validate schema
            try:
                sensor_data = SensorReadingData(**payload)
            except ValidationError as e:
                logger.warning(f"Invalid sensor data schema from {topic}: {e}")
                return  # Silent rejection

            # Validate device credentials
            async with db_session_factory() as db:
                is_valid, error = await device_validator.validate_device(
                    device_uuid=sensor_data.device_uuid,
                    device_id=sensor_data.device_id,
                    db=db,
                )

                if not is_valid:
                    logger.warning(
                        f"Rejected sensor data from {topic}: {error}"
                    )
                    return  # Silent rejection

                # Get sensor from database
                result = await db.execute(
                    select(Sensor).where(Sensor.device_id == sensor_data.device_id)
                )
                sensor = result.scalar_one_or_none()

                if not sensor:
                    logger.warning(f"Sensor with device_id {sensor_data.device_id} not found")
                    return

                if not sensor.is_active:
                    logger.debug(f"Sensor {sensor_data.device_id} is not active, ignoring message")
                    return

                # Update sensor last_seen and online status
                await db.execute(
                    update(Sensor)
                    .where(Sensor.id == sensor.id)
                    .values(last_seen_at=datetime.utcnow(), is_online=True)
                )

                # Extract sensor measurements from data field
                measurements = sensor_data.data

                # Create sensor reading
                reading_data = {
                    "timestamp": sensor_data.timestamp,
                    "sensor_id": sensor.id,
                    "pm25": measurements.get("pm25"),
                    "pm10": measurements.get("pm10"),
                    "pm1": measurements.get("pm1"),
                    "temperature": measurements.get("temperature"),
                    "humidity": measurements.get("humidity"),
                    "pressure": measurements.get("pressure"),
                    "co2": measurements.get("co2"),
                    "co": measurements.get("co"),
                    "no2": measurements.get("no2"),
                    "o3": measurements.get("o3"),
                    "so2": measurements.get("so2"),
                    "voc": measurements.get("voc"),
                    "battery_level": measurements.get("battery_level"),
                    "signal_strength": measurements.get("signal_strength"),
                }

                # Calculate AQI if PM2.5 is available
                if reading_data["pm25"] is not None:
                    aqi_result = calculate_aqi(reading_data["pm25"], pollutant="pm25")
                    reading_data["aqi"] = aqi_result["aqi"]
                    reading_data["aqi_category"] = aqi_result["category"]

                # Save reading to database
                reading = SensorReading(**reading_data)
                db.add(reading)
                await db.commit()

                logger.info(
                    f"Saved reading for sensor {sensor_data.device_id} (ID: {sensor.id}), "
                    f"PM2.5: {reading_data['pm25']}, AQI: {reading_data.get('aqi')}"
                )

        except json.JSONDecodeError:
            logger.error(f"Failed to decode JSON payload from {topic}: {message.payload}")
        except Exception as e:
            logger.error(f"Error processing message from {topic}: {e}", exc_info=True)

    async def publish(self, topic: str, payload: dict):
        """
        Publish message to MQTT topic.

        Args:
            topic: MQTT topic
            payload: Message payload (will be converted to JSON)
        """
        if not self.client:
            logger.warning("MQTT client not connected")
            return

        try:
            message = json.dumps(payload)
            await self.client.publish(topic, message)
            logger.debug(f"Published to {topic}: {message}")
        except Exception as e:
            logger.error(f"Failed to publish to {topic}: {e}", exc_info=True)

    async def stop(self):
        """Stop the MQTT service."""
        self.running = False
        logger.info("MQTT service stopped")


# Global MQTT service instance
mqtt_service = MQTTService()
