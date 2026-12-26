# Author: Godwill Nkwain <gnyong@andrew.cmu.edu>
# Contributors: Noupouwo Dongmo Stephane Merci <merci.noupouwo@gmail.com>
"""Redis client factory and connectivity check."""

from functools import lru_cache

from redis.asyncio import Redis

from app.core.config import get_settings


@lru_cache
def get_redis() -> Redis:
    """Return the shared Redis client, created on first use."""
    url = get_settings().redis_url.get_secret_value()
    return Redis.from_url(url, socket_connect_timeout=2)


async def check_redis() -> bool:
    """Return True if Redis answers PING."""
    try:
        return bool(await get_redis().ping())
    except Exception:
        # Readiness must report failure, not raise; any connection error counts.
        return False
