# Author: Paola Bashige <pbashige@andrew.cmu.edu>
"""Integration tests against real PostgreSQL and Redis.

CI starts both as service containers and sets REQUIRE_SERVICES=1, so a missing
service fails the build. Locally the tests skip until the services are running.
"""

import os
from collections.abc import AsyncIterator

import pytest
from httpx import AsyncClient
from sqlalchemy import text

from app.core import db, redis
from app.core.config import get_settings

REQUIRED_EXTENSIONS = {"vector", "pg_trgm", "citext"}


def _clear_caches() -> None:
    for cached in (get_settings, db.get_engine, db.get_sessionmaker, redis.get_redis):
        cached.cache_clear()


@pytest.fixture(autouse=True)
async def fresh_clients() -> AsyncIterator[None]:
    """Give each test its own engine and Redis client (each test has its own loop)."""
    _clear_caches()
    yield
    await db.get_engine().dispose()
    await redis.get_redis().aclose()
    _clear_caches()


async def _require(service: str, reachable: bool) -> None:
    if reachable:
        return
    message = f"{service} is not reachable with the configured URL"
    if os.environ.get("REQUIRE_SERVICES") == "1":
        pytest.fail(message)
    pytest.skip(f"{message}; start it locally to run this test")


async def test_database_answers_a_query() -> None:
    await _require("PostgreSQL", await db.check_database())
    async with db.get_sessionmaker()() as session:
        assert (await session.execute(text("SELECT 1"))).scalar_one() == 1


async def test_database_has_the_extensions_the_data_model_needs() -> None:
    await _require("PostgreSQL", await db.check_database())
    async with db.get_engine().connect() as connection:
        rows = await connection.execute(text("SELECT extname FROM pg_extension"))
        installed = {row[0] for row in rows}
    missing = REQUIRED_EXTENSIONS - installed
    assert not missing, f"Missing PostgreSQL extensions: {sorted(missing)}"


async def test_redis_answers_ping() -> None:
    await _require("Redis", await redis.check_redis())
    assert await redis.get_redis().ping() is True


async def test_ready_is_ok_with_real_services(client: AsyncClient) -> None:
    await _require("PostgreSQL", await db.check_database())
    await _require("Redis", await redis.check_redis())
    response = await client.get("/api/v1/ready")
    assert response.status_code == 200
    assert response.json()["checks"] == {"database": True, "redis": True}


async def test_checks_report_false_for_unreachable_services(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("DATABASE_URL", "postgresql+asyncpg://nobody:x@127.0.0.1:1/none")
    monkeypatch.setenv("REDIS_URL", "redis://127.0.0.1:1/0")
    _clear_caches()
    assert await db.check_database() is False
    assert await redis.check_redis() is False
