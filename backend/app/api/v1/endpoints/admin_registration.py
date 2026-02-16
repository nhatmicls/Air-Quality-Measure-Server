"""Admin endpoints for device registration management."""

import logging
from typing import Optional
from datetime import datetime, timezone
from uuid import uuid4
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.db.session import get_db
from app.models.device_registration import DeviceRegistration, RegistrationStatus
from app.schemas.device_registration import (
    DeviceRegistrationAdminView,
    RegistrationApprovalRequest,
    RegistrationRejectionRequest,
)
from app.services.mqtt_user_manager import mqtt_user_manager
from app.middleware.device_validation import device_validator
from app.core.config import settings

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get(
    "/registrations",
    summary="List all device registrations",
    description="""
    **List and filter device registration requests (Admin only)**

    Returns paginated list of device registrations with optional status filtering.

    **Use Cases:**
    - View all pending registrations awaiting approval
    - Review approval/rejection history
    - Audit device registration activity
    - Monitor registration patterns

    **Filtering:**
    - `status=pending`: Show only pending registrations
    - `status=approved`: Show approved registrations with UUIDs
    - `status=rejected`: Show rejected registrations with reasons
    """,
    responses={
        200: {
            "description": "List of registrations",
            "content": {
                "application/json": {
                    "example": {
                        "total": 15,
                        "registrations": [
                            {
                                "id": 42,
                                "device_id": "AQS-A1B2C3D4E5F6",
                                "api_version": "1.0",
                                "request_timestamp": "2024-06-01T12:00:00Z",
                                "request_timezone": "+0000",
                                "status": "pending",
                                "created_at": "2024-06-01T12:00:05Z"
                            }
                        ]
                    }
                }
            }
        }
    },
    tags=["Admin - Registration"]
)
async def list_registrations(
    status_filter: Optional[str] = Query(None, alias="status", description="Filter by status: pending, approved, or rejected"),
    skip: int = Query(0, ge=0, description="Number of records to skip for pagination"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of records to return"),
    db: AsyncSession = Depends(get_db),
):
    """List device registrations with optional filtering and pagination."""
    query = select(DeviceRegistration)

    if status_filter:
        try:
            status_enum = RegistrationStatus(status_filter)
            query = query.where(DeviceRegistration.status == status_enum)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid status: {status_filter}. Must be: pending, approved, rejected",
            )

    # Get total count
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar()

    # Get paginated results
    query = query.order_by(DeviceRegistration.created_at.desc()).offset(skip).limit(limit)
    result = await db.execute(query)
    registrations = result.scalars().all()

    return {
        "total": total,
        "registrations": [
            DeviceRegistrationAdminView.model_validate(r) for r in registrations
        ],
    }


@router.get("/registrations/{registration_id}")
async def get_registration(
    registration_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Get single registration by ID."""
    result = await db.execute(
        select(DeviceRegistration).where(DeviceRegistration.id == registration_id)
    )
    registration = result.scalar_one_or_none()

    if not registration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Registration {registration_id} not found",
        )

    return DeviceRegistrationAdminView.model_validate(registration)


@router.post("/registrations/{registration_id}/approve")
async def approve_registration(
    registration_id: int,
    approval_data: RegistrationApprovalRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Approve device registration.

    Workflow:
    1. Generate UUID v4
    2. Create MQTT user (username=UUID, password=UUID)
    3. Update registration status to approved
    4. Return UUID and MQTT credentials

    Args:
        registration_id: Registration ID
        approval_data: Approval metadata (approved_by)
        db: Database session

    Returns:
        Approved registration with MQTT credentials

    Raises:
        404: Registration not found
        400: Registration not pending or already processed
    """
    # Fetch registration
    result = await db.execute(
        select(DeviceRegistration).where(DeviceRegistration.id == registration_id)
    )
    registration = result.scalar_one_or_none()

    if not registration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Registration {registration_id} not found",
        )

    if registration.status != RegistrationStatus.PENDING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Registration already {registration.status.value}",
        )

    # Generate UUID
    device_uuid = uuid4()
    device_uuid_str = str(device_uuid)

    # Create MQTT user (non-blocking - failure doesn't prevent approval)
    success, error = await mqtt_user_manager.create_mqtt_user_with_uuid(device_uuid_str)

    if not success:
        logger.warning(f"Failed to create MQTT user for {device_uuid_str}: {error}")
        logger.warning("Device approved but MQTT user creation failed - create manually if needed")

    # Update registration
    registration.status = RegistrationStatus.APPROVED
    registration.device_uuid = device_uuid
    registration.approved_at = datetime.now(timezone.utc)
    registration.approved_by = approval_data.approved_by

    await db.commit()
    await db.refresh(registration)

    # Invalidate cache (device just approved)
    await device_validator.invalidate_cache(device_uuid)

    logger.info(
        f"Registration {registration_id} approved: "
        f"device_id={registration.device_id}, uuid={device_uuid_str}, "
        f"by={approval_data.approved_by}"
    )

    return {
        "id": registration.id,
        "device_id": registration.device_id,
        "device_uuid": device_uuid_str,
        "status": "approved",
        "mqtt_credentials": {
            "username": device_uuid_str,
            "password": device_uuid_str,
            "topic": f"sensors/{device_uuid_str}/#",
            "broker": f"{settings.MQTT_BROKER_HOST}:{settings.MQTT_BROKER_PORT}",
        },
    }


@router.post("/registrations/{registration_id}/reject")
async def reject_registration(
    registration_id: int,
    rejection_data: RegistrationRejectionRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Reject device registration.

    No response sent to device (silent rejection).
    All rejection data logged for security audit.

    Args:
        registration_id: Registration ID
        rejection_data: Rejection metadata
        db: Database session

    Returns:
        Rejected registration details

    Raises:
        404: Registration not found
        400: Registration not pending
    """
    # Fetch registration
    result = await db.execute(
        select(DeviceRegistration).where(DeviceRegistration.id == registration_id)
    )
    registration = result.scalar_one_or_none()

    if not registration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Registration {registration_id} not found",
        )

    if registration.status != RegistrationStatus.PENDING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Registration already {registration.status.value}",
        )

    # Update registration
    registration.status = RegistrationStatus.REJECTED
    registration.rejected_at = datetime.now(timezone.utc)
    registration.rejected_by = rejection_data.rejected_by
    registration.rejection_reason = rejection_data.rejection_reason

    await db.commit()
    await db.refresh(registration)

    logger.warning(
        f"Registration {registration_id} rejected: "
        f"device_id={registration.device_id}, "
        f"reason={rejection_data.rejection_reason}, "
        f"by={rejection_data.rejected_by}"
    )

    return {
        "id": registration.id,
        "device_id": registration.device_id,
        "status": "rejected",
        "rejection_reason": registration.rejection_reason,
    }
