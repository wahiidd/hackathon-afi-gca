"""Event sources: something happened, update the pool now.

lot_status   payload {"lot_id": 123, "state": 5, "stage": 3, "area_sold_m2": 1200}   (from AFI's app or a person)
tender_step  payload {"row_no": 36, "sent_eval_date": "2026-12-01", "awardee": "...", ...} then alerts are recomputed
"""
from ..core.source import Source

LOT_FIELDS = {"state", "stage", "area_sold_m2", "area_staked_m2", "valid", "project_sector"}
TENDER_FIELDS = {"tuneps_date", "opening_at", "sent_eval_date", "report_date", "committee_no", "committee_date",
                 "committee_note", "awardee", "board_no", "board_date", "board_note", "signed_date",
                 "registered_date", "amount_tnd", "unsuccessful"}


class LotStatus(Source):
    category = "territory"

    def fetch(self):
        p = self.payload
        if "lot_id" not in p:
            raise ValueError("payload needs lot_id")
        bad = set(p) - LOT_FIELDS - {"lot_id"}
        if bad:
            raise ValueError(f"fields not allowed: {sorted(bad)} (owner/contract data never goes through events)")
        return p

    def load(self, cur, p):
        sets = {k: v for k, v in p.items() if k in LOT_FIELDS}
        if not sets:
            return 1, 0
        cols = ", ".join(f"{k} = %s" for k in sets)
        cur.execute(f"UPDATE territory.lots SET {cols}, fetched_at = now(), source_id = %s, hash = md5(random()::text) "
                    "WHERE lot_id = %s", (*sets.values(), self.id, p["lot_id"]))
        if cur.rowcount == 0:
            raise LookupError(f"lot {p['lot_id']} not found")
        return 1, 1


class TenderStep(Source):
    category = "procurement"

    def fetch(self):
        p = self.payload
        if "row_no" not in p:
            raise ValueError("payload needs row_no")
        bad = set(p) - TENDER_FIELDS - {"row_no"}
        if bad:
            raise ValueError(f"fields not allowed: {sorted(bad)}")
        return p

    def load(self, cur, p):
        sets = {k: v for k, v in p.items() if k in TENDER_FIELDS}
        cols = ", ".join(f"{k} = %s" for k in sets)
        cur.execute(f"UPDATE procurement.tenders SET {cols}, fetched_at = now(), source_id = %s WHERE row_no = %s",
                    (*sets.values(), self.id, p["row_no"]))
        if cur.rowcount == 0:
            raise LookupError(f"tender row {p['row_no']} not found")
        from .procurement_files import refresh_alerts
        refresh_alerts(cur)
        return 1, 1


SOURCES = {"lot_status": LotStatus, "tender_step": TenderStep}
