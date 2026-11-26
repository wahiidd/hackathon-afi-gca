"""Pluggable embeddings. The model is NOT decided yet: pick one with EMBED_PROVIDER / EMBED_MODEL in .env.

  EMBED_PROVIDER=none                 (default) no vectors; search uses full-text (chunks.tsv) + labels
  EMBED_PROVIDER=ollama               local Ollama server, e.g. EMBED_MODEL=bge-m3 or nomic-embed-text
  EMBED_PROVIDER=sentence-transformers  local Python model, e.g. EMBED_MODEL=intfloat/multilingual-e5-small

Every vector stores model_name, so changing model = `cli embed` again (rows from another model are redone).
Only local providers are offered: chunk text never leaves the machine.
"""
import json
import urllib.request

from .db import connect, setting


def _ollama(texts, model):
    url = setting("OLLAMA_URL", "http://localhost:11434") + "/api/embed"
    req = urllib.request.Request(url, data=json.dumps({"model": model, "input": texts}).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.loads(r.read())["embeddings"]


_ST = {}


def _st(texts, model):
    from sentence_transformers import SentenceTransformer   # optional dependency
    if model not in _ST:
        _ST[model] = SentenceTransformer(model)
    return [v.tolist() for v in _ST[model].encode(texts, normalize_embeddings=True)]


PROVIDERS = {"ollama": _ollama, "sentence-transformers": _st}


def embed_chunks(batch=64):
    provider = setting("EMBED_PROVIDER", "none")
    model = setting("EMBED_MODEL", "")
    if provider == "none":
        print("EMBED_PROVIDER=none: no vectors computed (full-text search still works)")
        return 0
    fn = PROVIDERS[provider]
    done = 0
    with connect() as conn:
        while True:
            with conn.cursor() as cur:
                cur.execute("SELECT id, text FROM knowledge.chunks WHERE embedding IS NULL OR model_name IS DISTINCT FROM %s "
                            "ORDER BY id LIMIT %s", (model, batch))
                rows = cur.fetchall()
                if not rows:
                    break
                vecs = fn([r["text"] for r in rows], model)
                for r, v in zip(rows, vecs):
                    cur.execute("UPDATE knowledge.chunks SET embedding=%s::vector, model_name=%s WHERE id=%s",
                                ("[" + ",".join(f"{x:.6f}" for x in v) + "]", model, r["id"]))
            conn.commit()
            done += len(rows)
            print("embedded", done)
    return done
