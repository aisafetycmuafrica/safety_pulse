# Author: Godwill Nkwain <gnyong@andrew.cmu.edu>
"""Liveness and readiness endpoints used by Docker, the host and uptime checks."""

from typing import Annotated

from fastapi import APIRouter, Depends, Response, status

from app.core.db import check_database
from app.core.redis import check_redis
from app.health.schemas import HealthResponse, ReadinessChecks, ReadinessResponse

router = APIRouter(tags=["platform"])


async def run_readiness_checks() -> ReadinessChecks:
    """Check every dependency the API needs to serve requests."""
    return ReadinessChecks(database=await check_database(), redis=await check_redis())


@router.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    """Report that the process is running."""
    return HealthResponse()


@router.get(
    "/ready",
    response_model=ReadinessResponse,
    responses={503: {"model": ReadinessResponse}},
)
async def ready(
    response: Response,
    checks: Annotated[ReadinessChecks, Depends(run_readiness_checks)],
) -> ReadinessResponse:
    """Report whether the database and Redis are reachable; 503 if either is not."""
    healthy = checks.database and checks.redis
    if not healthy:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return ReadinessResponse(status="ok" if healthy else "unavailable", checks=checks)
