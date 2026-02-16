"""Device registration endpoints."""

import logging
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, case

from app.db.session import get_db
from app.models.device_registration import DeviceRegistration, RegistrationStatus
from app.schemas.device_registration import DeviceRegistrationRequest
from app.middleware.rate_limit import rate_limiter
from app.core.config import settings

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post(
    "/register",
    status_code=status.HTTP_202_ACCEPTED,
    summary="Register new IoT device",
    description="""
    **Device Registration Endpoint for Air Quality Sensors**

    Devices submit registration requests with device_id and metadata.
    Requests are stored in pending state for admin review and approval.

    **Workflow:**
    1. Device sends registration (device_uuid empty)
    2. Server logs request, returns 202 Accepted with request_id
    3. Admin reviews and approves/rejects via admin dashboard
    4. If approved: device receives UUID + MQTT credentials
    5. If rejected: no response sent (silent rejection for security)

    **Security Features:**
    - Rate limited: 2 requests/minute globally (prevents spam/DoS)
    - Idempotent: duplicate pending requests return existing request_id
    - Silent rejection: rejected devices never receive response
    - All requests logged for security audit

    **Device Polling:**
    Devices must re-send registration periodically to check approval status.
    If response contains device_uuid (approved), device can proceed with MQTT connection.
    """,
    responses={
        202: {
            "description": "Registration request accepted and queued for admin approval",
            "content": {
                "application/json": {
                    "example": {
                        "status": "pending",
                        "message": "Registration request received and pending admin approval",
                        "device_id": "AQS-A1B2C3D4E5F6",
                        "request_id": 42
                    }
                }
            }
        },
        429: {
            "description": "Rate limit exceeded (2 requests/minute globally)",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Rate limit exceeded. Try again in 45 seconds."
                    }
                }
            }
        },
        422: {
            "description": "Validation error - invalid request data",
            "content": {
                "application/json": {
                    "example": {
                        "detail": [
                            {
                                "loc": ["body", "timezone"],
                                "msg": "Timezone must be in format ±HHMM",
                                "type": "value_error"
                            }
                        ]
                    }
                }
            }
        }
    },
    tags=["Device Registration"]
)
async def register_device(
    request: DeviceRegistrationRequest,
    db: AsyncSession = Depends(get_db),
):
    """Device registration endpoint - accepts IoT sensor registration requests."""
    device_id = request.device_id

    # Rate limiting (global)
    await rate_limiter.check_rate_limit(
        key="registration:global",
        max_requests=settings.REGISTRATION_RATE_LIMIT,
        window_seconds=settings.REGISTRATION_RATE_WINDOW,
    )

    # Check for ANY existing registration (prioritize approved > pending > rejected)
    # Use CASE to set explicit priority: approved=1, pending=2, rejected=3
    status_priority = case(
        (DeviceRegistration.status == RegistrationStatus.APPROVED, 1),
        (DeviceRegistration.status == RegistrationStatus.PENDING, 2),
        (DeviceRegistration.status == RegistrationStatus.REJECTED, 3),
        else_=4
    )

    existing = await db.execute(
        select(DeviceRegistration)
        .where(DeviceRegistration.device_id == device_id)
        .order_by(
            status_priority.asc(),  # Lowest priority first (approved=1 wins)
            DeviceRegistration.created_at.desc()  # Most recent within same priority
        )
        .limit(1)
    )
    existing_registration = existing.scalar_one_or_none()

    if existing_registration:
        # If already approved, return UUID (device can use this for MQTT)
        if existing_registration.status == RegistrationStatus.APPROVED:
            logger.info(
                f"Device {device_id} already approved, returning UUID={existing_registration.device_uuid}"
            )
            return {
                "status": "approved",
                "message": "Device already approved",
                "device_id": device_id,
                "device_uuid": str(existing_registration.device_uuid),
                "request_id": existing_registration.id,
            }

        # If pending, return existing request
        elif existing_registration.status == RegistrationStatus.PENDING:
            logger.info(
                f"Duplicate registration request for {device_id}, "
                f"returning existing request_id={existing_registration.id}"
            )
            return {
                "status": "pending",
                "message": "Registration request already exists and pending admin approval",
                "device_id": device_id,
                "request_id": existing_registration.id,
            }

        # If rejected, prevent re-registration (security: rejected devices stay rejected)
        else:  # REJECTED
            logger.warning(
                f"Rejected device {device_id} attempted re-registration, denying silently"
            )
            # Return pending status to prevent device from knowing it was rejected
            # (security measure - rejected devices get no feedback)
            return {
                "status": "pending",
                "message": "Registration request received and pending admin approval",
                "device_id": device_id,
                "request_id": existing_registration.id,
            }

    # Create new registration request
    registration = DeviceRegistration(
        device_id=device_id,
        api_version=request.api_version,
        request_timestamp=request.timestamp,
        request_timezone=request.timezone,
        status=RegistrationStatus.PENDING,
    )

    db.add(registration)
    await db.commit()
    await db.refresh(registration)

    logger.info(
        f"New registration request created: id={registration.id}, "
        f"device_id={device_id}, api_version={request.api_version}"
    )

    return {
        "status": "pending",
        "message": "Registration request received and pending admin approval",
        "device_id": device_id,
        "request_id": registration.id,
    }
