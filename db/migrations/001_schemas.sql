-- Data pool: one schema per data category (see README.md)
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS pg_trgm;
CREATE EXTENSION IF NOT EXISTS unaccent;

CREATE SCHEMA IF NOT EXISTS territory;    -- where things are: zones, plots, shapes, places
CREATE SCHEMA IF NOT EXISTS legal;        -- what the rules are, with the article that says so
CREATE SCHEMA IF NOT EXISTS knowledge;    -- what Afifa knows and learns
CREATE SCHEMA IF NOT EXISTS procurement;  -- what AFI buys and where each tender stands
CREATE SCHEMA IF NOT EXISTS meta;         -- where each fact came from, how fresh it is

-- meta ---------------------------------------------------------------
CREATE TABLE IF NOT EXISTS meta.sources (
  id           text PRIMARY KEY,
  category     text NOT NULL,              -- territory | legal | knowledge | procurement
  kind         text NOT NULL,              -- static | live
  trigger      text NOT NULL,              -- manual | cron:<expr> | event
  enabled      boolean NOT NULL DEFAULT true,
  location     text,                       -- url or file path
  agents       text[] NOT NULL DEFAULT '{}',
  description  text
);

CREATE TABLE IF NOT EXISTS meta.pipeline_runs (
  id           bigserial PRIMARY KEY,
  source_id    text NOT NULL REFERENCES meta.sources(id),
  started_at   timestamptz NOT NULL DEFAULT now(),
  finished_at  timestamptz,
  status       text NOT NULL DEFAULT 'running',  -- running | success | failed
  triggered_by text,                             -- manual | schedule | event
  rows_seen    int DEFAULT 0,
  rows_changed int DEFAULT 0,
  message      text
);
CREATE INDEX IF NOT EXISTS pipeline_runs_source_idx ON meta.pipeline_runs (source_id, started_at DESC);
