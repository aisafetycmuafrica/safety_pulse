# Coding Standards - SafetyPulse

This document is the single source of truth for code quality rules in this repo. Every
tool config, AI instruction, and PR checklist item traces back to a rule defined here.

| | |
|---|---|
| **Frontend** | Next.js 16 (App Router) + React 19 + TypeScript 5 + Tailwind CSS 4 + shadcn/ui, in `client/` |
| **Backend** | Python 3.13 + FastAPI + SQLAlchemy 2 (async) + Pydantic v2 + Celery, in `server/` |
| **Database** | PostgreSQL 16 with pgvector, migrations with Alembic; Redis for queues and cache |
| **Hosting** | Vercel (client) + a container host for the server, worker and databases (final pick in M0) |
| **Team** | 7 people, see the table below. Maintainer: @godsakani |

| Role | Workstream | Owns | GitHub handle |
|------|------------|------|---------------|
| P1 | PLAT | Repo layout, CI/CD, Docker, environments, observability | TBD |
| P2 | API | Data model, items/orgs/topics, moderation, admin APIs | TBD |
| P3 | API | Auth, personal features, notifications | TBD |
| P4 | ING | Connectors, ingestion, dedupe, content seeding | TBD |
| P5 | AI | Enrichment, embeddings, search, Ask, LLM metering | TBD |
| P6 | WEB | Design system, public pages, admin console | TBD |
| P7 | WEB | Signed-in app, personalisation UI | TBD |

Fill in the handles at kickoff. CODEOWNERS (E1-1) uses the same mapping: `client/` to P6/P7,
`server/` to P2/P3, `infra/` and `.github/` to P1.

---

## File Header

Every source file (`.py`, `.ts`, `.tsx`) begins with an author comment as the very
first line, above all imports:

```python
# Author: Full Name <email@example.edu>
```

```typescript
// Author: Full Name <email@example.edu>
```

When others edit the file, add a second line:

```python
# Author: Full Name <email@example.edu>
# Contributors: Name2 <name2@example.edu>, Name3 <name3@example.edu>
```

Exceptions: generated files (the OpenAPI client in `client/src/lib/api/generated/`, Alembic's
auto-generated parts, lock files) and config files (`*.json`, `*.yaml`, `*.toml`).
A file with `"use client"` puts that directive first and the author comment on the next line,
because Next.js requires the directive at the top.

---

## General Rules (Frontend and Backend)

- **Language versions:** Python 3.13, Node 22, TypeScript 5, ES2022 target
- **Max line length:** 88 characters (server, ruff) / 100 characters (client, Prettier)
- **No commented-out code** in the repo: delete it, git history keeps it
- **No debug statements:** no `print()` (Python) or `console.log()` (TypeScript) in
  production code; use the logger
- **No emojis** in source code, comments, commit messages, PR titles or descriptions,
  or committed documentation. Typographic symbols such as `→`, `·`, `✓` and the `✦`
  AI marker are allowed; pictographic emoji are not
- **No AI attribution trailers** (for example `Co-Authored-By:` lines for AI tools or
  "Generated with ..." footers) in commits, PRs or issues. The author is the person who
  reviewed and pushed the change
- **Docstrings required** on all public functions:
  - Python: `"""Does X given Y."""`
  - TypeScript: `/** Does X given Y. */`
- **Comments explain why**, not what the code already says
- **Indentation:** 4 spaces for Python, 2 spaces for TypeScript/JSON/YAML (enforced by
  `.editorconfig`)
- **Line endings:** LF on all platforms (enforced by `.editorconfig`)
- **Encoding:** UTF-8 with a trailing newline on every file

---

## Naming and File Structure

The overall layout is described in [architecture.md §7](architecture.md#7-repository-layout).

### Backend (`server/`)

The server is organised by feature module (see [architecture.md §3](architecture.md#3-backend-internal-structure)).
Each module is a folder with the same set of files, so the file name tells you the layer and the
folder tells you the resource.

| Item | Convention | Example |
|---|---|---|
| Python files | `snake_case` | `ingestion_service.py`, `cursor.py` |
| Directories | `snake_case` | `app/items/`, `app/sources/connectors/` |
| Feature module | `app/<module>/` | `app/items/`, `app/auth/`, `app/sources/` |
| Routes (HTTP only) | `app/<module>/router.py` | `app/items/router.py` |
| Request/response schemas | `app/<module>/schemas.py` | `app/items/schemas.py` |
| Business rules | `app/<module>/service.py` | `app/items/service.py` |
| Database queries | `app/<module>/repository.py` | `app/items/repository.py` |
| ORM models | `app/<module>/models.py` | `app/items/models.py` |
| Celery tasks | `app/<module>/tasks.py` | `app/sources/tasks.py` |
| Connectors | `app/sources/connectors/<name>_connector.py` | `arxiv_connector.py` |
| Migrations | `migrations/versions/<rev>_<slug>.py` | `0003_add_opportunities.py` |
| Classes | `PascalCase` | `class ItemCard`, `class ArxivConnector` |
| Functions / methods | `snake_case` | `def get_current_user()` |
| Variables | `snake_case` | `access_token` |
| Constants | `UPPER_SNAKE_CASE` | `MAX_PAGE_SIZE` |
| Environment variables | `UPPER_SNAKE_CASE` | `DATABASE_URL`, `ANTHROPIC_API_KEY` |
| Test files | `tests/<module>/test_<topic>.py` | `tests/items/test_list_items.py` |

### Frontend (`client/`)

The client follows Next.js App Router conventions.

| Item | Convention | Example |
|---|---|---|
| Route folders | `kebab-case` inside a route group | `src/app/(public)/opportunities/[slug]/` |
| Route group folders | `(name)` | `(public)`, `(app)`, `(admin)` |
| Special route files | Next.js names | `page.tsx`, `layout.tsx`, `loading.tsx`, `error.tsx` |
| Component files | `PascalCase.tsx` | `ItemCard.tsx`, `DeadlineBadge.tsx` |
| Component names | `PascalCase` | `function ItemCard()` |
| Design-system components | `src/components/ui/` | `src/components/ui/Button.tsx` |
| Feature components | `src/components/<feature>/` | `src/components/ask/AskPanel.tsx` |
| Hook files | `useX.ts` | `useBookmarks.ts` |
| Utility files | `camelCase.ts` | `formatDeadline.ts` |
| API client and query hooks | `src/lib/api/` | `src/lib/api/items.ts` |
| Type files | `camelCase.ts` | `src/types/item.ts` |
| Unit test files | `<Component>.test.tsx` next to the component | `ItemCard.test.tsx` |
| End-to-end tests | `tests/e2e/<flow>.spec.ts` | `tests/e2e/bookmark.spec.ts` |
| Other directories | `camelCase` | `src/lib/`, `src/hooks/` |
| Variables / functions | `camelCase` | `fetchItems` |
| Interfaces / types | `PascalCase` | `interface ItemCardProps` |

---

## Backend Standards (Python / FastAPI)

- **Layers:** `router.py` handles HTTP only (validation, auth dependencies, status codes);
  business rules live in `service.py`; SQL lives in `repository.py`; database shapes in
  `models.py`; request and response shapes in `schemas.py`
- **Async:** `async def` for route handlers, services and repositories; no blocking calls
  inside async code (use `httpx.AsyncClient`, `asyncpg`, `asyncio.to_thread` for CPU work)
- **Imports:** stdlib, then third-party, then local, one blank line between groups
  (enforced by ruff `I` rules)
- **Type annotations** on every function signature, parameters and return type;
  `mypy --strict` passes on `app/`
- **Schemas:** Pydantic models for every request and response; no raw `dict` in route
  handlers. The OpenAPI spec generated from them is the API contract ([rest-api.md](rest-api.md))
- **Exceptions:** no bare `except:`; catch specific types. Services raise domain errors
  (`NotFound`, `Conflict`, `Forbidden`); one exception handler maps them to RFC 9457
  `problem+json` responses
- **Dependencies:** inject the DB session, current user and role checks with `Depends()`
  (`require_role("moderator")`)
- **Pagination:** list endpoints use the shared cursor-pagination helpers; never return
  unbounded lists
- **Migrations:** every schema change ships with an Alembic migration and an update to
  `docs/data-model/model.py`; never edit a migration that has been merged to `main`;
  keep a single head
- **Concurrency:** check-then-write rules (uniqueness, dedupe, moderation state changes)
  run under a row lock or a database constraint, never a read alone
- **Time:** store and compare datetimes in UTC, timezone-aware (`timestamptz`,
  `datetime.now(UTC)`)
- **Configuration:** read settings only through the `pydantic-settings` `Settings` object;
  no `os.getenv` scattered through the code
- **Logging:** structured JSON logs with the request ID; never log secrets, tokens or
  personal data (emails, IPs) at info level
- **Background work:** Celery tasks are thin (they call a service), idempotent and safe to
  retry; no slow work inside a request handler
- **External calls:** LLM calls go only through `LLMClient` (metering, daily budget,
  refusal handling); content-source HTTP goes only through `HttpConnector` or
  `SafeFetcher` (rate limits, SSRF guard)

---

## Frontend Standards (Next.js / React / TypeScript)

- **Strict mode:** `strict: true` in `tsconfig.json`; no `@ts-ignore` without a comment
  on the same line saying why
- **No `any`:** use the generated API types or interfaces in `src/types/`
- **Styling with Tailwind and design tokens only:** no raw hex colours or pixel values
  that bypass the tokens in `src/styles/tokens.css`; no inline `style={{}}` except to set
  CSS custom properties from data; no global CSS outside `globals.css`. Build on the
  shadcn/ui primitives in `src/components/ui/` ([DESIGN.md §4](frontend-design/DESIGN.md#4-design-system))
- **One component per file**, and the file name matches the component name
- **Server Components by default;** add `"use client"` only when the component needs
  state, effects or browser APIs
- **Hook rules** enforced by the linter: no hooks inside conditions or loops
- **Data fetching:** through the generated API client and TanStack Query hooks in
  `src/lib/api/`; components never call `fetch` directly
- **Forms:** react-hook-form with a zod schema; server validation errors are shown next
  to the field they belong to
- **Text:** every user-facing string lives in `messages/en.json` (next-intl), so the app
  can be translated
- **Accessibility (WCAG 2.2 AA):** every input has a label; errors are linked with
  `aria-describedby`; interactive elements are reachable by keyboard with a visible focus
  ring; images have alt text; motion respects `prefers-reduced-motion`
- **AI-generated text** is always shown with the `AiLabel` component
- **User-facing text** is plain and specific ("Choose at least one topic to follow."), not
  technical ("topics must be a non-empty array")

---

## Secrets and Sensitive Information

- **Never commit `.env` files**; they are in `.gitignore`. Commit a `.env.example` with
  placeholder values instead
- **Never hardcode secrets** (passwords, API keys, tokens, OAuth client secrets) in source code
- **Never log secret values**, not even while debugging
- A secret that was committed is **compromised**: rotate it first, then remove it from
  history
- Secrets this project uses include `DATABASE_URL`, `REDIS_URL`, `JWT_SECRET`,
  `ANTHROPIC_API_KEY`, `TAVILY_API_KEY`, `GOOGLE_CLIENT_SECRET`, `GITHUB_CLIENT_SECRET`
  and the email provider key

Every variable, and how to rotate or add one: [configuration.md](configuration.md).

| Environment | How secrets are provided |
|---|---|
| Local dev | Copy `.env.example` to `.env` and fill in real values |
| CI | GitHub repository secrets, referenced as `${{ secrets.NAME }}` |
| Staging and production | Vercel environment variables (client) and the container host's environment variables (server, worker) |

---

## Git and Pull Request Standards

### Branch naming

| Prefix | Use for |
|---|---|
| `feature/` | New functionality |
| `fix/` | Bug fixes |
| `chore/` | Dependencies, config, tooling |
| `docs/` | Documentation only |

Include the issue ID from the roadmap. Example: `feature/E3-6-arxiv-connector`,
`fix/E5-2-duplicate-bookmark-409`

### Commit messages

- Imperative present tense, subject at most 72 characters, no emojis
- **Good:** `Add arXiv connector with category filter`
- **Bad:** `Added connector`, `fixes`, `wip`
- Optional body after a blank line, explaining *why*:

```
Lock the source row before starting a run

Two schedulers firing at once could start the same source twice and
insert duplicate items. The advisory lock serializes them.
```

### Pull requests

- Reference an issue: `Closes #n` in the description
- At least **1 approving review** before merge, from someone outside your workstream
  where possible; nobody merges their own work alone
- Branch **up to date with `main`** and **CI green** before merge
- Keep PRs focused: aim for under **400 changed lines**; split larger features
- Stacked PRs say so at the top ("Merge #n first")
- Request a new review when a PR changes meaningfully after an approval
- Resolve review conversations before merging
- Merge method: **squash merge**, the same for every PR. The PR title becomes the commit
  subject on `main`, so it follows the commit message rules

### PR description template

GitHub pre-fills every new PR from
[`.github/pull_request_template.md`](../.github/pull_request_template.md). Fill in every
section; delete a section only if it truly does not apply. Its sections:

- **What this PR does:** one or two sentences
- **Changes:** files added or changed, and why
- **Type of change:** feature, bug fix, documentation, refactor, CI / config
- **How to test:** steps a reviewer can follow
- **Checklist:** up to date with `main`, follows these standards, no debug code or
  commented-out blocks, docs updated, tests added or updated
- **Related issues:** `Closes #n`

### Branch protection on `main`

- Pull request with 1 approval required
- Required checks: server lint and tests, client lint and tests
- Branch must be up to date with `main`
- No force pushes, no deleting `main`

---

## Testing Standards

### General

- Test names say exactly what is tested:
  `test_list_opportunities_filters_africa_friendly`, not `test_list`
- Order: happy path first, then error cases, then auth and role guards
- Tests are independent: no test relies on state from another
- A bug fix comes with a test that fails without the fix

### Backend (pytest + httpx)

- One test folder per module (`tests/<module>/`); shared fixtures in `tests/conftest.py`
- Call routes with `httpx.AsyncClient` and `ASGITransport`; no live server
- Tests run against a real PostgreSQL test database (the CI service container), not SQLite,
  so pgvector, full-text search and constraints behave as in production
- Connectors are tested against recorded responses (VCR cassettes); no live network calls in CI
- LLM calls are replaced with a fake `LLMClient`; no real API calls in tests
- Minimum cases per endpoint:
  - valid request returns `200` or `201`
  - invalid input returns `422`
  - no token on a protected route returns `401`
  - wrong role returns `403`

### Frontend (Vitest + React Testing Library)

- Test files sit next to the component
- Use `render`, `screen` and `userEvent`; test what the user sees and does
- Mock the API with MSW handlers built from the OpenAPI examples; no real HTTP requests
- Minimum cases per component:
  - it renders
  - a user action triggers the right API call
  - an API error is shown to the user
- End-to-end: Playwright specs in `tests/e2e/` for the core flows, with axe accessibility
  checks on every page they visit

### Coverage

- **80% line coverage** is the CI gate, on both server and client
- Run locally:
  ```bash
  cd server && uv run pytest --cov=app --cov-report=term-missing
  cd client && npm run test -- --coverage
  ```

---

## Documentation

- `README.md`: how to install, configure, run and test the project
- [`docs/rest-api.md`](rest-api.md): every endpoint with its request, response and status codes
- [`docs/data-model/`](data-model/README.md): the tables and their constraints;
  `model.py` is the source, regenerate with `make docs-model`
- Design decisions are recorded with their reason as ADRs in
  [architecture.md §8](architecture.md#8-architecture-decision-records-summary); add a row for each new decision
- Diagrams are PlantUML with the rendered PNG committed ([diagrams/README.md](diagrams/README.md))
- Docs change in the same PR as the code they describe

---

## AI-Assisted Work

- Every AI-assisted change is reviewed and understood by its author before it is pushed
- AI usage is recorded in [docs/AI_USAGE_LOG.md](AI_USAGE_LOG.md)
- AI tools follow this document; when they disagree, this document wins
- AI tools do not add themselves as authors or co-authors (see General Rules)
- Never paste secrets, credentials or private data into an AI tool

---

## How These Rules Are Enforced

| Rule | Enforced by | Set up in |
|------|-------------|-----------|
| Indentation, line endings, encoding | `.editorconfig` | E1-1 |
| Python style, imports, line length, no `print` | ruff (`E`, `F`, `I`, `T20`, `B`, `UP`) | E1-3 |
| Python types | mypy `--strict` on `app/` | E1-3 |
| TypeScript strictness, hook rules, no `console` | `tsc --noEmit`, eslint (`next/core-web-vitals`, `no-console`, `@typescript-eslint/no-explicit-any`) | E1-3 |
| Client formatting, line length | Prettier (`printWidth: 100`) | E1-3 |
| Tests and 80% coverage | CI jobs for server and client | E1-3 |
| Secrets not committed | `.gitignore`, gitleaks in pre-commit and CI | E1-4, E14-5 |
| Commit and PR rules, PR template | pre-commit hooks, `.github/pull_request_template.md` (in place), review | E1-4 |
| Review and merge rules | Branch protection on `main` | E1-3 |
| Code ownership | `CODEOWNERS` | E1-1 |
