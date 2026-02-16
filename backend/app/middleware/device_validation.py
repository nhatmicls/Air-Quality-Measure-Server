"""
Device validation middleware.
Validates device_uuid and device_id for all sensor data.
"""

import logging
from typing import Optional, Tuple
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import redis.asyncio as redis

from app.models.device_registration import DeviceRegistration, RegistrationStatus
from app.core.config import settings

logger = logging.getLogger(__name__)


class DeviceValidator:
    """
    Validates device credentials against approved registrations.

    Uses Redis cache for performance, falls back to database.
    """

    def __init__(self):
        self.redis: Optional[redis.Redis] = None
        self.cache_ttl = 3600  # 1 hour cache

    async def init(self):
        """Initialize Redis connection."""
        try:
            self.redis = await redis.from_url(
                settings.REDIS_URL,
                encoding="utf-8",
                decode_responses=True,
            )
        except Exception as e:
            logger.error(f"Failed to initialize Redis for device validation: {e}")
            self.redis = None

    async def close(self):
        """Close Redis connection."""
        if self.redis:
            await self.redis.close()

    async def validate_device(
        self,
        device_uuid: UUID,
        device_id: str,
        db: AsyncSession,
    ) -> Tuple[bool, Optional[str]]:
        """
        Validate device credentials.

        Args:
            device_uuid: Device UUID
            device_id: Device ID
            db: Database session

        Returns:
            Tuple of (is_valid: bool, error_message: Optional[str])
        """
        device_uuid_str = str(device_uuid)

        # Try cache first
        if self.redis:
            try:
                cached_device_id = await self.redis.get(f"device:{device_uuid_str}")
                if cached_device_id:
                    if cached_device_id == device_id:
                        return True, None
                    else:
                        error = f"device_id mismatch: expected {cached_device_id}, got {device_id}"
                        logger.warning(f"Device validation failed: {error}")
                        return False, error
            except Exception as e:
                logger.error(f"Redis cache lookup failed: {e}")

        # Query database
        result = await db.execute(
            select(DeviceRegistration)
            .where(DeviceRegistration.device_uuid == device_uuid)
            .where(DeviceRegistration.status == RegistrationStatus.APPROVED)
        )
        registration = result.scalar_one_or_none()

        if not registration:
            error = f"device_uuid {device_uuid_str} not found in approved registrations"
            logger.warning(f"Device validation failed: {error}")
            return False, error

        if registration.device_id != device_id:
            error = f"device_id mismatch: expected {registration.device_id}, got {device_id}"
            logger.warning(f"Device validation failed: {error}")
            return False, error

        # Cache result
        if self.redis:
            try:
                await self.redis.setex(
                    f"device:{device_uuid_str}",
                    self.cache_ttl,
                    device_id,
                )
            except Exception as e:
                logger.error(f"Failed to cache device validation: {e}")

        return True, None

    async def invalidate_cache(self, device_uuid: UUID):
        """Invalidate cache for device (e.g., after approval)."""
        if self.redis:
            try:
                await self.redis.delete(f"device:{str(device_uuid)}")
            except Exception as e:
                logger.error(f"Failed to invalidate device cache: {e}")


# Global instance
device_validator = DeviceValidator()
