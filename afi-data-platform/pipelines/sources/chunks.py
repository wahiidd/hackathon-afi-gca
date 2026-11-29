"""Cut every long text into search chunks (knowledge.chunks), ready for a RAG.

Each chunk carries what an answer needs to cite it, with no extra join:
  title, citation (document + article), url (web page or original file), as_of (date the content was captured
  from its source, not our load date), verified (legal content checked by a person), lang (detected),
  code_zone (filter before searching), page (of the original PDF).
Numbers never come from a chunk: `tool` names the fixed tool (pipelines/core/tools.py, GET /tools/...) that returns
the exact value with its source. Rule chunks exist so a question finds the rule, not to be quoted for a figure.
Text is kept in its original language. Only institutional content is chunked (laws, zone specs and their rules,
official pages, AFI's KB, spec docs): user questions/needs and plot owners never enter this table.
The zone-spec chunks are an index copy cleaned of OCR noise; legal.articles keeps the text as is.
Vectors are added separately by `cli embed` with the model chosen later.
"""
import datetime as dt
import re
import urllib.parse

from ..core.db import RESOURCES_DIR, row_hash
from ..core.source import Source
from ..core.text import clean_ocr, detect_lang

MAX = 1200
MIN = 60            # shorter pieces (a lone heading) carry nothing to retrieve

def _rule_tool(kind, code_zone):
    """Which fixed tool gives the exact numbers of a rule (see pipelines/core/tools.py)."""
    if code_zone:
        return f"zone_rules?code_zone={code_zone}"
    return {"threshold": "procedure_for_amount", "deadline": "tender_deadlines", "penalty": "late_penalty",
            "procedure_step": "zone_details"}.get(kind)


KIND_FR = {
    "threshold": "Seuil de procédure (art. 50) : choix entre appel d'offres et procédure simplifiée",
    "deadline": "Délai de procédure (marchés publics)",
    "penalty": "Pénalités de retard",
    "procedure_step": "Étape de procédure",
    "zone_ban": "Activité interdite dans la zone",
    "zone_obligation": "Obligation de l'acquéreur : délai de clôture / construction",
    "zone_urbanism": "Règles d'urbanisme : COS, hauteur, CUF",
}


def split(text, size=MAX):
    text = " ".join((text or "").split())
    if len(text) <= size:
        return [text] if len(text) >= MIN else []
    parts, cur = [], ""
    for sent in re.split(r"(?<=[.!?؟;:])\s+", text):
        if len(cur) + len(sent) + 1 > size and cur:
            parts.append(cur)
            cur = ""
        while len(sent) > size:                    # very long sentence (OCR) -> hard cut
            parts.append(sent[:size])
            sent = sent[size:]
        cur = (cur + " " + sent).strip()
    if cur:
        parts.append(cur)
    return [p for p in parts if len(p) >= MIN]


def _params(p):
    return "; ".join(f"{k}: {v}" for k, v in (p or {}).items() if v not in (None, "", [], {}) and k != "excerpt")


class Src(Source):
    category = "knowledge"

    def fetch(self):
        return None

    def load(self, cur, _):
        sid, seen, changed = self.id, 0, 0
        wanted = []

        def add(**c):
            c["text"] = re.sub(r"[‎‏‪-‮⁦-⁩]", "", c["text"])   # invisible bidi marks
            c["lang"] = c.get("lang") if c.get("lang") in ("fr", "ar", "en") else (detect_lang(c["text"]) or "fr")
            wanted.append(c)

        # 1. legal articles (zone specs, laws, decree, AFI rules)
        cur.execute("""SELECT a.id, a.number, a.title, a.body, a.lang, a.subzone, a.verified, a.page, t.id AS text_id,
                              t.title AS ttitle, t.scope, t.kind AS tkind, t.location, t.url AS turl,
                              coalesce(t.in_force_from::timestamptz, t.fetched_at) AS as_of
                       FROM legal.articles a JOIN legal.texts t ON t.id=a.text_id
                       WHERE a.valid_to IS NULL AND (t.scope IS DISTINCT FROM 'jort' OR a.verified)""")
        for a in cur.fetchall():
            agents = ["afifa"] if a["scope"].startswith("zone:") or a["scope"] == "land" else ["afif", "afifa"]
            cite = f"{a['ttitle']} — {a['number']}" + (f" (zone {a['subzone']})" if a["subzone"] else "") \
                + (f", p. {a['page']}" if a["page"] and not str(a["number"]).startswith("p. ") else "")  # guides: number is the page
            if a['scope'] == 'jort':
                cite += f" — {a['location']} (extrait non vérifié ; consulter l'original)"
            head = cite + (f" : {a['title']}" if a["title"] else "")
            body = clean_ocr(a["body"]) if a["tkind"] == "zone_spec" else a["body"]
            zone = a["scope"][5:] if a["scope"].startswith("zone:") else None
            for part in split(body):
                add(kind="legal_article", ref=str(a["id"]), category="legal", agents=agents, lang=a["lang"],
                    text=f"{head}\n{part}", title=a["ttitle"], citation=cite, url=a["turl"] or a["location"], as_of=a["as_of"],
                    verified=a["verified"], code_zone=zone, page=a["page"],
                    tool=f"zone_rules?code_zone={zone}" if zone else None)

        # 2. legal rules: the machine values in words, so "seuil appel d'offres" or "délai clôture Kef" finds them
        cur.execute("""SELECT r.id, r.kind, r.scope, r.params, r.summary, r.verified, t.title AS ttitle, t.location, t.url AS turl,
                              coalesce(t.in_force_from::timestamptz, t.fetched_at, r.fetched_at) AS as_of, a.number, a.page,
                              z.name_fr, z.name_ar
                       FROM legal.rules r LEFT JOIN legal.texts t ON t.id=r.text_id
                       LEFT JOIN legal.articles a ON a.id=r.article_id
                       LEFT JOIN territory.zones z ON 'zone:'||z.code_zone = r.scope""")
        for r in cur.fetchall():
            zone = f" {r['name_fr']} ({r['name_ar']})" if r["name_fr"] else ""
            cite = (r["ttitle"] or r["id"]) + (f" — {r['number']}" if r["number"] else "")
            quote = (r["params"] or {}).get("excerpt")          # the article's own words ("tanneries et huileries")
            code = r["scope"][5:] if r["scope"].startswith("zone:") else None
            tool = _rule_tool(r["kind"], code)
            text = (f"{KIND_FR.get(r['kind'], r['kind'])}{zone} : {r['summary']}\n"
                    f"{_params(r['params'])}\n" + (f"Texte : « {quote} »\n" if quote else "")
                    + f"Source : {cite} (règle {r['id']})" + ("" if r["verified"] else " — non vérifié sur le PDF")
                    + (f"\nChiffres exacts : outil {tool.split('?')[0]} (ne pas recopier les chiffres de ce passage)"
                       if tool else ""))
            add(kind="legal_rule", ref=r["id"], category="legal",
                agents=["afifa"] if r["scope"].startswith("zone:") else ["afif", "afifa"], lang="fr", text=text,
                title=r["ttitle"], citation=cite + (f", p. {r['page']}" if r["page"] else ""), url=r["turl"] or r["location"],
                as_of=r["as_of"], verified=r["verified"], code_zone=code, page=r["page"], tool=tool)

        # 3. official pages (as_of = when the text was read on the site)
        # agents = the agents of the source that read the page (ONMP is for Afif; the dump's pages for Afifa)
        cur.execute("""SELECT p.id, p.site, p.url, p.title, p.content, p.lang, coalesce(p.captured_at, p.fetched_at) AS as_of,
                              coalesce(s.agents, '{afifa}') AS agents
                       FROM knowledge.official_pages p LEFT JOIN meta.sources s ON s.id = p.source_id
                       WHERE p.site NOT LIKE 'announce:%%'""")
        for p in cur.fetchall():
            title = (p["title"] or "").strip()
            if len(title) < 12:                       # empty or just the site name ("HAICOP"): add the page path
                path = urllib.parse.unquote(urllib.parse.urlparse(p["url"]).path).strip("/").replace("/", " › ")
                title = f"{title or (p['site'] or '').upper()} — {path or 'accueil'}"
            for part in split(p["content"]):
                add(kind="official_page", ref=str(p["id"]), category="knowledge", agents=list(p["agents"]),
                    lang=p["lang"], text=f"{title}\n{part}", title=title,
                    citation=f"{(p['site'] or '').upper()} — {title}", url=p["url"], as_of=p["as_of"], verified=None)

        # 4. AFI's knowledge base (lang 'toutes' = "for every language": the actual language is detected)
        cur.execute("""SELECT k.id, k.question, k.answer, k.lang, coalesce(k.updated_at, k.fetched_at) AS as_of
                       FROM knowledge.kb_qa k WHERE k.active""")
        for k in cur.fetchall():
            add(kind="kb_qa", ref=str(k["id"]), category="knowledge", agents=["afifa"], lang=k["lang"],
                text=f"Q: {k['question']}\nR: {k['answer']}", title=k["question"],
                citation=f"Base de connaissances AFI n° {k['id']}", url=None, as_of=k["as_of"], verified=None)

        # 5. procurement spec documents (Afif)
        for name in ("06_marches_cahier_des_charges_assistant_ia.md", "05_marches_cahier_des_besoins_fonctionnels.md"):
            f = RESOURCES_DIR / "fr" / name
            if f.exists():
                mtime = dt.datetime.fromtimestamp(f.stat().st_mtime, dt.timezone.utc)
                for i, sec in enumerate(re.split(r"\n(?=#{2,3} )", f.read_text(encoding="utf-8"))):
                    head = sec.strip().splitlines()[0].lstrip("# ").strip() if sec.strip() else name
                    for part in split(sec):
                        add(kind="spec_doc", ref=f"{name}#{i}", category="knowledge", agents=["afif"], lang="fr",
                            text=part, title=head, citation=f"{name} — {head}", url=f"resources/fr/{name}",
                            as_of=mtime, verified=None)

        keep = set()
        for c in wanted:
            h = row_hash(c["text"])
            keep.add((c["kind"], c["ref"], h))
            seen += 1
            cur.execute("""INSERT INTO knowledge.chunks (doc_kind, doc_ref, category, agents, lang, text, hash, source_id,
                                                         title, citation, url, as_of, verified, code_zone, page, tool)
                           VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                           ON CONFLICT (doc_kind, doc_ref, hash) DO UPDATE SET
                             agents=EXCLUDED.agents, lang=EXCLUDED.lang, title=EXCLUDED.title, citation=EXCLUDED.citation,
                             url=EXCLUDED.url, as_of=EXCLUDED.as_of, verified=EXCLUDED.verified,
                             code_zone=EXCLUDED.code_zone, page=EXCLUDED.page, tool=EXCLUDED.tool
                           WHERE (knowledge.chunks.lang, knowledge.chunks.title, knowledge.chunks.citation,
                                  knowledge.chunks.url, knowledge.chunks.as_of, knowledge.chunks.verified, knowledge.chunks.agents,
                                  knowledge.chunks.code_zone, knowledge.chunks.page, knowledge.chunks.tool)
                             IS DISTINCT FROM (EXCLUDED.lang, EXCLUDED.title, EXCLUDED.citation, EXCLUDED.url,
                                  EXCLUDED.as_of, EXCLUDED.verified, EXCLUDED.agents,
                                  EXCLUDED.code_zone, EXCLUDED.page, EXCLUDED.tool)""",
                        (c["kind"], c["ref"], c["category"], c["agents"], c["lang"], c["text"], h, sid,
                         c["title"], c["citation"], c["url"], c["as_of"], c["verified"],
                         c.get("code_zone"), c.get("page"), c.get("tool")))
            changed += cur.rowcount
        # drop chunks whose source text changed or disappeared
        cur.execute("SELECT id, doc_kind, doc_ref, hash FROM knowledge.chunks")
        stale = [r["id"] for r in cur.fetchall() if (r["doc_kind"], r["doc_ref"], r["hash"]) not in keep]
        if stale:
            cur.execute("DELETE FROM knowledge.chunks WHERE id = ANY(%s)", (stale,))
            changed += len(stale)
        return seen, changed
