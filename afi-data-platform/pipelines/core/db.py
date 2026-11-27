"""Database access + settings (read from .env, never hard-coded)."""
import hashlib
import json
import os
import pathlib

try:
    import psycopg
    from psycopg.rows import dict_row
except ImportError:      # packages not installed yet: only `cli doctor` runs, and it reports them
    psycopg = dict_row = None

ROOT = pathlib.Path(__file__).resolve().parents[2]          # data-platform/


def _load_env():
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())


_load_env()


def setting(name, default=None):
    return os.environ.get(name, default)


def path_setting(name, default):
    p = pathlib.Path(setting(name, default))
    return p if p.is_absolute() else (ROOT / p).resolve()


AFI_SOURCE_DIR = path_setting("AFI_SOURCE_DIR", "../Agentic hackathon")
RESOURCES_DIR = path_setting("RESOURCES_DIR", "resources")   # in the repo: OCR cache, spec docs, team notes


def connect(url=None):
    return psycopg.connect(url or setting("DATABASE_URL"), row_factory=dict_row, autocommit=False)


def row_hash(*parts):
    """Stable content hash used to skip unchanged rows."""
    blob = json.dumps(parts, ensure_ascii=False, sort_keys=True, default=str)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()[:32]


def upsert(cur, table, key_cols, row, source_id):
    """Insert or update one row; returns 1 if it changed, 0 if identical (hash match)."""
    data = dict(row)
    data["source_id"] = source_id
    data["hash"] = row_hash({k: v for k, v in row.items()})
    cols = list(data)
    keys = key_cols if isinstance(key_cols, (list, tuple)) else [key_cols]
    upd = [c for c in cols if c not in keys]
    sql = (
        f"INSERT INTO {table} ({', '.join(cols)}, fetched_at) "
        f"VALUES ({', '.join(['%s'] * len(cols))}, now()) "
        f"ON CONFLICT ({', '.join(keys)}) DO UPDATE SET "
        + ", ".join(f"{c} = EXCLUDED.{c}" for c in upd)
        + ", fetched_at = now() "
        f"WHERE {table}.hash IS DISTINCT FROM EXCLUDED.hash"
    )
    cur.execute(sql, [psycopg.types.json.Jsonb(v) if isinstance(v, (dict, list)) and not _is_array_col(c) else v
                      for c, v in data.items()])
    return cur.rowcount


_ARRAY_COLS = {"issues", "tags", "agents"}


def _is_array_col(col):
    return col in _ARRAY_COLS
