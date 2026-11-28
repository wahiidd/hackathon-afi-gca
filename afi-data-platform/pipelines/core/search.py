"""Cross-lingual search over knowledge.chunks, usable before the LLM and the embedding model are chosen.

1. Concepts: the query is matched (whole words) against territory.labels in FR/AR/EN/arabizi: activities, places,
   zones, ban categories and search topics (permit, incentives, deadline, threshold...).
2. Each concept becomes a group of all its labels in every language ("building permit" -> "autorisation de bâtir",
   "رخصة البناء"...). Query words not covered by a concept form one more group.
3. Full-text search (index normalised like the query: no accents, Arabic letters folded). A chunk scores one point
   per group it matches (place/activity/zone groups count double), then by text rank. So "huilerie Kef" puts the
   chunk that mentions both first, not a page that mentions only one.
4. Hybrid: if vectors exist for the configured EMBED_MODEL, a vector search is merged in (reciprocal rank fusion).

Every result carries what a RAG answer needs to cite it: citation, title, url, as_of, verified, lang.
Legal passages also carry legal_version and in_force_from (None = unknown) and stored_revision/stored_from/
stored_to (our copy only, never a legal version): A-BF02, Q15.
"""
import re

from .db import connect, setting
from .text import norm

STOP = {"the", "and", "for", "les", "des", "une", "dans", "pour", "avec", "est", "sur", "que", "qui", "nheb",
        "na3mel", "fil", "mta3", "kifech", "comment", "quel", "quels", "quelle", "what", "how", "can", "want",
        "veux", "are", "there", "any", "which", "where", "est-ce", "une", "aux", "par", "pas", "mon", "ma",
        "do", "does", "is", "to", "of", "in", "a", "an", "my", "i", "on", "it", "be", "with", "from", "this",
        "في", "من", "على", "ما", "هل", "كيف", "عن", "الى", "إلى", "ou", "et", "le", "la", "du", "de", "en", "un"}
STRONG = {"activity", "place", "zone", "ban_category", "service"}   # what makes a result specific to the question
# A question about one of AFI's services or about a procedure (D-BF22, D-BF23): AFI's own Q&A (kb_qa) answers it
# best, so for Afifa a kb_qa chunk then counts one group more and comes first among equals (PR-P2).
SERVICE_TOPICS = {"documents", "procedure", "contact", "company_creation", "investment_declaration"}


def is_service_question(groups):
    return any(k == "service" or (k == "topic" and v in SERVICE_TOPICS) for k, v in groups)


def _tokens(text):
    out = []
    for t in re.findall(r"[\w؀-ۿ]+", norm(text).replace("'", " ").replace("’", " ")):
        if len(t) >= 3 and t not in STOP:
            out.append(t)
    return out


def _tsq(terms):
    toks = set()
    for term in terms:
        ws = _tokens(term)
        if not ws:
            continue
        # a multi-word label must match as a phrase-ish AND; a single word may match plurals by prefix
        parts = [w + ":*" if len(w) >= 6 else w for w in ws]
        toks.add("(" + " & ".join(parts) + ")" if len(parts) > 1 else parts[0])
    return " | ".join(sorted(toks))


def expand(cur, query):
    """-> {(kind, key): [labels in every language]}, leftover query words"""
    q = " " + " ".join(re.findall(r"[\w؀-ۿ]+", norm(query))) + " "
    cur.execute("SELECT kind, key, text FROM territory.labels")
    rows = cur.fetchall()
    hits, covered = set(), set()
    for r in rows:
        t = " ".join(re.findall(r"[\w؀-ۿ]+", norm(r["text"])))
        if len(t) >= 3 and f" {t} " in q:                      # whole words only ("lot" never matches "pilot")
            hits.add((r["kind"], r["key"]))
            covered.update(t.split())
    for kind, key in list(hits):                               # an activity also pulls its ban-category labels
        if kind == "activity":
            cur.execute("SELECT ban_category FROM territory.activities WHERE code=%s", (key,))
            b = cur.fetchone()
            if b and b["ban_category"]:
                hits.add(("ban_category", b["ban_category"]))
    groups = {h: sorted({r["text"] for r in rows if (r["kind"], r["key"]) == h}) for h in hits}
    leftover = [w for w in _tokens(query) if w not in covered]
    return groups, leftover


# Reject stale JORT chunks even before the index is rebuilt. The article's current
# verification state is authoritative, not the possibly outdated chunk flag.
SAFE_JORT = """NOT EXISTS (
    SELECT 1 FROM legal.articles a JOIN legal.texts t ON t.id = a.text_id
    WHERE knowledge.chunks.doc_kind = 'legal_article' AND knowledge.chunks.doc_ref = a.id::text
      AND t.scope = 'jort' AND (a.verified IS NOT TRUE OR a.valid_to IS NOT NULL))"""


def _vector_hits(cur, query, agent, limit, code_zone=None):
    provider, model = setting("EMBED_PROVIDER", "none"), setting("EMBED_MODEL", "")
    if provider == "none":
        return []
    cur.execute("SELECT 1 FROM knowledge.chunks WHERE model_name = %s LIMIT 1", (model,))
    if not cur.fetchone():
        return []
    from .embed import PROVIDERS
    vec = PROVIDERS[provider]([query], model)[0]
    cur.execute(f"""SELECT id FROM knowledge.chunks WHERE model_name = %s
                     AND (%s::text IS NULL OR %s = ANY(agents))
                     AND (%s::text IS NULL OR code_zone IS NULL OR code_zone = %s)
                     AND {SAFE_JORT}
                   ORDER BY embedding <=> %s::vector LIMIT %s""",
                (model, agent, agent, code_zone, code_zone, "[" + ",".join(f"{x:.6f}" for x in vec) + "]", limit))
    return [r["id"] for r in cur.fetchall()]


# "article 72", "art. 50", "l'article 104", "الفصل 72": the question names an article number (A-BF17)
ARTICLE_RE = re.compile(r"(?:\barticles?|\bart\.?|الفصل|فصل)\s*(?:n°\s*|عدد\s*)?(\d{1,3})\b", re.IGNORECASE)


def article_numbers(query):
    return sorted({m.group(1) for m in ARTICLE_RE.finditer(query or "")}, key=int)


def _article_hits(cur, numbers, agent, kinds, code_zone, limit):
    """Chunks of the legal articles (then rules) whose article number the question names: these come first."""
    if not numbers:
        return []
    cur.execute(f"""SELECT {COLS} FROM knowledge.chunks
                    WHERE ((doc_kind = 'legal_article' AND doc_ref IN (
                              SELECT a.id::text FROM legal.articles a WHERE a.number = ANY(%s) AND a.valid_to IS NULL))
                        OR (doc_kind = 'legal_rule' AND doc_ref IN (
                              SELECT r.id FROM legal.rules r JOIN legal.articles a ON a.id = r.article_id
                              WHERE a.number = ANY(%s))))
                      AND (%s::text IS NULL OR %s = ANY(agents))
                      AND (%s::text[] IS NULL OR doc_kind = ANY(%s))
                      AND (%s::text IS NULL OR code_zone IS NULL OR code_zone = %s)
                      AND {SAFE_JORT}
                    ORDER BY (doc_kind = 'legal_article') DESC, doc_ref, id
                    LIMIT %s""",
                (numbers, numbers, agent, agent, kinds, kinds, code_zone, code_zone, limit))
    return cur.fetchall()


COLS = ("id, doc_kind, doc_ref, category, lang, text, title, citation, url, as_of, verified, fetched_at, "
        "code_zone, page, tool")


def search(query, agent=None, limit=8, kinds=None, code_zone=None):
    """agent: 'afifa' | 'afif' | None. kinds: e.g. ['legal_article', 'legal_rule'] to search the law only.
    code_zone: the zone the investor is looking at -> zone-spec chunks of OTHER zones are left out
    (general texts with no zone stay in). Each result's `tool` names the fixed tool for exact numbers."""
    with connect() as conn, conn.cursor() as cur:
        groups, leftover = expand(cur, query)
        weighted = [(2 if k[0] in STRONG else 1, _tsq(terms)) for k, terms in groups.items()]
        if leftover:
            weighted.append((1, _tsq(leftover)))
        weighted = [(w, q) for w, q in weighted if q]
        service = is_service_question(groups) and agent != "afif"
        ranked = []
        if weighted:
            any_q = " | ".join(f"({q})" for _, q in weighted)
            score = " + ".join(f"{w} * (tsv @@ to_tsquery('simple', %s))::int" for w, _ in weighted)
            if service:
                score += " + (doc_kind = 'kb_qa')::int"
            cur.execute(
                f"""SELECT {COLS}, ({score}) AS groups_matched,
                           ts_rank(tsv, to_tsquery('simple', %s), 1) AS rank
                    FROM knowledge.chunks
                    WHERE tsv @@ to_tsquery('simple', %s)
                      AND (%s::text IS NULL OR %s = ANY(agents))
                      AND (%s::text[] IS NULL OR doc_kind = ANY(%s))
                      AND (%s::text IS NULL OR code_zone IS NULL OR code_zone = %s)
                      AND {SAFE_JORT}
                    ORDER BY groups_matched DESC, (%s AND doc_kind = 'kb_qa') DESC,
                             (code_zone IS NOT NULL AND code_zone = %s) DESC,
                             -- same match: the more authoritative source first (law > AFI KB > web page)
                             CASE doc_kind WHEN 'legal_rule' THEN 0 WHEN 'legal_article' THEN 1 WHEN 'kb_qa' THEN 2
                                           WHEN 'official_page' THEN 3 ELSE 4 END, rank DESC
                    LIMIT %s""",
                [q for _, q in weighted] + [any_q, any_q, agent, agent, kinds, kinds, code_zone, code_zone, service,
                                            code_zone, limit * 3])
            ranked = cur.fetchall()
        vec_ids = _vector_hits(cur, query, agent, limit * 3, code_zone)
        if vec_ids:                                       # reciprocal rank fusion of text and vector results
            fused = {}
            for i, r in enumerate(ranked):
                fused[r["id"]] = fused.get(r["id"], 0) + 1 / (60 + i)
            for i, cid in enumerate(vec_ids):
                fused[cid] = fused.get(cid, 0) + 1 / (60 + i)
            ids = sorted(fused, key=fused.get, reverse=True)[:limit]
            cur.execute(f"SELECT {COLS} FROM knowledge.chunks WHERE id = ANY(%s) AND {SAFE_JORT}", (ids,))
            byid = {r["id"]: r for r in cur.fetchall()}
            ranked = [byid[i] for i in ids if i in byid and (not kinds or byid[i]["doc_kind"] in kinds)]
        numbers = article_numbers(query)
        named = _article_hits(cur, numbers, agent, kinds, code_zone, limit)
        if named:                                         # the named article first, then the rest without repeats
            seen = {r["id"] for r in named}
            ranked = named + [r for r in ranked if r["id"] not in seen]
        concepts = sorted(f"{k}:{v}" for k, v in groups) + [f"article:{n}" for n in numbers]
        out = [dict(r, concepts=concepts) for r in ranked[:limit]]
        _add_versions(cur, out)
        return out


VERSION_KEYS = ("legal_version", "in_force_from", "version_source", "stored_revision", "stored_from", "stored_to")


def _add_versions(cur, rows):
    """A-BF02 / Q15: legal passages carry the cited article's version fields (same names as the tools).
    legal_version / in_force_from = the law's own (None = unknown); stored_* = our copy only, never a legal version."""
    arts = [int(r["doc_ref"]) for r in rows if r["doc_kind"] == "legal_article"]
    rules = [r["doc_ref"] for r in rows if r["doc_kind"] == "legal_rule"]
    found = {}
    if arts or rules:
        cur.execute("""SELECT 'legal_article' AS kind, a.id::text AS ref, t.legal_version, t.in_force_from, t.version_source,
                              a.version AS stored_revision, a.valid_from AS stored_from, a.valid_to AS stored_to
                       FROM legal.articles a JOIN legal.texts t ON t.id = a.text_id WHERE a.id = ANY(%s)
                       UNION ALL
                       SELECT 'legal_rule', r.id, t.legal_version, t.in_force_from, t.version_source,
                              a.version, a.valid_from, a.valid_to
                       FROM legal.rules r LEFT JOIN legal.texts t ON t.id = r.text_id
                       LEFT JOIN legal.articles a ON a.id = r.article_id WHERE r.id = ANY(%s)""", (arts, rules))
        found = {(f.pop("kind"), f.pop("ref")): f for f in cur.fetchall()}
    for r in rows:
        if r["doc_kind"] in ("legal_article", "legal_rule"):
            r.update(found.get((r["doc_kind"], r["doc_ref"]), dict.fromkeys(VERSION_KEYS)))
