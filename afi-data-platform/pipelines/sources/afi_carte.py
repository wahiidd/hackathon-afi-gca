"""AFI public map -> territory.afi_carte_cache (daily).

Reads, anonymously, the public JSON behind https://carte.afi.nat.tn:
  - /zones-marqueurs              -> kind 'markers' (visible zones: position, aid zone, plot counts)
  - /zone/{code}/indicateurs      -> kind 'indicators' (sales state, land state, occupancy, transactions, key figures)
One request per second (fetch.get_json). Plot photos are fetched on demand by the lot_photos tool.
"""
import datetime as dt

from ..core import fetch
from ..core.source import Source

BASE = "https://carte.afi.nat.tn"
KEEP_INDICATORS = ("etat_vente", "etat_terrain", "total_lots", "lots_viabilises", "occupation", "disponibilite",
                   "repartition_superficie", "transactions_par_annee", "indicateurs_cles", "derniere_maj")


class Src(Source):
    category = "territory"

    def fetch(self):
        base = self.conf.get("location", BASE).rstrip("/")
        markers = fetch.get_json(base + "/zones-marqueurs")
        zones = markers.get("zones") if isinstance(markers, dict) else markers
        if not zones:
            raise ValueError("zones-marqueurs: no zone list (layout changed?)")
        indicators = {}
        for z in zones:
            code = str(z.get("id") or z.get("code_zone") or "").strip()
            if not code:
                continue
            try:
                indicators[code] = fetch.get_json(f"{base}/zone/{code}/indicateurs")
            except Exception:  # une zone en panne ne bloque pas les autres
                continue
        return {"markers": markers, "indicators": indicators}

    def parse(self, raw):
        self.data_as_of = dt.datetime.now(dt.timezone.utc)
        rows = [("markers", "all", raw["markers"])]
        for code, ind in raw["indicators"].items():
            if isinstance(ind, dict) and "etat_vente" in ind:
                rows.append(("indicators", code, {k: ind.get(k) for k in KEEP_INDICATORS}))
        if len(rows) < 2:
            raise ValueError("no zone indicators read (layout changed?)")
        return rows

    def load(self, cur, rows):
        from psycopg.types.json import Jsonb
        changed = 0
        for kind, key, data in rows:
            cur.execute("""INSERT INTO territory.afi_carte_cache (kind, key, data, source_id)
                           VALUES (%s, %s, %s, %s)
                           ON CONFLICT (kind, key) DO UPDATE SET data = EXCLUDED.data, fetched_at = now()
                           WHERE territory.afi_carte_cache.data IS DISTINCT FROM EXCLUDED.data""",
                        (kind, key, Jsonb(data), self.id))
            changed += cur.rowcount
        return len(rows), changed
