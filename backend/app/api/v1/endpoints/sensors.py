"""Sensor endpoints."""

import logging
from typing import List
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError

from app.db.session import get_db
from app.models.sensor import Sensor
from app.schemas.sensor import SensorCreate, SensorUpdate, SensorResponse
from app.services.mqtt_user_manager import mqtt_user_manager

router = APIRouter()


@router.get("/", response_model=List[SensorResponse])
async def get_sensors(
    skip: int = 0,
    limit: int = 100,
    location_id: int = None,
    active_only: bool = False,
    online_only: bool = False,
    db: AsyncSession = Depends(get_db),
):
    """
    Get all sensors with optional filtering.

    Args:
        skip: Number of records to skip
        limit: Maximum number of records to return
        location_id: Filter by location ID
        active_only: Filter for active sensors only
        online_only: Filter for online sensors only
        db: Database session

    Returns:
        List of sensors
    """
    query = select(Sensor)

    if location_id:
        query = query.where(Sensor.location_id == location_id)
    if active_only:
        query = query.where(Sensor.is_active == True)  # noqa: E712
    if online_only:
        query = query.where(Sensor.is_online == True)  # noqa: E712

    query = query.offset(skip).limit(limit)

    result = await db.execute(query)
    sensors = result.scalars().all()
    return sensors


@router.get("/{sensor_id}", response_model=SensorResponse)
async def get_sensor(sensor_id: int, db: AsyncSession = Depends(get_db)):
    """
    Get a specific sensor by ID.

    Args:
        sensor_id: Sensor ID
        db: Database session

    Returns:
        Sensor details

    Raises:
        HTTPException: 404 if sensor not found
    """
    result = await db.execute(select(Sensor).where(Sensor.id == sensor_id))
    sensor = result.scalar_one_or_none()

    if not sensor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Sensor with ID {sensor_id} not found",
        )

    return sensor


@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_sensor(sensor: SensorCreate, db: AsyncSession = Depends(get_db)):
    """
    Create a new sensor and MQTT user.

    MQTT topic will be auto-generated as sensors/{device_id}/# if not provided.
    MQTT user is automatically created for the sensor device.

    Args:
        sensor: Sensor data
        db: Database session

    Returns:
        Dict with sensor data and MQTT credentials

    Raises:
        HTTPException: 400 if device_id already exists
    """
    sensor_data = sensor.model_dump()

    # Auto-generate mqtt_topic if not provided
    if not sensor_data.get('mqtt_topic'):
        sensor_data['mqtt_topic'] = f"sensors/{sensor_data['device_id']}/#"

    db_sensor = Sensor(**sensor_data)

    try:
        # Create sensor in main database
        db.add(db_sensor)
        await db.commit()
        await db.refresh(db_sensor)

        # Auto-create MQTT user and ACL entry
        device_id = db_sensor.device_id
        success, mqtt_password, error = await mqtt_user_manager.create_mqtt_user(device_id)

        if not success:
            # Log warning but don't fail sensor creation
            # MQTT user can be created manually later
            logger = logging.getLogger(__name__)
            logger.warning(f"Failed to create MQTT user for {device_id}: {error}")
            mqtt_password = None

        # Return sensor data with MQTT credentials
        return {
            **SensorResponse.model_validate(db_sensor).model_dump(),
            "mqtt_credentials": {
                "username": device_id,
                "password": mqtt_password,
                "topic": db_sensor.mqtt_topic,
                "broker": "emqx:1883"
            } if mqtt_password else None
        }

    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Sensor with this device_id already exists",
        )


@router.patch("/{sensor_id}", response_model=SensorResponse)
async def update_sensor(
    sensor_id: int,
    sensor_update: SensorUpdate,
    db: AsyncSession = Depends(get_db),
):
    """
    Update a sensor.

    Args:
        sensor_id: Sensor ID
        sensor_update: Updated sensor data
        db: Database session

    Returns:
        Updated sensor

    Raises:
        HTTPException: 404 if sensor not found
    """
    result = await db.execute(select(Sensor).where(Sensor.id == sensor_id))
    db_sensor = result.scalar_one_or_none()

    if not db_sensor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Sensor with ID {sensor_id} not found",
        )

    # Update only provided fields
    update_data = sensor_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_sensor, field, value)

    try:
        await db.commit()
        await db.refresh(db_sensor)
        return db_sensor
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Sensor with this device_id already exists",
        )


@router.post("/{sensor_id}/heartbeat", response_model=SensorResponse)
async def sensor_heartbeat(sensor_id: int, db: AsyncSession = Depends(get_db)):
    """
    Update sensor last_seen timestamp and mark as online.

    Args:
        sensor_id: Sensor ID
        db: Database session

    Returns:
        Updated sensor

    Raises:
        HTTPException: 404 if sensor not found
    """
    result = await db.execute(
        update(Sensor)
        .where(Sensor.id == sensor_id)
        .values(last_seen_at=datetime.utcnow(), is_online=True)
        .returning(Sensor)
    )

    await db.commit()
    sensor = result.scalar_one_or_none()

    if not sensor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Sensor with ID {sensor_id} not found",
        )

    return sensor


@router.delete("/{sensor_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_sensor(sensor_id: int, db: AsyncSession = Depends(get_db)):
    """
    Delete a sensor and associated MQTT user.

    Args:
        sensor_id: Sensor ID
        db: Database session

    Raises:
        HTTPException: 404 if sensor not found
    """
    logger = logging.getLogger(__name__)

    result = await db.execute(select(Sensor).where(Sensor.id == sensor_id))
    db_sensor = result.scalar_one_or_none()

    if not db_sensor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Sensor with ID {sensor_id} not found",
        )

    device_id = db_sensor.device_id

    # Delete sensor from main database
    await db.delete(db_sensor)
    await db.commit()

    # Delete MQTT user and ACL entries
    success, error = await mqtt_user_manager.delete_mqtt_user(device_id)
    if not success:
        logger.warning(f"Failed to delete MQTT user for {device_id}: {error}")
