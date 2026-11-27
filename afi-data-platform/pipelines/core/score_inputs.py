"""Inputs for Afifa's compatibility score (the formula and weights are decided later).

score_inputs("usine plastique", "Carthage") ->
  {"activity": {...}, "place": {...}, "candidates": [ one row per AFI zone with every input ]}
Each candidate carries: banned? (+ rule/article), regional_dev, price, distance from the place,
available plots (territory.lot_is_available), zone spec on hand, last refresh. Nothing is combined into a score here.
"""
from .db import connect
from .text import norm


def resolve(cur, kind, query):
    """Find the concept a free-text query refers to, through territory.labels (all languages)."""
    q = norm(query)
    cur.execute("SELECT key, lang, text FROM territory.labels WHERE kind=%s", (kind,))
    best = None
    for r in cur.fetchall():
        t = norm(r["text"])
        if not t:
            continue
        if t in q or q in t:
            score = len(t)                      # longest matching label wins
            if not best or score > best[0]:
                best = (score, r["key"], r["text"], r["lang"])
    return None if not best else {"key": best[1], "matched": best[2], "lang": best[3]}


def score_inputs(activity_query, place_query=None, limit=10, code_zone=None):
    """code_zone: score against that AFI zone instead of a free-text place (its row comes first, distance 0)."""
    with connect() as conn, conn.cursor() as cur:
        act = resolve(cur, "activity", activity_query)
        activity = None
        if act:
            cur.execute("SELECT * FROM territory.activities WHERE code=%s", (act["key"],))
            activity = dict(cur.fetchone(), matched=act["matched"])
        place = None
        if code_zone:
            cur.execute("SELECT code_zone, name_fr, name_ar, ST_X(location) lon, ST_Y(location) lat, "
                        "territory.zone_location_ok(location) AS location_ok "
                        "FROM territory.zones WHERE code_zone=%s", (str(code_zone),))
            z = cur.fetchone()
            if not z:
                raise LookupError(f"unknown zone: {code_zone}")
            if not z["location_ok"]:                    # wrong or missing coordinates: no distances from it
                z["lon"] = z["lat"] = None
            place = dict(z, is_afi_zone=True, industrial_ok=True)
        elif place_query:
            p = resolve(cur, "place", place_query)
            if p:
                cur.execute("SELECT name_fr, name_ar, name_en, kind, governorate, industrial_ok, note, "
                            "ST_X(location) lon, ST_Y(location) lat FROM territory.places WHERE name_fr=%s", (p["key"],))
                place = dict(cur.fetchone(), is_afi_zone=False)
            else:
                z = resolve(cur, "zone", place_query)
                if z:
                    cur.execute("SELECT code_zone, name_fr, name_ar, ST_X(location) lon, ST_Y(location) lat "
                                "FROM territory.zones WHERE code_zone=%s", (z["key"],))
                    place = dict(cur.fetchone(), is_afi_zone=True, industrial_ok=True)
        ban_cat = (activity or {}).get("ban_category")
        lon, lat = (place or {}).get("lon"), (place or {}).get("lat")
        cur.execute(
            """
            SELECT z.code_zone, z.name_fr, z.name_ar, z.regional_dev, NULLIF(z.price_m2,0) AS price_m2,
                   territory.zone_location_ok(z.location) AS location_ok,
                   CASE WHEN %(lon)s::float IS NULL OR NOT territory.zone_location_ok(z.location) THEN NULL
                        ELSE round((ST_Distance(z.location::geography,
                             ST_SetSRID(ST_MakePoint(%(lon)s::float, %(lat)s::float),4326)::geography)/1000)::numeric,1) END AS distance_km,
                   (SELECT count(*) FROM territory.lots l WHERE l.code_zone=z.code_zone) AS lots_total,
                   (SELECT count(*) FROM territory.lots l WHERE l.code_zone=z.code_zone
                       AND territory.lot_is_available(l.stage, l.nature)) AS lots_available,
                   (SELECT max(l.area_lotted_m2) FROM territory.lots l WHERE l.code_zone=z.code_zone
                       AND territory.lot_is_available(l.stage, l.nature)) AS largest_available_m2,
                   EXISTS (SELECT 1 FROM legal.texts t WHERE t.scope='zone:'||z.code_zone) AS has_zone_spec,
                   b.id AS ban_rule, b.article_id AS ban_article, b.params->>'excerpt' AS ban_excerpt,
                   (SELECT json_agg(json_build_object('label', a.label_fr, 'distance', a.value_text))
                      FROM territory.amenities a WHERE a.code_zone=z.code_zone) AS amenities,
                   z.fetched_at
            FROM territory.zones z
            LEFT JOIN legal.rules b ON b.kind='zone_ban' AND b.scope='zone:'||z.code_zone
                                    AND b.params->>'category' = %(ban)s
            WHERE z.location IS NOT NULL
            ORDER BY (z.code_zone = %(zone)s) DESC, distance_km NULLS LAST, z.regional_dev DESC
            LIMIT %(limit)s
            """, {"lon": lon, "lat": lat, "ban": ban_cat, "limit": limit,
                  "zone": str(code_zone) if code_zone else None})
        cands = [dict(r, banned=r["ban_rule"] is not None) for r in cur.fetchall()]
        return {"activity": activity, "place": place, "candidates": cands,
                "notes": ["lots_available = LOT_ETAPE 1 and LOT_NATURE 1: matches AFI's public map on 14 zones, "
                          "awaiting AFI's confirmation",
                          "zones without a zone spec on hand: activity bans unknown (has_zone_spec = false)"]}
