# Roadmap & Work Breakdown

This is the plan that our GitHub issues are generated from. Each row in §4 becomes one issue. Each
epic becomes a tracking issue and a label, and each milestone becomes a GitHub milestone.

## 1. Team & workstreams (7 people)

| WS | Workstream | People | Owns |
|----|------------|--------|------|
| **PLAT** | Platform & DevOps | 1 | Monorepo, CI/CD, Docker, environments, observability, security baseline |
| **API** | Backend core | 2 | Data model & migrations, auth, items/orgs/topics APIs, personal features, moderation, admin APIs |
| **ING** | Ingestion & content | 1 | Connector framework, all connectors, dedupe, source seeding, taxonomy & learning-path content |
| **AI** | AI, search & Ask | 1 | Enrichment, embeddings, hybrid search, Ask, LLM metering, eval set |
| **WEB** | Frontend | 2 | Design system, public pages, signed-in app, admin console, a11y/perf |

Everyone reviews PRs outside their workstream. Rotate the "release captain" role each sprint.

## 2. Milestones (12 weeks, 2-week sprints)

| Milestone | Weeks | Goal / exit criteria |
|-----------|-------|----------------------|
| **M0 · Foundations** | 1–2 | `make dev` runs the full stack. CI is green. Schema v1 is migrated. Design tokens and app shell exist. The API client is generated from OpenAPI. |
| **M1 · Discovery (v1 parity+)** | 3–5 | All v1 sources ingest through the worker. Public pages for every type, filters, detail pages, keyword search, org/topic pages. Admin can manage sources. **Deployed to staging.** |
| **M2 · Accounts & personalisation** | 5–7 | Sign-in, onboarding, follows, bookmarks, For-you feed, reminders, weekly digest, iCal, notifications. |
| **M3 · Intelligence** | 6–9 | AI summaries and topics on all new items, embeddings, hybrid search, related items, Ask with citations, LLM cost dashboard, eval set in CI. |
| **M4 · Community & learning** | 8–10 | Submissions with AI pre-fill, moderation queue, reports, learning paths, collections, API keys, RSS/Atom feeds. |
| **M5 · Launch** | 11–12 | Performance & a11y budgets met, security review done, load test passed, content seeded (≥ 40 sources, 3 learning paths), public beta. |

```
Week:        1  2  3  4  5  6  7  8  9  10 11 12
M0 Found.   ██████
M1 Discov.        █████████
M2 Personal.            █████████
M3 Intell.                 ████████████
M4 Commun.                          █████████
M5 Launch                                 ██████
```

## 3. Labels

- **Type:** `type:feature`, `type:task`, `type:bug`, `type:docs`, `type:spike`, `epic`
- **Area:** `area:api`, `area:web`, `area:worker`, `area:ai`, `area:infra`, `area:docs`, `area:content`
- **Priority:** `P0` (blocks milestone), `P1`, `P2`
- **Size:** `size:S` (≤ 1 day), `size:M` (2–3 days), `size:L` (4–5 days; split if bigger)
- `good first issue` for well-scoped starter tasks

## 4. Epics and issues

ID format: `<EPIC>-<n>`. "Req" points to [requirements.md](requirements.md). "Deps" lists issues that must be done first.

### E1 · Platform foundations (PLAT) · M0

| ID | Title | Area | Size | P | Req | Deps |
|----|-------|------|------|---|-----|------|
| E1-1 | Scaffold monorepo (`apps/api`, `apps/web`, `infra/`, Makefile, editorconfig, CODEOWNERS) | infra | S | P0 | NFR-MAINT-01 | |
| E1-2 | Docker Compose dev stack: api, worker, beat, postgres+pgvector, redis, mailpit, web | infra | M | P0 | | E1-1 |
| E1-3 | GitHub Actions CI: ruff, mypy, pytest (Postgres service), eslint, tsc, vitest, build | infra | M | P0 | NFR-QUAL-01 | E1-1 |
| E1-4 | Pre-commit hooks + contribution guide (branching, PR template, commit style, review rules) | docs | S | P1 | | E1-1 |
| E1-5 | Config & secrets management (pydantic-settings, `.env.example`, staging/prod secrets) | infra | S | P0 | NFR-SEC-02 | E1-1 |
| E1-6 | Structured JSON logging with request IDs (API + worker) | api | S | P1 | NFR-OBS-01 | E2-1 |
| E1-7 | Sentry for web, API and worker | infra | S | P1 | NFR-OBS-01 | E1-2 |
| E1-8 | Prometheus metrics endpoint + Grafana dashboards (API latency, queue depth, ingestion) | infra | M | P2 | NFR-OBS-01 | E1-6 |
| E1-9 | Staging environment + auto-deploy from `main` (Vercel + container host) | infra | M | P0 | | E1-3 |
| E1-10 | Production environment, release-tag deploys, Alembic migration step, DB backups/PITR | infra | M | P0 | NFR-AVAIL-01 | E1-9 |
| E1-11 | CI check: PlantUML renders and generated data-model files are up to date | infra | S | P2 | | E1-3 |

### E2 · Data model & API core (API) · M0–M1

| ID | Title | Area | Size | P | Req | Deps |
|----|-------|------|------|---|-----|------|
| E2-1 | FastAPI app skeleton: module layout, settings, async SQLAlchemy session, health/ready | api | M | P0 | FR-API-01 | E1-1 |
| E2-2 | Alembic + initial migration from `docs/data-model` (extensions, enums, all tables, indexes) | api | L | P0 | | E2-1 |
| E2-3 | Content ORM: joined-table inheritance `Item` + 6 subtypes, `item_topics` | api | M | P0 | | E2-2 |
| E2-4 | Problem+json error handling, cursor pagination helpers, common filter parsing | api | M | P0 | | E2-1 |
| E2-5 | `GET /items`, `/items/{id}`, `/items/by-slug/...` with filters (type, topic, org, region, dates, sort) | api | M | P0 | FR-FEED-01..04 | E2-3, E2-4 |
| E2-6 | Type endpoints: `/papers`, `/news`, `/policy`, `/events`, `/opportunities`, `/resources` with type filters | api | L | P0 | FR-FEED-02, FR-OPP-01..03 | E2-5 |
| E2-7 | Organizations API (list, detail, items, map) | api | M | P0 | FR-FEED-05 | E2-3 |
| E2-8 | Topics API (tree, detail, items incl. children) + taxonomy seed (≈ 25 topics) | api | M | P0 | FR-FEED-06 | E2-3 |
| E2-9 | Keyword search `/search` (tsvector trigger, GIN, facets, highlights) + `/search/suggest` | api | M | P0 | FR-SRCH-01 | E2-3 |
| E2-10 | Public `/stats` and `/trending` (popularity score job) | api | S | P1 | FR-FEED-07 | E2-5 |
| E2-11 | Item interactions endpoint + 90-day retention job | api | S | P2 | FR-FEED-07 | E2-5 |
| E2-12 | Export OpenAPI in CI; publish `openapi.json` artifact for web client generation | api | S | P0 | FR-API-01 | E2-1, E1-3 |
| E2-13 | Seed script: organizations (v1 list + African orgs), topics, demo items for dev | content | S | P1 | | E2-8 |
| E2-14 | Auto-archive expired opportunities/events (periodic task) | worker | S | P1 | FR-OPP-05 | E3-1 |

### E3 · Ingestion framework & connectors (ING) · M1

| ID | Title | Area | Size | P | Req | Deps |
|----|-------|------|------|---|-----|------|
| E3-1 | Celery worker + beat setup, queues (`ingest`, `enrich`, `notify`), DB-driven schedules | worker | M | P0 | FR-ADMIN-02 | E1-2, E2-1 |
| E3-2 | Connector framework: `SourceConnector`, registry, `HttpConnector` (rate-limit, retries, UA), config schemas | worker | M | P0 | NFR-MAINT-01 | E3-1 |
| E3-3 | `IngestionService`: run lifecycle, advisory lock, `ingestion_runs`, failure streaks + admin alert | worker | M | P0 | FR-ADMIN-02/03 | E3-2 |
| E3-4 | Normalizer: canonical URLs, HTML sanitisation, date parsing; relevance pre-filter | worker | M | P0 | NFR-SEC-03 | E3-2 |
| E3-5 | Deduplicator: external id → canonical URL → trigram/embedding similarity | worker | M | P0 | FR-ADMIN-04 | E3-4 |
| E3-6 | Connector: arXiv (port v1 + categories/keywords config) | worker | S | P0 | | E3-3 |
| E3-7 | Connector: Semantic Scholar (search + citation refresh job) | worker | S | P1 | | E3-3 |
| E3-8 | Connector: RSS/Atom (generic) + seed v1's 11 feeds | worker | S | P0 | | E3-3 |
| E3-9 | Connector: Alignment Forum GraphQL | worker | S | P1 | | E3-3 |
| E3-10 | Connectors: Greenhouse and Lever job boards (+ safety-role filter) | worker | M | P0 | | E3-3 |
| E3-11 | Connector: Tavily search (news, policy, events queries) | worker | M | P1 | | E3-3 |
| E3-12 | Connector: configurable HTML (CSS selectors, pagination, robots.txt) | worker | L | P1 | | E3-3 |
| E3-13 | Connector contract tests with recorded fixtures (VCR) for every connector | worker | M | P0 | NFR-QUAL-01 | E3-6..12 |
| E3-14 | Seed ≥ 40 sources incl. Africa-focused (AU, Smart Africa, Deep Learning Indaba, DSA, university groups) | content | M | P1 | | E3-8, E3-12 |
| E3-15 | Opportunity link checker (weekly re-validation, `last_verified_at`) | worker | S | P2 | FR-OPP-05 | E3-10 |

### E4 · Authentication & accounts (API + WEB) · M2

| ID | Title | Area | Size | P | Req | Deps |
|----|-------|------|------|---|-----|------|
| E4-1 | Session model: access JWT + rotating refresh cookies, CSRF double-submit, reuse detection | api | L | P0 | NFR-SEC-01 | E2-2 |
| E4-2 | Magic-link sign-in (request, verify, rate limits, email template) | api | M | P0 | FR-USER-01 | E4-1, E7-1 |
| E4-3 | Google + GitHub OAuth (Authlib, PKCE, account linking by verified email) | api | M | P0 | FR-USER-01 | E4-1 |
| E4-4 | RBAC dependencies (`require_role`) + tests for every protected route | api | S | P0 | NFR-SEC-02 | E4-1 |
| E4-5 | `/me` profile + preferences + onboarding endpoint | api | M | P0 | FR-USER-02, FR-USER-06 | E4-1 |
| E4-6 | Data export + account deletion (PII scrub) | api | M | P1 | NFR-PRIV-01 | E4-5 |
| E4-7 | Web: sign-in page, verify page, OAuth buttons, session handling & silent refresh | web | M | P0 | FR-USER-01 | E4-2, E4-3, E6-3 |
| E4-8 | Web: 3-step onboarding (topics, country/stage, digest) | web | M | P0 | FR-USER-02 | E4-5, E4-7 |
| E4-9 | Web: settings pages (profile, notifications, sessions, data & deletion) | web | M | P1 | FR-USER-06 | E4-7 |
| E4-10 | Rate limiting middleware (Redis sliding window) + `RateLimit-*` headers | api | M | P0 | NFR-SEC-03 | E2-1 |

### E5 · Personalisation (API + WEB) · M2

| ID | Title | Area | Size | P | Req | Deps |
|----|-------|------|------|---|-----|------|
| E5-1 | Follows API (topics, orgs) + `viewer.following` on responses | api | S | P0 | FR-USER-03 | E4-1 |
| E5-2 | Bookmarks API with notes + `viewer.bookmarked` | api | S | P0 | FR-USER-04 | E4-1 |
| E5-3 | "For you" feed ranking (`/me/feed`) | api | M | P0 | FR-USER-03 | E5-1 |
| E5-4 | Reminders API + auto-reminders on bookmarking events/opportunities | api | M | P0 | FR-NOTIF-02 | E5-2 |
| E5-5 | In-app notifications API + unread count | api | S | P1 | FR-USER-07 | E4-1 |
| E5-6 | Collections API (CRUD, ordering, public view) | api | M | P1 | FR-USER-05 | E5-2 |
| E5-7 | Web: Follow/Bookmark buttons (optimistic), Saved page (bookmarks, reminders) | web | M | P0 | FR-USER-03/04 | E5-1, E5-2 |
| E5-8 | Web: For-you tab on home, empty state prompting follows | web | S | P0 | FR-USER-03 | E5-3 |
| E5-9 | Web: notifications bell + page | web | S | P1 | FR-USER-07 | E5-5 |
| E5-10 | Web: collections (create, add from card, reorder, share page) | web | M | P1 | FR-USER-05 | E5-6 |
| E5-11 | "Open to me" / "Africa-friendly" opportunity filters (API + UI) | api | M | P0 | FR-OPP-03 | E2-6, E4-5 |

### E6 · Web foundation & public pages (WEB) · M0–M1

| ID | Title | Area | Size | P | Req | Deps |
|----|-------|------|------|---|-----|------|
| E6-1 | Next.js app scaffold: App Router, TS strict, Tailwind, shadcn/ui, next-intl, lint/test setup | web | M | P0 | | E1-1 |
| E6-2 | Design tokens (light/dark) + core UI components from DESIGN.md §4 | web | L | P0 | NFR-A11Y-01 | E6-1 |
| E6-3 | Generated API client (openapi-typescript + openapi-fetch) + TanStack Query setup | web | M | P0 | FR-API-01 | E2-12, E6-1 |
| E6-4 | App shell: top nav, mobile bottom bar, footer, skip link, theme toggle | web | M | P0 | | E6-2 |
| E6-5 | `ItemCard` (compact/rich/row), `DeadlineBadge`, `AiLabel`, Empty/Error/Skeleton states | web | M | P0 | FR-AI-05 | E6-2 |
| E6-6 | Home page (signed-out): hero search, Latest feed, closing-soon rail, start-here paths | web | M | P0 | FR-FEED-01 | E6-5, E2-5 |
| E6-7 | List pages for all 6 types with URL-synced FilterBar + infinite scroll | web | L | P0 | FR-FEED-02/04 | E6-5, E2-6 |
| E6-8 | Item detail pages per type (actions, related, report, JSON-LD, OG images) | web | L | P0 | FR-FEED-03 | E6-5, E2-5 |
| E6-9 | Organization list/detail (+ map view P2) and Topic pages | web | M | P0 | FR-FEED-05/06 | E2-7, E2-8 |
| E6-10 | Search results page + ⌘K command palette | web | M | P0 | FR-SRCH-01 | E2-9 |
| E6-11 | Events calendar view (month/agenda) + add-to-calendar | web | M | P1 | FR-OPP-04 | E2-6 |
| E6-12 | Low-bandwidth mode (no images/prefetch) | web | S | P2 | NFR-PERF-02 | E6-4 |
| E6-13 | SEO: sitemap, robots, canonical URLs, metadata | web | S | P1 | | E6-8 |

### E7 · Notifications: email, digests, calendar (API + worker) · M2

| ID | Title | Area | Size | P | Req | Deps |
|----|-------|------|------|---|-----|------|
| E7-1 | Mailer adapter (provider decision + mailpit in dev) + base email templates (MJML/React Email) | api | M | P0 | | E1-2 |
| E7-2 | Weekly/daily digest builder + hourly timezone-aware dispatch + `digest_deliveries` | worker | L | P0 | FR-NOTIF-01 | E5-3, E7-1 |
| E7-3 | Reminder dispatcher (every 15 min) | worker | S | P0 | FR-NOTIF-02 | E5-4, E7-1 |
| E7-4 | One-click unsubscribe (List-Unsubscribe) + per-type email prefs | api | S | P0 | FR-NOTIF-03 | E7-1 |
| E7-5 | iCal feeds: public events + personal token URL | api | M | P0 | FR-OPP-04 | E5-2 |
| E7-6 | Community webhooks digest (Discord/Slack/Telegram) | worker | M | P2 | FR-NOTIF-04 | E7-2 |

### E8 · AI enrichment (AI) · M3

| ID | Title | Area | Size | P | Req | Deps |
|----|-------|------|------|---|-----|------|
| E8-1 | `LLMClient` wrapper (Anthropic SDK): structured outputs, refusal/max_tokens handling, metering to `llm_calls`, daily budget | ai | M | P0 | NFR-COST-01 | E2-2 |
| E8-2 | Enrichment prompt + schema (summary, why-it-matters, topics, relevance) with cached taxonomy system prompt | ai | M | P0 | FR-AI-01/02 | E8-1, E2-8 |
| E8-3 | Batch enrichment via Message Batches API (every 15 min) + sync path for submissions | ai | M | P0 | FR-AI-01 | E8-2, E3-1 |
| E8-4 | Field extraction for opportunities/events (deadline, remote, eligibility, location) | ai | M | P1 | FR-AI-03 | E8-1 |
| E8-5 | Human override rules (never overwrite `summary_overridden` / human topics) + re-enrich endpoint | ai | S | P0 | FR-AI-05 | E8-3 |
| E8-6 | Low-confidence topic review queue | api | S | P1 | FR-AI-02 | E8-3 |
| E8-7 | Enrichment eval set (≈ 100 labelled items) + offline scorer run in CI on prompt/model change | ai | M | P1 | NFR-AI-01 | E8-2 |
| E8-8 | Admin LLM usage dashboard API + web page | web | M | P1 | NFR-COST-01 | E8-1, E10-1 |

### E9 · Semantic search & Ask (AI + WEB) · M3

| ID | Title | Area | Size | P | Req | Deps |
|----|-------|------|------|---|-----|------|
| E9-1 | `EmbeddingProvider` (local bge-small default) + embedding task + backfill command | ai | M | P0 | FR-AI-04 | E3-1 |
| E9-2 | HNSW index + vector search; hybrid RRF fusion in `/search` (`mode` param) | ai | M | P0 | FR-SRCH-02 | E9-1, E2-9 |
| E9-3 | Related items endpoint (vector neighbours, same-type boost) | ai | S | P1 | FR-SRCH-04 | E9-1 |
| E9-4 | Near-duplicate detection using embeddings in Deduplicator | ai | S | P1 | FR-ADMIN-04 | E9-1, E3-5 |
| E9-5 | Ask service: retrieval → document blocks with citations → streamed SSE answer → `qa_queries` | ai | L | P1 | FR-SRCH-03 | E9-2, E8-1 |
| E9-6 | Ask rating endpoint + Ask eval set (≈ 50 questions, citation-precision metric) | ai | M | P1 | FR-SRCH-05, NFR-AI-01 | E9-5 |
| E9-7 | Web: Ask page + AskPanel (streaming, citation chips, sources, rating, limits/error states) | web | L | P1 | FR-SRCH-03 | E9-5 |
| E9-8 | Web: related items on detail pages | web | S | P1 | FR-SRCH-04 | E9-3 |

### E10 · Admin console (API + WEB) · M1–M4

| ID | Title | Area | Size | P | Req | Deps |
|----|-------|------|------|---|-----|------|
| E10-1 | Web: admin layout, role-gated routes, DataTable component | web | M | P0 | | E4-4, E6-2 |
| E10-2 | Sources API: CRUD, connector schemas, dry-run test, enqueue run (202) | api | M | P0 | FR-ADMIN-01/06 | E3-3, E4-4 |
| E10-3 | Web: sources health table + schema-driven source editor + test preview | web | L | P0 | FR-ADMIN-01/03 | E10-1, E10-2 |
| E10-4 | Ingestion runs API + web run log | web | M | P1 | FR-ADMIN-06 | E10-2 |
| E10-5 | Users & roles admin (API + web), audited | api | M | P1 | FR-ADMIN-05 | E4-4, E11-6 |
| E10-6 | Topics & organizations admin (API + web) | web | M | P1 | FR-ADMIN-05 | E10-1 |
| E10-7 | Admin stats overview page | web | S | P2 | | E10-1 |

### E11 · Community submissions & moderation (API + WEB) · M4

| ID | Title | Area | Size | P | Req | Deps |
|----|-------|------|------|---|-----|------|
| E11-1 | SSRF-safe fetcher (public IPs only, size/time limits) | api | S | P0 | NFR-SEC-03 | E2-1 |
| E11-2 | Submission prefill endpoint (fetch + AI extraction) | api | M | P1 | FR-COMM-01 | E11-1, E8-4 |
| E11-3 | Submissions API (create with duplicate check, my submissions, edit) | api | M | P0 | FR-COMM-01 | E4-1 |
| E11-4 | Moderation API: queue, approve/reject/request-changes, item edit with overrides | api | M | P0 | FR-COMM-02 | E11-3, E4-4 |
| E11-5 | Reports API + moderation resolve/dismiss | api | S | P0 | FR-COMM-03 | E4-4 |
| E11-6 | Audit log service + admin viewer | api | S | P0 | FR-COMM-05 | E2-2 |
| E11-7 | Web: Submit flow (URL → AI pre-fill → form → review) | web | L | P0 | FR-COMM-01 | E11-2, E11-3 |
| E11-8 | Web: moderation queue with preview pane + keyboard shortcuts; reports page | web | L | P0 | FR-COMM-02/03 | E11-4, E10-1 |
| E11-9 | Trusted submitter auto-approve for events | api | S | P2 | FR-COMM-04 | E11-4 |

### E12 · Learning paths (API + WEB + content) · M4

| ID | Title | Area | Size | P | Req | Deps |
|----|-------|------|------|---|-----|------|
| E12-1 | Learning paths API (list, detail with progress, complete/uncomplete step, my learning) | api | M | P1 | FR-LEARN-01/02 | E2-3, E4-1 |
| E12-2 | Path authoring API for moderators (create, order steps) | api | S | P1 | FR-LEARN-03 | E12-1 |
| E12-3 | Web: paths index, path page with stepper and progress | web | M | P1 | FR-LEARN-01/02 | E12-1 |
| E12-4 | Web: path editor in admin | web | M | P2 | FR-LEARN-03 | E12-2, E10-1 |
| E12-5 | Content: write 3 launch paths (Intro to AI Safety, Interpretability 101, AI Governance in Africa) | content | M | P1 | | E12-2 |

### E13 · Public API & feeds (API) · M4

| ID | Title | Area | Size | P | Req | Deps |
|----|-------|------|------|---|-----|------|
| E13-1 | API keys (create/list/revoke, hashed, scopes) + Bearer auth + per-key limits | api | M | P1 | FR-API-02 | E4-1, E4-10 |
| E13-2 | Atom/RSS feeds for lists and topics | api | S | P1 | FR-API-03 | E2-6 |
| E13-3 | Public API docs page (usage, auth, limits, examples) | docs | S | P2 | FR-API-01 | E13-1 |

### E14 · Quality, security & launch (ALL) · M5

| ID | Title | Area | Size | P | Req | Deps |
|----|-------|------|------|---|-----|------|
| E14-1 | Playwright e2e smoke suite for core flows (browse, search, sign-in, bookmark, submit, moderate) | web | L | P0 | NFR-QUAL-01 | M2, M4 |
| E14-2 | Accessibility audit (axe in CI + manual keyboard/screen-reader pass) and fixes | web | M | P0 | NFR-A11Y-01 | E6-* |
| E14-3 | Performance budget: Lighthouse CI, bundle analysis, API p95 checks | web | M | P0 | NFR-PERF-01/02 | E6-* |
| E14-4 | Load test (k6): 50 rps read mix, Ask concurrency | infra | M | P1 | NFR-PERF-01 | E1-10 |
| E14-5 | Security review: OWASP ASVS L1 checklist, dependency scanning, secrets scan, CORS/CSRF verification | infra | M | P0 | NFR-SEC-01..03 | E4-* |
| E14-6 | Privacy policy, terms, AI-use disclosure page | docs | S | P0 | NFR-PRIV-01 | |
| E14-7 | Data migration: import v1 database items into v2 | worker | M | P1 | | E2-2, E3-5 |
| E14-8 | Launch checklist, runbook (on-call, incident, source failure, LLM outage) | docs | S | P0 | NFR-AVAIL-01 | |
| E14-9 | Beta launch & feedback channel (in-app feedback link, GitHub Discussions) | docs | S | P1 | | |

## 5. Suggested initial assignment

| Person | Workstream | Sprint 1 starting issues |
|--------|-----------|--------------------------|
| 1 | PLAT | E1-1, E1-2, E1-3, E1-5 |
| 2 | API | E2-1, E2-2, E2-4 |
| 3 | API | E2-3, E4-1 (design), E4-10 |
| 4 | ING | E3-1, E3-2 (after E2-1) |
| 5 | AI | E8-1, E9-1 spike (embedding model benchmark), E2-8 taxonomy content |
| 6 | WEB | E6-1, E6-2 |
| 7 | WEB | E6-4, E6-5 (against mock data until E6-3) |

## 6. Definition of done (every issue)

- Code, tests and docs (API changes update `rest-api.md` and OpenAPI; schema changes update `data-model/model.py`).
- CI green; at least one approving review from outside the author's workstream.
- Accessible (keyboard + labels) for UI work; no new console errors.
- Deployed to staging and checked by the author.
