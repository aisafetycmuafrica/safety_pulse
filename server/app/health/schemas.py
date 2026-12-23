# Author: Godwill Nkwain <gnyong@andrew.cmu.edu>
"""Response shapes for the health endpoints."""

from typing import Literal

from pydantic import BaseModel


class HealthResponse(BaseModel):
    """Liveness: the process is up."""

    status: Literal["ok"] = "ok"


class ReadinessChecks(BaseModel):
    """Result of each dependency check."""

    database: bool
    redis: bool


class ReadinessResponse(BaseModel):
    """Readiness: the process can serve traffic."""

    status: Literal["ok", "unavailable"]
    checks: ReadinessChecks
