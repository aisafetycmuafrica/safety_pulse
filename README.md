# safety_pulse

**SafetyPulse v2.** The pulse of AI safety, and a way in. One place to follow AI safety research,
news, policy, events and opportunities. It is personalised, AI-summarised, and built with a focus
on making the field reachable from Africa and the wider Global South.

v2 is a team rebuild of [SafetyPulse v1](https://github.com/aisafetycmuafrica/safety). The stack is
still FastAPI + Next.js, now with Postgres/pgvector, Celery workers, accounts, digests, semantic
search and "Ask SafetyPulse".

> **Status:** design phase. Start with the docs.

| Doc | |
|---|---|
| Overview & index | [docs/README.md](docs/README.md) |
| Requirements | [docs/requirements.md](docs/requirements.md) |
| Architecture | [docs/architecture.md](docs/architecture.md) |
| REST API | [docs/rest-api.md](docs/rest-api.md) |
| Data model | [docs/data-model/](docs/data-model/README.md) |
| UML diagrams | [docs/diagrams/DIAGRAMS.md](docs/diagrams/DIAGRAMS.md) |
| Frontend design | [docs/frontend-design/DESIGN.md](docs/frontend-design/DESIGN.md) · [preview](docs/frontend-design/design-preview.html) |
| Roadmap & issues | [docs/roadmap.md](docs/roadmap.md) |
| Coding standards | [docs/CODING_STANDARDS.md](docs/CODING_STANDARDS.md) |
| Kickoff slides | [docs/slides.html](docs/slides.html) |

![Home](docs/screenshots/desktop-home.png)

## Repository layout

| Folder | What |
|--------|------|
| `client/` | Next.js web app |
| `server/` | FastAPI API and Celery workers |
| `infra/` | Docker Compose, deploy config |
| `docs/` | Design docs, diagrams, roadmap, coding standards |
| `.github/` | CI workflows, PR template, CODEOWNERS |

Details: [docs/architecture.md §7](docs/architecture.md#7-repository-layout). Run `make help` for the developer tasks.

## Run it locally

You only need Docker. From the repo root:

```bash
make dev
```

This starts the web app (http://localhost:3000), the API (http://localhost:8000/api/v1/docs), the
workers, Postgres, Redis and a test inbox. Without `make`, and for troubleshooting, see
[infra/README.md](infra/README.md).

## Working on the docs

```bash
make docs-model   # regenerate ERD / XMI / data dictionary from docs/data-model/model.py
make diagrams     # render all PlantUML diagrams (Java required, Graphviz not needed)
```
