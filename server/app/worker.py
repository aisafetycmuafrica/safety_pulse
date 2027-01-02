# Author: Sharon Kitavi <skitavi@andrew.cmu.edu>
"""Celery application shared by the worker and the beat scheduler.

Run with `celery -A app.worker worker` or `celery -A app.worker beat`. Queues, tasks
and database-driven schedules are added in E3-1.
"""

from celery import Celery

from app.core.config import get_settings


def create_celery() -> Celery:
    """Build the Celery app with Redis as both broker and result backend."""
    redis_url = get_settings().redis_url.get_secret_value()
    celery = Celery("safetypulse", broker=redis_url, backend=redis_url)
    celery.conf.update(
        timezone="UTC",
        # Keep retrying if Redis is still starting when the worker comes up.
        broker_connection_retry_on_startup=True,
    )
    return celery


app = create_celery()
