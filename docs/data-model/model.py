#!/usr/bin/env python3
"""
SafetyPulse v2 data model: single source of truth.

Running this script regenerates, from the MODEL definition below:
  - erd.puml            (PlantUML entity-relationship diagram)
  - data-model.xmi      (UML 2.5 XMI, importable into Papyrus / StarUML / Enterprise Architect)
  - data-dictionary.md  (table-by-table reference)

Usage:  python3 docs/data-model/model.py      (then `make diagrams` to render erd.png)

Column spec: (name, type, flags, description)
  flags: PK, FK:<table>, UQ, NN (not null), IDX, NULL (explicitly nullable)
"""
from __future__ import annotations

import html
from pathlib import Path

HERE = Path(__file__).parent

# ── Enumerations ────────────────────────────────────────────────────────────
ENUMS: dict[str, list[str]] = {
    "user_role": ["member", "moderator", "admin"],
    "career_stage": ["student", "early_career", "mid_career", "senior", "other"],
    "digest_frequency": ["off", "daily", "weekly"],
    "org_type": ["lab", "nonprofit", "academic", "government", "funder", "community", "company"],
    "connector_type": ["rss", "arxiv", "semantic_scholar", "greenhouse", "lever", "html", "tavily", "alignment_forum", "manual"],
    "run_status": ["running", "succeeded", "partial", "failed"],
    "item_type": ["paper", "news", "policy", "event", "opportunity", "resource"],
    "item_status": ["pending", "published", "rejected", "archived"],
    "news_category": ["research", "industry", "community", "opinion"],
    "policy_region": ["africa", "eu", "us", "uk", "asia", "latam", "global", "other"],
    "instrument_type": ["law", "bill", "regulation", "guidance", "strategy", "standard", "report"],
    "policy_status": ["proposed", "adopted", "in_force", "superseded"],
    "event_type": ["conference", "workshop", "meetup", "webinar", "course", "hackathon"],
    "opportunity_type": ["job", "fellowship", "internship", "grant", "program", "competition"],
    "remote_policy": ["onsite", "hybrid", "remote", "remote_regional"],
    "resource_format": ["article", "course", "book", "video", "podcast", "tool", "dataset"],
    "level": ["intro", "intermediate", "advanced"],
    "assigned_by": ["ai", "rule", "human"],
    "follow_target": ["topic", "organization"],
    "visibility": ["private", "unlisted", "public"],
    "path_status": ["draft", "published"],
    "submission_status": ["pending", "approved", "rejected", "changes_requested"],
    "report_reason": ["broken_link", "incorrect", "spam", "off_topic", "other"],
    "report_status": ["open", "resolved", "dismissed"],
    "channel": ["email", "in_app"],
    "interaction": ["view", "click_out", "bookmark", "share"],
    "llm_purpose": ["enrich", "extract", "ask", "submission_prefill"],
}

# ── Tables, grouped into packages ───────────────────────────────────────────
MODEL: dict[str, dict[str, dict]] = {
    "Identity & Access": {
        "users": {
            "desc": "A registered person. Soft-deleted via deleted_at (PII scrubbed).",
            "cols": [
                ("id", "uuid", "PK", "Primary key"),
                ("email", "citext", "UQ NN", "Login email, case-insensitive"),
                ("display_name", "varchar(120)", "NN", "Shown on profile and submissions"),
                ("avatar_url", "text", "NULL", "From OAuth or upload"),
                ("role", "user_role", "NN", "RBAC role; default member"),
                ("country_code", "char(2)", "NULL", "ISO 3166-1; drives 'open to me' filters"),
                ("career_stage", "career_stage", "NULL", "Onboarding answer"),
                ("bio", "text", "NULL", "Short profile text"),
                ("timezone", "varchar(64)", "NN", "IANA tz; default UTC"),
                ("email_verified_at", "timestamptz", "NULL", "Set on first magic-link/OAuth login"),
                ("created_at", "timestamptz", "NN", ""),
                ("updated_at", "timestamptz", "NN", ""),
                ("deleted_at", "timestamptz", "NULL", "Account deletion timestamp"),
            ],
        },
        "oauth_accounts": {
            "desc": "Linked Google/GitHub identities. Unique (provider, provider_account_id).",
            "cols": [
                ("id", "uuid", "PK", ""),
                ("user_id", "uuid", "FK:users NN IDX", ""),
                ("provider", "varchar(32)", "NN", "google | github"),
                ("provider_account_id", "varchar(255)", "NN", "Subject ID at the provider"),
                ("created_at", "timestamptz", "NN", ""),
            ],
        },
        "sessions": {
            "desc": "Refresh-token sessions (one per device). Rotated on every refresh.",
            "cols": [
                ("id", "uuid", "PK", ""),
                ("user_id", "uuid", "FK:users NN IDX", ""),
                ("refresh_token_hash", "char(64)", "UQ NN", "SHA-256 of refresh token"),
                ("user_agent", "text", "NULL", ""),
                ("ip_address", "inet", "NULL", ""),
                ("expires_at", "timestamptz", "NN", ""),
                ("revoked_at", "timestamptz", "NULL", ""),
                ("created_at", "timestamptz", "NN", ""),
            ],
        },
        "magic_link_tokens": {
            "desc": "One-time sign-in tokens, 15 min TTL.",
            "cols": [
                ("id", "uuid", "PK", ""),
                ("email", "citext", "NN IDX", ""),
                ("token_hash", "char(64)", "UQ NN", ""),
                ("expires_at", "timestamptz", "NN", ""),
                ("used_at", "timestamptz", "NULL", ""),
                ("created_at", "timestamptz", "NN", ""),
            ],
        },
        "user_preferences": {
            "desc": "1:1 with users. Notification and display preferences.",
            "cols": [
                ("user_id", "uuid", "PK FK:users", ""),
                ("digest_frequency", "digest_frequency", "NN", "Default weekly"),
                ("digest_weekday", "smallint", "NN", "0=Mon … 6=Sun; default 0"),
                ("email_reminders", "boolean", "NN", "Deadline reminder emails"),
                ("email_notifications", "boolean", "NN", "Submission reviewed, etc."),
                ("regions", "text[]", "NN", "Regions of interest for policy/opportunities"),
                ("low_bandwidth", "boolean", "NN", "Hide images, smaller pages"),
                ("calendar_token", "char(32)", "UQ NULL", "Secret for personal iCal URL"),
            ],
        },
        "api_keys": {
            "desc": "Personal read-only API keys. Only the hash is stored.",
            "cols": [
                ("id", "uuid", "PK", ""),
                ("user_id", "uuid", "FK:users NN IDX", ""),
                ("name", "varchar(80)", "NN", "Label"),
                ("prefix", "char(8)", "UQ NN", "Shown in UI to identify the key"),
                ("key_hash", "char(64)", "NN", "SHA-256 of full key"),
                ("scopes", "text[]", "NN", "e.g. {read:items}"),
                ("rate_limit_per_min", "integer", "NN", "Default 60"),
                ("last_used_at", "timestamptz", "NULL", ""),
                ("revoked_at", "timestamptz", "NULL", ""),
                ("created_at", "timestamptz", "NN", ""),
            ],
        },
    },
    "Catalog": {
        "organizations": {
            "desc": "Labs, nonprofits, universities, funders, communities in AI safety.",
            "cols": [
                ("id", "uuid", "PK", ""),
                ("name", "varchar(200)", "UQ NN", ""),
                ("slug", "varchar(200)", "UQ NN", "URL key"),
                ("org_type", "org_type", "NN", ""),
                ("description", "text", "NULL", ""),
                ("focus", "varchar(300)", "NULL", "Short focus line"),
                ("website", "text", "NULL", ""),
                ("country_code", "char(2)", "NULL", "HQ country"),
                ("city", "varchar(120)", "NULL", ""),
                ("latitude", "numeric(9,6)", "NULL", "For the map"),
                ("longitude", "numeric(9,6)", "NULL", ""),
                ("logo_url", "text", "NULL", ""),
                ("is_verified", "boolean", "NN", "Claimed/verified by admins"),
                ("created_at", "timestamptz", "NN", ""),
                ("updated_at", "timestamptz", "NN", ""),
            ],
        },
        "topics": {
            "desc": "Controlled taxonomy (two levels), e.g. Alignment > Scalable oversight.",
            "cols": [
                ("id", "uuid", "PK", ""),
                ("slug", "varchar(80)", "UQ NN", ""),
                ("name", "varchar(120)", "NN", ""),
                ("description", "text", "NULL", "Also given to the LLM tagger"),
                ("parent_id", "uuid", "FK:topics NULL", "Parent topic"),
                ("sort_order", "smallint", "NN", ""),
            ],
        },
    },
    "Content": {
        "items": {
            "desc": "Base table for all content (class-table inheritance). One row per paper/news/policy/event/opportunity/resource.",
            "cols": [
                ("id", "uuid", "PK", ""),
                ("item_type", "item_type", "NN IDX", "Discriminator for subtype table"),
                ("title", "varchar(500)", "NN", ""),
                ("slug", "varchar(200)", "NN", "Unique per item_type"),
                ("url", "text", "NN", "Original link"),
                ("canonical_url", "text", "UQ NN", "Normalised URL for dedupe"),
                ("external_id", "varchar(200)", "NULL", "Source-native id; unique per (item_type, external_id)"),
                ("description", "text", "NULL", "Raw abstract/description from source (sanitised)"),
                ("ai_summary", "text", "NULL", "2–3 sentence LLM summary"),
                ("ai_why_it_matters", "text", "NULL", "One-line significance"),
                ("ai_enriched_at", "timestamptz", "NULL", ""),
                ("summary_overridden", "boolean", "NN", "Human edit wins over re-enrichment"),
                ("image_url", "text", "NULL", ""),
                ("language", "char(2)", "NN", "Default en"),
                ("published_at", "timestamptz", "NN IDX", "Source publication time"),
                ("source_id", "uuid", "FK:sources NULL", "Null for community submissions"),
                ("organization_id", "uuid", "FK:organizations NULL", "Publishing/hiring org"),
                ("submitted_by_id", "uuid", "FK:users NULL", "Community submitter"),
                ("status", "item_status", "NN IDX", "Only published items are public"),
                ("region_codes", "text[]", "NN", "Regions the item concerns"),
                ("popularity_score", "real", "NN", "Recomputed hourly for trending"),
                ("search_vector", "tsvector", "NN", "GIN index; title A, summary B, description C"),
                ("embedding", "vector(384)", "NULL", "HNSW index (cosine)"),
                ("created_at", "timestamptz", "NN", ""),
                ("updated_at", "timestamptz", "NN", ""),
            ],
        },
        "papers": {
            "desc": "Subtype: research papers and preprints.",
            "cols": [
                ("item_id", "uuid", "PK FK:items", ""),
                ("arxiv_id", "varchar(32)", "UQ NULL", ""),
                ("doi", "varchar(255)", "UQ NULL", ""),
                ("authors", "jsonb", "NN", "[{name, affiliation?}]"),
                ("venue", "varchar(200)", "NULL", "NeurIPS, ICML, Preprint …"),
                ("pdf_url", "text", "NULL", ""),
                ("citation_count", "integer", "NN", "From Semantic Scholar"),
                ("citations_updated_at", "timestamptz", "NULL", ""),
            ],
        },
        "news_articles": {
            "desc": "Subtype: news, blog posts, newsletters.",
            "cols": [
                ("item_id", "uuid", "PK FK:items", ""),
                ("author", "varchar(200)", "NULL", ""),
                ("publisher", "varchar(200)", "NN", "e.g. Alignment Forum"),
                ("news_category", "news_category", "NN", ""),
            ],
        },
        "policy_updates": {
            "desc": "Subtype: laws, bills, regulations, strategies, standards.",
            "cols": [
                ("item_id", "uuid", "PK FK:items", ""),
                ("jurisdiction", "varchar(120)", "NN", "e.g. African Union, Kenya, EU"),
                ("region", "policy_region", "NN IDX", ""),
                ("instrument_type", "instrument_type", "NN", ""),
                ("policy_status", "policy_status", "NN", ""),
                ("effective_date", "date", "NULL", ""),
            ],
        },
        "events": {
            "desc": "Subtype: conferences, workshops, meetups, webinars, courses.",
            "cols": [
                ("item_id", "uuid", "PK FK:items", ""),
                ("event_type", "event_type", "NN", ""),
                ("starts_at", "timestamptz", "NULL IDX", ""),
                ("ends_at", "timestamptz", "NULL", ""),
                ("submission_deadline", "timestamptz", "NULL IDX", "Paper/application deadline"),
                ("timezone", "varchar(64)", "NULL", ""),
                ("venue_name", "varchar(200)", "NULL", ""),
                ("city", "varchar(120)", "NULL", ""),
                ("country_code", "char(2)", "NULL", ""),
                ("is_virtual", "boolean", "NN", ""),
                ("registration_url", "text", "NULL", ""),
            ],
        },
        "opportunities": {
            "desc": "Subtype: jobs, fellowships, internships, grants, programs.",
            "cols": [
                ("item_id", "uuid", "PK FK:items", ""),
                ("opportunity_type", "opportunity_type", "NN IDX", ""),
                ("location", "varchar(200)", "NULL", "Free text from source"),
                ("remote_policy", "remote_policy", "NN", ""),
                ("eligible_regions", "text[]", "NN", "Empty = worldwide; GIN index"),
                ("visa_sponsorship", "boolean", "NULL", "Null = unknown"),
                ("compensation_text", "varchar(200)", "NULL", ""),
                ("career_stages", "text[]", "NN", ""),
                ("deadline_at", "timestamptz", "NULL IDX", "Null with is_rolling = true"),
                ("is_rolling", "boolean", "NN", ""),
                ("last_verified_at", "timestamptz", "NULL", "Link checker"),
            ],
        },
        "resources": {
            "desc": "Subtype: learning resources (courses, books, videos, tools).",
            "cols": [
                ("item_id", "uuid", "PK FK:items", ""),
                ("resource_format", "resource_format", "NN", ""),
                ("level", "level", "NN", ""),
                ("est_minutes", "integer", "NULL", ""),
                ("is_free", "boolean", "NN", ""),
            ],
        },
        "item_topics": {
            "desc": "Many-to-many items↔topics with provenance.",
            "cols": [
                ("item_id", "uuid", "PK FK:items", ""),
                ("topic_id", "uuid", "PK FK:topics IDX", ""),
                ("confidence", "real", "NN", "0–1; 1 for human"),
                ("assigned_by", "assigned_by", "NN", ""),
            ],
        },
        "item_interactions": {
            "desc": "Lightweight events for trending and analytics (90-day retention).",
            "cols": [
                ("id", "bigserial", "PK", ""),
                ("item_id", "uuid", "FK:items NN IDX", ""),
                ("user_id", "uuid", "FK:users NULL", "Null for anonymous"),
                ("interaction", "interaction", "NN", ""),
                ("created_at", "timestamptz", "NN IDX", ""),
            ],
        },
    },
    "Ingestion": {
        "sources": {
            "desc": "A configured content source; connector_type selects the code, config holds parameters.",
            "cols": [
                ("id", "uuid", "PK", ""),
                ("name", "varchar(200)", "UQ NN", ""),
                ("connector_type", "connector_type", "NN", ""),
                ("item_type", "item_type", "NN", "Type of items produced"),
                ("config", "jsonb", "NN", "e.g. {feed_url}, {board_token}, {query}"),
                ("schedule_cron", "varchar(64)", "NN", "e.g. 0 */6 * * *"),
                ("enabled", "boolean", "NN", ""),
                ("organization_id", "uuid", "FK:organizations NULL", "Default org for items"),
                ("default_region_codes", "text[]", "NN", ""),
                ("last_run_at", "timestamptz", "NULL", ""),
                ("last_success_at", "timestamptz", "NULL", ""),
                ("consecutive_failures", "integer", "NN", "Alert at ≥3"),
                ("created_at", "timestamptz", "NN", ""),
                ("updated_at", "timestamptz", "NN", ""),
            ],
        },
        "ingestion_runs": {
            "desc": "One execution of one source.",
            "cols": [
                ("id", "uuid", "PK", ""),
                ("source_id", "uuid", "FK:sources NN IDX", ""),
                ("status", "run_status", "NN", ""),
                ("triggered_by_id", "uuid", "FK:users NULL", "Null = scheduler"),
                ("started_at", "timestamptz", "NN IDX", ""),
                ("finished_at", "timestamptz", "NULL", ""),
                ("items_found", "integer", "NN", ""),
                ("items_created", "integer", "NN", ""),
                ("items_updated", "integer", "NN", ""),
                ("items_skipped", "integer", "NN", "Duplicates / filtered"),
                ("errors", "jsonb", "NN", "[{stage, message}]"),
            ],
        },
        "llm_calls": {
            "desc": "Metering of every LLM request (cost dashboard, daily cap).",
            "cols": [
                ("id", "bigserial", "PK", ""),
                ("purpose", "llm_purpose", "NN", ""),
                ("model", "varchar(64)", "NN", ""),
                ("item_id", "uuid", "FK:items NULL", ""),
                ("input_tokens", "integer", "NN", ""),
                ("output_tokens", "integer", "NN", ""),
                ("cache_read_tokens", "integer", "NN", ""),
                ("cost_usd", "numeric(10,6)", "NN", ""),
                ("stop_reason", "varchar(32)", "NULL", ""),
                ("latency_ms", "integer", "NULL", ""),
                ("created_at", "timestamptz", "NN IDX", ""),
            ],
        },
    },
    "Personalisation": {
        "bookmarks": {
            "desc": "A user's saved item with optional private note.",
            "cols": [
                ("user_id", "uuid", "PK FK:users", ""),
                ("item_id", "uuid", "PK FK:items IDX", ""),
                ("note", "text", "NULL", ""),
                ("created_at", "timestamptz", "NN", ""),
            ],
        },
        "follows": {
            "desc": "User follows a topic or organization (polymorphic target).",
            "cols": [
                ("id", "uuid", "PK", ""),
                ("user_id", "uuid", "FK:users NN IDX", ""),
                ("target_type", "follow_target", "NN", ""),
                ("target_id", "uuid", "NN", "topics.id or organizations.id"),
                ("created_at", "timestamptz", "NN", ""),
            ],
        },
        "collections": {
            "desc": "User-curated reading lists, shareable.",
            "cols": [
                ("id", "uuid", "PK", ""),
                ("owner_id", "uuid", "FK:users NN IDX", ""),
                ("title", "varchar(200)", "NN", ""),
                ("slug", "varchar(200)", "NN", "Unique per owner"),
                ("description", "text", "NULL", ""),
                ("visibility", "visibility", "NN", ""),
                ("created_at", "timestamptz", "NN", ""),
                ("updated_at", "timestamptz", "NN", ""),
            ],
        },
        "collection_items": {
            "desc": "Ordered membership of items in a collection.",
            "cols": [
                ("collection_id", "uuid", "PK FK:collections", ""),
                ("item_id", "uuid", "PK FK:items", ""),
                ("position", "integer", "NN", ""),
                ("note", "text", "NULL", ""),
            ],
        },
        "reminders": {
            "desc": "Scheduled deadline reminders for bookmarked events/opportunities.",
            "cols": [
                ("id", "uuid", "PK", ""),
                ("user_id", "uuid", "FK:users NN", ""),
                ("item_id", "uuid", "FK:items NN", ""),
                ("remind_at", "timestamptz", "NN IDX", ""),
                ("channel", "channel", "NN", ""),
                ("sent_at", "timestamptz", "NULL", ""),
            ],
        },
        "notifications": {
            "desc": "In-app notification inbox.",
            "cols": [
                ("id", "uuid", "PK", ""),
                ("user_id", "uuid", "FK:users NN IDX", ""),
                ("kind", "varchar(48)", "NN", "e.g. submission.approved, deadline.soon"),
                ("title", "varchar(200)", "NN", ""),
                ("body", "text", "NULL", ""),
                ("link", "text", "NULL", "Relative app URL"),
                ("read_at", "timestamptz", "NULL", ""),
                ("created_at", "timestamptz", "NN", ""),
            ],
        },
        "digest_deliveries": {
            "desc": "Record of each digest email sent (idempotency + analytics).",
            "cols": [
                ("id", "uuid", "PK", ""),
                ("user_id", "uuid", "FK:users NN IDX", ""),
                ("period_start", "timestamptz", "NN", ""),
                ("period_end", "timestamptz", "NN", ""),
                ("item_count", "integer", "NN", ""),
                ("status", "varchar(16)", "NN", "queued | sent | failed | skipped"),
                ("provider_message_id", "varchar(200)", "NULL", ""),
                ("sent_at", "timestamptz", "NULL", ""),
            ],
        },
        "qa_queries": {
            "desc": "Ask SafetyPulse questions, answers and ratings (for evaluation).",
            "cols": [
                ("id", "uuid", "PK", ""),
                ("user_id", "uuid", "FK:users NULL", ""),
                ("question", "text", "NN", ""),
                ("answer", "text", "NULL", ""),
                ("cited_item_ids", "uuid[]", "NN", ""),
                ("retrieved_item_ids", "uuid[]", "NN", ""),
                ("model", "varchar(64)", "NN", ""),
                ("rating", "smallint", "NULL", "1 = helpful, -1 = not"),
                ("created_at", "timestamptz", "NN", ""),
            ],
        },
    },
    "Learning": {
        "learning_paths": {
            "desc": "Curated, ordered sequences of resources.",
            "cols": [
                ("id", "uuid", "PK", ""),
                ("slug", "varchar(200)", "UQ NN", ""),
                ("title", "varchar(200)", "NN", ""),
                ("summary", "text", "NN", ""),
                ("level", "level", "NN", ""),
                ("topic_id", "uuid", "FK:topics NULL", ""),
                ("author_id", "uuid", "FK:users NN", ""),
                ("status", "path_status", "NN", ""),
                ("est_hours", "real", "NULL", ""),
                ("created_at", "timestamptz", "NN", ""),
                ("updated_at", "timestamptz", "NN", ""),
            ],
        },
        "learning_path_steps": {
            "desc": "A step references an item or an external URL.",
            "cols": [
                ("id", "uuid", "PK", ""),
                ("path_id", "uuid", "FK:learning_paths NN IDX", ""),
                ("position", "integer", "NN", ""),
                ("title", "varchar(200)", "NN", ""),
                ("description", "text", "NULL", ""),
                ("item_id", "uuid", "FK:items NULL", ""),
                ("external_url", "text", "NULL", "Used when item_id is null"),
                ("est_minutes", "integer", "NULL", ""),
            ],
        },
        "learning_progress": {
            "desc": "Completed steps per user.",
            "cols": [
                ("user_id", "uuid", "PK FK:users", ""),
                ("step_id", "uuid", "PK FK:learning_path_steps", ""),
                ("completed_at", "timestamptz", "NN", ""),
            ],
        },
    },
    "Community & Governance": {
        "submissions": {
            "desc": "Community-submitted item awaiting moderation (the item row has status=pending).",
            "cols": [
                ("id", "uuid", "PK", ""),
                ("item_id", "uuid", "FK:items UQ NN", ""),
                ("submitted_by_id", "uuid", "FK:users NN IDX", ""),
                ("status", "submission_status", "NN IDX", ""),
                ("reviewer_id", "uuid", "FK:users NULL", ""),
                ("review_note", "text", "NULL", "Shown to submitter"),
                ("submitted_at", "timestamptz", "NN", ""),
                ("reviewed_at", "timestamptz", "NULL", ""),
            ],
        },
        "reports": {
            "desc": "User flags on published items.",
            "cols": [
                ("id", "uuid", "PK", ""),
                ("item_id", "uuid", "FK:items NN IDX", ""),
                ("reporter_id", "uuid", "FK:users NULL", ""),
                ("reason", "report_reason", "NN", ""),
                ("details", "text", "NULL", ""),
                ("status", "report_status", "NN IDX", ""),
                ("resolved_by_id", "uuid", "FK:users NULL", ""),
                ("created_at", "timestamptz", "NN", ""),
                ("resolved_at", "timestamptz", "NULL", ""),
            ],
        },
        "audit_logs": {
            "desc": "Append-only log of moderation and admin actions.",
            "cols": [
                ("id", "bigserial", "PK", ""),
                ("actor_id", "uuid", "FK:users NULL", "Null = system"),
                ("action", "varchar(64)", "NN", "e.g. item.approve, user.role_change"),
                ("entity_type", "varchar(48)", "NN", ""),
                ("entity_id", "varchar(64)", "NN", ""),
                ("changes", "jsonb", "NN", "{field: [old, new]}"),
                ("ip_address", "inet", "NULL", ""),
                ("created_at", "timestamptz", "NN IDX", ""),
            ],
        },
    },
}

# Subtype tables share their PK with items (1:1 "is-a")
SUBTYPES = {"papers", "news_articles", "policy_updates", "events", "opportunities", "resources"}

PKG_COLORS = {
    "Identity & Access": "#E8F0FE",
    "Catalog": "#E6F4EA",
    "Content": "#FEF7E0",
    "Ingestion": "#F3E8FD",
    "Personalisation": "#E0F7FA",
    "Learning": "#FCE8E6",
    "Community & Governance": "#F1F3F4",
}


def flags(spec: str) -> set[str]:
    return set(spec.split())


def fk_target(spec: str) -> str | None:
    for f in spec.split():
        if f.startswith("FK:"):
            return f[3:]
    return None


def all_tables():
    for pkg, tables in MODEL.items():
        for name, t in tables.items():
            yield pkg, name, t


# ── PlantUML ERD ────────────────────────────────────────────────────────────
def gen_puml() -> str:
    out = [
        "@startuml erd",
        "' GENERATED by docs/data-model/model.py — edit model.py, not this file.",
        "!pragma layout smetana",
        "title SafetyPulse v2 — Entity Relationship Diagram",
        "hide circle",
        "hide empty methods",
        "skinparam linetype ortho",
        "skinparam shadowing false",
        "skinparam defaultFontName Helvetica",
        "skinparam class {",
        "  BorderColor #5F6368",
        "  ArrowColor #5F6368",
        "}",
        "",
    ]
    for pkg, tables in MODEL.items():
        out.append(f'package "{pkg}" {PKG_COLORS[pkg]} {{')
        for name, t in tables.items():
            out.append(f'  entity "{name}" as {name} {{')
            pks = [c for c in t["cols"] if "PK" in flags(c[2])]
            rest = [c for c in t["cols"] if "PK" not in flags(c[2])]
            for c in pks:
                fk = " <<FK>>" if fk_target(c[2]) else ""
                out.append(f"    * {c[0]} : {c[1]} <<PK>>{fk}")
            out.append("    --")
            for c in rest:
                fl = flags(c[2])
                star = "* " if "NN" in fl else "  "
                tags = []
                if fk_target(c[2]):
                    tags.append("<<FK>>")
                if "UQ" in fl:
                    tags.append("<<UQ>>")
                out.append(f"    {star}{c[0]} : {c[1]} {' '.join(tags)}".rstrip())
            out.append("  }")
        out.append("}")
        out.append("")

    out.append("' Relationships")
    for _, name, t in all_tables():
        for c in t["cols"]:
            target = fk_target(c[2])
            if not target:
                continue
            fl = flags(c[2])
            if name in SUBTYPES and c[0] == "item_id":
                out.append(f"{target} ||--|| {name} : is-a")
                continue
            if name == "user_preferences":
                out.append(f"{target} ||--o| {name}")
                continue
            if target == name:
                out.append(f"{target} |o--o{{ {name} : parent")
                continue
            one = "||" if "NN" in fl or "PK" in fl else "|o"
            many = "o|" if "UQ" in fl else "o{"
            out.append(f"{target} {one}--{many} {name}")
    out.append("@enduml")
    return "\n".join(out) + "\n"


# ── XMI (UML 2.5.1) ─────────────────────────────────────────────────────────
def gen_xmi() -> str:
    def x(s: str) -> str:
        return html.escape(s, quote=True)

    prim_types = sorted({c[1] for _, _, t in all_tables() for c in t["cols"] if c[1] not in ENUMS})
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        "<!-- GENERATED by docs/data-model/model.py — edit model.py, not this file. -->",
        '<xmi:XMI xmi:version="20131001" xmlns:xmi="http://www.omg.org/spec/XMI/20131001" '
        'xmlns:uml="http://www.omg.org/spec/UML/20161101">',
        '  <uml:Model xmi:id="model_safetypulse" name="SafetyPulse v2 Data Model">',
        '    <packagedElement xmi:type="uml:Package" xmi:id="pkg_types" name="Types">',
    ]
    for p in prim_types:
        lines.append(f'      <packagedElement xmi:type="uml:PrimitiveType" xmi:id="t_{tid(p)}" name="{x(p)}"/>')
    for e, vals in ENUMS.items():
        lines.append(f'      <packagedElement xmi:type="uml:Enumeration" xmi:id="t_{e}" name="{e}">')
        for v in vals:
            lines.append(f'        <ownedLiteral xmi:id="t_{e}_{v}" name="{v}"/>')
        lines.append("      </packagedElement>")
    lines.append("    </packagedElement>")

    assocs = []
    for pkg, tables in MODEL.items():
        pid = tid(pkg)
        lines.append(f'    <packagedElement xmi:type="uml:Package" xmi:id="pkg_{pid}" name="{x(pkg)}">')
        for name, t in tables.items():
            lines.append(f'      <packagedElement xmi:type="uml:Class" xmi:id="c_{name}" name="{name}">')
            lines.append(f'        <ownedComment xmi:id="c_{name}_doc" body="{x(t["desc"])}"/>')
            if name in SUBTYPES:
                lines.append(f'        <generalization xmi:id="g_{name}" general="c_items"/>')
            for c in t["cols"]:
                fl = flags(c[2])
                typ = f"t_{c[1]}" if c[1] in ENUMS else f"t_{tid(c[1])}"
                lower = "1" if ("NN" in fl or "PK" in fl) else "0"
                pid_ = f"c_{name}_{c[0]}"
                attrs = f'xmi:id="{pid_}" name="{c[0]}" type="{typ}"'
                if "PK" in fl:
                    attrs += ' isID="true"'
                if "UQ" in fl or "PK" in fl:
                    attrs += ' isUnique="true"'
                lines.append(f"        <ownedAttribute {attrs}>")
                lines.append(f'          <lowerValue xmi:type="uml:LiteralInteger" xmi:id="{pid_}_lo" value="{lower}"/>')
                lines.append(f'          <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="{pid_}_up" value="1"/>')
                if c[3]:
                    lines.append(f'          <ownedComment xmi:id="{pid_}_doc" body="{x(c[3])}"/>')
                lines.append("        </ownedAttribute>")
                target = fk_target(c[2])
                if target and not (name in SUBTYPES and c[0] == "item_id"):
                    assocs.append((name, c[0], target, lower))
            lines.append("      </packagedElement>")
        lines.append("    </packagedElement>")

    lines.append('    <packagedElement xmi:type="uml:Package" xmi:id="pkg_associations" name="Associations">')
    for src, col, target, lower in assocs:
        aid = f"a_{src}_{col}"
        lines += [
            f'      <packagedElement xmi:type="uml:Association" xmi:id="{aid}" name="{src}.{col}" '
            f'memberEnd="{aid}_to {aid}_from">',
            f'        <ownedEnd xmi:id="{aid}_to" name="{col}" type="c_{target}" association="{aid}">',
            f'          <lowerValue xmi:type="uml:LiteralInteger" xmi:id="{aid}_to_lo" value="{lower}"/>',
            f'          <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="{aid}_to_up" value="1"/>',
            "        </ownedEnd>",
            f'        <ownedEnd xmi:id="{aid}_from" name="{src}" type="c_{src}" association="{aid}">',
            f'          <lowerValue xmi:type="uml:LiteralInteger" xmi:id="{aid}_from_lo" value="0"/>',
            f'          <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="{aid}_from_up" value="*"/>',
            "        </ownedEnd>",
            "      </packagedElement>",
        ]
    lines += ["    </packagedElement>", "  </uml:Model>", "</xmi:XMI>"]
    return "\n".join(lines) + "\n"


def tid(s: str) -> str:
    return "".join(ch if ch.isalnum() else "_" for ch in s).strip("_").lower()


# ── Data dictionary ─────────────────────────────────────────────────────────
def gen_dictionary() -> str:
    out = [
        "# Data Dictionary",
        "",
        "> GENERATED by `docs/data-model/model.py`. Edit that file and re-run it; don't edit this one by hand.",
        "",
        "Legend: **PK** primary key · **FK→t** foreign key · **UQ** unique · **NN** not null · **IDX** indexed",
        "",
    ]
    for pkg, tables in MODEL.items():
        out.append(f"## {pkg}")
        out.append("")
        for name, t in tables.items():
            out.append(f"### `{name}`")
            out.append("")
            out.append(t["desc"])
            out.append("")
            out.append("| Column | Type | Constraints | Notes |")
            out.append("|--------|------|-------------|-------|")
            for c in t["cols"]:
                cons = " ".join(f.replace("FK:", "FK→") for f in c[2].split() if f != "NULL")
                out.append(f"| `{c[0]}` | `{c[1]}` | {cons} | {c[3]} |")
            out.append("")
    out.append("## Enumerations")
    out.append("")
    out.append("| Enum | Values |")
    out.append("|------|--------|")
    for e, vals in ENUMS.items():
        out.append(f"| `{e}` | {', '.join(f'`{v}`' for v in vals)} |")
    out.append("")
    return "\n".join(out)


def validate():
    names = {n for _, n, _ in all_tables()}
    for _, name, t in all_tables():
        for c in t["cols"]:
            tgt = fk_target(c[2])
            assert tgt is None or tgt in names, f"{name}.{c[0]} → unknown table {tgt}"


if __name__ == "__main__":
    validate()
    (HERE / "erd.puml").write_text(gen_puml())
    (HERE / "data-model.xmi").write_text(gen_xmi())
    (HERE / "data-dictionary.md").write_text(gen_dictionary())
    n = sum(1 for _ in all_tables())
    print(f"Generated erd.puml, data-model.xmi, data-dictionary.md for {n} tables.")
