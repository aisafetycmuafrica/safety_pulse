# Author: Godwill Nkwain <gnyong@andrew.cmu.edu>
"""Tests for the liveness, readiness and OpenAPI endpoints."""

import pytest
from fastapi import FastAPI
from httpx import AsyncClient

from app.health.router import run_readiness_checks
from app.health.schemas import ReadinessChecks


def override_checks(app: FastAPI, *, database: bool, redis: bool) -> None:
    """Replace the real dependency checks with fixed results."""

    async def fake_checks() -> ReadinessChecks:
        return ReadinessChecks(database=database, redis=redis)

    app.dependency_overrides[run_readiness_checks] = fake_checks


async def test_health_returns_ok(client: AsyncClient) -> None:
    response = await client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


async def test_ready_returns_ok_when_database_and_redis_are_up(
    app: FastAPI, client: AsyncClient
) -> None:
    override_checks(app, database=True, redis=True)
    response = await client.get("/api/v1/ready")
    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "checks": {"database": True, "redis": True},
    }


@pytest.mark.parametrize(
    ("database", "redis"),
    [(False, True), (True, False), (False, False)],
    ids=["database-down", "redis-down", "both-down"],
)
async def test_ready_returns_503_when_a_dependency_is_down(
    app: FastAPI, client: AsyncClient, database: bool, redis: bool
) -> None:
    override_checks(app, database=database, redis=redis)
    response = await client.get("/api/v1/ready")
    assert response.status_code == 503
    body = response.json()
    assert body["status"] == "unavailable"
    assert body["checks"] == {"database": database, "redis": redis}


async def test_openapi_is_served_under_api_prefix(client: AsyncClient) -> None:
    response = await client.get("/api/v1/openapi.json")
    assert response.status_code == 200
    paths = response.json()["paths"]
    assert "/api/v1/health" in paths
    assert "/api/v1/ready" in paths
