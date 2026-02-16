"""Pydantic schemas package."""

from app.schemas.location import LocationBase, LocationCreate, LocationUpdate, LocationResponse
from app.schemas.sensor import SensorBase, SensorCreate, SensorUpdate, SensorResponse
from app.schemas.reading import SensorReadingBase, SensorReadingCreate, SensorReadingResponse
from app.schemas.device_registration import (
    DeviceRegistrationRequest,
    DeviceRegistrationResponse,
    DeviceRegistrationAdminView,
    RegistrationApprovalRequest,
    RegistrationRejectionRequest,
)

__all__ = [
    "LocationBase",
    "LocationCreate",
    "LocationUpdate",
    "LocationResponse",
    "SensorBase",
    "SensorCreate",
    "SensorUpdate",
    "SensorResponse",
    "SensorReadingBase",
    "SensorReadingCreate",
    "SensorReadingResponse",
    "DeviceRegistrationRequest",
    "DeviceRegistrationResponse",
    "DeviceRegistrationAdminView",
    "RegistrationApprovalRequest",
    "RegistrationRejectionRequest",
]
