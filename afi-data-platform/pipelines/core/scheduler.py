"""`cli serve`: runs every enabled source on its trigger + a small HTTP API for events.

  cron sources       APScheduler CronTrigger from sources.yaml ("cron: m h dom mon dow")
  on_event sources   re-run when an announcement watcher fires (see sources/announcements.py)
  event sources      POST /events/<source_id> with a JSON payload
  GET /freshness     meta.freshness as JSON (for the agents' "last updated" answers)
  GET /search        ?q=...&agent=afifa|afif&kinds=legal_article,legal_rule&limit=8 -> chunks with citation, url, as_of
  GET /checks        meta.run_checks(): every data check with actual vs expected (for the checker agent)
  GET /tools         the fixed tools per agent; GET /tools/<name>?... runs one (numbers come from here, not search)

After any source that changed rows in knowledge/legal text, `chunks` is re-run so search stays current.
"""
import logging
import threading

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from .db import connect, setting
from .registry import get_source, load_conf, sync_sources

log = logging.getLogger("datapool")
TEXT_SOURCES_CATEGORIES = {"knowledge", "legal"}
_lock = threading.Lock()          # one pipeline at a time: simple and safe for a laptop demo


def run_source(sid, triggered_by="schedule", payload=None):
    with _lock:
        conf = load_conf()
        src = get_source(sid, conf)
        res = src.run(triggered_by=triggered_by, payload=payload)
        log.info("%s", res)
        extra = []
        if res["status"] == "success" and hasattr(src, "after_success"):
            extra = src.after_success()
        changed = res.get("changed", 0) + sum(r.get("changed", 0) for r in extra)
        if res["status"] == "success" and changed and conf[sid]["category"] in TEXT_SOURCES_CATEGORIES and sid != "chunks":
            get_source("chunks", conf).run(triggered_by=f"after:{sid}")
        return {**res, "then": extra}


def build_scheduler():
    sched = BackgroundScheduler(timezone="Africa/Tunis")
    for sid, c in load_conf().items():
        trig = c["trigger"]
        if c.get("enabled", True) and trig.startswith("cron:"):
            sched.add_job(run_source, CronTrigger.from_crontab(trig[5:].strip(), timezone="Africa/Tunis"),
                          args=[sid], id=sid, max_instances=1, coalesce=True, misfire_grace_time=3600)
    return sched


def build_app(sched=None):
    """The HTTP API (without starting anything): serve() runs it; tests call it directly."""
    import psycopg
    from fastapi import Body, FastAPI, HTTPException, Request
    from fastapi.encoders import jsonable_encoder

    app = FastAPI(title="AFI data pool")
    from fastapi.middleware.gzip import GZipMiddleware
    app.add_middleware(GZipMiddleware, minimum_size=1000)  # réponses compressées (connexions lentes)

    @app.get("/freshness")
    def freshness():
        with connect() as conn, conn.cursor() as cur:
            cur.execute("SELECT * FROM meta.freshness ORDER BY category, source_id")
            return cur.fetchall()

    @app.get("/search")
    def search_api(q: str, agent: str | None = None, kinds: str | None = None, limit: int = 8,
                   code_zone: str | None = None):
        from .search import search
        rows = search(q, agent=agent, limit=min(limit, 50), kinds=kinds.split(",") if kinds else None,
                      code_zone=code_zone)
        return [{k: v for k, v in r.items() if k not in ("fetched_at",)} for r in rows]

    @app.get("/tools")
    def tools_list():
        import inspect
        from .tools import AGENT_TOOLS, TOOLS
        return {agent: [{"name": n, "params": list(inspect.signature(TOOLS[n]).parameters),
                         "doc": inspect.getdoc(TOOLS[n])} for n in names] for agent, names in AGENT_TOOLS.items()}

    @app.get("/tools/{name}")
    def tool_run(name: str, request: Request):
        from .tools import TOOLS, parse_args
        if name not in TOOLS:
            raise HTTPException(404, f"unknown tool: {name}")
        try:
            args = parse_args(name, request.query_params.multi_items())
            return jsonable_encoder(TOOLS[name](**args))
        except (LookupError, ValueError, TypeError, ArithmeticError) as e:
            raise HTTPException(400, str(e))
        except psycopg.errors.DataError as e:          # a value the database rejects: the caller's input, not a crash
            raise HTTPException(400, f"invalid parameter value for {name}: {e.diag.message_primary or e}")

    @app.get("/checks")
    def checks(failed_only: bool = False):
        with connect() as conn, conn.cursor() as cur:
            cur.execute("SELECT * FROM meta.run_checks()" + (" WHERE NOT ok" if failed_only else ""))
            return cur.fetchall()

    @app.get("/jobs")
    def jobs():
        return [{"source": j.id, "next_run": str(j.next_run_time)} for j in (sched.get_jobs() if sched else [])]

    @app.post("/events/{sid}")
    def event(sid: str, payload: dict = Body(default={})):
        c = load_conf().get(sid)
        if not c or c["trigger"] != "event":
            raise HTTPException(404, f"{sid} is not an event source")
        return run_source(sid, triggered_by="event", payload=payload)

    @app.post("/run/{sid}")
    def run_now(sid: str):
        if sid not in load_conf():
            raise HTTPException(404, sid)
        return run_source(sid, triggered_by="manual")

    return app


def serve(host=None, port=8800):
    host = host or setting("SERVE_HOST", "127.0.0.1")
    import uvicorn

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    sync_sources()
    sched = build_scheduler()
    sched.start()
    uvicorn.run(build_app(sched), host=host, port=port)
