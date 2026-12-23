# server

The SafetyPulse backend: Python 3.13, FastAPI, SQLAlchemy 2 (async), Pydantic v2, Alembic, and
Celery workers for ingestion, AI enrichment and email.

This folder is a placeholder until the app is scaffolded.

| What | Issue |
|------|-------|
| FastAPI app skeleton, settings, async DB session, health checks | E2-1 (#19) |
| Alembic and the initial migration | E2-2 (#20) |
| Celery worker and scheduler | E3-1 (#24) |

Planned layout (see [architecture.md §3 and §7](../docs/architecture.md#3-backend-internal-structure)):

```
server/
├── app/<module>/            # router.py, schemas.py, service.py, repository.py, models.py, tasks.py
├── app/sources/connectors/  # one file per connector type
├── migrations/              # Alembic
├── tests/                   # unit, integration, connector fixtures
└── pyproject.toml           # managed with uv
```

API contract: [docs/rest-api.md](../docs/rest-api.md). Data model: [docs/data-model/](../docs/data-model/README.md).
Naming and code rules: [docs/CODING_STANDARDS.md](../docs/CODING_STANDARDS.md).
