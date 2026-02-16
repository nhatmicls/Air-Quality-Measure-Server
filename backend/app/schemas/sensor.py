"""Pydantic schemas for Sensor model."""

from datetime import datetime
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field, field_validator


class SensorBase(BaseModel):
    """Base sensor schema with common attributes."""

    device_id: str = Field(..., min_length=1, max_length=100, description="Hardware device ID")
    name: str = Field(..., min_length=1, max_length=255, description="Sensor name")
    model: Optional[str] = Field(None, max_length=100, description="Sensor model")
    manufacturer: Optional[str] = Field(None, max_length=100, description="Manufacturer name")
    location_id: int = Field(..., description="Location ID where sensor is installed")
    mqtt_topic: Optional[str] = Field(None, min_length=1, max_length=255, description="MQTT topic for sensor data (auto-generated if not provided)")
    calibration_data: Optional[Dict[str, Any]] = Field(None, description="Calibration coefficients")
    is_active: bool = Field(True, description="Whether sensor is active")
    firmware_version: Optional[str] = Field(None, max_length=50)
    hardware_version: Optional[str] = Field(None, max_length=50)
    notes: Optional[str] = None


class SensorCreate(SensorBase):
    """Schema for creating a new sensor.

    MQTT topic will be auto-generated as sensors/{device_id}/# if not provided.
    """

    @field_validator('mqtt_topic')
    @classmethod
    def validate_mqtt_topic(cls, v: Optional[str], info) -> Optional[str]:
        """Validate that mqtt_topic matches the required pattern if provided."""
        if v is None:
            return v

        # Get device_id from the data being validated
        device_id = info.data.get('device_id')
        if not device_id:
            raise ValueError('device_id is required when mqtt_topic is provided')

        # Expected pattern: sensors/{device_id}/#
        expected_topic = f"sensors/{device_id}/#"

        if v != expected_topic:
            raise ValueError(
                f'mqtt_topic must match pattern: sensors/{{device_id}}/# '
                f'(expected: {expected_topic}, got: {v})'
            )

        return v


class SensorUpdate(BaseModel):
    """Schema for updating an existing sensor."""

    device_id: Optional[str] = Field(None, min_length=1, max_length=100)
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    model: Optional[str] = Field(None, max_length=100)
    manufacturer: Optional[str] = Field(None, max_length=100)
    location_id: Optional[int] = None
    mqtt_topic: Optional[str] = Field(None, min_length=1, max_length=255)
    calibration_data: Optional[Dict[str, Any]] = None
    is_active: Optional[bool] = None
    is_online: Optional[bool] = None
    firmware_version: Optional[str] = Field(None, max_length=50)
    hardware_version: Optional[str] = Field(None, max_length=50)
    notes: Optional[str] = None


class SensorResponse(SensorBase):
    """Schema for sensor response."""

    id: int
    is_online: bool
    last_seen_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
