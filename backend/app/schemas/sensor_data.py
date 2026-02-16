"""Standardized sensor data schemas."""

from datetime import datetime
from typing import Dict, Any
from uuid import UUID
from pydantic import BaseModel, Field, field_validator
import re


class SensorDataBase(BaseModel):
    """
    Base schema for all sensor communications.

    Required fields for all sensor data transmissions.
    """

    timestamp: datetime = Field(..., description="Device timestamp (ISO8601)")
    timezone: str = Field(..., min_length=5, max_length=6, description="Timezone offset (±HHMM)")
    device_uuid: UUID = Field(..., description="Approved device UUID")
    device_id: str = Field(..., min_length=1, max_length=100, description="Device ID")
    api_version: str = Field("1.0", description="API version")

    @field_validator("timezone")
    @classmethod
    def validate_timezone(cls, v: str) -> str:
        """Validate timezone format (±HHMM)."""
        if not re.match(r"^[+-]\d{4}$", v):
            raise ValueError("Timezone must be in format ±HHMM")
        return v


class SensorReadingData(SensorDataBase):
    """
    Sensor reading data with measurements.

    Example:
    {
      "timestamp": "2024-06-01T12:00:00Z",
      "timezone": "+0000",
      "device_uuid": "550e8400-e29b-41d4-a716-446655440000",
      "device_id": "sensor_12345",
      "api_version": "1.0",
      "data": {
        "pm25": 25.5,
        "temperature": 22.0,
        "humidity": 60.0
      }
    }
    """

    data: Dict[str, Any] = Field(..., description="Sensor measurements")
