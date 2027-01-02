# One image for the API, the Celery worker and beat; the command picks the role.
FROM ghcr.io/astral-sh/uv:0.14.0 AS uv

FROM python:3.13-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never \
    PATH="/srv/.venv/bin:$PATH"

COPY --from=uv /uv /usr/local/bin/uv
RUN useradd --create-home app && install -d -o app -g app /srv
WORKDIR /srv
USER app

COPY --chown=app:app pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev

COPY --chown=app:app app ./app

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
