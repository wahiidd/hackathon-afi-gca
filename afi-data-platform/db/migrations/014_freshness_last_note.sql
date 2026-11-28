-- 014: /freshness also shows what the last successful run skipped (e.g. a JORT issue whose texts are not listed yet).
-- Same view as 007 plus one column at the end (CREATE OR REPLACE keeps it idempotent and additive).
CREATE OR REPLACE VIEW meta.freshness AS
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
            ELSE 'ok' END AS state,
       r.message AS last_note                               -- what the last successful run skipped, if anything
FROM meta.sources s
LEFT JOIN LATERAL (SELECT finished_at, data_as_of, left(message, 300) AS message FROM meta.pipeline_runs
                   WHERE source_id = s.id AND status = 'success'
                   ORDER BY finished_at DESC LIMIT 1) r ON true
LEFT JOIN LATERAL (SELECT started_at, left(message, 300) AS message FROM meta.pipeline_runs
                   WHERE source_id = s.id AND status = 'failed'
                   ORDER BY started_at DESC LIMIT 1) f ON true;
