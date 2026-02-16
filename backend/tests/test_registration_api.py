"""Test device registration API."""

import pytest
from httpx import AsyncClient
from datetime import datetime, timezone


@pytest.mark.asyncio
async def test_register_device_success(client: AsyncClient):
    """Test successful device registration."""
    request_data = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "timezone": "+0000",
        "device_uuid": "",
        "device_id": "AQS-A1B2C3D4E5F6",
        "api_version": "1.0",
    }

    response = await client.post("/api/v1/sensors/register", json=request_data)

    assert response.status_code == 202
    data = response.json()
    assert data["status"] == "pending"
    assert data["device_id"] == "AQS-A1B2C3D4E5F6"
    assert "request_id" in data


@pytest.mark.asyncio
async def test_register_device_idempotent(client: AsyncClient):
    """Test duplicate registration returns same request_id."""
    request_data = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "timezone": "+0000",
        "device_uuid": "",
        "device_id": "TEST-123456789ABC",
        "api_version": "1.0",
    }

    # First request
    response1 = await client.post("/api/v1/sensors/register", json=request_data)
    assert response1.status_code == 202
    request_id_1 = response1.json()["request_id"]

    # Second request (duplicate)
    response2 = await client.post("/api/v1/sensors/register", json=request_data)
    assert response2.status_code == 202
    request_id_2 = response2.json()["request_id"]

    # Same request_id
    assert request_id_1 == request_id_2


@pytest.mark.asyncio
async def test_register_device_invalid_timezone(client: AsyncClient):
    """Test invalid timezone format."""
    request_data = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "timezone": "UTC",  # Invalid format
        "device_uuid": "",
        "device_id": "TEST-AABBCCDDEEFF",
        "api_version": "1.0",
    }

    response = await client.post("/api/v1/sensors/register", json=request_data)
    assert response.status_code == 422  # Validation error


@pytest.mark.asyncio
async def test_register_device_invalid_device_id_format(client: AsyncClient):
    """Test invalid device_id format."""
    request_data = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "timezone": "+0000",
        "device_uuid": "",
        "device_id": "invalid_format",  # Invalid format
        "api_version": "1.0",
    }

    response = await client.post("/api/v1/sensors/register", json=request_data)
    assert response.status_code == 422  # Validation error


@pytest.mark.asyncio
async def test_register_device_non_empty_uuid(client: AsyncClient):
    """Test that device_uuid must be empty."""
    request_data = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "timezone": "+0000",
        "device_uuid": "550e8400-e29b-41d4-a716-446655440000",  # Should be empty
        "device_id": "TEST-112233445566",
        "api_version": "1.0",
    }

    response = await client.post("/api/v1/sensors/register", json=request_data)
    assert response.status_code == 422  # Validation error
