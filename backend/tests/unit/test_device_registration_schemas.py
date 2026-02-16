"""Unit tests for device registration schemas."""

import pytest
from datetime import datetime, timezone
from uuid import uuid4
from pydantic import ValidationError

from app.schemas.device_registration import (
    DeviceRegistrationRequest,
    DeviceRegistrationResponse,
    RegistrationApprovalRequest,
    RegistrationRejectionRequest,
)


def test_registration_request_valid():
    """Test valid registration request."""
    data = {
        "timestamp": datetime.now(timezone.utc),
        "timezone": "+0000",
        "device_uuid": "",
        "device_id": "AQS-A1B2C3D4E5F6",
        "api_version": "1.0",
    }
    request = DeviceRegistrationRequest(**data)
    assert request.device_uuid == ""
    assert request.device_id == "AQS-A1B2C3D4E5F6"


def test_registration_request_invalid_timezone():
    """Test that invalid timezone format raises error."""
    data = {
        "timestamp": datetime.now(timezone.utc),
        "timezone": "UTC",  # Invalid format
        "device_uuid": "",
        "device_id": "AQS-A1B2C3D4E5F6",
        "api_version": "1.0",
    }
    with pytest.raises(ValidationError) as exc_info:
        DeviceRegistrationRequest(**data)
    assert "Timezone must be in format ±HHMM" in str(exc_info.value)


def test_registration_request_non_empty_uuid():
    """Test that non-empty device_uuid raises error."""
    data = {
        "timestamp": datetime.now(timezone.utc),
        "timezone": "+0000",
        "device_uuid": str(uuid4()),  # Should be empty
        "device_id": "AQS-A1B2C3D4E5F6",
        "api_version": "1.0",
    }
    with pytest.raises(ValidationError) as exc_info:
        DeviceRegistrationRequest(**data)
    assert "device_uuid must be empty" in str(exc_info.value)


def test_registration_request_invalid_device_id_format():
    """Test that invalid device_id format raises error."""
    data = {
        "timestamp": datetime.now(timezone.utc),
        "timezone": "+0000",
        "device_uuid": "",
        "device_id": "invalid_format",  # Should match [PREFIX]-[96BIT_HEX]
        "api_version": "1.0",
    }
    with pytest.raises(ValidationError) as exc_info:
        DeviceRegistrationRequest(**data)
    assert "device_id must match format" in str(exc_info.value)


def test_approval_request_requires_approved_by():
    """Test that approval request requires approved_by."""
    with pytest.raises(ValidationError):
        RegistrationApprovalRequest()  # Missing approved_by


def test_rejection_request_requires_reason():
    """Test that rejection request requires reason."""
    data = {
        "rejected_by": "admin",
        # Missing rejection_reason
    }
    with pytest.raises(ValidationError):
        RegistrationRejectionRequest(**data)


def test_rejection_request_reason_min_length():
    """Test that rejection reason has minimum length."""
    data = {
        "rejected_by": "admin",
        "rejection_reason": "a",  # Too short
    }
    with pytest.raises(ValidationError):
        RegistrationRejectionRequest(**data)
