"""Security tests for validation middleware."""

import pytest
from uuid import uuid4
from datetime import datetime, timezone

from app.middleware.device_validation import device_validator
from app.models.device_registration import DeviceRegistration, RegistrationStatus


@pytest.mark.asyncio
async def test_unapproved_uuid_silently_rejected(db):
    """Test that unapproved UUID is rejected without exposing info."""

    # Try to validate non-existent UUID
    fake_uuid = uuid4()
    is_valid, error = await device_validator.validate_device(
        device_uuid=fake_uuid,
        device_id="FAKE-A1B2C3D4E5F6",
        db=db,
    )

    assert is_valid is False
    assert error is not None
    # Error message should not expose sensitive system info
    assert "not found in approved registrations" in error


@pytest.mark.asyncio
async def test_device_id_spoofing_prevention(db):
    """Test that device cannot spoof another device's ID."""

    # Create approved registration for device A
    device_a_uuid = uuid4()
    device_a_id = "DEVA-A1B2C3D4E5F6"

    registration_a = DeviceRegistration(
        device_id=device_a_id,
        api_version="1.0",
        request_timestamp=datetime.now(timezone.utc),
        request_timezone="+0000",
        status=RegistrationStatus.APPROVED,
        device_uuid=device_a_uuid,
        approved_at=datetime.now(timezone.utc),
        approved_by="test",
    )
    db.add(registration_a)
    await db.commit()

    # Device B tries to use Device A's UUID with its own device_id
    device_b_id = "DEVB-B1C2D3E4F5A6"

    is_valid, error = await device_validator.validate_device(
        device_uuid=device_a_uuid,  # Device A's UUID
        device_id=device_b_id,  # Device B's ID
        db=db,
    )

    assert is_valid is False
    assert "device_id mismatch" in error


@pytest.mark.asyncio
async def test_pending_registration_not_validated(db):
    """Test that pending (unapproved) registrations fail validation."""

    # Create pending registration
    device_uuid = uuid4()
    device_id = "PEND-C1D2E3F4A5B6"

    registration = DeviceRegistration(
        device_id=device_id,
        api_version="1.0",
        request_timestamp=datetime.now(timezone.utc),
        request_timezone="+0000",
        status=RegistrationStatus.PENDING,
        device_uuid=device_uuid,
    )
    db.add(registration)
    await db.commit()

    # Try to validate (should fail because not approved)
    is_valid, error = await device_validator.validate_device(
        device_uuid=device_uuid,
        device_id=device_id,
        db=db,
    )

    assert is_valid is False
    assert error is not None


@pytest.mark.asyncio
async def test_rejected_registration_not_validated(db):
    """Test that rejected registrations fail validation."""

    # Create rejected registration
    device_uuid = uuid4()
    device_id = "REJE-D1E2F3A4B5C6"

    registration = DeviceRegistration(
        device_id=device_id,
        api_version="1.0",
        request_timestamp=datetime.now(timezone.utc),
        request_timezone="+0000",
        status=RegistrationStatus.REJECTED,
        device_uuid=device_uuid,
        rejected_at=datetime.now(timezone.utc),
        rejected_by="test",
        rejection_reason="Test rejection",
    )
    db.add(registration)
    await db.commit()

    # Try to validate (should fail)
    is_valid, error = await device_validator.validate_device(
        device_uuid=device_uuid,
        device_id=device_id,
        db=db,
    )

    assert is_valid is False
    assert "not found in approved registrations" in error


@pytest.mark.asyncio
async def test_uuid_enumeration_prevention(db):
    """Test that sequential UUID attempts don't expose system state."""

    # Try multiple random UUIDs
    for _ in range(5):
        fake_uuid = uuid4()
        is_valid, error = await device_validator.validate_device(
            device_uuid=fake_uuid,
            device_id=f"ENUM-{fake_uuid.hex[:12].upper()}",
            db=db,
        )

        # All should fail with same generic message
        assert is_valid is False
        assert "not found in approved registrations" in error
