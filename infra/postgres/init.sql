-- Runs once, when the database volume is first created.
-- Extensions the data model needs (docs/data-model/).
CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS pg_trgm;
CREATE EXTENSION IF NOT EXISTS citext;
