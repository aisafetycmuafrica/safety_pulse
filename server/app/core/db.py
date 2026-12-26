# Author: Godwill Nkwain <gnyong@andrew.cmu.edu>
# Contributors: Noupouwo Dongmo Stephane Merci <merci.noupouwo@gmail.com>
"""Async database engine, session factory and connectivity check."""

from collections.abc import AsyncIterator
from functools import lru_cache

from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.core.config import get_settings


@lru_cache
def get_engine() -> AsyncEngine:
    """Return the shared engine, created lazily so importing stays side-effect free."""
    url = get_settings().database_url.get_secret_value()
    return create_async_engine(url, pool_pre_ping=True)


@lru_cache
def get_sessionmaker() -> async_sessionmaker[AsyncSession]:
    """Return the session factory bound to the shared engine."""
    return async_sessionmaker(get_engine(), expire_on_commit=False)


async def get_session() -> AsyncIterator[AsyncSession]:
    """Yield a database session for one request (FastAPI dependency)."""
    async with get_sessionmaker()() as session:
        yield session


async def check_database() -> bool:
    """Return True if the database answers a trivial query."""
    try:
        async with get_engine().connect() as connection:
            await connection.execute(text("SELECT 1"))
    except Exception:
        # Readiness must report failure, not raise; any connection error counts.
        return False
    return True
