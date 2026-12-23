# Architecture

Diagrams referenced here live in [diagrams/architecture/](diagrams/architecture/) and
[diagrams/uml-component-diagrams/](diagrams/uml-component-diagrams/).

## 1. System context

![System context](diagrams/architecture/system-context.png)

SafetyPulse sits between **external content sources** (arXiv, Semantic Scholar, RSS feeds, ATS job
boards, Tavily search, curated pages) and **people** (visitors, members, moderators, admins, API
consumers). It depends on an **LLM provider** (Anthropic Claude) for enrichment and Q&A, an
**email provider** for digests, and **OAuth providers** (Google, GitHub) for sign-in.

## 2. Containers

![Containers](diagrams/architecture/containers.png)

| Container | Tech | Responsibility |
|-----------|------|----------------|
| **Web** | Next.js 16 (App Router), React 19, TypeScript, Tailwind 4, shadcn/ui, TanStack Query | Server-rendered public pages (SEO, share links), authenticated app UI, admin console. Talks only to the API. |
| **API** | Python 3.13, FastAPI, SQLAlchemy 2 (async), Pydantic v2, Alembic | REST `/api/v1`, auth/session, RBAC, search, Ask, feeds (iCal/RSS), enqueues background jobs. Stateless; scale horizontally. |
| **Worker** | Celery 5 (same codebase as API) | Ingestion runs, enrichment (summaries, tags, embeddings), dedupe, digests, reminders, link checks. |
| **Scheduler** | Celery Beat | Fires per-source schedules (from DB) and periodic jobs (digests, reminders, archive). |
| **PostgreSQL 16** | + `pgvector`, `pg_trgm`, full-text `tsvector` | System of record, full-text + vector search. |
| **Redis 7** | | Celery broker/result backend, cache, rate-limit counters, Ask streaming fan-out. |
| **Object storage** (optional) | S3-compatible | Organization logos, exported data. |

Why this shape: v1 ran scrapers inside the API process (startup blocked on a full scrape, and
`POST /api/scrape` blocked a request until done). v2 moves all slow/unreliable work to the worker
so the API stays fast, and makes sources data so they can be managed without deploys.

## 3. Backend internal structure

![Backend components](diagrams/uml-component-diagrams/backend-components.png)

Layered, feature-oriented modules (`server/app/<module>/`):

```
router.py      FastAPI routes: validation, auth deps, HTTP concerns only
schemas.py     Pydantic request/response models (the API contract)
service.py     Business logic; transactions; calls repositories and other services
repository.py  SQLAlchemy queries; no business rules
models.py      ORM models
tasks.py       Celery tasks for this module (thin; call services)
```

Modules: `auth`, `users`, `items` (+ papers, news, policy, events, opportunities), `organizations`,
`topics`, `search`, `ask`, `personal` (bookmarks, follows, collections), `notifications`,
`digests`, `learning`, `submissions`, `moderation`, `sources` (+ `connectors/`), `enrichment`,
`admin`, `apikeys`, `feeds`, `core` (config, db, security, logging, errors, pagination).

### 3.1 Ingestion pipeline

![Ingestion sequence](diagrams/uml-sequence-diagrams/ingestion-run.png)

```
Fetch (connector) → Normalize (RawItem → ItemDraft) → Dedupe → Upsert → Enqueue enrich
                                                                         ├─ summarize + tag (LLM)
                                                                         ├─ extract fields (LLM, opportunities/events)
                                                                         └─ embed
```

- A **connector** implements `SourceConnector.fetch(source, since) -> AsyncIterator[RawItem]`.
  Connector types: `rss`, `arxiv`, `semantic_scholar`, `greenhouse`, `lever`, `html` (CSS-selector
  config), `tavily`, `alignment_forum`, `manual`. New sources of an existing type = a DB row.
- Each run records an `ingestion_run` (found / created / updated / skipped / errors / duration).
  After 3 consecutive failures the source is flagged and admins are notified.
- **Dedupe** order: external ID (arXiv ID, DOI, ATS job ID) → canonical URL (strip tracking params,
  normalise host) → near-duplicate (trigram title similarity > 0.9 within 30 days, or embedding cosine > 0.95).
- Politeness: per-host concurrency limit, `User-Agent: SafetyPulseBot/2 (+https://…/bot)`,
  respect robots.txt for `html` connector, exponential backoff.

### 3.2 AI enrichment

| Task | Approach |
|------|----------|
| Summary + "why it matters" + topics | One Claude call per item with **structured outputs** (`output_config.format` JSON schema: `summary`, `why_it_matters`, `topics[{slug, confidence}]`). Taxonomy passed in a cached system prompt. Run through the **Message Batches API** (asynchronous, ~50 % cheaper) every 15 min for backlog; synchronous call for submissions. |
| Field extraction (opportunities/events) | Structured-output call over cleaned page text: deadline, location, remote policy, eligible regions, compensation. |
| Embeddings | Open-source sentence-embedding model run in the worker (e.g. `BAAI/bge-small-en-v1.5`, 384-d) by default; `EmbeddingProvider` interface allows a hosted provider (e.g. Voyage AI) later. Anthropic does not provide an embeddings endpoint. |
| Ask SafetyPulse (RAG) | Hybrid retrieve top-k items → pass them as `document` content blocks with **citations enabled** → stream the answer; map citations back to item IDs. |

- Model: `claude-opus-5-5` by default for all routes, configured per route via env
  (`LLM_MODEL_ENRICH`, `LLM_MODEL_ASK`) so the team can evaluate cheaper models against the eval
  set before switching. Use adaptive thinking with `effort: low` for enrichment, `medium` for Ask.
- Always check `stop_reason` (handle `refusal`, `max_tokens`); log tokens and cost per call into
  `llm_calls` for the cost dashboard; daily spend cap enforced in the `LLMClient` wrapper.
- Prompt caching on the stable system prompt + taxonomy.
- Human override: a moderator edit sets `assigned_by = human` and is never overwritten by re-enrichment.

### 3.3 Search & Ask

![Search and Ask sequence](diagrams/uml-sequence-diagrams/search-and-ask.png)

- `items.search_vector` (`tsvector`, weighted title A / summary B / body C) with GIN index.
- `items.embedding` (`vector(384)`) with HNSW index.
- Query → both searches (top 50 each) → **Reciprocal Rank Fusion** → filters → page.
- Ask: retrieve 8–12 items via hybrid search, stream answer over **SSE**; answer + cited IDs stored in `qa_queries` for evaluation.

## 4. Frontend structure

![Frontend components](diagrams/uml-component-diagrams/frontend-components.png)

See [frontend-design/DESIGN.md](frontend-design/DESIGN.md). Key points: App Router with route
groups `(public)`, `(app)` (signed-in), `(admin)`; Server Components fetch public data
(cacheable, SEO); client components use TanStack Query against the API; generated TypeScript API
client from OpenAPI (`openapi-typescript`) so contract drift fails the build.

## 5. Security

![Login sequence](diagrams/uml-sequence-diagrams/auth-login.png)

- **Sessions:** API issues a short-lived access JWT (15 min) + rotating refresh token (30 days,
  stored hashed in `sessions`) as **httpOnly Secure SameSite=Lax cookies** on the API domain
  (web and API share the parent domain). CSRF: double-submit token header on unsafe methods.
- **Auth methods:** email magic link (one-time token, 15 min), Google & GitHub OAuth (Authlib).
  No passwords to store.
- **API keys:** `sp_live_<prefix>_<secret>`, stored as SHA-256 hash, read-only scopes, per-key rate limits.
- **RBAC:** roles `member < moderator < admin`; enforced by FastAPI dependencies (`require_role`).
- **Input/content safety:** Pydantic validation; scraped HTML sanitised (bleach) and stored as text;
  external links `rel="noopener nofollow ugc"`; SSRF guard on URL-first submissions
  (block private IP ranges, size and time limits).
- **Rate limits** (Redis, sliding window): auth 10/min/IP, submissions 10/day/user, Ask 20/day/user
  (5 anonymous), public API 60/min/key.

## 6. Deployment

![Deployment](diagrams/architecture/deployment.png)

| Env | Where | Notes |
|-----|-------|-------|
| Local | `docker compose up` | web, api, worker, beat, postgres(+pgvector), redis, mailpit |
| Preview | Vercel preview + shared staging API | Every PR gets a web preview |
| Staging | Same as prod, smaller | Auto-deploy from `main` |
| Production | Vercel (web) + container host (api ×2, worker ×1, beat ×1) + managed Postgres + managed Redis | Deploy on tagged release; Alembic migrations run as a release step |

CI (GitHub Actions): lint (ruff, mypy, eslint, tsc) → tests (pytest with Postgres service,
vitest) → build images → Playwright smoke against compose → deploy.

## 7. Repository layout

One repository, with the client and the server as separate top-level folders. Each has its own
dependencies, tests and Dockerfile, and can be developed and deployed on its own.

```
safety_pulse/
├── client/                   # Next.js frontend
│   ├── src/app/(public)|(app)|(admin)/
│   ├── src/components/       # ui/ (design system) + feature components
│   ├── src/lib/api/          # generated client + query hooks
│   ├── tests/e2e/            # Playwright
│   └── package.json
├── server/                   # FastAPI + Celery backend (one Python package: app/)
│   ├── app/<module>/         # see §3
│   ├── app/sources/connectors/
│   ├── migrations/           # Alembic
│   ├── tests/                # unit, integration, connector fixtures
│   └── pyproject.toml        # uv-managed
├── infra/                    # docker-compose, Dockerfiles, deploy config
├── docs/                     # you are here
├── .github/workflows/
└── Makefile                  # make dev | test | lint | diagrams | seed
```

## 8. Architecture decision records (summary)

| # | Decision | Why | Alternatives considered |
|---|----------|-----|------------------------|
| ADR-01 | Keep FastAPI + Next.js | Team knows it from v1; strong typing both ends | Django + HTMX; full-stack Next.js |
| ADR-02 | PostgreSQL + pgvector for everything | One database for relational, full-text and vectors; cheap | Separate vector DB (Qdrant), Elasticsearch |
| ADR-03 | Celery + Redis for background work | Mature, scheduling via Beat, retries | APScheduler in-process (v1), RQ, Arq |
| ADR-04 | Class-table inheritance for content (`items` + subtype tables) | Unified feed, search, bookmarks, topics across types | Separate unrelated tables (v1), single wide table |
| ADR-05 | Sources as DB rows + connector types | Add sources without deploys; health per source | Hard-coded scraper modules (v1) |
| ADR-06 | Passwordless auth (magic link + OAuth) | No password storage; easy for users | Email/password |
| ADR-07 | Claude via official SDK behind `LLMClient` interface; local embeddings | Quality summaries + citations; embeddings at zero marginal cost | Hosted embeddings only |
| ADR-08 | One repo, separate `client/` and `server/` folders | One PR can change API + client + docs; each side keeps its own tooling | Separate repos; `apps/` wrapper folder |
