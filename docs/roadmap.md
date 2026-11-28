# Roadmap & Work Breakdown

This is the plan that our GitHub issues are generated from. Each row in §4 becomes one issue. Each
epic becomes a tracking issue and a label, and each milestone becomes a GitHub milestone.

## 1. Team & workstreams (7 people)

| WS | Workstream | People | Owns |
|----|------------|--------|------|
| **PLAT** | Platform & DevOps | 1 | Repo layout (`client/`, `server/`, `infra/`), CI/CD, Docker, environments, observability, security baseline |
| **API** | Backend core | 2 | Data model & migrations, auth, items/orgs/topics APIs, personal features, moderation, admin APIs |
| **ING** | Ingestion & content | 1 | Connector framework, all connectors, dedupe, source seeding, taxonomy & learning-path content |
| **AI** | AI, search & Ask | 1 | Enrichment, embeddings, hybrid search, Ask, LLM metering, eval set |
| **WEB** | Frontend | 2 | Design system, public pages, signed-in app, admin console, a11y/perf |

Everyone reviews PRs outside their workstream. Rotate the "release captain" role each sprint.

## 2. Milestones (14 weeks, 7 two-week sprints)

| Milestone | Weeks | Due | Goal / exit criteria |
|-----------|-------|-----|----------------------|
| **M0 · Foundations** | 1–2 | 11 Dec | `make dev` runs the full stack. CI is green. Schema v1 is migrated. The OpenAPI spec is exported. Next.js is scaffolded with design tokens. |
| **M1 · Discovery (v1 parity+)** | 3–8 | 22 Jan | All v1 sources ingest through the worker. Public pages for every type with filters, detail pages, keyword search, org/topic pages. Sessions, RBAC and rate limiting are in place. Admin can manage sources. **Deployed to staging.** |
| **M2 · Accounts & personalisation** | 5–10 | 5 Feb | Sign-in, onboarding, follows, bookmarks, For-you feed, reminders, weekly digest, iCal, notifications. |
| **M3 · Intelligence** | 3–10 | 5 Feb | AI summaries and topics on all new items, embeddings, hybrid search, related items, LLM cost dashboard. |
| **M4 · Community & learning** | 7–12 | 19 Feb | Submissions with AI pre-fill, moderation queue, reports, Ask SafetyPulse, learning paths, collections, API keys, RSS/Atom feeds. |
| **M5 · Launch** | 13–14 | 5 Mar | Performance & a11y budgets met, security review done, load test passed, content seeded (≥ 40 sources, 3 learning paths), public beta. Sprint 7 is also the **schedule buffer**. |

```
Week:        1  2  3  4  5  6  7  8  9  10 11 12 13 14
Sprint:      S1    S2    S3    S4    S5    S6    S7
M0 Found.   ██████
M1 Discov.        ██████████████████
M2 Personal.            ██████████████████
M3 Intell.        ████████████████████████
M4 Commun.                    ██████████████████
M5 Launch                                       ██████
```

Milestones overlap on purpose: workstreams run in parallel. The exact order is in [§5 Execution plan](#5-execution-plan).

## 3. Labels

- **Type:** `type:feature`, `type:task`, `type:bug`, `type:docs`, `type:spike`, `epic`
- **Area:** `area:api`, `area:web`, `area:worker`, `area:ai`, `area:infra`, `area:docs`, `area:content`
- **Priority:** `P0` (blocks milestone), `P1`, `P2`
- **Size:** `size:S` (≤ 1 day), `size:M` (2–3 days), `size:L` (4–5 days; split if bigger)
- `good first issue` for well-scoped starter tasks

## 4. Epics and issues

ID format: `<EPIC>-<n>`. "Req" points to [requirements.md](requirements.md). "Deps" lists issues that must be done first. **M** is the milestone; **Sprint** is when the work is planned to start (see §5).

### E1 · Platform foundations (PLAT) · M0–M4

| ID | Title | Area | Size | P | Req | Deps | M | Sprint |
|----|-------|------|------|---|-----|------|---|--------|
| E1-1 | Scaffold repo layout (`client/`, `server/`, `infra/`, Makefile, editorconfig, CODEOWNERS) | infra | S | P0 | NFR-MAINT-01 | | M0 | S1 |
| E1-2 | Docker Compose dev stack: api, worker, beat, postgres+pgvector, redis, mailpit, web | infra | M | P0 | | E1-1 | M0 | S1 |
| E1-3 | GitHub Actions CI: ruff, mypy, pytest (Postgres service), eslint, tsc, vitest, build | infra | M | P0 | NFR-QUAL-01 | E1-1 | M0 | S1 |
| E1-4 | Pre-commit hooks + contribution guide (branching, PR template, commit style, review rules) | docs | S | P1 | | E1-1 | M0 | S1 |
| E1-5 | Config & secrets management (pydantic-settings, `.env.example`, staging/prod secrets) | infra | S | P0 | NFR-SEC-02 | E1-1 | M0 | S1 |
| E1-6 | Structured JSON logging with request IDs (API + worker) | api | S | P1 | NFR-OBS-01 | E2-1 | M1 | S3 |
| E1-7 | Sentry for web, API and worker | infra | S | P1 | NFR-OBS-01 | E1-2 | M1 | S2 |
| E1-8 | Prometheus metrics endpoint + Grafana dashboards (API latency, queue depth, ingestion) | infra | M | P2 | NFR-OBS-01 | E1-6 | M3 | S4 |
| E1-9 | Staging environment + auto-deploy from `main` (Vercel + container host) | infra | M | P0 | | E1-3 | M1 | S1 |
| E1-10 | Production environment, release-tag deploys, Alembic migration step, DB backups/PITR | infra | M | P0 | NFR-AVAIL-01 | E1-9 | M4 | S2 |
| E1-11 | CI check: PlantUML renders and generated data-model files are up to date | infra | S | P2 | | E1-3 | M1 | S2 |

### E2 · Data model & API core (API) · M0–M4

| ID | Title | Area | Size | P | Req | Deps | M | Sprint |
|----|-------|------|------|---|-----|------|---|--------|
| E2-1 | FastAPI app skeleton: module layout, settings, async SQLAlchemy session, health/ready | api | M | P0 | FR-API-01 | E1-1 | M0 | S1 |
| E2-2 | Alembic + initial migration from `docs/data-model` (extensions, enums, all tables, indexes) | api | L | P0 | | E2-1 | M0 | S1 |
| E2-3 | Content ORM: joined-table inheritance `Item` + 6 subtypes, `item_topics` | api | M | P0 | | E2-2 | M1 | S2 |
| E2-4 | Problem+json error handling, cursor pagination helpers, common filter parsing | api | M | P0 | | E2-1 | M0 | S1 |
| E2-5 | `GET /items`, `/items/{id}`, `/items/by-slug/...` with filters (type, topic, org, region, dates, sort) | api | M | P0 | FR-FEED-01..04 | E2-3, E2-4 | M1 | S2 |
| E2-6 | Type endpoints: `/papers`, `/news`, `/policy`, `/events`, `/opportunities`, `/resources` with type filters | api | L | P0 | FR-FEED-02, FR-OPP-01..03 | E2-5 | M1 | S2 |
| E2-7 | Organizations API (list, detail, items, map) | api | M | P0 | FR-FEED-05 | E2-3 | M1 | S2 |
| E2-8 | Topics API (tree, detail, items incl. children) + taxonomy seed (≈ 25 topics) | api | M | P0 | FR-FEED-06 | E2-3 | M1 | S2 |
| E2-9 | Keyword search `/search` (tsvector trigger, GIN, facets, highlights) + `/search/suggest` | api | M | P0 | FR-SRCH-01 | E2-3 | M1 | S3 |
| E2-10 | Public `/stats` and `/trending` (popularity score job) | api | S | P1 | FR-FEED-07 | E2-5 | M1 | S3 |
| E2-11 | Item interactions endpoint + 90-day retention job | api | S | P2 | FR-FEED-07 | E2-5 | M4 | S6 |
| E2-12 | Export OpenAPI in CI; publish `openapi.json` artifact for web client generation | api | S | P0 | FR-API-01 | E2-1, E1-3 | M0 | S1 |
| E2-13 | Seed script: organizations (v1 list + African orgs), topics, demo items for dev | content | S | P1 | | E2-8 | M1 | S4 |
| E2-14 | Auto-archive expired opportunities/events (periodic task) | worker | S | P1 | FR-OPP-05 | E3-1 | M1 | S4 |

### E3 · Ingestion framework & connectors (ING) · M1–M2

| ID | Title | Area | Size | P | Req | Deps | M | Sprint |
|----|-------|------|------|---|-----|------|---|--------|
| E3-1 | Celery worker + beat setup, queues (`ingest`, `enrich`, `notify`), DB-driven schedules | worker | M | P0 | FR-ADMIN-02 | E1-2, E2-1 | M1 | S1 |
| E3-2 | Connector framework: `SourceConnector`, registry, `HttpConnector` (rate-limit, retries, UA), config schemas | worker | M | P0 | NFR-MAINT-01 | E3-1 | M1 | S2 |
| E3-3 | `IngestionService`: run lifecycle, advisory lock, `ingestion_runs`, failure streaks + admin alert | worker | M | P0 | FR-ADMIN-02/03 | E3-2 | M1 | S2 |
| E3-4 | Normalizer: canonical URLs, HTML sanitisation, date parsing; relevance pre-filter | worker | M | P0 | NFR-SEC-03 | E3-2 | M1 | S2 |
| E3-5 | Deduplicator: external id → canonical URL → trigram/embedding similarity | worker | M | P0 | FR-ADMIN-04 | E3-4 | M1 | S3 |
| E3-6 | Connector: arXiv (port v1 + categories/keywords config) | worker | S | P0 | | E3-3 | M1 | S3 |
| E3-7 | Connector: Semantic Scholar (search + citation refresh job) | worker | S | P1 | | E3-3 | M1 | S4 |
| E3-8 | Connector: RSS/Atom (generic) + seed v1's 11 feeds | worker | S | P0 | | E3-3 | M1 | S4 |
| E3-9 | Connector: Alignment Forum GraphQL | worker | S | P1 | | E3-3 | M1 | S4 |
| E3-10 | Connectors: Greenhouse and Lever job boards (+ safety-role filter) | worker | M | P0 | | E3-3 | M1 | S3 |
| E3-11 | Connector: Tavily search (news, policy, events queries) | worker | M | P1 | | E3-3 | M1 | S3 |
| E3-12 | Connector: configurable HTML (CSS selectors, pagination, robots.txt) | worker | L | P1 | | E3-3 | M2 | S4 |
| E3-13 | Connector contract tests with recorded fixtures (VCR) for every connector | worker | M | P0 | NFR-QUAL-01 | E3-6..12 | M1 | S3 |
| E3-14 | Seed ≥ 40 sources incl. Africa-focused (AU, Smart Africa, Deep Learning Indaba, DSA, university groups) | content | M | P1 | | E3-8, E3-12 | M2 | S5 |
| E3-15 | Opportunity link checker (weekly re-validation, `last_verified_at`) | worker | S | P2 | FR-OPP-05 | E3-10 | M2 | S5 |

### E4 · Authentication & accounts (API + WEB) · M1–M2

| ID | Title | Area | Size | P | Req | Deps | M | Sprint |
|----|-------|------|------|---|-----|------|---|--------|
| E4-1 | Session model: access JWT + rotating refresh cookies, CSRF double-submit, reuse detection | api | L | P0 | NFR-SEC-01 | E2-2 | M1 | S2 |
| E4-2 | Magic-link sign-in (request, verify, rate limits, email template) | api | M | P0 | FR-USER-01 | E4-1, E7-1 | M2 | S3 |
| E4-3 | Google + GitHub OAuth (Authlib, PKCE, account linking by verified email) | api | M | P0 | FR-USER-01 | E4-1 | M2 | S3 |
| E4-4 | RBAC dependencies (`require_role`) + tests for every protected route | api | S | P0 | NFR-SEC-02 | E4-1 | M1 | S3 |
| E4-5 | `/me` profile + preferences + onboarding endpoint | api | M | P0 | FR-USER-02, FR-USER-06 | E4-1 | M2 | S4 |
| E4-6 | Data export + account deletion (PII scrub) | api | M | P1 | NFR-PRIV-01 | E4-5 | M2 | S4 |
| E4-7 | Web: sign-in page, verify page, OAuth buttons, session handling & silent refresh | web | M | P0 | FR-USER-01 | E4-2, E4-3, E6-3 | M2 | S4 |
| E4-8 | Web: 3-step onboarding (topics, country/stage, digest) | web | M | P0 | FR-USER-02 | E4-5, E4-7 | M2 | S4 |
| E4-9 | Web: settings pages (profile, notifications, sessions, data & deletion) | web | M | P1 | FR-USER-06 | E4-7 | M2 | S4 |
| E4-10 | Rate limiting middleware (Redis sliding window) + `RateLimit-*` headers | api | M | P0 | NFR-SEC-03 | E2-1 | M1 | S1 |

### E5 · Personalisation (API + WEB) · M2

| ID | Title | Area | Size | P | Req | Deps | M | Sprint |
|----|-------|------|------|---|-----|------|---|--------|
| E5-1 | Follows API (topics, orgs) + `viewer.following` on responses | api | S | P0 | FR-USER-03 | E4-1 | M2 | S3 |
| E5-2 | Bookmarks API with notes + `viewer.bookmarked` | api | S | P0 | FR-USER-04 | E4-1 | M2 | S4 |
| E5-3 | "For you" feed ranking (`/me/feed`) | api | M | P0 | FR-USER-03 | E5-1 | M2 | S4 |
| E5-4 | Reminders API + auto-reminders on bookmarking events/opportunities | api | M | P0 | FR-NOTIF-02 | E5-2 | M2 | S4 |
| E5-5 | In-app notifications API + unread count | api | S | P1 | FR-USER-07 | E4-1 | M2 | S5 |
| E5-6 | Collections API (CRUD, ordering, public view) | api | M | P1 | FR-USER-05 | E5-2 | M2 | S4 |
| E5-7 | Web: Follow/Bookmark buttons (optimistic), Saved page (bookmarks, reminders) | web | M | P0 | FR-USER-03/04 | E5-1, E5-2 | M2 | S4 |
| E5-8 | Web: For-you tab on home, empty state prompting follows | web | S | P0 | FR-USER-03 | E5-3 | M2 | S5 |
| E5-9 | Web: notifications bell + page | web | S | P1 | FR-USER-07 | E5-5 | M2 | S5 |
| E5-10 | Web: collections (create, add from card, reorder, share page) | web | M | P1 | FR-USER-05 | E5-6 | M2 | S4 |
| E5-11 | "Open to me" / "Africa-friendly" opportunity filters (API + UI) | api | M | P0 | FR-OPP-03 | E2-6, E4-5 | M2 | S5 |

### E6 · Web foundation & public pages (WEB) · M0–M2

| ID | Title | Area | Size | P | Req | Deps | M | Sprint |
|----|-------|------|------|---|-----|------|---|--------|
| E6-1 | Next.js app scaffold: App Router, TS strict, Tailwind, shadcn/ui, next-intl, lint/test setup | web | M | P0 | | E1-1 | M0 | S1 |
| E6-2 | Design tokens (light/dark) + core UI components from DESIGN.md §4 | web | L | P0 | NFR-A11Y-01 | E6-1 | M0 | S1 |
| E6-3 | Generated API client (openapi-typescript + openapi-fetch) + TanStack Query setup | web | M | P0 | FR-API-01 | E2-12, E6-1 | M1 | S1 |
| E6-4 | App shell: top nav, mobile bottom bar, footer, skip link, theme toggle | web | M | P0 | | E6-2 | M1 | S2 |
| E6-5 | `ItemCard` (compact/rich/row), `DeadlineBadge`, `AiLabel`, Empty/Error/Skeleton states | web | M | P0 | FR-AI-05 | E6-2 | M1 | S2 |
| E6-6 | Home page (signed-out): hero search, Latest feed, closing-soon rail, start-here paths | web | M | P0 | FR-FEED-01 | E6-5, E2-5 | M1 | S2 |
| E6-7 | List pages for all 6 types with URL-synced FilterBar + infinite scroll | web | L | P0 | FR-FEED-02/04 | E6-5, E2-6 | M1 | S3 |
| E6-8 | Item detail pages per type (actions, related, report, JSON-LD, OG images) | web | L | P0 | FR-FEED-03 | E6-5, E2-5 | M1 | S2 |
| E6-9 | Organization list/detail (+ map view P2) and Topic pages | web | M | P0 | FR-FEED-05/06 | E2-7, E2-8 | M1 | S3 |
| E6-10 | Search results page + ⌘K command palette | web | M | P0 | FR-SRCH-01 | E2-9 | M1 | S3 |
| E6-11 | Events calendar view (month/agenda) + add-to-calendar | web | M | P1 | FR-OPP-04 | E2-6 | M2 | S3 |
| E6-12 | Low-bandwidth mode (no images/prefetch) | web | S | P2 | NFR-PERF-02 | E6-4 | M1 | S2 |
| E6-13 | SEO: sitemap, robots, canonical URLs, metadata | web | S | P1 | | E6-8 | M1 | S3 |

### E7 · Notifications: email, digests, calendar (API + worker) · M2–M4

| ID | Title | Area | Size | P | Req | Deps | M | Sprint |
|----|-------|------|------|---|-----|------|---|--------|
| E7-1 | Mailer adapter (provider decision + mailpit in dev) + base email templates (MJML/React Email) | api | M | P0 | | E1-2 | M2 | S3 |
| E7-2 | Weekly/daily digest builder + hourly timezone-aware dispatch + `digest_deliveries` | worker | L | P0 | FR-NOTIF-01 | E5-3, E7-1 | M2 | S4 |
| E7-3 | Reminder dispatcher (every 15 min) | worker | S | P0 | FR-NOTIF-02 | E5-4, E7-1 | M2 | S5 |
| E7-4 | One-click unsubscribe (List-Unsubscribe) + per-type email prefs | api | S | P0 | FR-NOTIF-03 | E7-1 | M2 | S5 |
| E7-5 | iCal feeds: public events + personal token URL | api | M | P0 | FR-OPP-04 | E5-2 | M2 | S5 |
| E7-6 | Community webhooks digest (Discord/Slack/Telegram) | worker | M | P2 | FR-NOTIF-04 | E7-2 | M4 | S6 |

### E8 · AI enrichment (AI) · M3–M4

| ID | Title | Area | Size | P | Req | Deps | M | Sprint |
|----|-------|------|------|---|-----|------|---|--------|
| E8-1 | `LLMClient` wrapper (Anthropic SDK): structured outputs, refusal/max_tokens handling, metering to `llm_calls`, daily budget | ai | M | P0 | NFR-COST-01 | E2-2 | M3 | S2 |
| E8-2 | Enrichment prompt + schema (summary, why-it-matters, topics, relevance) with cached taxonomy system prompt | ai | M | P0 | FR-AI-01/02 | E8-1, E2-8 | M3 | S3 |
| E8-3 | Batch enrichment via Message Batches API (every 15 min) + sync path for submissions | ai | M | P0 | FR-AI-01 | E8-2, E3-1 | M3 | S3 |
| E8-4 | Field extraction for opportunities/events (deadline, remote, eligibility, location) | ai | M | P1 | FR-AI-03 | E8-1 | M3 | S2 |
| E8-5 | Human override rules (never overwrite `summary_overridden` / human topics) + re-enrich endpoint | ai | S | P0 | FR-AI-05 | E8-3 | M3 | S4 |
| E8-6 | Low-confidence topic review queue | api | S | P1 | FR-AI-02 | E8-3 | M3 | S5 |
| E8-7 | Enrichment eval set (≈ 100 labelled items) + offline scorer run in CI on prompt/model change | ai | M | P1 | NFR-AI-01 | E8-2 | M4 | S5 |
| E8-8 | Admin LLM usage dashboard API + web page | web | M | P1 | NFR-COST-01 | E8-1, E10-1 | M3 | S5 |

### E9 · Semantic search & Ask (AI + WEB) · M3–M4

| ID | Title | Area | Size | P | Req | Deps | M | Sprint |
|----|-------|------|------|---|-----|------|---|--------|
| E9-1 | `EmbeddingProvider` (local bge-small default) + embedding task + backfill command | ai | M | P0 | FR-AI-04 | E3-1 | M3 | S2 |
| E9-2 | HNSW index + vector search; hybrid RRF fusion in `/search` (`mode` param) | ai | M | P0 | FR-SRCH-02 | E9-1, E2-9 | M3 | S3 |
| E9-3 | Related items endpoint (vector neighbours, same-type boost) | ai | S | P1 | FR-SRCH-04 | E9-1 | M3 | S2 |
| E9-4 | Near-duplicate detection using embeddings in Deduplicator | ai | S | P1 | FR-ADMIN-04 | E9-1, E3-5 | M3 | S4 |
| E9-5 | Ask service: retrieval → document blocks with citations → streamed SSE answer → `qa_queries` | ai | L | P1 | FR-SRCH-03 | E9-2, E8-1 | M4 | S4 |
| E9-6 | Ask rating endpoint + Ask eval set (≈ 50 questions, citation-precision metric) | ai | M | P1 | FR-SRCH-05, NFR-AI-01 | E9-5 | M4 | S5 |
| E9-7 | Web: Ask page + AskPanel (streaming, citation chips, sources, rating, limits/error states) | web | L | P1 | FR-SRCH-03 | E9-5 | M4 | S5 |
| E9-8 | Web: related items on detail pages | web | S | P1 | FR-SRCH-04 | E9-3 | M4 | S3 |

### E10 · Admin console (API + WEB) · M1–M4

| ID | Title | Area | Size | P | Req | Deps | M | Sprint |
|----|-------|------|------|---|-----|------|---|--------|
| E10-1 | Web: admin layout, role-gated routes, DataTable component | web | M | P0 | | E4-4, E6-2 | M1 | S3 |
| E10-2 | Sources API: CRUD, connector schemas, dry-run test, enqueue run (202) | api | M | P0 | FR-ADMIN-01/06 | E3-3, E4-4 | M1 | S3 |
| E10-3 | Web: sources health table + schema-driven source editor + test preview | web | L | P0 | FR-ADMIN-01/03 | E10-1, E10-2 | M2 | S4 |
| E10-4 | Ingestion runs API + web run log | web | M | P1 | FR-ADMIN-06 | E10-2 | M2 | S5 |
| E10-5 | Users & roles admin (API + web), audited | api | M | P1 | FR-ADMIN-05 | E4-4, E11-6 | M4 | S6 |
| E10-6 | Topics & organizations admin (API + web) | web | M | P1 | FR-ADMIN-05 | E10-1 | M4 | S5 |
| E10-7 | Admin stats overview page | web | S | P2 | | E10-1 | M4 | S6 |

### E11 · Community submissions & moderation (API + WEB) · M4

| ID | Title | Area | Size | P | Req | Deps | M | Sprint |
|----|-------|------|------|---|-----|------|---|--------|
| E11-1 | SSRF-safe fetcher (public IPs only, size/time limits) | api | S | P0 | NFR-SEC-03 | E2-1 | M4 | S5 |
| E11-2 | Submission prefill endpoint (fetch + AI extraction) | api | M | P1 | FR-COMM-01 | E11-1, E8-4 | M4 | S5 |
| E11-3 | Submissions API (create with duplicate check, my submissions, edit) | api | M | P0 | FR-COMM-01 | E4-1 | M4 | S5 |
| E11-4 | Moderation API: queue, approve/reject/request-changes, item edit with overrides | api | M | P0 | FR-COMM-02 | E11-3, E4-4 | M4 | S5 |
| E11-5 | Reports API + moderation resolve/dismiss | api | S | P0 | FR-COMM-03 | E4-4 | M4 | S6 |
| E11-6 | Audit log service + admin viewer | api | S | P0 | FR-COMM-05 | E2-2 | M4 | S5 |
| E11-7 | Web: Submit flow (URL → AI pre-fill → form → review) | web | L | P0 | FR-COMM-01 | E11-2, E11-3 | M4 | S6 |
| E11-8 | Web: moderation queue with preview pane + keyboard shortcuts; reports page | web | L | P0 | FR-COMM-02/03 | E11-4, E10-1 | M4 | S6 |
| E11-9 | Trusted submitter auto-approve for events | api | S | P2 | FR-COMM-04 | E11-4 | M4 | S6 |

### E12 · Learning paths (API + WEB + content) · M4

| ID | Title | Area | Size | P | Req | Deps | M | Sprint |
|----|-------|------|------|---|-----|------|---|--------|
| E12-1 | Learning paths API (list, detail with progress, complete/uncomplete step, my learning) | api | M | P1 | FR-LEARN-01/02 | E2-3, E4-1 | M4 | S5 |
| E12-2 | Path authoring API for moderators (create, order steps) | api | S | P1 | FR-LEARN-03 | E12-1 | M4 | S6 |
| E12-3 | Web: paths index, path page with stepper and progress | web | M | P1 | FR-LEARN-01/02 | E12-1 | M4 | S6 |
| E12-4 | Web: path editor in admin | web | M | P2 | FR-LEARN-03 | E12-2, E10-1 | M4 | S6 |
| E12-5 | Content: write 3 launch paths (Intro to AI Safety, Interpretability 101, AI Governance in Africa) | content | M | P1 | | E12-2 | M4 | S6 |

### E13 · Public API & feeds (API) · M4

| ID | Title | Area | Size | P | Req | Deps | M | Sprint |
|----|-------|------|------|---|-----|------|---|--------|
| E13-1 | API keys (create/list/revoke, hashed, scopes) + Bearer auth + per-key limits | api | M | P1 | FR-API-02 | E4-1, E4-10 | M4 | S5 |
| E13-2 | Atom/RSS feeds for lists and topics | api | S | P1 | FR-API-03 | E2-6 | M4 | S6 |
| E13-3 | Public API docs page (usage, auth, limits, examples) | docs | S | P2 | FR-API-01 | E13-1 | M4 | S6 |

### E14 · Quality, security & launch (ALL) · M5

| ID | Title | Area | Size | P | Req | Deps | M | Sprint |
|----|-------|------|------|---|-----|------|---|--------|
| E14-1 | Playwright e2e smoke suite for core flows (browse, search, sign-in, bookmark, submit, moderate) | web | L | P0 | NFR-QUAL-01 | E5-7, E11-7, E9-7 | M5 | S6 |
| E14-2 | Accessibility audit (axe in CI + manual keyboard/screen-reader pass) and fixes | web | M | P0 | NFR-A11Y-01 | E6-* | M5 | S6 |
| E14-3 | Performance budget: Lighthouse CI, bundle analysis, API p95 checks | web | M | P0 | NFR-PERF-01/02 | E6-* | M5 | S6 |
| E14-4 | Load test (k6): 50 rps read mix, Ask concurrency | infra | M | P1 | NFR-PERF-01 | E1-10, E5-3, E9-5 | M5 | S5 |
| E14-5 | Security review: OWASP ASVS L1 checklist, dependency scanning, secrets scan, CORS/CSRF verification | infra | M | P0 | NFR-SEC-01..03 | E4-* | M5 | S5 |
| E14-6 | Privacy policy, terms, AI-use disclosure page | docs | S | P0 | NFR-PRIV-01 | | M5 | S2 |
| E14-7 | Data migration: import v1 database items into v2 | worker | M | P1 | | E2-2, E3-5 | M5 | S5 |
| E14-8 | Launch checklist, runbook (on-call, incident, source failure, LLM outage) | docs | S | P0 | NFR-AVAIL-01 | E1-10, E14-5 | M5 | S5 |
| E14-9 | Beta launch & feedback channel (in-app feedback link, GitHub Discussions) | docs | S | P1 | | E14-1, E14-2, E14-3, E14-4, E14-5, E14-6, E14-8 | M5 | S7 |

## 5. Execution plan

This is the order of work: who does what, sprint by sprint. It was produced by scheduling every
issue against its dependencies (§4 "Deps") and each person's capacity, so every row only starts
after the work it depends on is finished. Re-plan at each sprint review if reality differs.

![Roadmap Gantt](diagrams/planning/roadmap-gantt.png)

### 5.1 Assumptions

- **Capacity:** 8 focused days per person per 2-week sprint. The rest is reviews, meetings and support.
- **Size → days:** S = 1, M = 2.5, L = 4.5. Total ≈ 288 person-days against ≈ 392 available (7 people × 7 sprints × 8).
- **Owners:** each issue goes to its workstream (§1). The API and AI people also build the web page for a
  feature they own when the web pair is busy (e.g. admin pages, Ask UI). Whoever takes it owns it end to end.
- **Start date:** Monday 30 Nov 2026. Sprints end on Fridays.
- **Order within a cell:** left to right. `A → B` means do A, then B.

### 5.2 Critical path

The longest chain of strictly sequential work (30 focused days). A slip on any of these delays launch:

**E1-1** → **E2-1** → **E2-2** → **E2-3** → **E2-9** → **E9-2** → **E9-5** → **E9-7** → **E14-1** → **E14-9**

i.e. repo layout → API skeleton → migration → content model → keyword search → hybrid search → Ask service → Ask UI → end-to-end tests → beta launch.

**Capacity bottleneck:** the two backend (API) developers. Auth (E4) and personalisation (E5) run back to back on
P3 from S2 to S5. Protect their time: no ad-hoc requests, and review their PRs first.

### 5.3 Sprint-by-sprint plan

| Sprint | P1 PLAT | P2 API | P3 API | P4 ING | P5 AI | P6 WEB | P7 WEB |
|--------|---------|--------|--------|--------|-------|--------|--------|
| **S1**<br>30 Nov – 11 Dec | E1-1 → E1-3 → E1-2 → E1-5 → E1-9 | E2-1 → E2-2 | E2-4 → E4-10 | E3-1 | E1-4 → E2-12 | E6-1 → E6-2 | E6-3 |
| **S2**<br>14 Dec – 25 Dec | E1-7 → E1-10 → E14-6 → E1-11 | E2-3 → E2-5 → E2-6 | E4-1 → E2-7 → E2-8 | E3-2 → E3-3 → E3-4 | E8-1 → E9-1 → E8-4 → E9-3 | E6-5 → E6-12 → E6-8 | E6-4 → E6-6 |
| **S3**<br>28 Dec – 08 Jan | E3-11 | E2-9 → E7-1 → E2-10 → E4-2 | E4-4 → E10-2 → E1-6 → E5-1 → E4-3 | E3-6 → E3-5 → E3-10 → E3-13 | E8-2 → E8-3 → E9-2 | E6-7 → E10-1 | E9-8 → E6-13 → E6-9 → E6-10 → E6-11 |
| **S4**<br>11 Jan – 22 Jan | E1-8 → E3-8 → E3-12 | E5-3 → E5-6 → E4-6 | E5-2 → E4-5 → E5-4 | E2-13 → E2-14 → E3-7 → E3-9 → E7-2 | E8-5 → E9-4 → E9-5 | E10-3 → E5-7 → E5-10 | E4-7 → E4-9 → E4-8 |
| **S5**<br>25 Jan – 05 Feb | E14-4 → E14-5 → E14-8 → E12-1 | E7-5 → E7-4 → E8-6 → E11-2 | E5-11 → E5-5 → E11-3 → E11-4 | E3-14 → E7-3 → E14-7 → E3-15 | E8-7 → E9-6 → E11-1 → E11-6 → E13-1 | E10-4 → E5-9 → E10-6 | E8-8 → E5-8 → E9-7 |
| **S6**<br>08 Feb – 19 Feb | E11-5 → E13-3 → E11-9 | E12-2 → E13-2 → E2-11 → E10-7 → E14-3 | E10-5 → E12-4 | E7-6 → E12-5 | E11-8 | E14-2 → E12-3 → E14-1 | E11-7 |
| **S7**<br>22 Feb – 05 Mar | E14-9 | *buffer* | *buffer* | *buffer* | *buffer* | *buffer* | *buffer* |

**Planned load (focused days of the 8 available):**

| Sprint | P1 PLAT | P2 API | P3 API | P4 ING | P5 AI | P6 WEB | P7 WEB |
|--------|---------|--------|--------|--------|-------|--------|--------|
| S1 | 9.5 | 7 | 5 | 2.5 | 2 | 7 | 2.5 |
| S2 | 5.5 | 9.5 | 9.5 | 7.5 | 8.5 | 8 | 5 |
| S3 | 2.5 | 8.5 | 8 | 8.5 | 7.5 | 7 | 9.5 |
| S4 | 8 | 7.5 | 6 | 8.5 | 6.5 | 9.5 | 7.5 |
| S5 | 8.5 | 7 | 8.5 | 7 | 9.5 | 6 | 8 |
| S6 | 3 | 6.5 | 5 | 5 | 4.5 | 9.5 | 4.5 |
| S7 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |

Use spare capacity (low numbers above) for code review, pairing on the critical path, and these
unscheduled-but-useful tasks:
- **S1:** P4 records connector fixtures from v1 sources. P5 benchmarks embedding models on 200 sample items.
  P7 builds `ItemCard` and the app shell against **mock data**, so it doesn't wait for the API client.
- **S3:** P1 has slack after the environments are up. Use it to pair on connectors (P4) and to draft the runbook.
- **S6:** P1, P4 and P5 have slack. They review and test the M4 features, fix bugs found in demos, and help P6/P7 with web tasks.
- **S7:** only the e2e suite and the beta launch are planned. The rest is buffer for slips, holiday losses and bug fixing.

### 5.4 Integration checkpoints (sprint demos)

Each sprint ends with a demo on staging (on `make dev` in S1–S2). A checkpoint passes only if every point works live.

| Sprint | Demo must show |
|--------|----------------|
| S1 (11 Dec) | `make dev` boots the full stack. CI green. Alembic migration applies. Next.js renders the design tokens and calls the API through the generated client. |
| S2 (25 Dec) | **Staging and production pipelines live.** Home page and `ItemCard` show items from `/items`. The worker runs the ingestion service on a test source. LLM client and embeddings work. Sign-in sessions are issued. |
| S3 (08 Jan) | Real arXiv, Greenhouse/Lever and Tavily items ingest on staging (deduplicated) and appear on list and detail pages with **AI summaries**. Keyword search and ⌘K work. RBAC protects admin routes. |
| S4 (22 Jan) | **M1 done.** All v1 sources ingest; admins manage sources in the console. Sign in with magic link or OAuth. Follow topics, bookmark items, For-you feed (API). Hybrid search live. |
| S5 (05 Feb) | **M2 + M3 done.** Onboarding → For-you feed. Digest and reminder emails arrive. iCal subscription works. 'Open to me' filters. LLM cost dashboard. Eval sets run in CI. Security review and load test done. |
| S6 (19 Feb) | **M4 done.** Submit → AI pre-fill → moderate → publish works end to end. Ask SafetyPulse answers with citations. Learning paths with progress. API keys and RSS feeds. |
| S7 (05 Mar) | **M5: launch.** E2E, accessibility and performance suites green. Launch checklist complete. **Public beta announced.** Remaining time is buffer. |

### 5.5 Working agreements that keep people unblocked

1. **API-first:** open a PR with the Pydantic schemas + route stubs (so OpenAPI updates) *before*
   implementing an endpoint. Web regenerates the client and builds against it right away.
2. **Mock data on the web:** until an endpoint exists, web uses MSW mocks generated from the OpenAPI examples.
3. **Recorded fixtures:** connectors and AI work against recorded responses (VCR), so they don't depend on live sites or keys.
4. **Feature flags:** merge unfinished features behind flags instead of keeping long branches.
5. **Dependency check at planning:** before a sprint starts, confirm every issue's "Deps" is merged; if not, swap in the next issue for that person.

### 5.6 Risks

| Risk | Impact | Mitigation |
|------|--------|------------|
| Holidays (24 Dec – 1 Jan) fall in S3–S4 | ~1 week of lost capacity | S7 buffer absorbs it; agree on availability in S1 |
| Backend pair is the bottleneck | M1–M2 slip | API-first contracts; P1/P5 take overflow API tasks; trim P2 items first |
| Source sites change or block scraping | Missing content | Prefer APIs/RSS; contract tests; failure alerts (E3-3) |
| LLM cost or quality issues | Budget or trust | Daily cap (E8-1), eval sets in CI (E8-7, E9-6), human override (E8-5) |
| Someone leaves or is unavailable | Workstream stalls | Every workstream has a reviewer who knows it; docs + DoD |

If the schedule slips by more than one sprint, cut in this order: P2 issues → E7-6, E10-7, E12-4 → Ask UI polish → move Ask (E9-5…E9-7) to post-launch.

## 6. Definition of done (every issue)

- Code, tests and docs (API changes update `rest-api.md` and OpenAPI; schema changes update `data-model/model.py`).
- CI green; at least one approving review from outside the author's workstream.
- Accessible (keyboard + labels) for UI work; no new console errors.
- Deployed to staging and checked by the author.
