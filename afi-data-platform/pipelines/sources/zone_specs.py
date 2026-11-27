"""23 zone specifications -> legal.texts (one per zone), legal.articles (as is, OCR), legal.rules
(zone_ban per activity category, zone_obligation fence/build deadlines, zone_urbanism COS/height/CUF).

OCR text comes from the cache resources/_ocr_raw/<pdf stem>.txt (Tesseract fra+ara, done once).
New PDFs dropped in inbox/ are OCR'd by inbox_scan before this runs. Everything is verified=false unless
seed/zone_specs.yaml has a `verified:` block for the zone (values checked by a person on the PDF images).
"""
import re

import yaml

from ..core.db import AFI_SOURCE_DIR, RESOURCES_DIR, ROOT, upsert
from ..core.source import Source
from .legal_seed import upsert_article

HEAD = re.compile(r"^\s*(?:\S{1,3}\s+)?(?:Article|ARTICLE|Art\.)\s*(Premier|premier|1er|\d+)\s*[:\-—–.]?\s*(.*)$")
SUB = re.compile(r"(?:ZONE|Zone|zone)\s*[«\"“(]?\s*([A-F])\s*[»\"”)]", re.U)
TITRE = re.compile(r"^\s*TITRE\s+([IVX]+)", re.I)
TAGS = {
    "forbidden": r"interdit", "allowed": r"autoris", "cos": r"occupation du sol|C\.?O\.?S", "cuf": r"utilisation fonci|C\.?U\.?F",
    "height": r"hauteur", "setback_roads": r"rapport aux voies", "setback_limits": r"limites s[ée]paratives",
    "plot_area": r"surfaces? des parcelles|superficie", "parking": r"stationnement", "open_space": r"espaces libres|espaces verts",
    "deadlines": r"d[ée]lai|d[ée]ch[ée]ance|prolongation", "use_change": r"affectation|changement d.activit",
    "nuisance": r"nuisance|pollution|rejet", "fence": r"cl[ôo]ture",
}
# activity categories detected inside "forbidden" articles (must match territory.activities.ban_category)
BAN_RX = {
    "tannery": r"tanneri", "oil_mill": r"huileri", "concrete_plant": r"centrales? [àa] b[ée]ton",
    "quarry": r"carri[èe]re|sabli[èe]re", "scrap_waste": r"ferraille|d[ée]chets", "vehicle_repair": r"r[ée]paration de v[ée]hicules",
    "housing": r"usage d.habitation|b[âa]timents [àa] usage d.habitation", "commerce": r"[ée]tablissements commerciaux",
    "storage": r"stockage, de d[ée]p[ôo]t ou d.entrep[ôo]t",
}


def split_articles(text):
    arts, cur, sub, titre, page = [], None, None, None, None
    for ln in text.splitlines():
        pm = re.match(r"=== PAGE (\d+)", ln)
        if pm:
            page = int(pm.group(1))
        t = TITRE.match(ln)
        if t:
            titre = t.group(1).upper()
        m = SUB.search(ln)
        if m and ("REGLEMENT" in ln.upper() or "CHAPITRE" in ln.upper()):
            sub = m.group(1)
        h = HEAD.match(ln)
        if h:
            if cur:
                arts.append(cur)
            n = h.group(1)
            n = "1" if n.lower() in ("premier", "1er") else n
            cur = {"n": n, "title": h.group(2).strip(" .…"), "sub": sub, "titre": titre, "page": page, "lines": []}
        elif cur is not None and not ln.startswith("=== PAGE"):
            cur["lines"].append(ln)
    if cur:
        arts.append(cur)
    out = []
    for a in arts:
        body = " ".join(" ".join(a["lines"]).split())
        if len(body) < 120:                    # table-of-contents lines
            continue
        tags = [k for k, rx in TAGS.items() if re.search(rx, a["title"], re.I)]
        if not tags and re.search(r"d[ée]lai de .{0,40}(mois|ans?)", body, re.I):
            tags = ["deadlines"]
        if not tags and re.search(r"sont (?:également )?interdit", body, re.I):
            tags = ["forbidden"]
        out.append({"number": (f"Titre {a['titre']} art. {a['n']}" if a["titre"] else f"art. {a['n']}"),
                    "title": a["title"], "sub": a["sub"], "tags": tags, "body": body, "page": a["page"]})
    # make numbers unique per subzone (OCR can repeat headings)
    seen = {}
    for a in out:
        k = (a["number"], a["sub"])
        seen[k] = seen.get(k, 0) + 1
        if seen[k] > 1:
            a["number"] = f"{a['number']} ({seen[k]})"
    return out


class Src(Source):
    category = "legal"

    def fetch(self):
        pdf_dir = AFI_SOURCE_DIR / self.conf["location"]
        ocr_dir = RESOURCES_DIR / "_ocr_raw"
        curated = {z["code_zone"]: z for z in yaml.safe_load((ROOT / "seed" / "zone_specs.yaml").read_text(encoding="utf-8"))["zones"]}
        docs = []
        extra = ROOT / "inbox" / "zone_specs"                 # new specs dropped in inbox/ (see inbox_scan)
        pdfs = sorted(pdf_dir.glob("*.pdf")) + (sorted(extra.glob("*.pdf")) if extra.exists() else [])
        for pdf in pdfs:
            txt = ocr_dir / (pdf.stem + ".txt")
            if not txt.exists():
                raise FileNotFoundError(f"no OCR text for {pdf.name}: run inbox_scan (OCR) first")
            code = pdf.name.split("__")[0]
            docs.append({"code": code, "pdf": pdf, "text": txt.read_text(encoding="utf-8"), "curated": curated.get(code, {})})
        return docs

    def load(self, cur, docs):
        sid, seen, changed = self.id, 0, 0
        for d in docs:
            code, c = d["code"], d["curated"]
            text_id = f"zone-spec-{code}"
            year = c.get("year")
            changed += upsert(cur, "legal.texts", "id", dict(
                id=text_id, title=f"Cahier des charges de la zone {c.get('name', code)} ({year or '?'})", kind="zone_spec",
                rank=4, lang="fr", location=_rel(d["pdf"]),
                scope=f"zone:{code}"), sid)
            cur.execute("UPDATE territory.zone_documents SET supplied = true WHERE code_zone=%s AND doc_type ILIKE %s",
                        (code, "%cahier%"))
            arts = split_articles(d["text"])
            ids = []
            for a in arts:
                aid, ch = upsert_article(cur, sid, text_id, a["number"], a["title"], a["body"], "fr",
                                         verified=False, subzone=a["sub"], tags=a["tags"])
                cur.execute("UPDATE legal.articles SET page = %s WHERE id = %s AND page IS DISTINCT FROM %s",
                            (a["page"], aid, a["page"]))       # page of the PDF where the article starts
                ids.append((aid, a))
                seen += 1
                changed += ch
            # articles no longer produced by the split (e.g. after a parser fix) are closed, not deleted
            cur.execute("UPDATE legal.articles SET valid_to = current_date WHERE text_id=%s AND valid_to IS NULL "
                        "AND NOT (id = ANY(%s))", (text_id, [i for i, _ in ids]))
            cur.execute("DELETE FROM legal.rules WHERE source_id=%s AND scope=%s", (sid, f"zone:{code}"))

            def rule(rid, kind, params, summary, aid, verified=False):
                verified = bool(verified)
                cur.execute("""INSERT INTO legal.rules (id, kind, scope, params, summary, text_id, article_id, verified, source_id, hash)
                               VALUES (%s,%s,%s,%s::jsonb,%s,%s,%s,%s,%s,md5(%s))
                               ON CONFLICT (id) DO UPDATE SET params=EXCLUDED.params, summary=EXCLUDED.summary,
                                 article_id=EXCLUDED.article_id, verified=EXCLUDED.verified""",
                            (rid, kind, f"zone:{code}", _json(params), summary, text_id, aid, verified, sid, rid + summary))
                if verified and aid:            # the article a person read on the PDF is marked verified too
                    cur.execute("UPDATE legal.articles SET verified = true WHERE id = %s", (aid,))

            # bans: detected in forbidden-activity articles, per sub-zone
            found, non_industrial = {}, []
            for aid, a in ids:
                if "allowed" in a["tags"] and "forbidden" not in a["tags"]:
                    continue                      # "allowed under conditions" article (may mention one interdiction)
                if "forbidden" in a["tags"] or re.search(r"sont (?:également )?interdit", a["body"], re.I):
                    body = _forbidden_part(a["body"])
                    if re.search(r"toutes les activit[ée]s industrielles", body, re.I):
                        # "centre de vie" / services sub-zone: all industry is banned there, so its list
                        # (tanneries, oil mills...) says nothing about the industrial sub-zones
                        non_industrial.append(aid)
                        continue
                    for cat, rx in BAN_RX.items():
                        m = re.search(rx, body, re.I)
                        if m:
                            found.setdefault(cat, []).append(
                                (aid, a["sub"], body[max(0, m.start() - 160): m.end() + 80],
                                 bool(re.match(r"[^;.]{0,15}en dehors de", body[m.end():], re.I))))
            if c.get("bans_tannery_oil_mill") and not non_industrial and not ("oil_mill" in found and "tannery" in found):
                m = re.search(r"tanneries? et huileries?", d["text"], re.I)
                for cat in ("tannery", "oil_mill"):
                    found.setdefault(cat, [(None, None, m.group(0) if m else "curated: bans tanneries and oil mills", False)])
            ver = c.get("verified") or {}
            for cat, hits in found.items():
                aid, sub, excerpt, conditional = hits[0]
                subs = sorted({h[1] for h in hits if h[1]})
                rule(f"zone-{code}-ban-{cat}", "zone_ban",
                     {"category": cat, "subzones": subs or None, "conditional": conditional or None,
                      "excerpt": " ".join(excerpt.split())},
                     f"Activité interdite : {cat}" + (f" (sous-zones {', '.join(subs)})" if subs else "")
                     + (" (sauf dans certaines sous-zones)" if conditional else ""), aid, ver.get("bans"))
                changed += 1

            # obligations (curated values from the OCR)
            dl_aid = next((aid for aid, a in ids if {"deadlines", "fence"} & set(a["tags"])), None)
            if c.get("fence_months"):
                rule(f"zone-{code}-fence", "zone_obligation",
                     {"obligation": "fence", "months": c["fence_months"], "from": c.get("fence_from") or "contract",
                      "sanction": "déchéance (loi 91-37 / 97-31)"},
                     f"Clôture dans {c['fence_months']} mois", dl_aid, ver.get("deadlines"))
            if c.get("build_months"):
                rule(f"zone-{code}-build", "zone_obligation",
                     {"obligation": "build", "months": c["build_months"], "from": "contract",
                      "sanction": "déchéance (loi 91-37 / 97-31)"},
                     f"Construction dans {c['build_months']} mois", dl_aid, ver.get("deadlines"))
            urb_aid = next((aid for aid, a in ids if {"cos", "height", "cuf"} & set(a["tags"])), None)
            rule(f"zone-{code}-urbanism", "zone_urbanism",
                 {"cos": c.get("cos"), "height": c.get("height"), "cuf": c.get("cuf"), "note": c.get("note"),
                  "parking_min_pct_of_plot": 15, "open_space_min_pct": 50},
                 f"COS {c.get('cos')} · hauteur {c.get('height')} · CUF {c.get('cuf')}", urb_aid, ver.get("urbanism"))
        return seen, changed


def _rel(path):
    """Path of the original PDF relative to AFI's shared folder: the same on Windows and in Docker."""
    try:
        return "afi-shared/" + path.relative_to(AFI_SOURCE_DIR).as_posix()
    except ValueError:
        return "inbox/" + path.name


def _forbidden_part(body):
    """Keep only the 'forbidden' list: cut where the next 'allowed under conditions' list starts
    (Kef extension and Béni Khalled allow storage under conditions right after the ban list)."""
    i = re.search(r"interdit", body, re.I)
    m = re.search(r"autoris\w*\s+sous\s+conditions?", body[i.end():], re.I) if i else None
    return body[: i.end() + m.start()] if m else body


def _json(o):
    import json
    return json.dumps(o, ensure_ascii=False)
