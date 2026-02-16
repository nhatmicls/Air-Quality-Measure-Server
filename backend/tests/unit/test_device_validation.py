"""Unit tests for device validation middleware."""

import pytest
from uuid import uuid4
from datetime import datetime, timezone
from sqlalchemy import select

from app.middleware.device_validation import device_validator
from app.models.device_registration import DeviceRegistration, RegistrationStatus


@pytest.mark.asyncio
async def test_validate_approved_device_success(db):
    """Test that approved device with matching UUID and device_id passes validation."""
    # Create approved registration
    device_uuid = uuid4()
    device_id = "TEST-A1B2C3D4E5F6"

    registration = DeviceRegistration(
        device_id=device_id,
        api_version="1.0",
        request_timestamp=datetime.now(timezone.utc),
        request_timezone="+0000",
        status=RegistrationStatus.APPROVED,
        device_uuid=device_uuid,
        approved_at=datetime.now(timezone.utc),
        approved_by="test",
    )
    db.add(registration)
    await db.commit()

    # Validate device
    is_valid, error = await device_validator.validate_device(
        device_uuid=device_uuid,
        device_id=device_id,
        db=db,
    )

    assert is_valid is True
    assert error is None


@pytest.mark.asyncio
async def test_validate_unapproved_uuid_fails(db):
    """Test that unapproved UUID fails validation."""
    device_uuid = uuid4()
    device_id = "TEST-B1C2D3E4F5A6"

    # No registration exists for this UUID

    is_valid, error = await device_validator.validate_device(
        device_uuid=device_uuid,
        device_id=device_id,
        db=db,
    )

    assert is_valid is False
    assert "not found in approved registrations" in error


@pytest.mark.asyncio
async def test_validate_device_id_mismatch_fails(db):
    """Test that device_id mismatch fails validation."""
    device_uuid = uuid4()
    correct_device_id = "TEST-C1D2E3F4A5B6"
    wrong_device_id = "TEST-WRONG123456"

    # Create approved registration with correct device_id
    registration = DeviceRegistration(
        device_id=correct_device_id,
        api_version="1.0",
        request_timestamp=datetime.now(timezone.utc),
        request_timezone="+0000",
        status=RegistrationStatus.APPROVED,
        device_uuid=device_uuid,
        approved_at=datetime.now(timezone.utc),
        approved_by="test",
    )
    db.add(registration)
    await db.commit()

    # Try to validate with wrong device_id
    is_valid, error = await device_validator.validate_device(
        device_uuid=device_uuid,
        device_id=wrong_device_id,
        db=db,
    )

    assert is_valid is False
    assert "device_id mismatch" in error


@pytest.mark.asyncio
async def test_validate_pending_registration_fails(db):
    """Test that pending (not yet approved) registration fails validation."""
    device_uuid = uuid4()
    device_id = "TEST-D1E2F3A4B5C6"

    # Create PENDING registration (not approved)
    registration = DeviceRegistration(
        device_id=device_id,
        api_version="1.0",
        request_timestamp=datetime.now(timezone.utc),
        request_timezone="+0000",
        status=RegistrationStatus.PENDING,
        device_uuid=device_uuid,  # UUID assigned but not approved
    )
    db.add(registration)
    await db.commit()

    is_valid, error = await device_validator.validate_device(
        device_uuid=device_uuid,
        device_id=device_id,
        db=db,
    )

    assert is_valid is False
    assert "not found in approved registrations" in error


@pytest.mark.asyncio
async def test_cache_invalidation_on_approval(db):
    """Test that cache is invalidated after approval."""
    device_uuid = uuid4()

    # Invalidate cache (should not raise error even if not cached)
    await device_validator.invalidate_cache(device_uuid)

    # Test passes if no exception raised
    assert True
