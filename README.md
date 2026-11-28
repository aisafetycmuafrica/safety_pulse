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

## Working on the docs

```bash
make docs-model   # regenerate ERD / XMI / data dictionary from docs/data-model/model.py
make diagrams     # render all PlantUML diagrams (Java required, Graphviz not needed)
```
