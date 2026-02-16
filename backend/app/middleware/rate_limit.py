"""
Rate limiting middleware using Redis.
"""

import logging
from typing import Optional
from fastapi import HTTPException, status
import redis.asyncio as redis
from app.core.config import settings

logger = logging.getLogger(__name__)


class RateLimiter:
    """
    Redis-based rate limiter.

    Uses sliding window counter pattern.
    """

    def __init__(self):
        self.redis: Optional[redis.Redis] = None

    async def init(self):
        """Initialize Redis connection."""
        self.redis = await redis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True,
        )

    async def close(self):
        """Close Redis connection."""
        if self.redis:
            await self.redis.close()

    async def check_rate_limit(
        self,
        key: str,
        max_requests: int,
        window_seconds: int,
    ) -> bool:
        """
        Check if request is within rate limit.

        Args:
            key: Unique identifier (e.g., "registration:global")
            max_requests: Maximum requests allowed in window
            window_seconds: Time window in seconds

        Returns:
            True if within limit, raises HTTPException if exceeded

        Raises:
            HTTPException: 429 if rate limit exceeded
        """
        if not self.redis:
            logger.warning("Redis not initialized, skipping rate limit check")
            return True

        try:
            # Get current count
            current = await self.redis.get(key)
            count = int(current) if current else 0

            if count >= max_requests:
                # Get TTL to inform user when they can retry
                ttl = await self.redis.ttl(key)
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail=f"Rate limit exceeded. Try again in {ttl} seconds.",
                )

            # Increment counter
            pipe = self.redis.pipeline()
            pipe.incr(key)
            if count == 0:
                # Set expiration on first request
                pipe.expire(key, window_seconds)
            await pipe.execute()

            return True

        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Rate limit check failed: {e}")
            # Fail open (allow request) on Redis errors
            return True


# Global instance
rate_limiter = RateLimiter()
