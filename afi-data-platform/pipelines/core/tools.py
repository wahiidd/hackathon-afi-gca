"""Fixed-scope tools for the agents: every NUMBER an agent says comes from here, never from a RAG passage.

Each tool reads the agent-safe views and tables (public_lots / public_zones, legal.rules, procurement views), takes
a few typed arguments (no free SQL from the model), and returns JSON-ready dicts:

  {"tool": name, "data": ..., "sources": [{source_id, last_success, data_as_of, state}], "notes": [...]}

so the answer can always say where a figure comes from and how fresh it is.

Afifa:  search_zones, zone_details, zone_rules, exchange_rate
Afif:   procedure_for_amount, tender_deadlines, late_penalty, tuneps_notices, onmp_watch
Exposed on the API as GET /tools/<name>?... (see scheduler.py) and callable from Python.
"""
from decimal import Decimal

from .db import connect
from .score_inputs import resolve

AVAILABLE_NOTE = ("available plot = LOT_ETAPE 1 and LOT_NATURE 1: matches AFI's public map on 14 zones, "
                  "awaiting AFI's confirmation")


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
        cur.execute("""SELECT DISTINCT ON (category) category, name, distance_km, origin, source_id FROM territory.services
                       WHERE code_zone = %s ORDER BY category, distance_km NULLS LAST""", (zone["code_zone"],))
        services = cur.fetchall()
        cur.execute("""SELECT code, label, period, value, unit, derived, note FROM territory.region_indicators_latest
                       WHERE gouv_id = %s ORDER BY code""", (zone["gouv_id"],))
        region = cur.fetchall()
        cur.execute("""SELECT id, kind, summary, verified FROM legal.rules WHERE scope = %s ORDER BY kind, id""",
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
                              t.title AS document, t.location AS pdf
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
                     else None])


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
        cur.execute("""SELECT r.id, r.params, r.summary, r.verified, a.number AS article, t.title AS document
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
                     "article text is a summary from AFI's spec [06], not the JORT text" if not rule["verified"] else None])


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
        cur.execute("""SELECT r.id, r.params, r.summary, a.number AS article, t.title AS document, t.location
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
                    ["draft only: a person checks the contract's own rate and validates before anything is applied"])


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


TOOLS = {f.__name__: f for f in (search_zones, zone_details, zone_rules, exchange_rate, procedure_for_amount,
                                 tender_deadlines, late_penalty, tuneps_notices, onmp_watch, jort_watch)}
AGENT_TOOLS = {"afifa": ["search_zones", "zone_details", "zone_rules", "exchange_rate", "jort_watch"],
               "afif": ["procedure_for_amount", "tender_deadlines", "late_penalty", "tuneps_notices", "onmp_watch",
                        "jort_watch"]}
