"""Integration tests for admin approval/rejection API."""

import pytest
from httpx import AsyncClient
from datetime import datetime, timezone
from sqlalchemy import select

from app.models.device_registration import DeviceRegistration, RegistrationStatus


@pytest.mark.asyncio
async def test_list_registrations_empty(client: AsyncClient):
    """Test listing registrations when none exist."""
    response = await client.get("/api/v1/admin/registrations")

    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 0
    assert len(data["registrations"]) == 0


@pytest.mark.asyncio
async def test_list_registrations_filter_by_status(client: AsyncClient, db):
    """Test filtering registrations by status."""
    # Create test registrations
    pending_reg = DeviceRegistration(
        device_id="PEND-A1B2C3D4E5F6",
        api_version="1.0",
        request_timestamp=datetime.now(timezone.utc),
        request_timezone="+0000",
        status=RegistrationStatus.PENDING,
    )
    db.add(pending_reg)
    await db.commit()

    # List pending registrations
    response = await client.get("/api/v1/admin/registrations?status=pending")

    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 1
    assert all(r["status"] == RegistrationStatus.PENDING.value for r in data["registrations"])


@pytest.mark.asyncio
async def test_approve_registration_creates_uuid(client: AsyncClient, db):
    """Test that approval generates UUID."""
    # Create pending registration
    registration = DeviceRegistration(
        device_id="APPR-A1B2C3D4E5F6",
        api_version="1.0",
        request_timestamp=datetime.now(timezone.utc),
        request_timezone="+0000",
        status=RegistrationStatus.PENDING,
    )
    db.add(registration)
    await db.commit()
    await db.refresh(registration)

    # Approve registration
    response = await client.post(
        f"/api/v1/admin/registrations/{registration.id}/approve",
        json={"approved_by": "test_admin"}
    )

    assert response.status_code == 200
    data = response.json()
    assert "device_uuid" in data
    assert data["device_uuid"] is not None
    assert data["status"] == RegistrationStatus.APPROVED.value
    assert "mqtt_credentials" in data


@pytest.mark.asyncio
async def test_reject_registration_logs_reason(client: AsyncClient, db):
    """Test that rejection stores reason."""
    # Create pending registration
    registration = DeviceRegistration(
        device_id="REJE-A1B2C3D4E5F6",
        api_version="1.0",
        request_timestamp=datetime.now(timezone.utc),
        request_timezone="+0000",
        status=RegistrationStatus.PENDING,
    )
    db.add(registration)
    await db.commit()
    await db.refresh(registration)

    # Reject registration
    response = await client.post(
        f"/api/v1/admin/registrations/{registration.id}/reject",
        json={
            "rejected_by": "test_admin",
            "rejection_reason": "Test rejection reason"
        }
    )

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == RegistrationStatus.REJECTED.value
    assert data["rejection_reason"] == "Test rejection reason"


@pytest.mark.asyncio
async def test_cannot_approve_already_approved(client: AsyncClient, db):
    """Test that already approved registration cannot be approved again."""
    # Create and approve registration
    registration = DeviceRegistration(
        device_id="DUP-A1B2C3D4E5F6",
        api_version="1.0",
        request_timestamp=datetime.now(timezone.utc),
        request_timezone="+0000",
        status=RegistrationStatus.PENDING,
    )
    db.add(registration)
    await db.commit()
    await db.refresh(registration)

    # First approval
    response1 = await client.post(
        f"/api/v1/admin/registrations/{registration.id}/approve",
        json={"approved_by": "test_admin"}
    )
    assert response1.status_code == 200

    # Second approval attempt (should fail)
    response2 = await client.post(
        f"/api/v1/admin/registrations/{registration.id}/approve",
        json={"approved_by": "test_admin"}
    )
    assert response2.status_code == 400
    assert "already approved" in response2.json()["detail"]


@pytest.mark.asyncio
async def test_get_registration_not_found(client: AsyncClient):
    """Test getting non-existent registration returns 404."""
    response = await client.get("/api/v1/admin/registrations/99999")
    assert response.status_code == 404
