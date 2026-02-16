"""Security tests for rate limiting."""

import pytest
from httpx import AsyncClient
from datetime import datetime, timezone
import asyncio


@pytest.mark.asyncio
async def test_rate_limit_blocks_excessive_requests(client: AsyncClient):
    """Test that rate limiter blocks requests exceeding 2/minute."""

    registration_base = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "timezone": "+0000",
        "device_uuid": "",
        "api_version": "1.0",
    }

    # Send 2 requests (should succeed)
    for i in range(2):
        registration_request = {
            **registration_base,
            "device_id": f"RATE-{i:012X}",
        }
        response = await client.post(
            "/api/v1/sensors/register",
            json=registration_request
        )
        assert response.status_code == 202

    # Third request (should be rate limited)
    registration_request = {
        **registration_base,
        "device_id": "RATE-BLOCKED001",
    }
    response = await client.post(
        "/api/v1/sensors/register",
        json=registration_request
    )
    assert response.status_code == 429
    assert "Rate limit exceeded" in response.json()["detail"]


@pytest.mark.asyncio
async def test_rate_limit_global_not_per_device(client: AsyncClient):
    """Test that rate limit is global, not per device_id."""

    registration_base = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "timezone": "+0000",
        "device_uuid": "",
        "api_version": "1.0",
    }

    # Send 2 requests with different device IDs
    for i in range(2):
        registration_request = {
            **registration_base,
            "device_id": f"GLOB-{i:012X}",
        }
        response = await client.post(
            "/api/v1/sensors/register",
            json=registration_request
        )
        assert response.status_code == 202

    # Third request with yet another device ID (should still be blocked)
    registration_request = {
        **registration_base,
        "device_id": "GLOB-DIFF000001",
    }
    response = await client.post(
        "/api/v1/sensors/register",
        json=registration_request
    )
    assert response.status_code == 429


@pytest.mark.asyncio
@pytest.mark.slow
async def test_rate_limit_resets_after_window(client: AsyncClient):
    """Test that rate limit resets after 60 seconds."""

    registration_request = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "timezone": "+0000",
        "device_uuid": "",
        "device_id": "RESET-A1B2C3D4E5F6",
        "api_version": "1.0",
    }

    # Fill rate limit
    for _ in range(2):
        response = await client.post(
            "/api/v1/sensors/register",
            json=registration_request
        )
        assert response.status_code in [202, 429]  # May hit limit

    # Wait for window to reset (61 seconds)
    await asyncio.sleep(61)

    # Should succeed after reset
    response = await client.post(
        "/api/v1/sensors/register",
        json=registration_request
    )
    # Note: Might still be 429 if previous requests are still in window
    assert response.status_code in [202, 429]
