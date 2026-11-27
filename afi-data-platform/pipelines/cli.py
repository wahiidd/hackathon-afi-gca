"""Command line.

  python -m pipelines.cli doctor             check folders, AFI files, OCR cache, .env, Docker, database
  python -m pipelines.cli migrate            apply db/migrations/*.sql + role passwords
  python -m pipelines.cli run <source_id>    run one source now
  python -m pipelines.cli run-static         doctor, then load every static source in order (stops at the first failure)
  python -m pipelines.cli seed-inventory     seed database with 50 zones, 326 lots and amenities from inventory
  python -m pipelines.cli event <id> '{json}'  fire an event source with a payload
  python -m pipelines.cli freshness          show meta.freshness
  python -m pipelines.cli score <activity> [place]  inputs for the compatibility score
  python -m pipelines.cli embed              add vectors with the model set in .env (EMBED_PROVIDER)
  python -m pipelines.cli search <words>     full-text + label search over chunks
  python -m pipelines.cli checks [--failed]  run the data checks (seed/checks.yaml) and print actual vs expected
  python -m pipelines.cli serve              scheduler + HTTP API (freshness, search, checks, events)
"""
import json
import sys
from zoneinfo import ZoneInfo

if __name__ == "__main__" and sys.argv[1:2] == ["doctor"]:   # runs before the packages below are installed
    from .doctor import doctor
    sys.exit(1 if doctor() else 0)

from psycopg import sql  # noqa: E402

from .core.db import ROOT, connect, setting  # noqa: E402
from .core.registry import get_source, load_conf, sync_sources  # noqa: E402

STATIC_ORDER = ["afi_dump", "legal_seed", "vocabulary", "zone_specs", "annual_plan", "tender_tracker", "chunks"]


def migrate():
    with connect() as conn, conn.cursor() as cur:
        for f in sorted((ROOT / "db" / "migrations").glob("*.sql")):
            cur.execute(f.read_text(encoding="utf-8"))
            print("applied", f.name)
        for role, env in (("afifa_ro", "AFIFA_RO_PASSWORD"), ("afif_ro", "AFIF_RO_PASSWORD")):
            pw = setting(env)
            if pw:
                cur.execute(sql.SQL("ALTER ROLE {} PASSWORD {}").format(sql.Identifier(role), sql.Literal(pw)))
        conn.commit()
    sync_sources()
    print("sources synced")
    load_checks()


def load_checks():
    import yaml
    items = yaml.safe_load((ROOT / "seed" / "checks.yaml").read_text(encoding="utf-8"))["checks"]
    with connect() as conn, conn.cursor() as cur:
        for c in items:
            cur.execute("""INSERT INTO meta.checks (id, category, description, sql, op, expected, severity)
                           VALUES (%s,%s,%s,%s,%s,%s,%s)
                           ON CONFLICT (id) DO UPDATE SET category=EXCLUDED.category, description=EXCLUDED.description,
                             sql=EXCLUDED.sql, op=EXCLUDED.op, expected=EXCLUDED.expected, severity=EXCLUDED.severity""",
                        (c["id"], c["category"], c["description"], c["sql"], c["op"], c["expected"],
                         c.get("severity", "error")))
        cur.execute("DELETE FROM meta.checks WHERE NOT (id = ANY(%s))", ([c["id"] for c in items],))
        conn.commit()
    print(f"{len(items)} data checks loaded")


def checks(failed_only=False):
    with connect() as conn, conn.cursor() as cur:
        cur.execute("SELECT * FROM meta.run_checks()")
        rows = cur.fetchall()
    bad = 0
    for r in rows:
        if failed_only and r["ok"]:
            continue
        mark = "ok  " if r["ok"] else ("FAIL" if r["severity"] == "error" else "warn")
        bad += (not r["ok"]) and r["severity"] == "error"
        print(f"{mark} {r['category']:11} {r['id']:32} {str(r['actual']):>8} {r['op']} {str(r['expected']):<8} {r['description']}")
    print(f"{len(rows)} checks, {bad} errors")
    return bad


def run(sid, triggered_by="manual", payload=None):
    sync_sources()
    res = get_source(sid).run(triggered_by=triggered_by, payload=payload)
    print(json.dumps(res, ensure_ascii=False))
    return res


def freshness():
    with connect() as conn, conn.cursor() as cur:
        cur.execute("SELECT source_id, category, trigger, state, last_success, data_as_of FROM meta.freshness "
                    "ORDER BY category, source_id")
        print(f"{'category':12} {'source':24} {'trigger':22} {'state':22} {'last run':16} data as of")
        for r in cur.fetchall():
            tn = ZoneInfo("Africa/Tunis")                      # shown in Tunis time
            ls = r["last_success"].astimezone(tn).strftime("%Y-%m-%d %H:%M") if r["last_success"] else "-"
            da = r["data_as_of"].astimezone(tn).strftime("%Y-%m-%d %H:%M") if r["data_as_of"] else "-"
            print(f"{r['category']:12} {r['source_id']:24} {r['trigger']:22} {r['state']:22} {ls:16} {da}")


def main(argv):
    if not argv:
        print(__doc__)
        return 0
    cmd = argv[0]
    if cmd == "migrate":
        migrate()
    elif cmd == "run":
        return 0 if run(argv[1])["status"] == "success" else 1
    elif cmd == "doctor":
        from .doctor import doctor
        return 1 if doctor() else 0
    elif cmd == "run-static":
        from .doctor import doctor
        if doctor():
            print("\nrun-static stopped: fix the errors above first (`--force` to load anyway)")
            if "--force" not in argv:
                return 1
        for s in STATIC_ORDER:
            if run(s)["status"] != "success":
                print(f"\nrun-static stopped at '{s}': later sources depend on it. Fix it, then run-static again.")
                return 1
        return 0
    elif cmd == "seed-inventory":
        from .sources.seed_from_angular import seed
        seed()
        return 0
    elif cmd == "event":
        payload = json.loads(argv[2]) if len(argv) > 2 else {}
        return 0 if run(argv[1], "event", payload)["status"] == "success" else 1
    elif cmd == "freshness":
        freshness()
    elif cmd == "checks":
        return 1 if checks("--failed" in argv) else 0
    elif cmd == "serve":
        from .core.scheduler import serve
        serve()
    elif cmd == "score":
        from .core.score_inputs import score_inputs
        print(json.dumps(score_inputs(argv[1], argv[2] if len(argv) > 2 else None), ensure_ascii=False, indent=1, default=str))
    elif cmd == "embed":
        from .core.embed import embed_chunks
        embed_chunks()
    elif cmd == "search":
        from .core.search import search
        for r in search(" ".join(argv[1:])):
            print(f"[{r['doc_kind']}:{r['doc_ref']}] {r['text'][:200]!r}")
    elif cmd == "sources":
        for sid, c in load_conf().items():
            print(sid, c["trigger"], "enabled" if c["enabled"] else "declared")
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
