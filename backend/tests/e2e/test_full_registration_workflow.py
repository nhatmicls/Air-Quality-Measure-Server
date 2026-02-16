"""End-to-end tests for device registration workflow."""

import pytest
from httpx import AsyncClient
from datetime import datetime, timezone
from sqlalchemy import select

from app.models.device_registration import DeviceRegistration, RegistrationStatus


@pytest.mark.asyncio
async def test_full_registration_to_approval_workflow(client: AsyncClient, db):
    """Test complete workflow: register → approve → receive UUID."""

    # Step 1: Device registers
    registration_request = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "timezone": "+0000",
        "device_uuid": "",
        "device_id": "E2E-A1B2C3D4E5F6",
        "api_version": "1.0",
    }

    response = await client.post(
        "/api/v1/sensors/register",
        json=registration_request
    )
    assert response.status_code == 202
    request_id = response.json()["request_id"]

    # Step 2: Verify pending state
    result = await db.execute(
        select(DeviceRegistration).where(DeviceRegistration.id == request_id)
    )
    registration = result.scalar_one()
    assert registration.status == RegistrationStatus.PENDING.value
    assert registration.device_uuid is None

    # Step 3: Admin approves
    approval_response = await client.post(
        f"/api/v1/admin/registrations/{request_id}/approve",
        json={"approved_by": "test_admin"}
    )
    assert approval_response.status_code == 200
    approval_data = approval_response.json()
    device_uuid = approval_data["device_uuid"]
    mqtt_credentials = approval_data["mqtt_credentials"]

    assert device_uuid is not None
    assert mqtt_credentials["username"] == device_uuid
    assert mqtt_credentials["password"] == device_uuid
    assert "topic" in mqtt_credentials
    assert "broker" in mqtt_credentials

    # Step 4: Verify approved state
    await db.refresh(registration)
    assert registration.status == RegistrationStatus.APPROVED.value
    assert str(registration.device_uuid) == device_uuid
    assert registration.approved_by == "test_admin"
    assert registration.approved_at is not None

    # Step 5: Validate device credentials
    from app.middleware.device_validation import device_validator
    is_valid, error = await device_validator.validate_device(
        device_uuid=registration.device_uuid,
        device_id="E2E-A1B2C3D4E5F6",
        db=db
    )

    assert is_valid is True
    assert error is None


@pytest.mark.asyncio
async def test_rejection_workflow(client: AsyncClient, db):
    """Test rejection workflow: register → reject → silent failure."""

    # Step 1: Device registers
    registration_request = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "timezone": "+0000",
        "device_uuid": "",
        "device_id": "REJ-B1C2D3E4F5A6",
        "api_version": "1.0",
    }

    response = await client.post(
        "/api/v1/sensors/register",
        json=registration_request
    )
    assert response.status_code == 202
    request_id = response.json()["request_id"]

    # Step 2: Admin rejects
    rejection_response = await client.post(
        f"/api/v1/admin/registrations/{request_id}/reject",
        json={
            "rejected_by": "test_admin",
            "rejection_reason": "Unauthorized device for testing"
        }
    )
    assert rejection_response.status_code == 200

    # Step 3: Verify rejected state
    result = await db.execute(
        select(DeviceRegistration).where(DeviceRegistration.id == request_id)
    )
    registration = result.scalar_one()
    assert registration.status == RegistrationStatus.REJECTED.value
    assert registration.device_uuid is None
    assert registration.rejection_reason == "Unauthorized device for testing"
    assert registration.rejected_by == "test_admin"
    assert registration.rejected_at is not None

    # Step 4: Device data should be rejected (no UUID to validate)
    # Silent rejection - device never receives response in real workflow


@pytest.mark.asyncio
async def test_duplicate_registration_idempotency(client: AsyncClient):
    """Test that duplicate registration requests return same request_id."""

    registration_request = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "timezone": "+0000",
        "device_uuid": "",
        "device_id": "DUP-C1D2E3F4A5B6",
        "api_version": "1.0",
    }

    # First registration
    response1 = await client.post(
        "/api/v1/sensors/register",
        json=registration_request
    )
    assert response1.status_code == 202
    request_id_1 = response1.json()["request_id"]

    # Duplicate registration
    response2 = await client.post(
        "/api/v1/sensors/register",
        json=registration_request
    )
    assert response2.status_code == 202
    request_id_2 = response2.json()["request_id"]

    # Same request_id returned
    assert request_id_1 == request_id_2


@pytest.mark.asyncio
async def test_approve_after_rejection_fails(client: AsyncClient, db):
    """Test that rejected registration cannot be approved."""

    # Create and reject registration
    registration = DeviceRegistration(
        device_id="FAIL-D1E2F3A4B5C6",
        api_version="1.0",
        request_timestamp=datetime.now(timezone.utc),
        request_timezone="+0000",
        status=RegistrationStatus.PENDING,
    )
    db.add(registration)
    await db.commit()
    await db.refresh(registration)

    # Reject it
    reject_response = await client.post(
        f"/api/v1/admin/registrations/{registration.id}/reject",
        json={
            "rejected_by": "test_admin",
            "rejection_reason": "Test rejection"
        }
    )
    assert reject_response.status_code == 200

    # Try to approve (should fail)
    approve_response = await client.post(
        f"/api/v1/admin/registrations/{registration.id}/approve",
        json={"approved_by": "test_admin"}
    )
    assert approve_response.status_code == 400
    assert "already rejected" in approve_response.json()["detail"]
