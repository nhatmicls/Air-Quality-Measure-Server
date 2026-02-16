"""Pydantic schemas for SensorReading model."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class SensorReadingBase(BaseModel):
    """Base sensor reading schema."""

    timestamp: datetime = Field(..., description="Reading timestamp")
    sensor_id: int = Field(..., description="Sensor ID")
    pm25: Optional[float] = Field(None, ge=0, description="PM2.5 concentration (μg/m³)")
    pm10: Optional[float] = Field(None, ge=0, description="PM10 concentration (μg/m³)")
    pm1: Optional[float] = Field(None, ge=0, description="PM1 concentration (μg/m³)")
    temperature: Optional[float] = Field(None, description="Temperature (°C)")
    humidity: Optional[float] = Field(None, ge=0, le=100, description="Relative humidity (%)")
    pressure: Optional[float] = Field(None, ge=0, description="Atmospheric pressure (hPa)")
    co2: Optional[float] = Field(None, ge=0, description="CO2 concentration (ppm)")
    co: Optional[float] = Field(None, ge=0, description="CO concentration (ppm)")
    no2: Optional[float] = Field(None, ge=0, description="NO2 concentration (ppb)")
    o3: Optional[float] = Field(None, ge=0, description="O3 concentration (ppb)")
    so2: Optional[float] = Field(None, ge=0, description="SO2 concentration (ppb)")
    voc: Optional[float] = Field(None, ge=0, description="Total VOC (ppb)")
    aqi: Optional[int] = Field(None, ge=0, le=500, description="Air Quality Index")
    aqi_category: Optional[str] = Field(None, max_length=50, description="AQI category")
    battery_level: Optional[float] = Field(None, ge=0, le=100, description="Battery level (%)")
    signal_strength: Optional[int] = Field(None, description="Signal strength (dBm)")


class SensorReadingCreate(SensorReadingBase):
    """Schema for creating a new sensor reading."""

    pass


class SensorReadingResponse(SensorReadingBase):
    """Schema for sensor reading response."""

    class Config:
        from_attributes = True
