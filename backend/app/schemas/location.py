"""Pydantic schemas for Location model."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class LocationBase(BaseModel):
    """Base location schema with common attributes."""

    name: str = Field(..., min_length=1, max_length=255, description="Location name")
    description: Optional[str] = Field(None, description="Location description")
    latitude: Optional[float] = Field(None, ge=-90, le=90, description="Latitude coordinate")
    longitude: Optional[float] = Field(None, ge=-180, le=180, description="Longitude coordinate")
    altitude: Optional[float] = Field(None, description="Altitude in meters")
    floor_number: Optional[int] = Field(None, description="Building floor number")
    room_number: Optional[str] = Field(None, max_length=50, description="Room identifier")
    is_active: bool = Field(True, description="Whether location is active")


class LocationCreate(LocationBase):
    """Schema for creating a new location."""

    pass


class LocationUpdate(BaseModel):
    """Schema for updating an existing location."""

    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)
    altitude: Optional[float] = None
    floor_number: Optional[int] = None
    room_number: Optional[str] = Field(None, max_length=50)
    is_active: Optional[bool] = None


class LocationResponse(LocationBase):
    """Schema for location response."""

    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
