-- 007: honest freshness (data date vs load date), citation fields on chunks, data checks for a checker agent

-- when the data itself was captured (dump generation date, page read date), not when we loaded it
ALTER TABLE meta.sources         ADD COLUMN IF NOT EXISTS stale_after interval;   -- live sources: age after which data counts as stale
ALTER TABLE meta.pipeline_runs   ADD COLUMN IF NOT EXISTS data_as_of timestamptz;
ALTER TABLE knowledge.official_pages ADD COLUMN IF NOT EXISTS captured_at timestamptz;  -- last time this text was read on the site
ALTER TABLE knowledge.kb_qa      ADD COLUMN IF NOT EXISTS updated_at timestamptz;       -- AFI's own edit date (dump)

-- everything a RAG needs to cite a chunk without extra joins
ALTER TABLE knowledge.chunks ADD COLUMN IF NOT EXISTS title    text;          -- document title
ALTER TABLE knowledge.chunks ADD COLUMN IF NOT EXISTS citation text;          -- e.g. "Cahier des charges ... — Titre V art. 1 (zone C)"
ALTER TABLE knowledge.chunks ADD COLUMN IF NOT EXISTS url      text;          -- web page or file path of the original
ALTER TABLE knowledge.chunks ADD COLUMN IF NOT EXISTS as_of    timestamptz;   -- date the content was captured from its source
ALTER TABLE knowledge.chunks ADD COLUMN IF NOT EXISTS verified boolean;       -- legal content checked by a person
CREATE INDEX IF NOT EXISTS chunks_kind_idx ON knowledge.chunks (doc_kind, doc_ref);

DROP VIEW IF EXISTS meta.freshness;
CREATE VIEW meta.freshness AS
SELECT s.id AS source_id, s.category, s.kind, s.trigger, s.enabled, s.agents,
       r.finished_at AS last_success,                       -- last time the pipeline ran fine
       coalesce(r.data_as_of, r.finished_at) AS data_as_of, -- date of the data itself
       f.started_at  AS last_failure, f.message AS last_error,
       s.stale_after,
       CASE WHEN NOT s.enabled THEN 'not connected yet'
            WHEN r.finished_at IS NULL AND f.started_at IS NOT NULL THEN 'failing'
            WHEN r.finished_at IS NULL THEN 'never loaded'
            WHEN s.stale_after IS NOT NULL AND r.finished_at < now() - s.stale_after THEN 'stale'
            WHEN f.started_at > r.finished_at THEN 'ok (last run failed)'
            ELSE 'ok' END AS state
FROM meta.sources s
LEFT JOIN LATERAL (SELECT finished_at, data_as_of FROM meta.pipeline_runs
                   WHERE source_id = s.id AND status = 'success'
                   ORDER BY finished_at DESC LIMIT 1) r ON true
LEFT JOIN LATERAL (SELECT started_at, left(message, 300) AS message FROM meta.pipeline_runs
                   WHERE source_id = s.id AND status = 'failed'
                   ORDER BY started_at DESC LIMIT 1) f ON true;

-- data checks: one SQL per check, run by meta.run_checks() (for the checker agent, CI and the demo)
CREATE TABLE IF NOT EXISTS meta.checks (
  id          text PRIMARY KEY,
  category    text NOT NULL,            -- territory | legal | knowledge | procurement | meta
  description text NOT NULL,
  sql         text NOT NULL,            -- must return one number
  op          text NOT NULL CHECK (op IN ('=', '>=', '<=')),
  expected    numeric NOT NULL,
  severity    text NOT NULL DEFAULT 'error'   -- error | warning
);

CREATE OR REPLACE FUNCTION meta.run_checks()
RETURNS TABLE (id text, category text, severity text, description text, actual numeric, op text, expected numeric, ok boolean)
LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog, public AS $$
DECLARE c record; v numeric;
BEGIN
  FOR c IN SELECT * FROM meta.checks ORDER BY meta.checks.category, meta.checks.id LOOP
    EXECUTE c.sql INTO v;
    id := c.id; category := c.category; severity := c.severity; description := c.description;
    actual := v; op := c.op; expected := c.expected;
    ok := CASE c.op WHEN '=' THEN v = c.expected WHEN '>=' THEN v >= c.expected ELSE v <= c.expected END;
    RETURN NEXT;
  END LOOP;
END $$;

GRANT SELECT ON meta.freshness, meta.checks TO afifa_ro, afif_ro;
GRANT EXECUTE ON FUNCTION meta.run_checks() TO afifa_ro, afif_ro;

-- search index: same normalisation as the Python side (pipelines/core/text.py norm): lower case, no accents,
-- Arabic letter variants folded (أ إ آ -> ا, ة -> ه, ى -> ي, ڤ -> ق), no tatweel or diacritics.
-- Before this, "délai" in a chunk never matched the query token "delai".
CREATE OR REPLACE FUNCTION knowledge.search_norm(t text) RETURNS text
LANGUAGE sql IMMUTABLE PARALLEL SAFE AS $f$
  SELECT regexp_replace(translate(lower(public.unaccent('public.unaccent'::regdictionary, coalesce(t, ''))),
                                  'أإآةىڤـ', 'اااهيق'),
                        '[ً-ْ]', '', 'g')
$f$;

DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_attribute a JOIN pg_attrdef d ON d.adrelid = a.attrelid AND d.adnum = a.attnum
                 WHERE a.attrelid = 'knowledge.chunks'::regclass AND a.attname = 'tsv'
                   AND pg_get_expr(d.adbin, d.adrelid) LIKE '%search_norm%') THEN
    ALTER TABLE knowledge.chunks DROP COLUMN IF EXISTS tsv;
    ALTER TABLE knowledge.chunks ADD COLUMN tsv tsvector
      GENERATED ALWAYS AS (to_tsvector('simple', knowledge.search_norm(text))) STORED;
    CREATE INDEX IF NOT EXISTS chunks_tsv_idx ON knowledge.chunks USING gin (tsv);
  END IF;
END $$;
GRANT EXECUTE ON FUNCTION knowledge.search_norm(text) TO afifa_ro, afif_ro;
