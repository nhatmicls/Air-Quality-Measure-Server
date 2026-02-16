"""Pydantic schemas for Device Registration."""

from datetime import datetime
from typing import Optional
from uuid import UUID
from pydantic import BaseModel, Field, field_validator
import re


class DeviceRegistrationRequest(BaseModel):
    """
    Device registration request schema (from device).

    Example:
    {
      "timestamp": "2024-06-01T12:00:00Z",
      "timezone": "+0000",
      "device_uuid": "",
      "device_id": "sensor_12345",
      "api_version": "1.0"
    }
    """

    timestamp: datetime = Field(..., description="Device timestamp (ISO8601)")
    timezone: str = Field(..., min_length=5, max_length=6, description="Timezone offset (±HHMM)")
    device_uuid: str = Field("", max_length=0, description="Empty on first registration")
    device_id: str = Field(..., min_length=1, max_length=100, description="Hardware device ID")
    api_version: str = Field("1.0", min_length=1, max_length=10, description="API version")

    @field_validator("timezone")
    @classmethod
    def validate_timezone(cls, v: str) -> str:
        """Validate timezone format (±HHMM)."""
        if not re.match(r"^[+-]\d{4}$", v):
            raise ValueError("Timezone must be in format ±HHMM (e.g., +0000, -0500)")
        return v

    @field_validator("device_uuid")
    @classmethod
    def validate_device_uuid_empty(cls, v: str) -> str:
        """Ensure device_uuid is empty on registration."""
        if v != "":
            raise ValueError("device_uuid must be empty string on registration request")
        return v

    @field_validator("device_id")
    @classmethod
    def validate_device_id_format(cls, v: str) -> str:
        """Validate device_id format (3-4 char prefix + 24-char hex for 96 bits)."""
        # Pattern: AQS-A1B2C3D4E5F6A1B2C3D4E5F6 (PREFIX-96BIT_HEX)
        # Allows both uppercase and lowercase
        if not re.match(r"^[A-Za-z]{3,4}-[A-Fa-f0-9]{24}$", v):
            raise ValueError(
                "device_id must match format: [PREFIX]-[96BIT_HEX] "
                "(e.g., AQS-A1B2C3D4E5F6A1B2C3D4E5F6, test-a3f7e1b9c42d8056f1e3a7b2)"
            )
        return v


class DeviceRegistrationResponse(BaseModel):
    """
    Device registration approval response (to device).

    Example:
    {
      "timestamp": "2024-06-01T12:00:00Z",
      "timezone": "+0000",
      "device_uuid": "550e8400-e29b-41d4-a716-446655440000",
      "device_id": "sensor_12345",
      "api_version": "1.0",
      "status": "approved"
    }
    """

    timestamp: datetime = Field(..., description="Server timestamp")
    timezone: str = Field(..., description="Server timezone")
    device_uuid: UUID = Field(..., description="Generated UUID for device")
    device_id: str = Field(..., description="Device ID")
    api_version: str = Field(..., description="API version")
    status: str = Field("approved", description="Always 'approved' in response")


class DeviceRegistrationAdminView(BaseModel):
    """Admin view of registration request."""

    id: int
    device_id: str
    api_version: str
    request_timestamp: datetime
    request_timezone: str
    status: str
    device_uuid: Optional[UUID] = None
    approved_at: Optional[datetime] = None
    approved_by: Optional[str] = None
    rejected_at: Optional[datetime] = None
    rejected_by: Optional[str] = None
    rejection_reason: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class RegistrationApprovalRequest(BaseModel):
    """Admin approval request."""

    approved_by: str = Field(..., min_length=1, max_length=100, description="Admin username/ID")


class RegistrationRejectionRequest(BaseModel):
    """Admin rejection request."""

    rejected_by: str = Field(..., min_length=1, max_length=100, description="Admin username/ID")
    rejection_reason: str = Field(..., min_length=1, description="Why request was rejected")
