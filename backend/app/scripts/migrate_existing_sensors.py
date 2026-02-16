"""
Migrate existing sensors to UUID-based registration system.

This script:
1. Finds all sensors without device_uuid
2. Generates UUID v4 for each
3. Creates approved registration entry
4. Creates MQTT user (username=UUID, password=UUID)
5. Updates sensor record with UUID and registration_id

Run: python -m app.scripts.migrate_existing_sensors
"""

import asyncio
import logging
from uuid import uuid4
from datetime import datetime, timezone
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import AsyncSessionLocal
from app.models.sensor import Sensor
from app.models.device_registration import DeviceRegistration, RegistrationStatus
from app.services.mqtt_user_manager import mqtt_user_manager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def migrate_sensor(sensor: Sensor, db: AsyncSession) -> bool:
    """
    Migrate single sensor to UUID system.

    Args:
        sensor: Sensor to migrate
        db: Database session

    Returns:
        True if successful, False otherwise
    """
    try:
        # Generate UUID
        device_uuid = uuid4()
        device_uuid_str = str(device_uuid)

        logger.info(f"Migrating sensor {sensor.id} (device_id={sensor.device_id})")

        # Create registration entry
        registration = DeviceRegistration(
            device_id=sensor.device_id,
            api_version="1.0",
            request_timestamp=sensor.created_at,
            request_timezone="+0000",  # Default, unknown from existing sensors
            status=RegistrationStatus.APPROVED,
            device_uuid=device_uuid,
            approved_at=datetime.now(timezone.utc),
            approved_by="auto_migration",
        )

        db.add(registration)
        await db.flush()  # Get registration.id

        # Create MQTT user
        success, error = await mqtt_user_manager.create_mqtt_user_with_uuid(device_uuid_str)

        if not success:
            logger.error(f"Failed to create MQTT user for {sensor.device_id}: {error}")
            # Continue anyway, MQTT user can be created manually
            # Don't block migration

        # Update sensor
        sensor.device_uuid = device_uuid
        sensor.registration_id = registration.id

        await db.commit()

        logger.info(
            f"✅ Migrated sensor {sensor.id}: "
            f"device_id={sensor.device_id}, uuid={device_uuid_str}"
        )

        return True

    except Exception as e:
        logger.error(f"❌ Failed to migrate sensor {sensor.id}: {e}", exc_info=True)
        await db.rollback()
        return False


async def migrate_all_sensors():
    """Migrate all existing sensors."""
    async with AsyncSessionLocal() as db:
        # Find sensors without UUID
        result = await db.execute(
            select(Sensor).where(Sensor.device_uuid.is_(None))
        )
        sensors = result.scalars().all()

        total = len(sensors)
        logger.info(f"Found {total} sensors to migrate")

        if total == 0:
            logger.info("No sensors to migrate")
            return

        success_count = 0
        fail_count = 0

        for sensor in sensors:
            success = await migrate_sensor(sensor, db)
            if success:
                success_count += 1
            else:
                fail_count += 1

        logger.info(f"\n{'='*50}")
        logger.info(f"Migration complete!")
        logger.info(f"Total: {total}")
        logger.info(f"✅ Success: {success_count}")
        logger.info(f"❌ Failed: {fail_count}")
        logger.info(f"{'='*50}\n")


if __name__ == "__main__":
    asyncio.run(migrate_all_sensors())
