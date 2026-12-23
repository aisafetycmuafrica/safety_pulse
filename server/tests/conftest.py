# Author: Godwill Nkwain <gnyong@andrew.cmu.edu>
"""Shared test fixtures: the app and an HTTP client that calls it in-process."""

from collections.abc import AsyncIterator

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient

from app.main import create_app


@pytest.fixture
def app() -> FastAPI:
    """A fresh app per test, so dependency overrides never leak between tests."""
    return create_app()


@pytest.fixture
async def client(app: FastAPI) -> AsyncIterator[AsyncClient]:
    """An HTTP client bound to the app through ASGI; no server or network needed."""
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as http_client:
        yield http_client
