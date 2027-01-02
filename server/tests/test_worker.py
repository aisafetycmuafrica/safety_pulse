# Author: Sharon Kitavi <skitavi@andrew.cmu.edu>
"""Tests for the Celery application."""

from collections.abc import Iterator

import pytest

from app.core.config import get_settings
from app.worker import create_celery


@pytest.fixture(autouse=True)
def fresh_settings() -> Iterator[None]:
    """Read settings again for each test, and leave no changed values behind."""
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


def test_celery_uses_redis_url_for_broker_and_results(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("REDIS_URL", "redis://cache.test:6379/3")
    celery = create_celery()
    assert celery.conf.broker_url == "redis://cache.test:6379/3"
    assert celery.conf.result_backend == "redis://cache.test:6379/3"


def test_celery_schedules_in_utc() -> None:
    celery = create_celery()
    assert celery.conf.timezone == "UTC"
    assert celery.conf.enable_utc is True
