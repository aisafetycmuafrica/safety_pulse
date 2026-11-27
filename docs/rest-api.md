# REST API v1

Base URL: `https://api.safetypulse.org/api/v1` (local: `http://localhost:8000/api/v1`).
Interactive docs: `/api/v1/docs` (Swagger UI) · machine-readable: `/api/v1/openapi.json`.

The web app uses exactly this API. The TypeScript client in `apps/web` is generated from
`openapi.json`, so **the OpenAPI spec produced by FastAPI is the contract**. This document is the
human-readable design of that contract. Keep both in sync.

---

## 1. Conventions

### 1.1 Format
- JSON (`application/json; charset=utf-8`), `snake_case` fields.
- Timestamps are ISO-8601 UTC (`2026-11-27T09:00:00Z`). Dates are `YYYY-MM-DD`.
- IDs are UUID strings. Public pages use `slug`. Endpoints accept either an `{id}` or a `{slug}` where noted.
- Unknown query parameters are ignored. Unknown body fields are rejected (`422`).

### 1.2 Authentication

| Client | Mechanism |
|--------|-----------|
| Web app (browser) | `sp_access` (JWT, 15 min) + `sp_refresh` (30 days) **httpOnly Secure SameSite=Lax cookies**. Unsafe methods must send `X-CSRF-Token` equal to the `sp_csrf` cookie. |
| API consumers | `Authorization: Bearer sp_live_<prefix>_<secret>` (personal API key, read-only scopes). |
| Anonymous | Allowed on public `GET` endpoints, Ask (stricter limit) and feeds. |

Roles: `member` < `moderator` < `admin`. Each endpoint lists the minimum: 🌐 public, 👤 member, 🛡 moderator, 🔑 admin.

### 1.3 Pagination (cursor)

```
GET /items?limit=20&cursor=eyJwIjoiMjAyNi0xMS0yN1QwOTowMDowMFoiLCJpZCI6Ii4uLiJ9
```
```json
{
  "data": [ ... ],
  "page": { "next_cursor": "eyJ...", "has_more": true, "limit": 20 }
}
```
- `limit` defaults to 20, max 100. `cursor` is opaque. Pass `next_cursor` back to get the next page.
- Admin tables may use `?page=&page_size=` and return `total` (offset pagination is fine for small sets).

### 1.4 Filtering & sorting
- Repeated params mean OR within a field and AND across fields: `?topic=interpretability&topic=evals&region=africa`.
- Date ranges: `from`, `to` (inclusive, on the type's primary date: `published_at`, `deadline_at`, `starts_at`).
- `sort` values per endpoint (default first), e.g. `-published_at`, `deadline_at`, `-popularity`, `relevance` (search only).

### 1.5 Errors: RFC 9457 `application/problem+json`

```json
{
  "type": "https://safetypulse.org/problems/validation-error",
  "title": "Validation failed",
  "status": 422,
  "detail": "deadline_at must be in the future",
  "instance": "/api/v1/submissions",
  "request_id": "01JDZ…",
  "errors": [ { "field": "opportunity.deadline_at", "message": "must be in the future" } ]
}
```

| Status | `type` suffix | When |
|--------|---------------|------|
| 400 | `bad-request` | Malformed request |
| 401 | `unauthenticated` / `token-expired` | Missing or expired credentials (`token-expired` → call `/auth/refresh`) |
| 403 | `forbidden` / `csrf` | Role insufficient / CSRF failure |
| 404 | `not-found` | Not found **or** not visible to caller |
| 409 | `conflict` / `duplicate` | Uniqueness, duplicate submission (`existing` field included) |
| 422 | `validation-error` | Body/query validation |
| 429 | `rate-limited` | See `Retry-After` |
| 503 | `llm-unavailable` / `budget-exceeded` | AI features temporarily off |

### 1.6 Rate limits
Headers on every response: `RateLimit-Limit`, `RateLimit-Remaining`, `RateLimit-Reset`.

| Scope | Limit |
|-------|-------|
| Anonymous, per IP | 120 req/min |
| Signed-in user | 300 req/min |
| API key | 60 req/min (configurable per key) |
| `POST /auth/magic-link` | 5/hour/email, 10/min/IP |
| `POST /ask` | 5/day anonymous, 20/day member, 100/day moderator |
| `POST /submissions` | 10/day/user |

### 1.7 Caching
Public `GET`s send `Cache-Control: public, max-age=60, stale-while-revalidate=300` and an `ETag`.
Personalised responses send `Cache-Control: private, no-store`.

### 1.8 Versioning
Breaking changes go to `/api/v2`. Additive changes (new fields, endpoints, enum values) are
non-breaking. Clients must ignore unknown fields. Deprecations get a `Deprecation` header and 3 months' notice.

---

## 2. Resources (shapes)

### ItemCard (lists)
```json
{
  "id": "0193…",
  "item_type": "opportunity",
  "slug": "mats-winter-2027-cohort",
  "title": "MATS Winter 2027 Cohort",
  "url": "https://matsprogram.org/apply",
  "summary": "Ten-week mentored research program…",
  "summary_is_ai": true,
  "published_at": "2026-11-20T00:00:00Z",
  "organization": { "id": "…", "slug": "mats", "name": "MATS", "logo_url": "…" },
  "topics": [ { "slug": "alignment", "name": "Alignment" } ],
  "regions": ["global"],
  "key_date": { "kind": "deadline", "at": "2027-01-10T23:59:00Z" },
  "badges": ["remote", "africa_eligible", "stipend"],
  "viewer": { "bookmarked": false }
}
```
`viewer` is present only for signed-in callers. `key_date.kind` is one of `deadline`, `starts`, `published`.

### ItemDetail
`ItemCard` plus `description`, `why_it_matters`, `ai_enriched_at`, `source {id,name}`, `related: ItemCard[]` (≤ 6), and the subtype object:

| item_type | subtype field | Fields |
|-----------|--------------|--------|
| `paper` | `paper` | `arxiv_id, doi, authors[{name, affiliation}], venue, pdf_url, citation_count` |
| `news` | `news` | `author, publisher, news_category` |
| `policy` | `policy` | `jurisdiction, region, instrument_type, policy_status, effective_date` |
| `event` | `event` | `event_type, starts_at, ends_at, submission_deadline, timezone, venue_name, city, country_code, is_virtual, registration_url` |
| `opportunity` | `opportunity` | `opportunity_type, location, remote_policy, eligible_regions[], visa_sponsorship, compensation_text, career_stages[], deadline_at, is_rolling, last_verified_at` |
| `resource` | `resource` | `resource_format, level, est_minutes, is_free` |

### Others
- **Organization**: `id, slug, name, org_type, description, focus, website, country_code, city, latitude, longitude, logo_url, is_verified, counts {items, open_opportunities}, viewer {following}`
- **Topic**: `id, slug, name, description, parent {slug,name}|null, children[], counts {items}, viewer {following}`
- **User (me)**: `id, email, display_name, avatar_url, role, country_code, career_stage, bio, timezone, created_at, preferences {…}`
- **Collection**: `id, slug, title, description, visibility, owner {display_name}, item_count, items?: [{item: ItemCard, position, note}]`
- **LearningPath**: `id, slug, title, summary, level, topic, est_hours, steps[{id, position, title, description, item?: ItemCard, external_url, est_minutes, completed?}], progress? {completed, total}`

---

## 3. Endpoints

### 3.1 Auth

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| POST | `/auth/magic-link` | 🌐 | Body `{email, redirect_to?}` → **202** always (no account enumeration). |
| POST | `/auth/magic-link/verify` | 🌐 | Body `{token}` → 200 `{user, is_new}` + session cookies. |
| GET | `/auth/oauth/{provider}/authorize` | 🌐 | `provider` = `google`\|`github` → 302 to IdP (state + PKCE). |
| GET | `/auth/oauth/{provider}/callback` | 🌐 | IdP redirect → 302 to web app with cookies set. |
| POST | `/auth/refresh` | cookie | Rotates refresh token → 204 + new cookies. Reuse revokes all sessions. |
| POST | `/auth/logout` | 👤 | Revokes current session → 204. |
| GET | `/auth/sessions` | 👤 | List active sessions (device, last used). |
| DELETE | `/auth/sessions/{id}` | 👤 | Revoke a session. |

### 3.2 Me (profile, preferences, data)

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| GET | `/me` | 👤 | Current user + preferences. |
| PATCH | `/me` | 👤 | Update `display_name, bio, country_code, career_stage, timezone, avatar_url`. |
| PATCH | `/me/preferences` | 👤 | `digest_frequency, digest_weekday, email_reminders, email_notifications, regions[], low_bandwidth`. |
| POST | `/me/onboarding` | 👤 | One call to save onboarding: `{topics[], organizations[], country_code, career_stage, digest_frequency}`. |
| POST | `/me/export` | 👤 | Starts data export → 202. Emails a download link. |
| DELETE | `/me` | 👤 | Delete account (body `{confirm: "DELETE"}`) → 204. |
| POST | `/me/calendar-token` | 👤 | (Re)generate personal iCal URL → `{url}`. |

### 3.3 Items (all content types)

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| GET | `/items` | 🌐 | Mixed feed. Query: `type[]`, `topic[]`, `organization[]`, `region[]`, `from`, `to`, `sort` (`-published_at`\|`-popularity`), `limit`, `cursor`. |
| GET | `/items/{id}` | 🌐 | ItemDetail by id. |
| GET | `/items/by-slug/{item_type}/{slug}` | 🌐 | ItemDetail by slug (used by web pages). |
| GET | `/items/{id}/related` | 🌐 | Vector neighbours, `limit` ≤ 20. |
| POST | `/items/{id}/interactions` | 🌐 | `{interaction: "click_out"\|"share"}` → 204 (anonymous allowed, de-duplicated). |
| POST | `/items/{id}/reports` | 👤 | `{reason, details?}` → 201. |
| GET | `/trending` | 🌐 | Top items this week by popularity; `type[]`, `limit`. |

Type-specific list endpoints (same response shape as `/items`, plus extra filters):

| Path | Extra filters | Sorts |
|------|---------------|-------|
| GET `/papers` | `venue`, `min_citations`, `author` | `-published_at`, `-citations` |
| GET `/news` | `category[]`, `publisher` | `-published_at` |
| GET `/policy` | `region[]`, `jurisdiction`, `instrument_type[]`, `policy_status[]` | `-published_at`, `-effective_date` |
| GET `/events` | `event_type[]`, `is_virtual`, `country`, `upcoming=true` (default), `deadline_from/to` | `starts_at`, `submission_deadline` |
| GET `/opportunities` | `opportunity_type[]`, `remote_policy[]`, `eligible_region[]`, `open_to_me=true` (👤, uses profile), `africa_friendly=true`, `career_stage[]`, `include_rolling=true`, `include_expired=false` | `deadline_at`, `-published_at` |
| GET `/resources` | `resource_format[]`, `level[]`, `is_free` | `-popularity`, `-published_at` |

`africa_friendly=true` ≡ `remote_policy ∈ {remote}` with `eligible_regions` empty or containing `africa`, **or** location/country in Africa.

### 3.4 Organizations & topics

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| GET | `/organizations` | 🌐 | `org_type[]`, `country`, `q`, `has_open_opportunities`, `limit`, `cursor`. |
| GET | `/organizations/{id_or_slug}` | 🌐 | Organization detail. |
| GET | `/organizations/{id_or_slug}/items` | 🌐 | That org's items; same filters as `/items`. |
| GET | `/organizations/map` | 🌐 | `[{slug, name, org_type, latitude, longitude}]` for the map. |
| GET | `/topics` | 🌐 | Full taxonomy tree. |
| GET | `/topics/{slug}` | 🌐 | Topic detail + top orgs + learning paths. |
| GET | `/topics/{slug}/items` | 🌐 | Items in topic (includes child topics). |

### 3.5 Search & Ask

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| GET | `/search` | 🌐 | `q` (required, 2–200 chars), `type[]`, `topic[]`, `from`, `to`, `mode` = `hybrid` (default)\|`keyword`\|`semantic`, `limit`, `cursor`. Returns `{data: [ItemCard & {score, highlights}], facets: {type: {paper: 12, …}, topic: {…}}}`. |
| GET | `/search/suggest` | 🌐 | `q` → top 8 `{kind: item\|org\|topic, title, url}` for the ⌘K palette. |
| POST | `/ask` | 🌐 | Body `{question, filters?: {type[], topic[], from}}`. Responds `text/event-stream` (see below). |
| POST | `/ask/{qa_id}/rating` | 🌐 | `{rating: 1\|-1, comment?}` → 204. |
| GET | `/me/ask-history` | 👤 | Past questions. |

**Ask SSE events**
```
event: sources      data: {"items":[{"n":1,"id":"…","title":"…","url":"…"}, …]}
event: token        data: {"text":"Recent work on sparse autoencoders "}
event: citation     data: {"n":1,"item_id":"…","cited_text":"…"}
event: token        data: {"text":"suggests …"}
event: done         data: {"qa_id":"…","stop_reason":"end_turn"}
event: error        data: {"type":"llm-unavailable","detail":"…"}
```

### 3.6 Personal: bookmarks, follows, collections, reminders, notifications

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| GET | `/me/bookmarks` | 👤 | `type[]`, `cursor` → `[{item: ItemCard, note, created_at}]`. |
| PUT | `/me/bookmarks/{item_id}` | 👤 | Create or update `{note?}` → 200 (idempotent). For events/opportunities, default reminders are auto-created if `email_reminders` is on. |
| DELETE | `/me/bookmarks/{item_id}` | 👤 | 204. |
| GET | `/me/follows` | 👤 | `{topics: Topic[], organizations: Organization[]}`. |
| PUT | `/me/follows/{target_type}/{target_id}` | 👤 | Follow → 204 (idempotent). |
| DELETE | `/me/follows/{target_type}/{target_id}` | 👤 | Unfollow → 204. |
| GET | `/me/feed` | 👤 | "For you" feed: followed topics/orgs first, then trending. Same params as `/items`. |
| GET | `/me/reminders` | 👤 | Upcoming reminders. |
| POST | `/me/reminders` | 👤 | `{item_id, remind_at, channel}` → 201. |
| DELETE | `/me/reminders/{id}` | 👤 | 204. |
| GET | `/me/notifications` | 👤 | `unread_only`, `cursor`. Header `X-Unread-Count`. |
| POST | `/me/notifications/read` | 👤 | `{ids[]}` or `{all: true}` → 204. |
| GET | `/me/collections` | 👤 | My collections. |
| POST | `/me/collections` | 👤 | `{title, description?, visibility}` → 201. |
| PATCH | `/me/collections/{id}` | 👤 | Update meta. |
| DELETE | `/me/collections/{id}` | 👤 | 204. |
| PUT | `/me/collections/{id}/items/{item_id}` | 👤 | Add/update `{position?, note?}`. |
| DELETE | `/me/collections/{id}/items/{item_id}` | 👤 | Remove. |
| GET | `/collections/{owner_slug}/{slug}` | 🌐 | View a public/unlisted collection. |

### 3.7 Learning paths

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| GET | `/learning-paths` | 🌐 | `level[]`, `topic` → list with `progress` if signed in. |
| GET | `/learning-paths/{slug}` | 🌐 | Path with steps (+ `completed` per step if signed in). |
| PUT | `/learning-paths/{slug}/steps/{step_id}/complete` | 👤 | Mark complete → 204. |
| DELETE | `/learning-paths/{slug}/steps/{step_id}/complete` | 👤 | Unmark → 204. |
| GET | `/me/learning` | 👤 | Paths in progress. |

### 3.8 Submissions (community)

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| POST | `/submissions/prefill` | 👤 | `{url, item_type}` → AI-suggested draft fields (SSRF-guarded fetch). `503` if AI unavailable (form still works manually). |
| POST | `/submissions` | 👤 | `{item_type, title, url, description, topics[], organization_id?, event?|opportunity?|resource?}` → 201 `{submission}`; `409 duplicate` with `existing` ItemCard. |
| GET | `/me/submissions` | 👤 | My submissions and their statuses. |
| PATCH | `/me/submissions/{id}` | 👤 | Edit while `pending` or `changes_requested` (re-enters queue). |

### 3.9 Moderation 🛡

| Method | Path | Description |
|--------|------|-------------|
| GET | `/moderation/submissions` | `status[]` (default pending), `item_type[]`, offset pagination. |
| POST | `/moderation/submissions/{id}/approve` | Optional body with field edits → publishes item, notifies submitter. |
| POST | `/moderation/submissions/{id}/reject` | `{note}` (required). |
| POST | `/moderation/submissions/{id}/request-changes` | `{note}`. |
| GET | `/moderation/reports` | `status[]` (default open), `reason[]`. |
| POST | `/moderation/reports/{id}/resolve` | `{action: "none"\|"edited"\|"archived", note?}`. |
| POST | `/moderation/reports/{id}/dismiss` | `{note?}`. |
| PATCH | `/moderation/items/{id}` | Edit any item field incl. `ai_summary` (sets `summary_overridden`), `topics[]` (sets `assigned_by=human`), `status`. |
| GET | `/moderation/review/topics` | Items whose AI topic confidence < threshold. |
| POST | `/moderation/learning-paths` · PATCH/DELETE `/moderation/learning-paths/{id}` · PUT `/moderation/learning-paths/{id}/steps` | Author and order learning paths. |

### 3.10 Admin 🔑

| Method | Path | Description |
|--------|------|-------------|
| GET | `/admin/sources` | List with health: `last_success_at, consecutive_failures, items_7d`. |
| POST | `/admin/sources` | `{name, connector_type, item_type, config, schedule_cron, enabled, organization_id?, default_region_codes[]}`. `config` is validated against the connector's schema. |
| GET / PATCH / DELETE | `/admin/sources/{id}` | Read / update / delete (soft-disable if it has items). |
| POST | `/admin/sources/{id}/test` | Dry run: fetch + normalize first 10 items, **no writes** → preview. |
| POST | `/admin/sources/{id}/run` | Enqueue a run → **202** `{run_id}`. Never blocks. |
| GET | `/admin/connectors` | Connector types with their JSON config schemas (drives the source form). |
| GET | `/admin/ingestion-runs` | `source_id`, `status[]`, pagination. |
| GET | `/admin/ingestion-runs/{id}` | Run detail incl. errors. |
| GET | `/admin/users` | `q`, `role[]`, pagination. |
| PATCH | `/admin/users/{id}` | `{role}` or `{disabled: true}`. Audited. |
| POST / PATCH / DELETE | `/admin/topics[/{id}]` | Manage taxonomy (delete requires `reassign_to`). |
| POST / PATCH / DELETE | `/admin/organizations[/{id}]` | Manage organizations. |
| POST | `/admin/items/{id}/re-enrich` | Re-run AI enrichment (respects human overrides). |
| GET | `/admin/llm-usage` | `from`, `to`, `group_by=day\|purpose\|model` → tokens & cost. |
| GET | `/admin/stats` | Items by type/day, users, digests sent, Ask volume & rating. |
| GET | `/admin/audit-logs` | `actor_id`, `entity_type`, `action`, pagination. |

### 3.11 API keys

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| GET | `/me/api-keys` | 👤 | List (prefix, name, scopes, last_used_at). |
| POST | `/me/api-keys` | 👤 | `{name}` → 201 `{key}` (**only time the full key is shown**). |
| DELETE | `/me/api-keys/{id}` | 👤 | Revoke. |

### 3.12 Feeds (non-JSON)

| Path | Description |
|------|-------------|
| GET `/feeds/{type}.xml` | Atom feed for `items`, `papers`, `news`, `policy`, `events`, `opportunities`. Accepts the list filters (e.g. `?topic=governance&region=africa`). |
| GET `/feeds/topics/{slug}.xml` | Topic feed. |
| GET `/calendar/events.ics` | Public iCal of events + deadlines (filters as `/events`). |
| GET `/calendar/me/{calendar_token}.ics` | Personal iCal: bookmarked events/opportunity deadlines + followed-topic deadlines. |

### 3.13 Platform

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Liveness `{status: "ok"}`. |
| GET | `/ready` | Readiness: DB + Redis reachable. |
| GET | `/stats` | Public counters: items by type, organizations, this week's new items. |
| GET | `/metrics` | Prometheus (internal network only). |

---

## 4. Examples

**List Africa-friendly fellowships closing soonest**
```http
GET /api/v1/opportunities?opportunity_type=fellowship&africa_friendly=true&sort=deadline_at&limit=10
```

**Bookmark with note**
```http
PUT /api/v1/me/bookmarks/0193a6c2-…
Cookie: sp_access=…; sp_csrf=abc
X-CSRF-Token: abc
Content-Type: application/json

{"note": "Ask Prof. K for a reference letter"}
```

**Search**
```http
GET /api/v1/search?q=sparse+autoencoders&type=paper&from=2026-06-01
```

**Admin: add an RSS source**
```http
POST /api/v1/admin/sources
{
  "name": "Deep Learning Indaba Blog",
  "connector_type": "rss",
  "item_type": "news",
  "config": {"feed_url": "https://deeplearningindaba.com/blog/feed/"},
  "schedule_cron": "0 */6 * * *",
  "enabled": true,
  "default_region_codes": ["africa"]
}
```

## 5. Changes from v1

| v1 | v2 |
|----|----|
| `/api/papers`, `/api/news`, … (offset, `total` computed after tag filter) | `/api/v1/papers`, … cursor-paginated, filters in SQL |
| `/api/fellowships` (subset of jobs) | `/api/v1/opportunities?opportunity_type=fellowship` |
| `/api/conferences` | `/api/v1/events` |
| `POST /api/scrape` (unauthenticated, blocking) | `POST /api/v1/admin/sources/{id}/run` (🔑, 202 + background) |
| `/api/scrape/status` | `/api/v1/admin/ingestion-runs` |
| CORS `*` with credentials | Explicit origin allow-list |
| No auth | Cookies + CSRF for web, API keys for integrations |
