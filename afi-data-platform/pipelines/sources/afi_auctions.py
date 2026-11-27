"""AFI auctions -> territory.auctions (daily).

Reads the public JSON feed behind https://carte.afi.nat.tn/encheres (``/encheres-data``), fetched anonymously:
the feed then carries no personal data. Fields that only make sense for a logged-in user (``deja_participe``,
``depot_ouvert``, ``fin_depot``) and the photos (always empty) are not kept.

The feed is undocumented and may change: on any shape problem the source fails and the last loaded rows stay.
"""
import datetime as dt

from ..core import fetch
from ..core.source import Source

URL = "https://carte.afi.nat.tn/encheres-data"
REQUIRED = {"lot_id", "ZONE_ID", "LOT_NUM", "mise_a_prix", "statut_affiche"}


def _num(v):
    if v in (None, ""):
        return None
    try:
        return float(str(v).replace(",", "."))
    except ValueError:
        return None


def _date(v):
    if not v:
        return None
    try:
        return dt.datetime.fromisoformat(str(v).replace(" ", "T")).replace(tzinfo=dt.timezone(dt.timedelta(hours=1)))
    except ValueError:
        return None


class Src(Source):
    category = "territory"

    def fetch(self):
        return fetch.get_json(self.conf.get("location", URL))

    def parse(self, data):
        items = data if isinstance(data, list) else next((v for v in (data or {}).values() if isinstance(v, list)), None)
        if not items:
            raise ValueError("auctions feed: no list of auctions (layout changed?)")
        missing = REQUIRED - set(items[0])
        if missing:
            raise ValueError(f"auctions feed: missing fields {sorted(missing)} (layout changed?)")
        self.data_as_of = dt.datetime.now(dt.timezone.utc)
        rows = []
        for i in items:
            if i.get("lot_id") in (None, ""):
                continue
            rows.append({
                "lot_id": int(i["lot_id"]),
                "auction_id": int(i["id"]) if i.get("id") not in (None, "") else None,
                "code_zone": str(i["ZONE_ID"]).strip(),
                "lot_num": str(i["LOT_NUM"]).strip(),
                "zone_name_fr": i.get("ZONE_NAME_FR"),
                "zone_name_ar": i.get("ZONE_NAME_AR"),
                "governorate_fr": i.get("GVT_LIB_FR"),
                "governorate_ar": i.get("GVT_LIB_AR"),
                "area_m2": _num(i.get("superficie_m2") or i.get("LOT_SUP_LOTIS")),
                "opening_price_m2": _num(i.get("prix_ouverture_m2")),
                "reserve_price": _num(i.get("mise_a_prix")),
                "deposit": _num(i.get("montant_garantie")),
                "total_amount": _num(i.get("montant_total")),
                "deposit_required": bool(i.get("depot_requis")) if i.get("depot_requis") is not None else None,
                "start_date": _date(i.get("date_debut")),
                "end_date": _date(i.get("date_fin")),
                "deposit_deadline": _date(i.get("date_limite_depot")),
                "bid_opening_date": _date(i.get("date_btte")),
                "status": i.get("statut"),
                "status_display": i.get("statut_affiche"),
            })
        # Un même lot peut apparaître deux fois (vente annulée puis nouvelle annonce) : on garde la ligne la plus utile.
        rank = {"en_cours": 0, "a_venir": 1, "terminee": 2, "annulee": 3}
        best = {}
        for r in rows:
            key = (rank.get(r["status_display"], 4), r["reserve_price"] is None)
            if r["lot_id"] not in best or key < best[r["lot_id"]][0]:
                best[r["lot_id"]] = (key, r)
        return [r for _, r in best.values()]

    def load(self, cur, rows):
        cols = list(rows[0])
        changed = 0
        for r in rows:
            cur.execute(
                f"""INSERT INTO territory.auctions ({", ".join(cols)}, source_id)
                    VALUES ({", ".join("%(" + c + ")s" for c in cols)}, %(sid)s)
                    ON CONFLICT (lot_id) DO UPDATE SET {", ".join(f"{c} = EXCLUDED.{c}" for c in cols if c != "lot_id")},
                      fetched_at = now()
                    WHERE ({", ".join("territory.auctions." + c for c in cols if c != "lot_id")})
                      IS DISTINCT FROM ({", ".join("EXCLUDED." + c for c in cols if c != "lot_id")})""",
                dict(r, sid=self.id))
            changed += cur.rowcount
        # Un lot retiré du flux public n'est plus annoncé : on le retire aussi.
        cur.execute("DELETE FROM territory.auctions WHERE NOT (lot_id = ANY(%s))", ([r["lot_id"] for r in rows],))
        changed += cur.rowcount
        return len(rows), changed
