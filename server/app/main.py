# Author: Godwill Nkwain <gnyong@andrew.cmu.edu>
"""FastAPI application factory and the ASGI app used by uvicorn."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.health.router import router as health_router

API_PREFIX = "/api/v1"


def create_app() -> FastAPI:
    """Build the FastAPI app with middleware and all routers mounted under /api/v1."""
    settings = get_settings()
    app = FastAPI(
        title="SafetyPulse API",
        version="0.1.0",
        docs_url=f"{API_PREFIX}/docs",
        redoc_url=None,
        openapi_url=f"{API_PREFIX}/openapi.json",
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(health_router, prefix=API_PREFIX)
    return app


app = create_app()
