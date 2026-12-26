# SafetyPulse v2 — Design Documentation

> **The pulse of AI Safety — and a way in.** One place to follow AI safety research, news, policy,
> events and opportunities, personalised to you, with a focus on making the field reachable for
> people in Africa and the wider Global South.

This folder is the single source of truth for **what** we are building and **how**. Code should
follow these docs; when the design changes, update the doc in the same PR.

## Contents

| Doc | What it answers |
|-----|-----------------|
| [requirements.md](requirements.md) | Vision, personas, scope, functional (FR-*) and non-functional (NFR-*) requirements |
| [architecture.md](architecture.md) | System architecture, tech stack, repo layout, key design decisions (ADRs) |
| [rest-api.md](rest-api.md) | REST API v1 contract: conventions, auth, every endpoint, errors |
| [configuration.md](configuration.md) | Environment variables, staging and production secrets, rotation |
| [data-model/](data-model/README.md) | ERD (PlantUML + PNG), XMI model, table-by-table data dictionary |
| [diagrams/](diagrams/README.md) | UML: use-case, class, component, sequence + architecture (C4-style) diagrams |
| [frontend-design/](frontend-design/DESIGN.md) | Information architecture, page specs, design system, interactive preview |
| [CODING_STANDARDS.md](CODING_STANDARDS.md) | Code quality rules: naming, layers, git and PR rules, testing, secrets, AI use |
| [AI_USAGE_LOG.md](AI_USAGE_LOG.md) | Record of AI-assisted changes |
| [slides.html](slides.html) | Team kickoff presentation (open in a browser) |
| [roadmap.md](roadmap.md) | Milestones, epics, issues, and the sprint-by-sprint execution plan (who does what, in which order) |
| [screenshots/](screenshots/) | Rendered screenshots of the design preview (and later, the real app) |

## Where v2 comes from

SafetyPulse v1 ([aisafetycmuafrica/safety](https://github.com/aisafetycmuafrica/safety)) proved the
idea: a FastAPI + Next.js aggregator that scrapes papers (arXiv, Semantic Scholar), news (RSS,
Tavily), conference deadlines, jobs (Greenhouse, Lever, 80k Hours), policy updates and an
organisation directory into SQLite, and shows them on a single tabbed page.

v2 is a **from-scratch rebuild by a 7-person team** that keeps the stack (FastAPI + Next.js) but
turns a read-only feed into a tool people use every week:

| v1 limitation | v2 answer |
|---------------|-----------|
| Anonymous, read-only feed | Accounts, follows, bookmarks, collections, personalised feed |
| You must come back to check | Weekly digest email, deadline reminders, iCal feeds |
| Keyword tagging, raw abstracts | LLM summaries + topic tagging, plain-language "why it matters" |
| No real search | Hybrid full-text + semantic search, "Ask SafetyPulse" Q&A with citations |
| Generic, US/UK-centric opportunities | Eligibility, remote and region flags; Africa-friendly filter; local events |
| Only what scrapers find | Community submissions with moderation |
| No guidance for newcomers | Curated learning paths with progress tracking |
| Fragile scrapers, blocking `/api/scrape`, no auth | Connector framework, background worker, source health dashboard, RBAC |
| Single 630-line page, no tests | Routed Next.js app, design system, CI, tests, observability |

## Conventions for these docs

- Diagrams are **PlantUML** (`.puml`) with rendered `.png` next to them. Re-render with
  `make diagrams` (see [diagrams/README.md](diagrams/README.md)).
- Requirements have stable IDs (`FR-FEED-01`, `NFR-PERF-02`). Issues and PRs reference them.
- Keep docs short and current. A stale doc is worse than no doc.
