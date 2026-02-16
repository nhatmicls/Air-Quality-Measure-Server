"""Sensor readings endpoints."""

from typing import List, Optional
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, text

from app.db.session import get_db
from app.models.sensor_reading import SensorReading
from app.schemas.reading import SensorReadingCreate, SensorReadingResponse

router = APIRouter()


@router.get("/", response_model=List[SensorReadingResponse])
async def get_readings(
    sensor_id: Optional[int] = None,
    start_time: Optional[datetime] = Query(None, description="Start timestamp"),
    end_time: Optional[datetime] = Query(None, description="End timestamp"),
    limit: int = Query(1000, le=10000, description="Maximum number of records"),
    db: AsyncSession = Depends(get_db),
):
    """
    Get sensor readings with time-range filtering.

    Args:
        sensor_id: Filter by sensor ID
        start_time: Start of time range
        end_time: End of time range
        limit: Maximum number of records to return
        db: Database session

    Returns:
        List of sensor readings
    """
    # Default time range: last 24 hours
    if not end_time:
        end_time = datetime.utcnow()
    if not start_time:
        start_time = end_time - timedelta(hours=24)

    query = select(SensorReading).where(
        SensorReading.timestamp >= start_time, SensorReading.timestamp <= end_time
    )

    if sensor_id:
        query = query.where(SensorReading.sensor_id == sensor_id)

    query = query.order_by(SensorReading.timestamp.desc()).limit(limit)

    result = await db.execute(query)
    readings = result.scalars().all()
    return readings


@router.get("/latest", response_model=List[SensorReadingResponse])
async def get_latest_readings(
    sensor_id: Optional[int] = None,
    db: AsyncSession = Depends(get_db),
):
    """
    Get the latest reading for each sensor (or specific sensor).

    Args:
        sensor_id: Optional sensor ID to filter
        db: Database session

    Returns:
        List of latest sensor readings
    """
    if sensor_id:
        # Get latest reading for specific sensor
        query = (
            select(SensorReading)
            .where(SensorReading.sensor_id == sensor_id)
            .order_by(SensorReading.timestamp.desc())
            .limit(1)
        )
    else:
        # Get latest reading for each sensor using DISTINCT ON
        query = text(
            """
            SELECT DISTINCT ON (sensor_id) *
            FROM aqms.sensor_readings
            ORDER BY sensor_id, timestamp DESC
            """
        )

    result = await db.execute(query)

    if sensor_id:
        readings = result.scalars().all()
    else:
        readings = [SensorReading(**dict(row._mapping)) for row in result]

    return readings


@router.get("/hourly")
async def get_hourly_aggregates(
    sensor_id: Optional[int] = None,
    start_time: Optional[datetime] = Query(None),
    end_time: Optional[datetime] = Query(None),
    limit: int = Query(168, le=1000, description="Max hours (default: 7 days)"),
    db: AsyncSession = Depends(get_db),
):
    """
    Get hourly aggregated sensor data.

    Args:
        sensor_id: Filter by sensor ID
        start_time: Start of time range
        end_time: End of time range
        limit: Maximum number of hours to return
        db: Database session

    Returns:
        List of hourly aggregates
    """
    if not end_time:
        end_time = datetime.utcnow()
    if not start_time:
        start_time = end_time - timedelta(days=7)

    query = """
        SELECT *
        FROM aqms.sensor_readings_hourly
        WHERE bucket >= :start_time AND bucket <= :end_time
    """

    if sensor_id:
        query += " AND sensor_id = :sensor_id"

    query += " ORDER BY bucket DESC LIMIT :limit"

    params = {"start_time": start_time, "end_time": end_time, "limit": limit}
    if sensor_id:
        params["sensor_id"] = sensor_id

    result = await db.execute(text(query), params)
    rows = result.fetchall()

    return [dict(row._mapping) for row in rows]


@router.get("/daily")
async def get_daily_aggregates(
    sensor_id: Optional[int] = None,
    start_time: Optional[datetime] = Query(None),
    end_time: Optional[datetime] = Query(None),
    limit: int = Query(30, le=365, description="Max days (default: 30 days)"),
    db: AsyncSession = Depends(get_db),
):
    """
    Get daily aggregated sensor data.

    Args:
        sensor_id: Filter by sensor ID
        start_time: Start of time range
        end_time: End of time range
        limit: Maximum number of days to return
        db: Database session

    Returns:
        List of daily aggregates
    """
    if not end_time:
        end_time = datetime.utcnow()
    if not start_time:
        start_time = end_time - timedelta(days=30)

    query = """
        SELECT *
        FROM aqms.sensor_readings_daily
        WHERE bucket >= :start_time AND bucket <= :end_time
    """

    if sensor_id:
        query += " AND sensor_id = :sensor_id"

    query += " ORDER BY bucket DESC LIMIT :limit"

    params = {"start_time": start_time, "end_time": end_time, "limit": limit}
    if sensor_id:
        params["sensor_id"] = sensor_id

    result = await db.execute(text(query), params)
    rows = result.fetchall()

    return [dict(row._mapping) for row in rows]


@router.post("/", response_model=SensorReadingResponse, status_code=status.HTTP_201_CREATED)
async def create_reading(reading: SensorReadingCreate, db: AsyncSession = Depends(get_db)):
    """
    Create a new sensor reading.

    Args:
        reading: Sensor reading data
        db: Database session

    Returns:
        Created sensor reading

    Note:
        This endpoint is typically used by MQTT ingestion service,
        not directly called by clients.
    """
    db_reading = SensorReading(**reading.model_dump())

    try:
        db.add(db_reading)
        await db.commit()
        await db.refresh(db_reading)
        return db_reading
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=f"Failed to create reading: {str(e)}"
        )
