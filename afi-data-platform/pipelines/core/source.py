"""Base class for every source: fetch -> parse -> load, with a run log in meta.pipeline_runs."""
import time
import traceback

from .db import connect


class Source:
    id = ""            # must match sources.yaml
    category = ""      # territory | legal | knowledge | procurement

    def __init__(self, conf):
        self.conf = conf or {}

    # --- to implement in each source -----------------------------------
    def fetch(self):
        """Return raw items (rows, pages, file contents)."""
        raise NotImplementedError

    def parse(self, raw):
        """Return clean records ready to load. Default: unchanged."""
        return raw

    def load(self, cur, records):
        """Write records; return (rows_seen, rows_changed)."""
        raise NotImplementedError

    # --- framework -------------------------------------------------------
    data_as_of = None   # a source sets this when its data has its own date (e.g. dump generation date)
    notes = ()          # a source appends what a successful run skipped (shown as last_note in /freshness)

    def run(self, triggered_by="manual", retries=3, payload=None):
        self.payload = payload or {}
        with connect() as conn:
            with conn.cursor() as cur:
                cur.execute("INSERT INTO meta.pipeline_runs (source_id, triggered_by) VALUES (%s, %s) RETURNING id",
                            (self.id, triggered_by))
                run_id = cur.fetchone()["id"]
            conn.commit()
            last_err = None
            for attempt in range(1, retries + 1):
                self.notes = []
                try:
                    records = self.parse(self.fetch())
                    with conn.cursor() as cur:
                        seen, changed = self.load(cur, records)
                        cur.execute("UPDATE meta.pipeline_runs SET finished_at = now(), status = 'success', "
                                    "rows_seen = %s, rows_changed = %s, data_as_of = coalesce(%s, now()), message = %s WHERE id = %s",
                                    (seen, changed, self.data_as_of, "; ".join(self.notes) or None, run_id))
                    conn.commit()
                    out = {"source": self.id, "status": "success", "seen": seen, "changed": changed}
                    return {**out, "notes": list(self.notes)} if self.notes else out
                except Exception as e:  # noqa: BLE001 - logged and retried
                    conn.rollback()
                    last_err = f"{type(e).__name__}: {e}\n{traceback.format_exc(limit=3)}"
                    if attempt < retries and getattr(e, "retryable", True) and not isinstance(e, (NotImplementedError, FileNotFoundError, ValueError, LookupError, PermissionError)):
                        time.sleep(2 ** attempt)
                        continue
                    break
            with conn.cursor() as cur:
                cur.execute("UPDATE meta.pipeline_runs SET finished_at = now(), status = 'failed', message = %s "
                            "WHERE id = %s", (last_err[:4000], run_id))
            conn.commit()
            return {"source": self.id, "status": "failed", "error": last_err.splitlines()[0]}
