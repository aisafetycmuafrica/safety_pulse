# infra

Docker Compose for local development, and later the deployment configuration. The Dockerfiles live
next to the code they build: [`server/Dockerfile`](../server/Dockerfile) and
[`client/Dockerfile`](../client/Dockerfile).

## Run the dev stack

You need Docker with Compose 2.24 or later, and nothing else. From the repo root:

```bash
make dev
# or, without make:
docker compose -f infra/docker-compose.yml up --build --watch
```

| Service | Where | What |
|---------|-------|------|
| `web` | http://localhost:3000 | Next.js dev server |
| `api` | http://localhost:8000/api/v1/docs | FastAPI |
| `worker` | | Celery worker |
| `beat` | | Celery scheduler; run only one |
| `postgres` | `localhost:5432` | PostgreSQL 16 with `vector`, `pg_trgm` and `citext`. User, password and database: `safetypulse` |
| `redis` | `localhost:6379` | Redis 7 |
| `mailpit` | http://localhost:8025 | Catches outgoing email. SMTP is `mailpit:1025` inside the stack, `localhost:1025` outside |

The worker has no tasks and beat has no schedules until E3-1.

Saved changes reach the running containers: `web` and `api` reload, `worker` and `beat` restart.
Changing a lock file rebuilds the image. This needs `--watch`, which `make dev` passes.

No configuration is needed. For features that need secrets, create `server/.env`
([docs/configuration.md](../docs/configuration.md)) and restart the stack.

## Common tasks

Run these from the repo root.

```bash
docker compose -f infra/docker-compose.yml ps                  # which services are healthy
docker compose -f infra/docker-compose.yml logs -f worker      # follow one service
docker compose -f infra/docker-compose.yml exec postgres psql -U safetypulse
docker compose -f infra/docker-compose.yml down                # stop; keeps the database
docker compose -f infra/docker-compose.yml down --volumes      # stop and delete the database
```

- **"port is already allocated":** another program uses that port, often a local Postgres or Redis.
  Stop it and start the stack again.
- **A Postgres extension is missing:** `postgres/init.sql` runs only when the database is first
  created. Delete the database with `down --volumes`, then start again.

## Still to come

| What | Issue |
|------|-------|
| Staging environment and auto-deploy from `main` | E1-9 (#35) |
| Production environment and release deploys | E1-10 |

Deployment overview: [docs/architecture.md §6](../docs/architecture.md#6-deployment).
