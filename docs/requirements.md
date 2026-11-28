# Requirements

## 1. Vision

SafetyPulse helps people **keep up with** and **get into** AI safety. It aggregates research,
news, policy, events and opportunities from across the field, makes them understandable
(summaries, topics, plain language), and brings the relevant ones to each user (follows, digests,
reminders). It gives special attention to people outside the traditional hubs, starting with
Africa (ASICA / CMU-Africa community), by surfacing remote-friendly and region-eligible
opportunities and local events.

### Goals

1. **Coverage:** the important items in AI safety each week are on SafetyPulse within 24 h.
2. **Understanding:** every item has a short, accurate summary and topic tags.
3. **Relevance:** a signed-in user's feed and digest show what they follow first.
4. **Access:** a newcomer can find a learning path and an opportunity they are eligible for in under 5 minutes.
5. **Trust:** sources are always linked; AI-generated text is labelled; Q&A answers cite items.

### Non-goals (v2)

- Hosting full paper text or acting as a preprint server.
- Social network features (DMs, follower graphs between users, comments threads).
- Native mobile apps (the web app must be mobile-first and installable as a PWA instead).
- Paid tiers.

## 2. Personas

| Persona | Who | Main jobs |
|---------|-----|-----------|
| **Newcomer (Amina)** | Undergrad/early-career in Kigali or Lagos, curious about AI safety | Understand the field, find a learning path, find fellowships she is eligible for, not miss deadlines |
| **Researcher (Daniel)** | PhD student / researcher working on interpretability | Track new papers in his subfields, conference deadlines, ask "what's been published on X" |
| **Policy follower (Wanjiru)** | Policy analyst, NGO or government | Follow regulation by region (AU, EU, US, UK, global), get a weekly briefing |
| **Organizer / Moderator (Kofi)** | Runs a reading group or ASICA chapter | Post local events and opportunities, curate collections for the group, moderate submissions |
| **Admin (Platform team)** | Core maintainers | Manage sources, watch ingestion health, manage users/roles, topics, learning paths |
| **API consumer** | Another community site or bot | Pull filtered feeds via the public API |

## 3. Scope overview (modules)

```
Discover ── Feed, Papers, News, Policy, Events, Opportunities, Organizations, Topics, Search, Ask
Personal ── Account, Follows, Bookmarks, Collections, Digest, Reminders, Calendar, Notifications
Learn ───── Learning paths, progress
Community ─ Submissions, Reports, Moderation
Operate ─── Sources & ingestion, Enrichment (AI), Admin console, Public API, Observability
```

## 4. Functional requirements

Priority: **M** = must (launch), **S** = should, **C** = could (post-launch).

### 4.1 Discovery & content (FEED)

| ID | Requirement | P |
|----|-------------|---|
| FR-FEED-01 | Show a home feed mixing all item types, newest/most relevant first, with infinite scroll (cursor pagination). | M |
| FR-FEED-02 | Dedicated pages per type: Papers, News, Policy, Events, Opportunities, with type-specific filters. | M |
| FR-FEED-03 | Every item has a detail page with a stable, shareable URL (`/papers/{slug}` etc.), source link, summary, topics, related items. | M |
| FR-FEED-04 | Filter by topic, organization, date range, region; sort by newest / trending / deadline. | M |
| FR-FEED-05 | Organization directory with profile pages listing their recent items and open opportunities. | M |
| FR-FEED-06 | Topic pages (e.g. Interpretability) showing items, organizations, learning paths for the topic. | M |
| FR-FEED-07 | "Trending this week" based on bookmarks, clicks and citation velocity. | S |
| FR-FEED-08 | Organization map view. | C |

### 4.2 Events & opportunities (OPP)

| ID | Requirement | P |
|----|-------------|---|
| FR-OPP-01 | Events (conferences, workshops, meetups, webinars, courses) with start/end, submission deadline, location, virtual flag. | M |
| FR-OPP-02 | Opportunities (job, fellowship, internship, grant, program) with deadline or rolling, remote policy, eligible regions, visa sponsorship, compensation. | M |
| FR-OPP-03 | "Open to me" filter: remote or eligible for the user's region; "Africa-friendly" quick filter. | M |
| FR-OPP-04 | Calendar view of deadlines and events; add-to-calendar per item; iCal feed (public filtered + personal token URL). | M |
| FR-OPP-05 | Expired opportunities auto-archive after their deadline; rolling ones are re-validated weekly (link check). | M |

### 4.3 Search & Ask (SRCH)

| ID | Requirement | P |
|----|-------------|---|
| FR-SRCH-01 | Global search box (Cmd/Ctrl-K) across all items, orgs, topics, with type facets. | M |
| FR-SRCH-02 | Hybrid ranking: Postgres full-text + vector similarity, fused (RRF). | M |
| FR-SRCH-03 | "Ask SafetyPulse": natural-language question answered from indexed items only, with inline citations linking to items. Refuses/hedges when the corpus lacks support. | S |
| FR-SRCH-04 | Related items on every detail page (vector neighbours). | S |
| FR-SRCH-05 | Users rate answers (helpful / not helpful) for evaluation. | S |

### 4.4 AI enrichment (AI)

| ID | Requirement | P |
|----|-------------|---|
| FR-AI-01 | Generate a 2–3 sentence summary and a one-line "why it matters" for each new item. | M |
| FR-AI-02 | Assign topics from the controlled taxonomy with confidence; low-confidence goes to human review. | M |
| FR-AI-03 | Extract structured fields for opportunities/events from unstructured pages (deadline, location, eligibility, remote). | S |
| FR-AI-04 | Generate embeddings for every item for search, related items and dedupe. | M |
| FR-AI-05 | All AI-generated text is labelled in the UI and can be corrected by moderators (human override wins). | M |

### 4.5 Accounts & personalisation (USER)

| ID | Requirement | P |
|----|-------------|---|
| FR-USER-01 | Sign up / sign in with email magic link, Google or GitHub OAuth. | M |
| FR-USER-02 | Onboarding: choose topics, region/country, career stage, digest preference. | M |
| FR-USER-03 | Follow topics and organizations; personalised "For you" feed. | M |
| FR-USER-04 | Bookmark any item; add private notes. | M |
| FR-USER-05 | Collections (reading lists): create, order, share publicly via link. | S |
| FR-USER-06 | Profile & settings: edit profile, preferences, export data, delete account. | M |
| FR-USER-07 | In-app notifications (new items in followed topics, submission reviewed, deadline soon). | S |

### 4.6 Digests & reminders (NOTIF)

| ID | Requirement | P |
|----|-------------|---|
| FR-NOTIF-01 | Weekly (or daily) email digest built from follows, with top items per topic and upcoming deadlines. | M |
| FR-NOTIF-02 | Deadline reminders for bookmarked opportunities/events (7 days and 1 day before). | M |
| FR-NOTIF-03 | One-click unsubscribe; per-type email preferences. | M |
| FR-NOTIF-04 | Community digest to Discord/Slack/Telegram webhooks (per channel config). | C |

### 4.7 Learning paths (LEARN)

| ID | Requirement | P |
|----|-------------|---|
| FR-LEARN-01 | Curated learning paths (e.g. "Intro to AI Safety", "Interpretability 101", "AI Governance in Africa") composed of ordered steps that link to items or external resources. | S |
| FR-LEARN-02 | Users mark steps complete; progress shown on path and profile. | S |
| FR-LEARN-03 | Moderators/admins author and publish paths. | S |

### 4.8 Community & moderation (COMM)

| ID | Requirement | P |
|----|-------------|---|
| FR-COMM-01 | Signed-in users submit an event, opportunity, resource or organization via a form (URL-first, AI pre-fill). | M |
| FR-COMM-02 | Submissions enter a moderation queue; moderators approve, edit, or reject with reason; submitter is notified. | M |
| FR-COMM-03 | Users report an item (broken link, wrong info, spam, not AI-safety). | M |
| FR-COMM-04 | Trusted submitters (N approved submissions) skip the queue for events. | C |
| FR-COMM-05 | Audit log of all moderation and admin actions. | M |

### 4.9 Administration & ingestion (ADMIN)

| ID | Requirement | P |
|----|-------------|---|
| FR-ADMIN-01 | Sources are data, not code: admins create/enable/disable sources and set schedules in the console. Each source uses a connector type (rss, arxiv, semantic_scholar, greenhouse, lever, html, tavily, manual). | M |
| FR-ADMIN-02 | Ingestion runs per source in background workers with retries, timeouts and rate limits; never blocks API requests. | M |
| FR-ADMIN-03 | Source health dashboard: last success, items found/new, failure streaks; alert after N consecutive failures. | M |
| FR-ADMIN-04 | Deduplication by canonical URL, external IDs (arXiv, DOI) and near-duplicate title/embedding. | M |
| FR-ADMIN-05 | Manage users and roles (member, moderator, admin), topics taxonomy, learning paths. | M |
| FR-ADMIN-06 | Manually trigger a source run; view run logs. | M |

### 4.10 Public API (API)

| ID | Requirement | P |
|----|-------------|---|
| FR-API-01 | Versioned REST API (`/api/v1`) documented with OpenAPI; the web app uses the same API. | M |
| FR-API-02 | Personal API keys for read access with rate limits. | S |
| FR-API-03 | RSS/Atom feeds for any filtered list (e.g. `/feeds/opportunities.xml?region=africa`). | S |

## 5. Non-functional requirements

| ID | Category | Requirement |
|----|----------|-------------|
| NFR-PERF-01 | Performance | p95 API latency < 300 ms for list/detail endpoints at 50 rps; search < 600 ms; Ask first token < 3 s. |
| NFR-PERF-02 | Performance | Web: LCP < 2.5 s on a mid-range Android over 3G-fast; JS < 200 KB gz on first load. Low-bandwidth mode (no images). |
| NFR-AVAIL-01 | Availability | 99.5 % monthly for the web + read API. Ingestion may lag up to 24 h without user impact. |
| NFR-SEC-01 | Security | OWASP ASVS L1. httpOnly, Secure, SameSite=Lax cookies; CSRF protection on state-changing routes; strict CORS allow-list. |
| NFR-SEC-02 | Security | RBAC enforced server-side on every write and admin route. API keys stored hashed. Secrets only in env/secret manager. |
| NFR-SEC-03 | Security | Rate limiting on auth, submissions, Ask and public API. Scraped HTML is sanitised before render. |
| NFR-PRIV-01 | Privacy | Collect minimum PII (email, name, optional country). Data export & account deletion. No third-party ad trackers; privacy-friendly analytics. |
| NFR-A11Y-01 | Accessibility | WCAG 2.2 AA: keyboard navigable, contrast, focus states, alt text, reduced motion. |
| NFR-I18N-01 | i18n | UI strings externalised (English first; French next). Dates in user timezone. |
| NFR-OBS-01 | Observability | Structured JSON logs with request IDs, Sentry errors (web + API + worker), Prometheus metrics, ingestion & LLM cost dashboards. |
| NFR-QUAL-01 | Quality | ≥ 80 % line coverage on server and client (CI gate); connector contract tests with recorded fixtures; Playwright smoke tests for core flows; CI must pass to merge. |
| NFR-COST-01 | Cost | Runs on ≤ US$100/month at launch scale (≈ 5k users, 50k items) including LLM spend; LLM usage metered and capped per day. |
| NFR-AI-01 | Responsible AI | AI output labelled; Ask answers only from retrieved items with citations; prompts and outputs logged for evaluation; an offline eval set gates prompt/model changes. |
| NFR-MAINT-01 | Maintainability | Adding a new source of an existing connector type needs no code. Adding a connector type is one class + tests. |

## 6. Assumptions & open questions

- Team of **7** for **14 weeks** (7 two-week sprints) to public beta, 30 Nov 2026 – 5 Mar 2027 (see [roadmap.md](roadmap.md)).
- LLM provider: Anthropic Claude via the official `anthropic` Python SDK, behind a provider interface.
- Embeddings: open-source model run locally in the worker by default (no per-call cost), provider-swappable.
- Hosting: Vercel (web) + a container host (Railway/Fly/Render) for API, worker, Postgres, Redis — final pick in M0.
- **Open:** Which Africa-specific sources to add first (AU, Smart Africa, Deep Learning Indaba, Data Science Africa, local university groups)? Owner: Content workstream.
- **Open:** Email provider (Resend vs. SES vs. SMTP from a partner). Decide in M0.
