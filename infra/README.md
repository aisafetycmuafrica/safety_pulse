# infra

Everything needed to run SafetyPulse outside a single app folder: Docker Compose for local
development, Dockerfiles, and deployment configuration.

This folder is a placeholder until the dev stack is set up.

| What | Issue |
|------|-------|
| Docker Compose dev stack (api, worker, beat, Postgres + pgvector, Redis, Mailpit, web) | E1-2 (#16) |
| Staging environment and auto-deploy from `main` | E1-9 (#35) |
| Production environment and release deploys | E1-10 |

Deployment overview: [docs/architecture.md §6](../docs/architecture.md#6-deployment).
