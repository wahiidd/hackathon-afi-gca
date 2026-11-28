"""afi.sql -> territory (zones, lots, shapes, amenities, services, documents) + knowledge (KB, pages, questions, needs).

Personal data split: owner / contract / investor columns go to territory.lots_private only.
Questions and needs are anonymised before insert.
"""
import datetime as dt
import json

from ..core import anonymise
from ..core.db import AFI_SOURCE_DIR, ROOT, upsert
from ..core.mysqldump import read_dump
from ..core.source import Source


def _num(v):
    if v in (None, "", "-"):
        return None
    try:
        return float(str(v).replace(",", "."))
    except ValueError:
        return None


def _int(v):
    n = _num(v)
    return int(n) if n is not None else None


def _bool(v):
    return None if v is None else str(v) not in ("0", "", "False")


def _date(v):
    if not v or str(v).startswith("0000"):
        return None
    try:
        return dt.date.fromisoformat(str(v)[:10])
    except ValueError:
        return None


def _ts(v):
    if not v or str(v).startswith("0000"):
        return None
    try:
        return dt.datetime.fromisoformat(str(v)).replace(tzinfo=dt.timezone.utc)   # dump: SET time_zone = "+00:00"
    except ValueError:
        return None


_FR_MONTHS = {"janv": 1, "févr": 2, "fevr": 2, "mars": 3, "avr": 4, "mai": 5, "juin": 6, "juil": 7, "août": 8,
              "aout": 8, "sept": 9, "oct": 10, "nov": 11, "déc": 12, "dec": 12}


def dump_date(path):
    """phpMyAdmin header 'Généré le : ven. 13 nov. 2026 à 08:10' -> datetime (Tunis time)."""
    import re
    with open(path, encoding="utf-8") as f:
        head = "".join(next(f, "") for _ in range(15))
    m = re.search(r"G[ée]n[ée]r[ée] le\s*:\s*\S+\s+(\d{1,2})\s+([^\s.]+)\.?\s+(\d{4})\s+[àa]\s+(\d{1,2}):(\d{2})", head)
    if not m or m.group(2).lower() not in _FR_MONTHS:
        return None
    d, mon, y, hh, mm = m.groups()
    return dt.datetime(int(y), _FR_MONTHS[mon.lower()], int(d), int(hh), int(mm), tzinfo=dt.timezone(dt.timedelta(hours=1)))


def _json(v):
    if v in (None, ""):
        return None
    try:
        return json.loads(v)
    except (TypeError, ValueError):
        return {"raw": v}


def _clean_json(o):
    if isinstance(o, str):
        return anonymise.clean(o)
    if isinstance(o, list):
        return [_clean_json(x) for x in o]
    if isinstance(o, dict):
        return {k: _clean_json(v) for k, v in o.items()}
    return o


def _coords(s):
    pts = []
    for tok in (s or "").split():
        p = tok.split(",")
        if len(p) >= 2:
            try:
                pts.append((float(p[0]), float(p[1])))
            except ValueError:
                pass
    return pts


def kb_corrections():
    """seed/kb_corrections.yaml: sourced fixes of obvious errors in AFI's knowledge base (e.g. a reversed phone)."""
    import yaml
    path = ROOT / "seed" / "kb_corrections.yaml"
    return yaml.safe_load(path.read_text(encoding="utf-8"))["corrections"] if path.exists() else []


def correct_kb(kb_id, answer, fixes):
    for f in fixes:
        if f["id"] == kb_id and answer and f["find"] in answer:
            answer = answer.replace(f["find"], f["replace"])
    return answer


class Src(Source):
    category = "territory"

    def fetch(self):
        path = AFI_SOURCE_DIR / self.conf["location"]
        self.data_as_of = dump_date(path)          # "Généré le : ven. 13 nov. 2026 à 08:10" in the header
        tables = {}
        for table, row in read_dump(path):
            tables.setdefault(table, []).append(row)
        return tables

    def load(self, cur, t):
        sid, seen, changed = self.id, 0, 0

        def up(table, key, row):
            nonlocal seen, changed
            seen += 1
            changed += upsert(cur, table, key, row, sid)

        for z in t.get("zones", []):
            lon, lat = _num(z.get("zone_long")), _num(z.get("zone_lat"))
            row = dict(code_zone=str(z["code_zone"]), name_ar=z.get("zone_libelle_arabe"), name_fr=z.get("zone_libelle_francais"),
                       gouv_id=_int(z.get("gouv_id")), dirreg_id=_int(z.get("dirreg_id")), zone_type=_int(z.get("zone_type")),
                       niveau_id=_int(z.get("niveau_id")), area_total_m2=_num(z.get("zone_sup_total")),
                       area_developed_m2=_num(z.get("zone_sup_amenager")), regional_dev=_bool(z.get("zone_devReg")),
                       price_m2=_num(z.get("prixunitaire")), price_private=_num(z.get("zone_prix_prive")),
                       price_rate=_num(z.get("zone_prix_taux")), shown_on_map=_bool(z.get("zone_show")),
                       sanitised=_bool(z.get("zone_assainie")), sanitised_year=_int(z.get("annee_assainissement")),
                       created_label=z.get("datecreation"))
            up("territory.zones", "code_zone", row)
            if lon and lat:
                cur.execute("UPDATE territory.zones SET location = ST_SetSRID(ST_MakePoint(%s,%s),4326) WHERE code_zone=%s",
                            (lon, lat, row["code_zone"]))

        for lo in t.get("lots", []):
            pub = dict(lot_id=int(lo["LOT_ID"]), code_zone=str(lo["ZONE_ID"]), lot_num=lo.get("LOT_NUM"),
                       lot_count=_int(lo.get("LOT_NBR")), file_ref=lo.get("LOT_DOSSIER"),
                       area_lotted_m2=_num(lo.get("LOT_SUP_LOTIS")), area_staked_m2=_num(lo.get("LOT_SUP_PIQ")),
                       area_sold_m2=_num(lo.get("LOT_SUP_VENDU")), nature=_int(lo.get("LOT_NATURE")),
                       state_init=_int(lo.get("LOT_ETAT_INIT")), state=_int(lo.get("LOT_ETAT")),
                       stage=_int(lo.get("LOT_ETAPE")), valid=_int(lo.get("LOT_VALID")),
                       project_sector=(lo.get("LOT_PROJET") or None), release_done=_bool(lo.get("MAIN_LEVEE")),
                       otc_num=lo.get("LOT_NUM_OTC"), otc_area_m2=_num(lo.get("LOT_SUP_OTC")))
            up("territory.lots", "lot_id", pub)
            priv = dict(lot_id=pub["lot_id"], owner_name=lo.get("LOT_PROMOTEUR") or None,
                        investor_id=(str(lo["LOT_INV_ID"]) if lo.get("LOT_INV_ID") is not None else None),
                        contract_date=_date(lo.get("LOT_CONTRAT_DATE")), contract_ref=lo.get("LOT_CONTRAT_REF") or None,
                        release_date=_date(lo.get("MAIN_LEVEE_DATE")))
            up("territory.lots_private", "lot_id", priv)

        # shapes: replace all rows (no natural key in the dump)
        cur.execute("DELETE FROM territory.lot_shapes WHERE source_id = %s", (sid,))
        for k in t.get("lots_kml", []):
            pts = _coords(k.get("LOT_COORDINATES"))
            if len(pts) < 3:
                continue
            if pts[0] != pts[-1]:
                pts.append(pts[0])
            wkt = "POLYGON((" + ", ".join(f"{x} {y}" for x, y in pts) + "))"
            cur.execute(
                """INSERT INTO territory.lot_shapes (code_zone, lot_num, geom, source_id, hash)
                   VALUES (%s, %s, ST_MakeValid(ST_GeomFromText(%s, 4326)), %s, md5(%s))""",
                (str(k["ZONE_ID"]), (k.get("LOT_NUM") or "").strip() or None, wkt, sid, wkt))
            seen += 1
            changed += 1
        cur.execute("""UPDATE territory.lot_shapes SET centroid = ST_PointOnSurface(geom), bbox = Box2D(geom),
                       area_m2 = round(ST_Area(geom::geography)::numeric, 1) WHERE source_id = %s""", (sid,))

        for a in t.get("zone_commodites", []):
            up("territory.amenities", "id", dict(id=int(a["id"]), code_zone=str(a["code_zone"]), com_id=_int(a.get("com_id")),
                                                label_ar=a.get("zc_libelle_arabe"), label_fr=a.get("zc_libelle_francais"),
                                                distance=_num(a.get("zc_distance")), unit=a.get("zc_unite"),
                                                value_text=a.get("value")))
        cur.execute("SELECT id FROM territory.services WHERE source_id = 'osm_services'")
        live = {r["id"] for r in cur.fetchall()}         # refreshed from OpenStreetMap since: newer than the dump
        for s in t.get("zone_services", []):
            if int(s["id"]) in live:
                continue
            up("territory.services", "id", dict(id=int(s["id"]), code_zone=str(s["code_zone"]), category=s.get("categorie"),
                                               name=s.get("nom"), distance_km=_num(s.get("distance_km")),
                                               origin=s.get("source")))
            if s.get("lat") and s.get("lng"):
                cur.execute("UPDATE territory.services SET location = ST_SetSRID(ST_MakePoint(%s,%s),4326) WHERE id=%s",
                            (_num(s["lng"]), _num(s["lat"]), int(s["id"])))
        for d in t.get("zone_documents", []):
            up("territory.zone_documents", "id", dict(id=int(d["id"]), code_zone=str(d["zone_id"]), doc_type=d.get("type"),
                                                     file_path=d.get("fichier"), original_name=d.get("nom_original")))

        fixes = kb_corrections()
        for k in t.get("chatbot_connaissances", []):
            up("knowledge.kb_qa", "id", dict(id=int(k["id"]), question=k.get("question"),       # AFI-authored content: kept as is
                                            answer=correct_kb(int(k["id"]), k.get("reponse"), fixes),  # except seed fixes keywords=k.get("mots_cles"),
                                            lang=k.get("lang"), direct_answer=_bool(k.get("reponse_directe")),
                                            active=_bool(k.get("actif")), uses=_int(k.get("nb_utilisations")),
                                            source_log_id=_int(k.get("source_log_id")),
                                            updated_at=_ts(k.get("updated_at") or k.get("created_at"))))
        for p in t.get("chatbot_sources", []):
            seen += 1
            h = anonymise.session_key((p.get("contenu") or "") + (p.get("titre") or ""))
            # captured_at = when AFI's crawler read the page (row date, else the dump date), never "now"
            captured = _ts(p.get("updated_at") or p.get("created_at")) or self.data_as_of
            cur.execute(
                """INSERT INTO knowledge.official_pages (site, url, title, content, lang, hash, source_id, fetched_at, captured_at)
                   VALUES (%s,%s,%s,%s,'fr',%s,%s,now(),%s)
                   ON CONFLICT (url) DO UPDATE SET title=EXCLUDED.title, content=EXCLUDED.content, hash=EXCLUDED.hash,
                     changed_at=now(), fetched_at=now(), captured_at=EXCLUDED.captured_at
                   WHERE knowledge.official_pages.captured_at IS NULL
                      OR (knowledge.official_pages.hash IS DISTINCT FROM EXCLUDED.hash
                          AND knowledge.official_pages.captured_at <= EXCLUDED.captured_at)""",
                (p.get("source"), p.get("url"), p.get("titre"), p.get("contenu"), h, sid, captured))
            changed += cur.rowcount
        for q in t.get("chatbot_logs", []):
            up("knowledge.questions", "id", dict(id=int(q["id"]), session_key=anonymise.session_key(q.get("session_id")),
                                                question=anonymise.clean(q.get("question")),
                                                answer=anonymise.clean(q.get("answer")), lang=q.get("lang"),
                                                provider=q.get("provider"), success=_bool(q.get("success")),
                                                flagged_incomplete=_bool(q.get("flagged_as_incomplete")),
                                                handled=_bool(q.get("traite")), rating=q.get("avis"),
                                                rating_comment=anonymise.clean(q.get("avis_commentaire")),
                                                asked_at=q.get("created_at")))
        for b in t.get("chatbot_besoins", []):
            up("knowledge.needs", "id", dict(id=int(b["id"]), session_key=anonymise.session_key(b.get("session_id")),
                                            places=_json(b.get("lieux")), area_m2=_num(b.get("superficie")),
                                            sectors=_json(b.get("secteurs")), budget=_num(b.get("budget")),
                                            questions=_clean_json(_json(b.get("questions"))),
                                            analysis=_clean_json(_json(b.get("analyse"))), lang=b.get("langue"),
                                            last_activity=b.get("derniere_activite")))
        return seen, changed
