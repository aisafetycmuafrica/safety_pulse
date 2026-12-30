# server

The SafetyPulse backend: Python 3.13, FastAPI, SQLAlchemy 2 (async), Pydantic v2, and later Alembic
and Celery workers for ingestion, AI enrichment and email.

## Run it

You need [uv](https://docs.astral.sh/uv/). It installs Python 3.13 for you.

```bash
cd server
uv sync                                   # install dependencies into .venv
uv run uvicorn app.main:app --reload      # http://localhost:8000/api/v1/docs
```

| Endpoint | What |
|----------|------|
| `GET /api/v1/health` | Liveness: `{"status": "ok"}` while the process is up |
| `GET /api/v1/ready` | Readiness: 200 when Postgres and Redis answer, 503 otherwise |
| `GET /api/v1/docs` | Swagger UI; the spec is at `/api/v1/openapi.json` |

Until the Docker Compose stack exists (E1-2), `/ready` returns 503 unless Postgres and Redis run
locally.

Settings come from environment variables or `server/.env`. The defaults suit local development; to
change them, `cp .env.example .env`. All variables, and how staging and production get their secrets:
[docs/configuration.md](../docs/configuration.md).

## Check it

```bash
uv run ruff check .          # lint
uv run ruff format --check . # formatting
uv run mypy                  # types (strict)
uv run pytest --cov          # tests, fails below 80% line coverage
```

CI runs the same checks on every pull request that touches `server/`, with PostgreSQL (pgvector)
and Redis as service containers. Tests in `tests/core/test_services.py` use those real services.
Locally they skip until Postgres and Redis are running, whereas in CI (`REQUIRE_SERVICES=1`) they
fail instead, so a broken service cannot hide.

## Layout

```
server/
├── app/
│   ├── main.py          # create_app(): middleware, routers under /api/v1
│   ├── core/            # settings, database engine/session, Redis client
│   └── <module>/        # one folder per feature: router, schemas, service, repository, models, tasks
├── tests/               # mirrors app/: tests/<module>/test_<topic>.py
└── pyproject.toml       # dependencies, ruff, mypy and pytest config
```

How modules are structured: [docs/architecture.md §3](../docs/architecture.md#3-backend-internal-structure).
API contract: [docs/rest-api.md](../docs/rest-api.md). Code rules: [docs/CODING_STANDARDS.md](../docs/CODING_STANDARDS.md).

Next issues that build on this: E2-2 migrations (#20), E2-4 errors and pagination (#22).
