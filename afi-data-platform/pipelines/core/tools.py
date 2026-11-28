"""Fixed-scope tools for the agents: every NUMBER an agent says comes from here, never from a RAG passage.

Each tool reads the agent-safe views and tables (public_lots / public_zones, legal.rules, procurement views), takes
a few typed arguments (no free SQL from the model), and returns JSON-ready dicts:

  {"tool": name, "data": ..., "sources": [{source_id, last_success, data_as_of, state}], "notes": [...]}

so the answer can always say where a figure comes from and how fresh it is.

Afifa:  search_zones, zone_details, zone_rules, exchange_rate, lot_shapes, score_inputs
Afif:   procedure_for_amount, tender_deadlines, late_penalty, tuneps_notices, onmp_watch
Both:   deadline, deadline_rules (deadline engine, A-ANX2), jort_watch
Exposed on the API as GET /tools/<name>?... (see scheduler.py) and callable from Python.
"""
import inspect
from decimal import Decimal

from .db import connect
from .score_inputs import resolve

AVAILABLE_NOTE = ("available plot = LOT_ETAPE 1 and LOT_NATURE 1: matches AFI's public map on 14 zones, "
                  "awaiting AFI's confirmation")


# A-BF02 / Q15: every cited article carries its version fields. legal_version and in_force_from are the law's own
# (NULL = unknown); stored_* only describe the platform's copy and must never be quoted as a legal version.
VERSION_COLS = """t.legal_version, t.in_force_from, a.version AS stored_revision, a.valid_from AS stored_from,
                  a.valid_to AS stored_to"""
VERSION_NOTE = ("legal_version null = the text's version is unknown: say so; stored_revision/stored_from/stored_to "
                "only count our own copies of the text, never quote them as the law's version or date")


def _version_note(*rules):
    """The note, when a cited rule has no known legal version."""
    return VERSION_NOTE if any(r and r.get("legal_version") is None for r in rules) else None


def _sources(cur, *ids):
    cur.execute("""SELECT source_id, last_success, data_as_of, state FROM meta.freshness
                   WHERE source_id = ANY(%s) ORDER BY source_id""", (list(ids),))
    return cur.fetchall()


def _out(cur, tool, data, source_ids, notes=()):
    return {"tool": tool, "data": data, "sources": _sources(cur, *source_ids), "notes": [n for n in notes if n]}


def _gouv_id(cur, governorate):
    """'Sfax', 'صفاقس', 20 -> AFI's gouv_id (via the multilingual place labels)."""
    if governorate is None or str(governorate).strip() == "":
        return None
    if str(governorate).isdigit():
        return int(governorate)
    p = resolve(cur, "place", str(governorate))
    if not p:
        raise LookupError(f"unknown governorate: {governorate}")
    cur.execute("""SELECT g.afi_gouv_id FROM territory.places pl
                   JOIN territory.places g ON g.kind = 'governorate' AND g.name_fr = pl.governorate
                   WHERE pl.name_fr = %s LIMIT 1""", (p["key"],))
    r = cur.fetchone()
    if not r or r["afi_gouv_id"] is None:
        raise LookupError(f"no AFI governorate for: {governorate}")
    return r["afi_gouv_id"]


def _activity(cur, activity):
    if not activity:
        return None
    a = resolve(cur, "activity", activity)
    if not a:
        raise LookupError(f"unknown activity: {activity} (add it to seed/vocabulary.yaml)")
    cur.execute("SELECT code, name_fr, name_ar, name_en, ban_category FROM territory.activities WHERE code=%s", (a["key"],))
    return cur.fetchone()


# --- Afifa ------------------------------------------------------------------------------------------
def search_zones(governorate=None, activity=None, min_area_m2=None, regional_dev=None, only_available=True,
                 near=None, limit=10):
    """Zones matching the investor's criteria, with available plots, price, aid status and the activity check.
    near: a place name ('Carthage', 'قرطاج') -> sorted by distance from it."""
    with connect() as conn, conn.cursor() as cur:
        gid = _gouv_id(cur, governorate)
        act = _activity(cur, activity)
        lon = lat = None
        if near:
            p = resolve(cur, "place", near)
            if not p:
                raise LookupError(f"unknown place: {near}")
            cur.execute("SELECT ST_X(location) lon, ST_Y(location) lat FROM territory.places WHERE name_fr=%s", (p["key"],))
            r = cur.fetchone()
            lon, lat = r["lon"], r["lat"]
        cur.execute(
            """SELECT z.code_zone, z.name_fr, z.name_ar, g.governorate_fr, g.governorate_ar, z.regional_dev, z.price_m2,
                      z.lots_available, z.largest_available_m2, z.has_zone_spec,
                      ST_Y(z.location) AS lat, ST_X(z.location) AS lon,
                      CASE WHEN %(lon)s::float IS NULL OR NOT territory.zone_location_ok(z.location) THEN NULL
                           ELSE round((ST_Distance(z.location::geography,
                                ST_SetSRID(ST_MakePoint(%(lon)s::float, %(lat)s::float), 4326)::geography) / 1000)::numeric, 1)
                      END AS distance_km,
                      b.id AS ban_rule, b.verified AS ban_verified, b.params->>'conditional' AS ban_conditional
               FROM territory.public_zones z
               JOIN territory.zone_governorates g USING (code_zone)
               LEFT JOIN legal.rules b ON b.kind = 'zone_ban' AND b.scope = 'zone:' || z.code_zone
                                       AND b.params->>'category' = %(ban)s
               WHERE (%(gid)s::int IS NULL OR z.gouv_id = %(gid)s)
                 AND (%(rd)s::boolean IS NULL OR z.regional_dev = %(rd)s)
                 AND (NOT %(only)s OR z.lots_available > 0)
                 AND (%(area)s::numeric IS NULL OR z.largest_available_m2 >= %(area)s)
               ORDER BY distance_km NULLS LAST, z.lots_available DESC NULLS LAST
               LIMIT %(limit)s""",
            {"gid": gid, "rd": regional_dev, "only": only_available, "area": min_area_m2, "ban": (act or {}).get("ban_category"),
             "lon": lon, "lat": lat, "limit": min(int(limit), 50)})
        rows = []
        for r in cur.fetchall():
            if act and act["ban_category"]:
                r["activity_check"] = ("banned" if r["ban_rule"] else
                                       "not banned in the zone spec" if r["has_zone_spec"] else "unknown: no zone spec")
            rows.append(r)
        return _out(cur, "search_zones", {"activity": act, "zones": rows}, ["afi_dump", "zone_specs", "vocabulary"],
                    [AVAILABLE_NOTE, "price_m2 null = no price in AFI's data: say you don't know, never estimate",
                     "activity_check 'banned' comes from the zone spec; call zone_rules for the article and page"
                     if act else None])


def zone_details(code_zone):
    """One zone for the map and the answer: figures, available plots (no owner), amenities, nearest services,
    the zone's rules in short, and the land procedure in regional-development zones."""
    with connect() as conn, conn.cursor() as cur:
        cur.execute("""SELECT z.code_zone, z.name_fr, z.name_ar, g.governorate_fr, g.governorate_ar, z.area_total_m2,
                              z.area_developed_m2, z.regional_dev, z.price_m2, z.lot_count, z.lots_available,
                              z.largest_available_m2, z.has_zone_spec, ST_Y(z.location) lat, ST_X(z.location) lon,
                              territory.zone_location_ok(z.location) AS location_ok, z.gouv_id,
                              ST_AsGeoJSON(m.extent::geometry)::json AS extent
                       FROM territory.public_zones z JOIN territory.zone_governorates g USING (code_zone)
                       LEFT JOIN territory.map_zones m USING (code_zone) WHERE z.code_zone = %s""", (str(code_zone),))
        zone = cur.fetchone()
        if not zone:
            raise LookupError(f"unknown zone: {code_zone}")
        cur.execute("""SELECT lot_id, lot_num, area_lotted_m2, project_sector FROM territory.public_lots
                       WHERE code_zone = %s AND available ORDER BY area_lotted_m2 DESC NULLS LAST""", (zone["code_zone"],))
        available = cur.fetchall()
        cur.execute("""SELECT label_fr, label_ar, value_text FROM territory.amenities WHERE code_zone = %s
                       ORDER BY id""", (zone["code_zone"],))
        amenities = cur.fetchall()
        cur.execute("""SELECT DISTINCT ON (category) category, name, distance_km, origin, source_id,
                              ST_Y(location) AS lat, ST_X(location) AS lon FROM territory.services
                       WHERE code_zone = %s ORDER BY category, distance_km NULLS LAST""", (zone["code_zone"],))
        services = cur.fetchall()
        cur.execute("""SELECT code, label, period, value, unit, derived, note FROM territory.region_indicators_latest
                       WHERE gouv_id = %s ORDER BY code""", (zone["gouv_id"],))
        region = cur.fetchall()
        cur.execute("""SELECT id, kind, summary, verified, params FROM legal.rules WHERE scope = %s ORDER BY kind, id""",
                    ("zone:" + zone["code_zone"],))
        rules = cur.fetchall()
        procedure = None
        if zone["regional_dev"]:
            cur.execute("""SELECT r.id, r.summary, r.params, t.title AS source FROM legal.rules r
                           LEFT JOIN legal.texts t ON t.id = r.text_id WHERE r.scope = 'land' ORDER BY r.id""")
            procedure = cur.fetchall()
        return _out(cur, "zone_details",
                    {"zone": zone, "available_lots": available, "amenities": amenities, "nearest_services": services,
                     "region_indicators": region, "rules": rules, "regional_dev_procedure": procedure},
                    ["afi_dump", "zone_specs", "legal_seed", "afi_map", "osm_services", "regional_indicators"],
                    [AVAILABLE_NOTE, "neighbours are shown by sector only (project_sector); owners are never available",
                     None if zone["location_ok"] or zone["lat"] is None else
                     "this zone's coordinates are wrong in AFI's data: do not place it on the map or quote distances",
                     "region_indicators: unemployment_rate is derived by us from INS active/employed population (2016)"
                     if region else None,
                     None if zone["has_zone_spec"] else "no zone spec on hand: activity bans and deadlines unknown"])


def zone_rules(code_zone, activity=None):
    """The zone spec's rules with their article, page and verification: bans, fence/build deadlines, urbanism.
    With an activity: is it banned here?"""
    with connect() as conn, conn.cursor() as cur:
        act = _activity(cur, activity)
        cur.execute("""SELECT r.id, r.kind, r.params, r.summary, r.verified, a.number AS article, a.page,
                              t.title AS document, t.location AS pdf, """ + VERSION_COLS + """
                       FROM legal.rules r LEFT JOIN legal.articles a ON a.id = r.article_id
                       LEFT JOIN legal.texts t ON t.id = r.text_id
                       WHERE r.scope = %s ORDER BY r.kind, r.id""", ("zone:" + str(code_zone),))
        rules = cur.fetchall()
        has_spec = bool(rules)
        out = {"code_zone": str(code_zone), "has_zone_spec": has_spec,
               "bans": [r for r in rules if r["kind"] == "zone_ban"],
               "deadlines": [r for r in rules if r["kind"] == "zone_obligation"],
               "urbanism": [r for r in rules if r["kind"] == "zone_urbanism"]}
        if act:
            ban = next((r for r in out["bans"] if r["params"].get("category") == act["ban_category"]), None)
            out["activity"] = act
            out["activity_check"] = ("banned" if ban else "not banned in the zone spec" if has_spec
                                     else "unknown: no zone spec")
            out["activity_rule"] = ban
        cur.execute("""SELECT id, subject, side_a, side_b FROM legal.conflicts
                       WHERE id = 'four-months-vs-zone-deadlines'""")
        conflict = cur.fetchone()
        return _out(cur, "zone_rules", out, ["zone_specs"],
                    ["verified = false: read from OCR, say 'check the original' and give the article and page",
                     f"known conflict to mention with deadlines: {conflict['subject']}" if conflict and out["deadlines"]
                     else None, _version_note(*rules)])


def exchange_rate(currency="EUR", amount_tnd=None, kind="interbank_avg"):
    """BCT average rate of a currency in TND (latest published day). kind: interbank_avg | manual_change.
    With amount_tnd: the same amount in that currency. Informative only, never a price commitment."""
    with connect() as conn, conn.cursor() as cur:
        cur.execute("""SELECT rate_date, kind, currency, name, unit, rate_tnd FROM knowledge.fx_rates_latest
                       WHERE currency = %s AND kind = %s""", (str(currency).upper(), kind))
        r = cur.fetchone()
        if not r:
            raise LookupError(f"no BCT rate for {currency} ({kind})")
        per_unit = Decimal(str(r["rate_tnd"])) / r["unit"]
        data = dict(r, tnd_per_1=round(per_unit, 6))
        if amount_tnd is not None:
            data["amount_tnd"] = Decimal(str(amount_tnd))
            data["amount_in_currency"] = round(Decimal(str(amount_tnd)) / per_unit, 2)
        return _out(cur, "exchange_rate", data, ["fx_rates"],
                    ["BCT average rate of the day shown (rate_date); banks apply their own rate: informative only"])


def lot_shapes(code_zone, only_available=False):
    """The zone's plots as a GeoJSON FeatureCollection for the map (polygons in WGS84, EPSG:4326).
    Properties: plot number, areas, available or not, sector of activity only. Never an owner, investor or contract.
    only_available: keep the available plots only."""
    with connect() as conn, conn.cursor() as cur:
        cur.execute("SELECT code_zone, name_fr, name_ar FROM territory.public_zones WHERE code_zone = %s",
                    (str(code_zone),))
        zone = cur.fetchone()
        if not zone:
            raise LookupError(f"unknown zone: {code_zone}")
        # Explicit public columns only: territory.lots_private is never joined here.
        cur.execute("""SELECT s.id AS shape_id, s.lot_num, l.lot_id, l.area_lotted_m2, l.area_staked_m2,
                              round(s.area_m2, 1) AS shape_area_m2, l.available, l.project_sector,
                              ST_AsGeoJSON(s.geom, 7)::json AS geometry,
                              ST_X(s.centroid) AS centroid_lon, ST_Y(s.centroid) AS centroid_lat
                       FROM territory.lot_shapes s
                       LEFT JOIN territory.public_lots l ON l.code_zone = s.code_zone AND l.lot_num = s.lot_num
                       WHERE s.code_zone = %s AND (NOT %s OR coalesce(l.available, false))
                       ORDER BY s.lot_num, s.id""", (zone["code_zone"], bool(only_available)))
        rows = cur.fetchall()
        features = [{"type": "Feature", "id": r["shape_id"], "geometry": r.pop("geometry"),
                     "properties": dict(r, matched_plot=r["lot_id"] is not None)} for r in rows]
        unmatched = sum(1 for f in features if not f["properties"]["matched_plot"])
        cur.execute("""SELECT ST_XMin(e) xmin, ST_YMin(e) ymin, ST_XMax(e) xmax, ST_YMax(e) ymax
                       FROM (SELECT ST_Extent(geom) e FROM territory.lot_shapes WHERE code_zone = %s) x""",
                    (zone["code_zone"],))
        b = cur.fetchone()
        fc = {"type": "FeatureCollection", "code_zone": zone["code_zone"], "name_fr": zone["name_fr"],
              "name_ar": zone["name_ar"], "only_available": bool(only_available), "count": len(features),
              "bbox": [b["xmin"], b["ymin"], b["xmax"], b["ymax"]] if b and b["xmin"] is not None else None,
              "features": features}
        return _out(cur, "lot_shapes", fc, ["afi_dump"],
                    [AVAILABLE_NOTE, "neighbours are shown by sector only (project_sector); owners are never available",
                     "no plot shapes for this zone in AFI's data: show the zone marker only" if not features
                     and not only_available else None,
                     f"{unmatched} shapes have no matching plot row (lot number not in AFI's plot table): "
                     "availability unknown for them" if unmatched else None])


def score_inputs(activity, place=None, code_zone=None, limit=10):
    """Inputs for the compatibility score between a project and a place (the formula is decided by the agent):
    the activity (ban category), the place (industrial or not), and the nearest AFI zones with ban, regional
    development, price, distance, available plots, zone spec on hand. place: a free-text place ('Carthage',
    'قرطاج'); or code_zone: an AFI zone. Nothing is combined into a score here."""
    if place and code_zone:
        raise ValueError("give place or code_zone, not both")
    limit = max(1, min(int(limit), 50))
    from .score_inputs import score_inputs as _inputs
    r = _inputs(activity, place, limit=limit, code_zone=code_zone)
    if r["activity"] is None:
        raise LookupError(f"unknown activity: {activity} (add it to seed/vocabulary.yaml)")
    if place and r["place"] is None:
        raise LookupError(f"unknown place: {place}")
    notes = list(r.pop("notes"))
    with connect() as conn, conn.cursor() as cur:
        return _out(cur, "score_inputs", r, ["afi_dump", "zone_specs", "vocabulary"],
                    notes + ["price_m2 null = no price in AFI's data: say you don't know, never estimate",
                             "distance_km null: the zone has no or wrong coordinates in AFI's data"
                             if any(c["distance_km"] is None for c in r["candidates"]) and r["place"] else None,
                             "banned comes from the zone spec; call zone_rules for the article and page"
                             if any(c["banned"] for c in r["candidates"]) else None])


# --- Afif -------------------------------------------------------------------------------------------
CATEGORIES = {"works": "art50-works", "it_studies_supplies": "art50-it", "supplies_other": "art50-supplies",
              "studies_other": "art50-studies"}


def procedure_for_amount(category, amount_tnd, tax="TTC"):
    """Art. 50 thresholds: which procedure for this purchase? category: works | it_studies_supplies |
    supplies_other | studies_other. Fixed rule, no AI guess; the HT/TTC question is flagged, never decided."""
    if category not in CATEGORIES:
        raise LookupError(f"category must be one of {sorted(CATEGORIES)}")
    amount = Decimal(str(amount_tnd))
    with connect() as conn, conn.cursor() as cur:
        cur.execute("""SELECT r.id, r.params, r.summary, r.verified, a.number AS article, t.title AS document,
                              """ + VERSION_COLS + """
                       FROM legal.rules r LEFT JOIN legal.articles a ON a.id = r.article_id
                       LEFT JOIN legal.texts t ON t.id = r.text_id WHERE r.id = %s""", (CATEGORIES[category],))
        rule = cur.fetchone()
        lo, hi = Decimal(str(rule["params"]["min"])), Decimal(str(rule["params"]["max"]))
        if amount > hi:
            procedure = "call_for_tenders"
        elif amount >= lo:
            procedure = "simplified"
        else:
            procedure = "below_simplified_range"
        cur.execute("SELECT id, subject, side_a, side_b FROM legal.conflicts WHERE id = 'plan-cost-tax'")
        conflict = cur.fetchone()
        return _out(cur, "procedure_for_amount",
                    {"category": category, "amount_tnd": amount, "tax": tax, "procedure": procedure,
                     "range_tnd": {"min": lo, "max": hi, "tax": rule["params"].get("tax")}, "rule": rule},
                    ["legal_seed"],
                    ["below_simplified_range: no rule for this case in our data, ask the procurement team"
                     if procedure == "below_simplified_range" else None,
                     f"thresholds are {rule['params'].get('tax')}; the amount given is {tax}: convert before comparing"
                     if tax != rule["params"].get("tax") else None,
                     f"open question: {conflict['subject']}" if conflict else None,
                     "article text is a summary from AFI's spec [06], not the JORT text" if not rule["verified"] else None,
                     _version_note(rule)])


def tender_deadlines(ref=None, row_no=None, code_zone=None, status=None, with_alerts=True):
    """Deadlines of the tracked tenders (J0, J60, J90, J120, alert J120-45, evaluation due), computed in SQL."""
    with connect() as conn, conn.cursor() as cur:
        cur.execute("""SELECT * FROM procurement.tender_deadlines
                       WHERE (%(ref)s::text IS NULL OR ref = %(ref)s) AND (%(row)s::int IS NULL OR row_no = %(row)s)
                         AND (%(zone)s::text IS NULL OR code_zone = %(zone)s)
                         AND (%(status)s::text IS NULL OR status = %(status)s)
                       ORDER BY row_no""", {"ref": ref, "row": row_no, "zone": code_zone, "status": status})
        rows = cur.fetchall()
        if with_alerts and rows:
            cur.execute("""SELECT tender_row, kind, due_date, rule_id, message FROM procurement.alerts
                           WHERE status = 'open' AND tender_row = ANY(%s) ORDER BY due_date""",
                        ([r["row_no"] for r in rows],))
            alerts = {}
            for a in cur.fetchall():
                alerts.setdefault(a["tender_row"], []).append(a)
            for r in rows:
                r["alerts"] = alerts.get(r["row_no"], [])
        cur.execute("SELECT subject, side_a, side_b FROM legal.conflicts WHERE id = 'eval-15-days'")
        conflict = cur.fetchone()
        return _out(cur, "tender_deadlines", rows, ["tender_tracker", "legal_seed"],
                    ["eval_due_calendar follows AFI's sheet; eval_due_working follows the DG note: show both "
                     f"({conflict['subject']})" if conflict else None,
                     "drafts for a person: Afif never notifies, approves or signs"])


def late_penalty(amount_ht, final_amount_ht, daily_rate, days_late):
    """Late penalty = daily_rate × amount HT × days, capped at 5 % of the final amount HT (AFI's rule).
    daily_rate as a number (0.001) or a fraction string ('1/1000'). A draft for a person to check."""
    if isinstance(daily_rate, str) and "/" in daily_rate:
        n, d = daily_rate.split("/")
        rate = Decimal(n) / Decimal(d)
    else:
        rate = Decimal(str(daily_rate))
    amount, final, days = Decimal(str(amount_ht)), Decimal(str(final_amount_ht)), int(days_late)
    with connect() as conn, conn.cursor() as cur:
        cur.execute("""SELECT r.id, r.params, r.summary, a.number AS article, t.title AS document, t.location,
                              """ + VERSION_COLS + """
                       FROM legal.rules r LEFT JOIN legal.articles a ON a.id = r.article_id
                       LEFT JOIN legal.texts t ON t.id = r.text_id WHERE r.id = 'penalty-late'""")
        rule = cur.fetchone()
        cap = final * Decimal(str(rule["params"]["cap_pct"])) / 100
        raw = rate * amount * days
        penalty = min(raw, cap)
        return _out(cur, "late_penalty",
                    {"penalty_tnd": round(penalty, 3), "uncapped_tnd": round(raw, 3), "cap_tnd": round(cap, 3),
                     "capped": raw > cap, "inputs": {"amount_ht": amount, "final_amount_ht": final,
                                                     "daily_rate": rate, "days_late": days}, "rule": rule},
                    ["legal_seed"],
                    ["draft only: a person checks the contract's own rate and validates before anything is applied",
                     _version_note(rule)])


def tuneps_notices(kind=None, ref=None, limit=20):
    """Public AFI TUNEPS notices; no staff names. kind: bid or consultation."""
    if kind not in (None, 'bid', 'consultation'):
        raise ValueError('kind must be bid or consultation')
    limit = max(1, min(int(limit), 100))
    with connect() as conn, conn.cursor() as cur:
        cur.execute("""SELECT kind, ref, mod_seq, tuneps_id, title_fr, title_ar, buyer, department,
                              published_at, receipt_start, receipt_end, opening_at, procedure_type,
                              business_kind, execution_place, financing, eval_method, bid_validity_days,
                              international, fetched_at
                       FROM procurement.tuneps_notices
                       WHERE (%s::text IS NULL OR kind=%s) AND (%s::text IS NULL OR ref=%s)
                       ORDER BY published_at DESC NULLS LAST, ref, mod_seq DESC LIMIT %s""",
                    (kind, kind, ref, ref, limit))
        return _out(cur, 'tuneps_notices', cur.fetchall(), ['tuneps_notices'],
                    ['Public notices only, not the internal tracker; results are limited and may be stale.',
                     'The anonymous TUNEPS portal API is undocumented and may change.'])


# ONMP / HAICOP portal (marchespublics.gov.tn), read from the pages the onmp_watch source keeps
ONMP_KINDS = (("/annonces/", "announcement"), ("/appels-doffres/", "tender"), ("/resultats/", "award"),
              ("/projets-annuels/", "annual_plan_project"), ("/legislation", "legal_texts"),
              ("/documentation", "legal_texts"), ("/avis-", "opinion"), ("/liste-dexclusion", "exclusion_list"),
              ("/guides-pour", "guide"), ("/faq", "faq"))
ONMP_LISTINGS = {"", "/fr", "/fr/annonces", "/fr/appels-doffres", "/fr/resultats", "/fr/projets-annuels"}
ONMP_BASELINE = 600            # seconds: pages first seen in the source's first run are the baseline, not news


def _onmp_kind(url):
    import urllib.parse
    path = urllib.parse.urlparse(url).path.rstrip("/")
    if path in ONMP_LISTINGS or "/inscription" in path or "/password" in path or path.endswith("/contact"):
        return "listing"                                            # index or account pages: never news
    return next((k for frag, k in ONMP_KINDS if frag in path), "page")


def _onmp_fields(content):
    """Public header fields of a portal page (title/object, reference, buyer, date, state); nothing else is read,
    so a winner's name or tax id on an award page never leaves the database."""
    import datetime as dt
    import re
    lines = [ln.strip() for ln in (content or "").splitlines() if ln.strip()]
    keys = [ln.rstrip(" :").strip().lower() for ln in lines]
    # skip the portal's sign-up banner ("Acheteur public ... S'inscrire / Fournisseur ... S'inscrire")
    start = max((i + 1 for i, k in enumerate(keys[:12]) if k == "s'inscrire"), default=0)

    def after(*labels):
        for i, k in enumerate(keys[start:], start):
            if k in labels and i + 1 < len(lines):
                return lines[i + 1]
        return None

    published = None
    raw = after("date de publication", "date de publication de l'avis")
    m = re.search(r"(\d{1,2})[./-](\d{1,2})[./-](\d{4})", raw or "")
    if m:
        try:
            published = dt.date(int(m[3]), int(m[2]), int(m[1]))
        except ValueError:
            published = None
    title = after("objet")
    if not title and "date de publication" in keys[start:]:      # annual plan project: title just above the date
        i = keys.index("date de publication", start)
        title = lines[i - 1] if i > start else None
    return {"title": title, "ref": after("numéro a.o", "id", "numéro projet"),
            "buyer": after("acheteur public"), "published_on": published,
            "portal_status": after("etat", "catégorie de résultat")}


def onmp_watch(since=None, kind=None, limit=20):
    """Legal and procurement watch on the ONMP/HAICOP portal (A-ANX1): what appeared or changed since a date.
    Each item: link, kind (announcement, tender, award, annual_plan_project, legal_texts, guide, faq, page),
    title, reference, buyer, publication date, detection date, change (new / changed), portal status and
    review status. If nothing: result 'no new publication detected'. since: YYYY-MM-DD (default: 7 days ago)."""
    import datetime as dt
    limit = max(1, min(int(limit), 100))
    try:
        since_d = dt.date.fromisoformat(str(since).strip()) if since else dt.date.today() - dt.timedelta(days=7)
    except ValueError:
        raise ValueError(f"since must be a date YYYY-MM-DD, got {since!r}") from None
    kinds = {k for _, k in ONMP_KINDS} | {"page"}
    if kind and kind not in kinds:
        raise ValueError(f"kind must be one of {sorted(kinds)}")
    with connect() as conn, conn.cursor() as cur:
        cur.execute("""SELECT min(first_seen) AS baseline_at, count(*) AS pages
                       FROM knowledge.official_pages WHERE site = 'onmp'""")
        base = cur.fetchone()
        cur.execute("""SELECT url, title, content, first_seen, changed_at,
                              CASE WHEN first_seen > %(base)s + make_interval(secs => %(grace)s)
                                        AND first_seen::date >= %(since)s THEN 'new'
                                   WHEN changed_at > first_seen + interval '1 minute'
                                        AND changed_at::date >= %(since)s THEN 'changed' END AS change
                       FROM knowledge.official_pages
                       WHERE site = 'onmp' AND %(base)s IS NOT NULL""",
                    {"base": base["baseline_at"], "grace": ONMP_BASELINE, "since": since_d})
        items = []
        for r in cur.fetchall():
            k = _onmp_kind(r["url"])
            if not r["change"] or k == "listing" or (kind and k != kind):
                continue
            f = _onmp_fields(r["content"])
            title = f["title"] or (r["title"] if r["title"] and r["title"].strip().upper() != "HAICOP" else None) \
                or next((ln.strip() for ln in (r["content"] or "").splitlines() if ln.strip()), "")[:160]
            items.append({"url": r["url"], "kind": k, "title": title, "ref": f["ref"], "buyer": f["buyer"],
                          "published_on": f["published_on"], "change": r["change"],
                          "detected_at": r["first_seen"] if r["change"] == "new" else r["changed_at"],
                          "portal_status": f["portal_status"], "review_status": "to_review"})
        items.sort(key=lambda x: x["detected_at"], reverse=True)
        cur.execute("SELECT last_success, state FROM meta.freshness WHERE source_id = 'onmp_watch'")
        fr = cur.fetchone() or {}
        data = {"since": since_d, "result": "new_items" if items else "no new publication detected",
                "count": len(items), "items": items[:limit], "watched_pages": base["pages"],
                "baseline_at": base["baseline_at"], "last_check": fr.get("last_success")}
        return _out(cur, "onmp_watch", data, ["onmp_watch"],
                    ["no new publication detected on the ONMP/HAICOP portal since " + since_d.isoformat()
                     if not items else None,
                     "never checked: the onmp_watch source has not run yet" if not base["baseline_at"] else None,
                     f"the watch is {fr.get('state')}: results may miss recent publications"
                     if fr.get("state") not in (None, "ok") else None,
                     "pages first seen in the first run are the baseline, never reported as new"
                     if base["baseline_at"] else None,
                     "the watch follows the pages linked from the portal's home page: not an exhaustive legal search",
                     "review_status to_review: a person checks each item before it is used as a legal source"])


def jort_watch(topic=None, limit=20):
    """List recent indexed JORT texts; topic is one of the watch topics."""
    topics = {'procurement', 'industrial_land', 'investment', 'regional_development', 'industry'}
    if topic and topic not in topics:
        raise ValueError('unknown JORT topic')
    limit = max(1, min(int(limit), 100))
    with connect() as conn, conn.cursor() as cur:
        cur.execute("""SELECT issue_year, issue_no, issue_date, row_no, ministry, title, doc_kind, topics,
                              relevant, text_id, fetched_at FROM legal.jort_texts
                       WHERE (%s::text IS NULL OR %s = ANY(topics))
                       ORDER BY issue_date DESC, row_no LIMIT %s""", (topic, topic, limit))
        return _out(cur, 'jort_watch', cur.fetchall(), ['jort'],
                    ['Title keyword watch covers only the latest five issues, not all relevant law.',
                     'PDF extraction is unverified; consult the official original, and do not infer effective dates.'])


# --- Deadline engine (A-ANX2) ------------------------------------------------------------------------
DEADLINE_KINDS = ("deadline", "zone_obligation")
# deadline rules = kind deadline / zone_obligation, plus procedure steps with a duration (the 4-month land rule)
DEADLINE_SQL = "(r.kind = ANY(%s) OR (r.kind = 'procedure_step' AND r.params ? 'months'))"


def _rule_unit(params):
    return "months" if "months" in params else params.get("unit", "calendar")


def _rule_n(params):
    return params["months"] if "months" in params else params.get("days")


def _deadline_rule(cur, rule_id):
    cur.execute("""SELECT r.id, r.kind, r.scope, r.params, r.summary, r.verified, a.number AS article,
                          t.id AS text_id, t.title AS document, t.kind AS document_kind, t.location
                   FROM legal.rules r LEFT JOIN legal.articles a ON a.id = r.article_id
                   LEFT JOIN legal.texts t ON t.id = r.text_id
                   WHERE r.id = %s AND """ + DEADLINE_SQL, (str(rule_id), list(DEADLINE_KINDS)))
    return cur.fetchone()


def _open_conflicts(cur, rule_id):
    cur.execute("""SELECT id, subject, side_a, side_b, rule_a, rule_b FROM legal.conflicts
                   WHERE status = 'open' AND %s IN (rule_a, rule_b) ORDER BY id""", (rule_id,))
    return cur.fetchall()


def _rule_status(rule, conflicts):
    if conflicts or rule["article"] is None:
        return "to_confirm"
    return "active"


def deadline_rules(scope=None):
    """The deadline rules the `deadline` tool knows: rule_id, duration, unit, trigger event, article, status.
    scope: procurement | zone:<code_zone> | land (default: all)."""
    with connect() as conn, conn.cursor() as cur:
        cur.execute("""SELECT r.id AS rule_id, r.kind, r.scope, r.params, r.summary, r.verified, a.number AS article,
                              t.title AS document
                       FROM legal.rules r LEFT JOIN legal.articles a ON a.id = r.article_id
                       LEFT JOIN legal.texts t ON t.id = r.text_id
                       WHERE """ + DEADLINE_SQL + """ AND (%s::text IS NULL OR r.scope = %s)
                       ORDER BY r.scope, r.id""", (list(DEADLINE_KINDS), scope, scope))
        rows = cur.fetchall()
        cur.execute("SELECT rule_a, rule_b FROM legal.conflicts WHERE status = 'open'")
        in_conflict = {x for c in cur.fetchall() for x in (c["rule_a"], c["rule_b"]) if x}
        for r in rows:
            p = r["params"]
            r.update(unit=_rule_unit(p), n=_rule_n(p), event=p.get("event") or p.get("from"),
                     direction=p.get("direction", "after"),
                     status="to_confirm" if r["rule_id"] in in_conflict or r["article"] is None else "active")
        return _out(cur, "deadline_rules", rows, ["legal_seed", "zone_specs"],
                    ["status to_confirm: the rule is in an open conflict or has no article; show it as such"])


def deadline(rule_id, trigger_date, unit_override=None):
    """Due date of a legal or internal deadline from its trigger date, with the calculation shown step by step.
    rule_id: from deadline_rules (e.g. deadline-art104-file). trigger_date: YYYY-MM-DD (the triggering event).
    unit_override: calendar | working, to show the other reading of a disputed rule; the rule's own unit is kept
    in the answer. Weekends and legal.holidays are skipped for working days; a calendar due date is never moved."""
    from . import deadlines as D
    start = D.parse_date(trigger_date)
    if unit_override not in (None, "", "calendar", "working"):
        raise ValueError("unit_override must be calendar or working")
    with connect() as conn, conn.cursor() as cur:
        rule = _deadline_rule(cur, rule_id)
        if not rule:
            raise LookupError(f"unknown deadline rule: {rule_id} (see the deadline_rules tool)")
        p = rule["params"]
        rule_unit = _rule_unit(p)
        unit = unit_override or rule_unit
        if unit_override and rule_unit == "months":
            raise ValueError("unit_override does not apply to a rule counted in months")
        cur.execute("SELECT day, name_fr, movable FROM legal.holidays ORDER BY day")
        hol_rows = cur.fetchall()
        holidays = {h["day"]: h["name_fr"] for h in hol_rows}
        movable = {h["day"] for h in hol_rows if h["movable"]}
        per_year = {}
        for h in hol_rows:
            per_year[h["day"].year] = per_year.get(h["day"].year, 0) + 1
        covered = {y for y, c in per_year.items() if c >= 10}        # a full year has 12+ holidays

        direction = p.get("direction", "after")
        milestones = []
        if p.get("milestones"):                                     # tracker: J0 = opening + 1, then J60/J90/J120
            j0 = start + D.dt.timedelta(days=int(p.get("j0_offset", 0)))
            milestones.append({"label": "J0", "due_date": j0})
            for m in p["milestones"]:
                milestones.append({"label": f"J{m}", "due_date": D.compute(j0, m, unit, holidays)[0]})
            if p.get("alert_before_j120"):
                milestones.append({"label": f"J120-{p['alert_before_j120']} alert",
                                   "due_date": D.compute(j0, 120 - int(p["alert_before_j120"]), unit, holidays)[0]})
            due, detail = D.compute(j0, max(p["milestones"]), unit, holidays)
            detail["j0"] = j0
        else:
            n = _rule_n(p)
            if n is None:
                raise LookupError(f"rule {rule_id} has no duration in its params")
            due, detail = D.compute(start, n, unit, holidays, direction)
        special = None
        if p.get("special_case_days"):
            special = D.compute(start, p["special_case_days"], unit, holidays, direction)[0]

        lo, hi = sorted((start, due))
        unknown_years = sorted({y for y in range(lo.year, hi.year + 1) if y not in covered})
        movable_in = sorted(d for d in movable if lo < d <= hi)
        conflicts = _open_conflicts(cur, rule["id"])
        status = _rule_status(rule, conflicts)                    # only the rule's own conflicts make it to_confirm
        if rule["kind"] == "zone_obligation":                    # zone clocks vs the 4-month land rule
            cur.execute("""SELECT id, subject, side_a, side_b, rule_a, rule_b FROM legal.conflicts
                           WHERE status = 'open' AND id = 'four-months-vs-zone-deadlines'""")
            conflicts += cur.fetchall()
        other = []
        for c in conflicts:
            oid = c["rule_b"] if c["rule_a"] == rule["id"] else c["rule_a"]
            o = _deadline_rule(cur, oid) if oid else None
            if o and _rule_n(o["params"]) is not None and _rule_unit(o["params"]) != "months":
                od = D.compute(start, _rule_n(o["params"]), _rule_unit(o["params"]), holidays,
                               o["params"].get("direction", "after"))[0]
                other.append({"conflict": c["id"], "subject": c["subject"], "side_a": c["side_a"],
                              "side_b": c["side_b"], "other_rule": oid, "other_unit": _rule_unit(o["params"]),
                              "other_due_date": od})
            else:
                other.append({"conflict": c["id"], "subject": c["subject"], "side_a": c["side_a"],
                              "side_b": c["side_b"], "other_rule": oid})
        data = {"rule_id": rule["id"], "trigger_date": start, "trigger_event": p.get("event") or p.get("from"),
                "direction": direction, "duration": _rule_n(p) if not p.get("milestones") else max(p["milestones"]),
                "unit": unit, "rule_unit": rule_unit, "due_date": due, "special_case_due_date": special,
                "milestones": milestones or None, "calculation": detail, "status": status,
                "verified": rule["verified"], "conflicts": other,
                "rule": {k: rule[k] for k in ("summary", "article", "document", "document_kind", "location",
                                              "scope", "params")}}
        return _out(cur, "deadline", data, ["legal_seed"] + (["zone_specs"] if rule["kind"] == "zone_obligation" else []),
                    [f"unit overridden: the rule itself counts {rule_unit} days" if unit_override and
                     unit_override != rule_unit else None,
                     *(f"open conflict, not decided: {c['subject']}"
                       + (" — show both due dates" if c.get("other_due_date") else "") for c in other),
                     "status to_confirm: no article for this rule in our data" if rule["article"] is None else None,
                     "article text is a summary, not the official JORT text: check the original"
                     if not rule["verified"] and rule["document_kind"] in ("law", "decree") else None,
                     "not verified on the original document: check it"
                     if not rule["verified"] and rule["document_kind"] not in ("law", "decree", "zone_spec") else None,
                     "read from the zone spec by OCR: check the original" if not rule["verified"]
                     and rule["kind"] == "zone_obligation" else None,
                     f"public holidays unknown for {', '.join(map(str, unknown_years))}: the count assumes none"
                     if unknown_years and unit == "working" else
                     f"public holidays unknown for {', '.join(map(str, unknown_years))}" if unknown_years else None,
                     "religious holidays in the period are estimates (lunar calendar): confirm with the official decree"
                     if movable_in and unit == "working" else None,
                     f"the due date falls on a non-working day ({detail['due_day_kind']}); no rule here says to move it"
                     if detail.get("due_day_kind") else None,
                     f"special case: {p['special_case_days']} days instead of {p.get('days')}"
                     if special else None,
                     "computed date for a person to check; the agent never notifies or decides"])

# --- HTTP arguments -> typed Python arguments (GET /tools/<name>?...) --------------------------------------
# Parameters whose default is None get their type here; the others take the type of their default.
PARAM_TYPES = {"min_area_m2": "number", "amount_tnd": "number", "amount_ht": "number", "final_amount_ht": "number",
               "days_late": "int", "row_no": "int", "limit": "int", "regional_dev": "bool", "only_available": "bool",
               "with_alerts": "bool"}
_BOOL = {"true": True, "1": True, "yes": True, "false": False, "0": False, "no": False}


def _typed(name, param, value):
    kind = PARAM_TYPES.get(param)
    default = inspect.signature(TOOLS[name]).parameters[param].default
    if kind is None and isinstance(default, bool):
        kind = "bool"
    elif kind is None and isinstance(default, int) and default is not inspect.Parameter.empty:
        kind = "int"
    v = value.strip()
    if kind == "bool":
        if v.lower() not in _BOOL:
            raise ValueError(f"{param} must be true or false, got {value!r}")
        return _BOOL[v.lower()]
    if kind == "int":
        try:
            return int(v)
        except ValueError:
            raise ValueError(f"{param} must be a whole number, got {value!r}") from None
    if kind == "number":
        try:
            n = Decimal(v)
        except ArithmeticError:
            raise ValueError(f"{param} must be a number, got {value!r}") from None
        if not n.is_finite():
            raise ValueError(f"{param} must be a finite number, got {value!r}")
        return n
    return value


def parse_args(name, items):
    """Query-string pairs -> keyword arguments for TOOLS[name], or ValueError with a message for the caller:
    unknown, repeated, missing or badly typed parameter. Empty values count as absent."""
    params = inspect.signature(TOOLS[name]).parameters
    args = {}
    for k, v in items:
        if k not in params:
            raise ValueError(f"unknown parameter for {name}: {k} (expected: {', '.join(params)})")
        if k in args:
            raise ValueError(f"parameter given twice for {name}: {k}")
        if v is None or str(v).strip() == "":
            continue
        args[k] = _typed(name, k, str(v))
    missing = [k for k, p in params.items() if p.default is inspect.Parameter.empty and k not in args]
    if missing:
        raise ValueError(f"missing parameter for {name}: {', '.join(missing)}")
    return args


def zone_lots_geojson(code_zone):
    """Plot outlines of one zone as GeoJSON for the map: number, area, availability. Never the owner."""
    with connect() as conn, conn.cursor() as cur:
        cur.execute("""SELECT s.lot_num, COALESCE(l.area_lotted_m2, s.area_m2) AS area_m2,
                              COALESCE(l.available, false) AS available, l.project_sector,
                              ST_AsGeoJSON(s.geom, 6)::json AS geometry
                       FROM territory.lot_shapes s
                       LEFT JOIN territory.public_lots l USING (code_zone, lot_num)
                       WHERE s.code_zone = %s""", (str(code_zone),))
        rows = cur.fetchall()
        features = [{"type": "Feature", "geometry": r.pop("geometry"), "properties": r} for r in rows]
        return _out(cur, "zone_lots_geojson", {"type": "FeatureCollection", "features": features},
                    ["afi_dump"], [AVAILABLE_NOTE, None if rows else "no plot outlines for this zone"])


AUCTION_NOTE = ("auction amounts and dates are those AFI publishes on its public map (carte.afi.nat.tn/encheres): "
                "quote them with the refresh date, never as a promise")
_AUCTION_COLS = """a.lot_id, a.auction_id, a.code_zone, a.lot_num, a.zone_name_fr, a.zone_name_ar, a.governorate_fr, a.governorate_ar, a.area_m2,
                   a.opening_price_m2, a.reserve_price, a.deposit, a.total_amount, a.start_date, a.end_date,
                   a.deposit_deadline, a.bid_opening_date, a.status, a.status_display"""


def auctions(status=None, governorate=None, code_zone=None, limit=300):
    """AFI public auctions: lot, reserve price, deposit, dates and status as AFI publishes them, with the lot's centre
    (for a map link or a satellite thumbnail). status = a_venir | en_cours | terminee | annulee."""
    with connect() as conn, conn.cursor() as cur:
        cur.execute(f"""SELECT {_AUCTION_COLS}, ST_Y(s.centroid) AS lat, ST_X(s.centroid) AS lon
                        FROM territory.auctions a
                        LEFT JOIN LATERAL (SELECT centroid FROM territory.lot_shapes x
                                           WHERE x.code_zone = a.code_zone AND x.lot_num = a.lot_num LIMIT 1) s ON true
                        WHERE (%(st)s::text IS NULL OR a.status_display = %(st)s)
                          AND (%(g)s::text IS NULL OR a.governorate_fr ILIKE %(g)s)
                          AND (%(z)s::text IS NULL OR a.code_zone = %(z)s)
                        ORDER BY a.start_date DESC NULLS LAST, a.code_zone, a.lot_num
                        LIMIT %(lim)s""",
                    {"st": status, "g": governorate, "z": str(code_zone) if code_zone else None, "lim": int(limit)})
        return _out(cur, "auctions", cur.fetchall(), ["afi_auctions"], [AUCTION_NOTE])


def lot_details(code_zone, lot_num):
    """One plot for the lot sheet: area, availability, neighbours' sector, indicative price (zone price x area),
    centre, the zone's rules in short, and the auction if the plot is for sale by auction. Never the owner."""
    with connect() as conn, conn.cursor() as cur:
        cur.execute("""SELECT l.lot_id, l.code_zone, l.lot_num, l.area_lotted_m2, l.available, l.project_sector,
                              z.name_fr AS zone_name_fr, z.price_m2, z.regional_dev, z.has_zone_spec,
                              ST_Y(s.centroid) AS lat, ST_X(s.centroid) AS lon, s.area_m2 AS shape_area_m2
                       FROM territory.public_lots l
                       JOIN territory.public_zones z USING (code_zone)
                       LEFT JOIN territory.lot_shapes s ON s.code_zone = l.code_zone AND s.lot_num = l.lot_num
                       WHERE l.code_zone = %s AND l.lot_num = %s LIMIT 1""", (str(code_zone), str(lot_num)))
        lot = cur.fetchone()
        if not lot:
            raise LookupError(f"unknown plot: {code_zone} / {lot_num}")
        area = lot["area_lotted_m2"] or lot["shape_area_m2"]
        lot["indicative_price_tnd"] = (float(lot["price_m2"]) * float(area)) if lot["price_m2"] and area else None
        cur.execute("""SELECT kind, summary, verified, params FROM legal.rules
                       WHERE scope = %s AND kind IN ('zone_ban', 'zone_obligation', 'zone_urbanism') ORDER BY kind, id""",
                    ("zone:" + lot["code_zone"],))
        rules = cur.fetchall()
        cur.execute(f"SELECT {_AUCTION_COLS} FROM territory.auctions a WHERE a.code_zone = %s AND a.lot_num = %s "
                    "ORDER BY a.start_date DESC NULLS LAST LIMIT 1", (lot["code_zone"], lot["lot_num"]))
        auction = cur.fetchone()
        return _out(cur, "lot_details", {"lot": lot, "rules": rules, "auction": auction},
                    ["afi_dump", "zone_specs", "afi_auctions"],
                    [AVAILABLE_NOTE,
                     "indicative_price_tnd = zone price per m2 x plot area: an order of magnitude, not AFI's price"
                     if lot["indicative_price_tnd"] else "no zone price on hand: price unknown",
                     None if lot["has_zone_spec"] else "no zone spec on hand: activity bans and deadlines unknown",
                     AUCTION_NOTE if auction else None,
                     "neighbours are shown by sector only (project_sector); owners are never available"])


CARTE_NOTE = ("figures published by AFI on its public map (carte.afi.nat.tn), refreshed daily: "
              "quote them with their date, they are AFI's, not ours")


def map_markers():
    """Markers of the zones shown on AFI's public map (position, aid zone 1/2, total, available and auction plots),
    as AFI publishes them, refreshed daily. Fallback for the map when the static copy is stale."""
    with connect() as conn, conn.cursor() as cur:
        cur.execute("SELECT data, fetched_at FROM territory.afi_carte_cache WHERE kind = 'markers' AND key = 'all'")
        row = cur.fetchone()
        return _out(cur, "map_markers", row["data"] if row else None, ["afi_carte"],
                    [CARTE_NOTE if row else "markers not loaded yet: run the afi_carte source"])


def zone_indicators(code_zone):
    """Indicators of one zone as AFI publishes them (sales state, land state, serviced plots, occupancy, size split,
    transactions per year, key figures: area, plots, companies, investment, direct jobs), plus the governorate's
    INS indicators from our data (population, active and employed population, unemployment rate derived by us)."""
    with connect() as conn, conn.cursor() as cur:
        cur.execute("SELECT data, fetched_at FROM territory.afi_carte_cache WHERE kind = 'indicators' AND key = %s",
                    (str(code_zone),))
        row = cur.fetchone()
        cur.execute("""SELECT g.governorate_fr, g.gouv_id FROM territory.zone_governorates g WHERE g.code_zone = %s""",
                    (str(code_zone),))
        gov = cur.fetchone()
        region = []
        if gov:
            cur.execute("""SELECT code, label, period, value, unit, derived FROM territory.region_indicators_latest
                           WHERE gouv_id = %s ORDER BY code""", (gov["gouv_id"],))
            region = cur.fetchall()
        return _out(cur, "zone_indicators",
                    {"zone": row["data"] if row else None, "zone_as_of": row["fetched_at"] if row else None,
                     "governorate": gov["governorate_fr"] if gov else None, "governorate_indicators": region},
                    ["afi_carte", "regional_indicators"],
                    [CARTE_NOTE if row else "no AFI indicators for this zone (not on the public map, or source not run)",
                     "governorate unemployment rate is derived by us from INS active/employed population (2016)"
                     if region else "no INS indicators loaded for this governorate"])


def lot_photos(code_zone, lot_num):
    """Field photos of one plot published by AFI (with the survey date), cached for 7 days."""
    with connect() as conn, conn.cursor() as cur:
        cur.execute("SELECT lot_id FROM territory.public_lots WHERE code_zone = %s AND lot_num = %s LIMIT 1",
                    (str(code_zone), str(lot_num)))
        lot = cur.fetchone()
        if not lot:
            raise LookupError(f"unknown plot: {code_zone} / {lot_num}")
        key = str(lot["lot_id"])
        cur.execute("""SELECT data FROM territory.afi_carte_cache
                       WHERE kind = 'lot_photos' AND key = %s AND fetched_at > now() - interval '7 days'""", (key,))
        row = cur.fetchone()
        data = row["data"] if row else None
        if data is None:
            from psycopg.types.json import Jsonb
            from . import fetch as _fetch
            try:
                raw = _fetch.get_json(f"https://carte.afi.nat.tn/lot/{key}/photos")
                data = {"photos": [u for u in (raw.get("photos") or []) if isinstance(u, str) and u.startswith("https://")],
                        "constat_date": raw.get("constat_date")}
                cur.execute("""INSERT INTO territory.afi_carte_cache (kind, key, data) VALUES ('lot_photos', %s, %s)
                               ON CONFLICT (kind, key) DO UPDATE SET data = EXCLUDED.data, fetched_at = now()""",
                            (key, Jsonb(data)))
                conn.commit()
            except Exception:
                data = {"photos": [], "constat_date": None}
        return _out(cur, "lot_photos", data, ["afi_carte"],
                    ["photos published by AFI on its public map, with the field survey date" if data["photos"]
                     else "no photo published by AFI for this plot"])


TOOLS = {f.__name__: f for f in (search_zones, zone_details, zone_rules, exchange_rate, lot_shapes, score_inputs,
                                 procedure_for_amount, tender_deadlines, late_penalty, tuneps_notices, jort_watch,
                                 onmp_watch, deadline, deadline_rules, zone_lots_geojson, auctions, lot_details,
                                 map_markers, zone_indicators, lot_photos)}
AGENT_TOOLS = {"afifa": ["search_zones", "zone_details", "zone_rules", "exchange_rate", "lot_shapes", "score_inputs",
                         "jort_watch", "deadline", "deadline_rules", "zone_lots_geojson", "auctions", "lot_details",
                         "map_markers", "zone_indicators", "lot_photos"],
               "afif": ["procedure_for_amount", "tender_deadlines", "late_penalty", "tuneps_notices", "jort_watch",
                        "onmp_watch", "deadline", "deadline_rules"]}
