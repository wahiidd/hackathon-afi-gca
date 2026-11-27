"""TUNEPS public notices of AFI -> procurement.tuneps_notices (daily, read-only).

TUNEPS (www.tuneps.tn) is an Angular app; its public portal reads anonymous JSON endpoints under
https://www.tuneps.tn/api2/portail/ (no login). Approved by the team on 2026-11-26. They are not documented,
so this module keeps to what the public pages do:
  POST bid/master/data      list of calls for tenders  (filter bidInstNm ~ "Foncière Industrielle")
  POST vSpShopMaster/data   list of consultations      (filter instNm ~ "Foncière Industrielle")
  GET  bid/master/<id>      details of one call for tenders (procedure, deadlines, opening date ...)
Details are fetched only for new notices and for those whose deadline is not past. One request per second.
Staff names in the answers (person in charge, committee chair) are dropped: no personal data is stored.
"""
import datetime as dt
import time

import requests

from ..core.db import connect, row_hash
from ..core.fetch import UA, verify_for
from ..core.source import Source

API = "https://www.tuneps.tn/api2/portail/"
BUYER = "Foncière Industrielle"          # TUNEPS buyer name: "Agence Foncière Industrielle" (match is accent-sensitive)
PAGE = 50


def _ts(v):
    if not v:
        return None
    try:
        return dt.datetime.strptime(v[:19], "%Y-%m-%d %H:%M:%S").replace(tzinfo=dt.timezone(dt.timedelta(hours=1)))
    except ValueError:
        return None


class Src(Source):
    category = "procurement"

    def _call(self, method, path, body=None):
        time.sleep(1.0)
        r = requests.request(method, API + path, json=body, timeout=60, verify=verify_for(API),
                             headers={"User-Agent": UA, "Accept": "application/json"})
        r.raise_for_status()
        j = r.json()
        if str(j.get("code")) != "200":
            raise ValueError(f"TUNEPS {path}: code {j.get('code')}")
        return j["payload"]

    def _list(self, path, key):
        out, page = [], 0                               # offSet is a PAGE number (0, 1, 2 ...), not a row offset
        while True:
            p = self._call("POST", path, {"listSort": [], "listCol": [], "pagination": {"offSet": page, "limit": PAGE},
                                          "dataSearch": [{"key": key, "value": BUYER, "specificSearch": "upper_like"}],
                                          "sort": {"nameCol": "publicDt", "direction": "DESC"}})
            batch = p.get('data') or []
            total = p.get('total')
            if total is None:
                raise ValueError('TUNEPS pagination total missing')
            total = int(total)
            out += batch
            page += 1
            if len(out) >= total:
                return out
            if not batch or page > 100:
                raise ValueError(f'TUNEPS pagination incomplete: {len(out)}/{total}')

    def fetch(self):
        bids = self._list("bid/master/data", "bidInstNm")
        shops = self._list("vSpShopMaster/data", "instNm")
        if not bids and not shops:
            raise ValueError("TUNEPS returned no AFI notice: buyer name or API changed?")
        with connect() as conn, conn.cursor() as cur:
            cur.execute("""SELECT ref FROM procurement.tuneps_notices WHERE kind = 'bid'
                           AND (receipt_end IS NULL OR receipt_end < now() - interval '1 day') AND procedure_type IS NOT NULL""")
            done = {r["ref"] for r in cur.fetchall()}
        details = {}
        for b in bids:
            if b["bidNo"] not in done:
                try:
                    details[b["bidNo"]] = self._call("GET", f"bid/master/{b['epBidMasterId']}")
                except (requests.RequestException, ValueError):
                    pass                                    # keep the list row; details next run
        return bids, shops, details

    def parse(self, raw):
        bids, shops, details = raw
        rows = []
        for b in bids:
            d = details.get(b["bidNo"], {})
            rows.append(dict(
                kind="bid", ref=b["bidNo"], mod_seq=b.get("bidModSeq") or "00", tuneps_id=b.get("epBidMasterId"),
                title_fr=b.get("bidNmFr"), title_ar=b.get("bidNmAr"), buyer=b.get("bidInstNm"),
                department=d.get("bdDepartFr"), published_at=_ts(b.get("publicDt")),
                receipt_start=_ts(d.get("bdRecvStartDt")), receipt_end=_ts(b.get("bdRecvEndDt") or d.get("bdRecvEndDt")),
                opening_at=_ts(d.get("bdOpenDt")), procedure_type=d.get("procedureTypeStrFr"),
                business_kind=d.get("bizKindStrFr"), execution_place=d.get("executionPlaceStrFr"),
                financing=d.get("financialMethodStrFr"), eval_method=d.get("evalMethodStrFr") or d.get("evalMethodStrAr"),
                bid_validity_days=int(d["bidExpiredDays"]) if str(d.get("bidExpiredDays") or "").isdigit() else None,
                international=None if not d else d.get("internationalBidYn") == "Y", has_details=bool(d)))
        for s in shops:
            rows.append(dict(
                kind="consultation", ref=s["shopNo"], mod_seq=s.get("shopModSeq") or "00", tuneps_id=s.get("spShopMasterId"),
                title_fr=s.get("shopNmFr"), title_ar=s.get("shopNmAr"), buyer=s.get("instNm"), department=None,
                published_at=_ts(s.get("publicDt")), receipt_start=None, receipt_end=_ts(s.get("spRecvEndDt")),
                opening_at=None, procedure_type="Consultation", business_kind=None, execution_place=None, financing=None,
                eval_method=None, bid_validity_days=None, international=None, has_details=True))
        return rows

    def load(self, cur, rows):
        changed = 0
        for r in rows:
            r = dict(r, sid=self.id, hash=row_hash({k: v for k, v in r.items() if k != "has_details"}))
            keep = "" if r.pop("has_details") else "_keep"   # list row only: don't erase details loaded before
            cols = ["tuneps_id", "title_fr", "title_ar", "buyer", "published_at", "receipt_end"]
            detail_cols = ["department", "receipt_start", "opening_at", "procedure_type", "business_kind",
                           "execution_place", "financing", "eval_method", "bid_validity_days", "international"]
            columns = cols + detail_cols
            values = [f"EXCLUDED.{c}" for c in cols] + [
                f"coalesce(EXCLUDED.{c}, procurement.tuneps_notices.{c})" if keep else f"EXCLUDED.{c}"
                for c in detail_cols]
            sets = [f"{c} = {value}" for c, value in zip(columns, values)]
            # A list-only refresh has no details: compare the effective merged row, not a partial-row hash.
            existing = ', '.join(f'procurement.tuneps_notices.{c}' for c in columns)
            cur.execute(f"""INSERT INTO procurement.tuneps_notices (kind, ref, mod_seq, {', '.join(columns)},
                                                                   source_id, hash)
                            VALUES (%(kind)s, %(ref)s, %(mod_seq)s, {', '.join(f'%({c})s' for c in columns)},
                                    %(sid)s, %(hash)s)
                            ON CONFLICT (kind, ref, mod_seq) DO UPDATE SET {', '.join(sets)}, hash = EXCLUDED.hash,
                                                                         fetched_at = now()
                            WHERE ROW({existing}) IS DISTINCT FROM ROW({', '.join(values)})""", r)
            changed += cur.rowcount
        return len(rows), changed
