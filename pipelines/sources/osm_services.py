"""OpenStreetMap services near each zone -> territory.services (monthly).

AFI's dump already holds, for every zone with coordinates, the nearest service of 11 categories taken from
OpenStreetMap. This source refreshes them: ONE Overpass query for the whole of Tunisia (amenities and hotels),
then PostGIS picks the nearest of each category for each zone. Rows keep their id (zone + category);
source_id becomes osm_services and afi_dump no longer overwrites them.
Distance = straight line from the zone centre, in km. Zones whose coordinates are implausible
(territory.zone_location_ok) are skipped and keep AFI's values: a question for AFI. Data © OpenStreetMap contributors (ODbL).
"""
import re

import requests

from ..core.fetch import UA
from ..core.source import Source

MIRRORS = ["https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter",
           "https://maps.mail.ru/osm/tools/overpass/api/interpreter"]
QUERY = """[out:json][timeout:300];
area["ISO3166-1"="TN"][admin_level=2]->.tn;
(nwr["amenity"~"^(post_office|bank|restaurant|parking|school|college|university|clinic|hospital)$"](area.tn);
 nwr["tourism"="hotel"](area.tn););
out center tags;"""
LYCEE = re.compile(r"(?i)lyc[ée]e|معهد|ليسي|lycee")
COLLEGE = re.compile(r"(?i)coll[èe]ge|إعدادي|اعدادي|preparatoire|préparatoire")


def category(tags):
    a, name = tags.get("amenity"), " ".join(v for k, v in tags.items() if k.startswith("name"))
    if tags.get("tourism") == "hotel":
        return "hotel"
    if a == "school":
        return "lycee" if LYCEE.search(name) else "college" if COLLEGE.search(name) else "ecole"
    return {"post_office": "poste", "bank": "bank", "restaurant": "restaurant", "parking": "parking",
            "college": "faculte", "university": "faculte", "clinic": "clinique", "hospital": "hospital"}.get(a)


class Src(Source):
    category = "territory"

    def fetch(self):
        errors = []
        for url in MIRRORS:
            try:
                r = requests.post(url, data={"data": QUERY}, headers={"User-Agent": UA}, timeout=360)
                r.raise_for_status()
                return r.json()
            except (requests.RequestException, ValueError) as e:
                errors.append(f"{url}: {type(e).__name__}")
        raise ConnectionError("Overpass unreachable: " + "; ".join(errors))

    def parse(self, data):
        out = []
        for e in data.get("elements", []):
            t = e.get("tags", {})
            cat = category(t)
            lat = e.get("lat") or (e.get("center") or {}).get("lat")
            lon = e.get("lon") or (e.get("center") or {}).get("lon")
            if cat and lat and lon:
                out.append((cat, t.get("name:fr") or t.get("name") or t.get("name:ar") or t.get("name:en"), lon, lat))
        if len(out) < 1000:
            raise ValueError(f"Overpass returned only {len(out)} services for Tunisia: partial answer, not loaded")
        return out

    def load(self, cur, rows):
        cur.execute("CREATE TEMP TABLE osm_tmp (category text, name text, geom geometry(Point,4326)) ON COMMIT DROP")
        with cur.copy("COPY osm_tmp (category, name, geom) FROM STDIN") as cp:
            for cat, name, lon, lat in rows:
                cp.write_row((cat, name, f"SRID=4326;POINT({lon} {lat})"))
        cur.execute("CREATE INDEX ON osm_tmp USING gist (geom)")
        cur.execute("""CREATE TEMP TABLE osm_near ON COMMIT DROP AS
                       SELECT z.code_zone, c.category, n.name, n.geom,
                              round((ST_Distance(z.location::geography, n.geom::geography) / 1000)::numeric, 2) AS km
                       FROM territory.zones z
                       CROSS JOIN (SELECT DISTINCT category FROM osm_tmp) c
                       CROSS JOIN LATERAL (SELECT name, geom FROM osm_tmp o WHERE o.category = c.category
                                           ORDER BY o.geom <-> z.location LIMIT 1) n
                       WHERE z.location IS NOT NULL AND territory.zone_location_ok(z.location)""")
        cur.execute("""UPDATE territory.services s SET name = n.name, location = n.geom, distance_km = n.km,
                              origin = 'osm', source_id = %s, fetched_at = now()
                       FROM osm_near n WHERE s.code_zone = n.code_zone AND s.category = n.category
                         AND (s.name, s.distance_km, s.source_id) IS DISTINCT FROM (n.name, n.km, %s)""", (self.id, self.id))
        changed = cur.rowcount
        cur.execute("""INSERT INTO territory.services (id, code_zone, category, name, location, distance_km, origin, source_id)
                       SELECT (SELECT coalesce(max(id), 0) FROM territory.services) + row_number() OVER (),
                              n.code_zone, n.category, n.name, n.geom, n.km, 'osm', %s
                       FROM osm_near n WHERE NOT EXISTS (SELECT 1 FROM territory.services s
                                                         WHERE s.code_zone = n.code_zone AND s.category = n.category)""",
                    (self.id,))
        changed += cur.rowcount
        cur.execute("SELECT count(*) AS n FROM osm_near")
        return cur.fetchone()["n"], changed
