# Data Model

PostgreSQL 16 with `pgvector`, `pg_trgm` and `citext`. 34 tables in 7 areas.

![ERD](erd.png)

(Large diagram. Open [erd.svg](erd.svg) for a zoomable version.)

## Files

| File | What | Edit? |
|------|------|-------|
| [model.py](model.py) | **Source of truth**: tables, columns, enums, descriptions | Yes, edit this |
| [erd.puml](erd.puml) / [erd.png](erd.png) / [erd.svg](erd.svg) | PlantUML ERD + renders | generated |
| [data-model.xmi](data-model.xmi) | UML 2.5.1 XMI (import into Papyrus, StarUML, Enterprise Architect, MagicDraw) | generated |
| [data-dictionary.md](data-dictionary.md) | Every table and column with constraints and notes | generated |

Regenerate after editing `model.py`:

```bash
python3 docs/data-model/model.py   # writes erd.puml, data-model.xmi, data-dictionary.md
make diagrams                      # renders erd.png / erd.svg (see ../diagrams/README.md)
```

The SQLAlchemy models and Alembic migrations in `server/` must match this model. When a PR
changes the schema, it updates `model.py` in the same PR.

## Areas

| Area | Tables | Notes |
|------|--------|-------|
| **Identity & Access** | users, oauth_accounts, sessions, magic_link_tokens, user_preferences, api_keys | Passwordless. Tokens/keys stored only as SHA-256 hashes. |
| **Catalog** | organizations, topics | Topics are a 2-level controlled taxonomy used by the AI tagger. |
| **Content** | items + papers, news_articles, policy_updates, events, opportunities, resources; item_topics, item_interactions | Class-table inheritance (see below). |
| **Ingestion** | sources, ingestion_runs, llm_calls | Sources are rows, not code. LLM calls metered for cost. |
| **Personalisation** | bookmarks, follows, collections, collection_items, reminders, notifications, digest_deliveries, qa_queries | |
| **Learning** | learning_paths, learning_path_steps, learning_progress | |
| **Community & Governance** | submissions, reports, audit_logs | |

## Key design decisions

1. **Class-table inheritance for content.** `items` holds everything common (title, URLs, summary,
   topics, search vector, embedding, status). Each subtype table (`papers`, `events`, …) shares the
   primary key `item_id` and adds its own columns. This gives one feed, one search index, and one set
   of bookmarks/collections/topics across types, while keeping type-specific columns typed and
   constrained. SQLAlchemy: joined-table inheritance with `polymorphic_on=item_type`.
2. **Dedupe keys.** `items.canonical_url` is unique; `(item_type, external_id)` is unique when not
   null; `papers.arxiv_id` and `papers.doi` are unique. Near-duplicate detection uses `pg_trgm` on title
   and the embedding.
3. **Status lifecycle.** `pending → published | rejected`, `published → archived`. Only `published`
   is visible publicly. Opportunities auto-archive after `deadline_at`; events after `ends_at` + 30 days.
4. **AI fields are separate columns** (`ai_summary`, `ai_why_it_matters`, `item_topics.assigned_by`),
   so the UI can label them and a human edit (`summary_overridden = true`, `assigned_by = human`) is never
   overwritten by re-enrichment.
5. **Search.** `items.search_vector` is maintained by a trigger (`setweight` title A, ai_summary B,
   description C) with a GIN index. `items.embedding vector(384)` has an HNSW index (`vector_cosine_ops`).
6. **Polymorphic follows.** `follows(target_type, target_id)` with a unique constraint on
   `(user_id, target_type, target_id)`. Referential integrity is enforced in the service layer and by a
   cleanup job (Postgres can't FK to two tables).
7. **IDs.** UUIDv7 (time-ordered) for entities; `bigserial` for high-volume logs
   (`item_interactions`, `llm_calls`, `audit_logs`).
8. **Timestamps** are `timestamptz` in UTC; display in the user's `timezone`.
9. **Retention.** `item_interactions` 90 days; `llm_calls` 1 year; `audit_logs` kept indefinitely;
   deleted users have PII scrubbed and content re-attributed to "deleted user".

## Important indexes (beyond PK/UQ/FK)

```sql
CREATE INDEX ON items (status, item_type, published_at DESC);
CREATE INDEX ON items USING GIN (search_vector);
CREATE INDEX ON items USING HNSW (embedding vector_cosine_ops);
CREATE INDEX ON items USING GIN (title gin_trgm_ops);
CREATE UNIQUE INDEX ON items (item_type, external_id) WHERE external_id IS NOT NULL;
CREATE UNIQUE INDEX ON items (item_type, slug);
CREATE INDEX ON opportunities USING GIN (eligible_regions);
CREATE INDEX ON opportunities (deadline_at) WHERE deadline_at IS NOT NULL;
CREATE INDEX ON events (submission_deadline);
CREATE UNIQUE INDEX ON follows (user_id, target_type, target_id);
CREATE UNIQUE INDEX ON collections (owner_id, slug);
CREATE INDEX ON reminders (remind_at) WHERE sent_at IS NULL;
```

## Mapping from v1

| v1 table | v2 |
|----------|----|
| `papers` | `items` + `papers` |
| `news` | `items` + `news_articles` |
| `policy_updates` | `items` + `policy_updates` |
| `conferences` | `items` + `events` (`event_type = conference/workshop`) |
| `jobs` (incl. fellowships) | `items` + `opportunities` (`opportunity_type`) |
| `organizations` | `organizations` (+ slug, geo, type enum) |
| `scrape_logs` | `ingestion_runs` (one per source instead of one JSON blob per run) |
| hard-coded feeds/boards in scrapers | `sources` rows (seeded from v1 lists) |
| keyword tags (JSON) | `topics` + `item_topics` |
