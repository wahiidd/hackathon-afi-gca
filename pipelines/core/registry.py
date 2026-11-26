"""Reads sources.yaml, syncs meta.sources, and returns Source objects."""
import importlib

import yaml

from .db import ROOT, connect


def load_conf():
    data = yaml.safe_load((ROOT / "sources.yaml").read_text(encoding="utf-8"))
    out = {}
    for kind in ("static", "live"):
        for sid, c in (data.get(kind) or {}).items():
            c = dict(c)
            c["kind"] = kind
            c.setdefault("enabled", True)
            out[sid] = c
    return out


def sync_sources():
    conf = load_conf()
    with connect() as conn, conn.cursor() as cur:
        for sid, c in conf.items():
            cur.execute(
                """INSERT INTO meta.sources (id, category, kind, trigger, enabled, location, agents, description, stale_after)
                   VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s::interval)
                   ON CONFLICT (id) DO UPDATE SET category=EXCLUDED.category, kind=EXCLUDED.kind,
                     trigger=EXCLUDED.trigger, enabled=EXCLUDED.enabled, location=EXCLUDED.location,
                     agents=EXCLUDED.agents, description=EXCLUDED.description, stale_after=EXCLUDED.stale_after""",
                (sid, c["category"], c["kind"], c["trigger"], c["enabled"], c.get("location"),
                 c.get("agents", []), c.get("description"), c.get("stale_after")))
        # sources removed from sources.yaml and never run are dropped from meta.sources
        cur.execute("DELETE FROM meta.sources s WHERE NOT (s.id = ANY(%s)) "
                    "AND NOT EXISTS (SELECT 1 FROM meta.pipeline_runs r WHERE r.source_id = s.id)", (list(conf),))
        conn.commit()
    return conf


def get_source(sid, conf=None):
    conf = conf or load_conf()
    c = conf[sid]
    if not c.get("enabled", True) or not c.get("module"):
        raise RuntimeError(f"source '{sid}' is declared but not connected yet")
    mod = importlib.import_module(f"pipelines.sources.{c['module']}")
    cls = mod.SOURCES[sid] if hasattr(mod, "SOURCES") else mod.Src
    c = dict(c, id=sid)
    obj = cls(c)
    obj.id = sid
    return obj
