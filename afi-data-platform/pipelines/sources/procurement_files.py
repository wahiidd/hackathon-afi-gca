"""Excel files from AFI -> procurement.plan_2026 and procurement.tenders.

Cells are kept as is in `raw`; normalised values are added next to them. Deadlines are NOT read from Excel:
they are recomputed in procurement.tender_deadlines from the same rules (see seed/legal.yaml).
"""
import datetime as dt
import re
import warnings

import openpyxl

from ..core.db import AFI_SOURCE_DIR, upsert
from ..core.source import Source
from ..core.text import match_zone, norm, parse_month

warnings.filterwarnings("ignore", module="openpyxl")

PLAN_STEPS_AO = ["specs", "announcement", "opening", "purchasing_committee", "referral_procurement_committee",
                 "procurement_committee_answer", "publication", "notification", "start"]
PLAN_STEPS_CS = ["specs", "announcement", "opening", "purchasing_committee", "referral_ceo", "ceo_opinion",
                 "publication", "notification", "start"]


def _aliases(cur):
    cur.execute("SELECT alias, code_zone FROM territory.zone_aliases")
    rows = [(norm(r["alias"]), r["code_zone"]) for r in cur.fetchall()]
    return sorted(rows, key=lambda r: -len(r[0]))          # longest alias first = most specific


def _procedure(v):
    v = (v or "").strip()
    if "مبسط" in v:
        return "simplified"
    if v.startswith("عادي"):
        return "ordinary"
    if "إطاري" in v or "اطاري" in v:
        return "framework"
    return v or None


def _funding(v):
    v = (v or "").strip()
    if "أجنبي" in v:
        return "afi_foreign"
    if "الدولة" in v:
        return "state"
    if "الوكالة" in v:
        return "afi"
    return v or None


def _jsonable(v):
    return v.isoformat() if isinstance(v, (dt.date, dt.datetime)) else v


class Plan(Source):
    category = "procurement"

    def fetch(self):
        path = AFI_SOURCE_DIR / self.conf["location"]
        wb = openpyxl.load_workbook(path, data_only=True)
        out = []
        for sheet, ws in (("ao", wb.worksheets[0]), ("consultation", wb.worksheets[1])):
            for r in ws.iter_rows(min_row=9, values_only=True):
                if r[0] is None or not str(r[0]).strip().isdigit():
                    continue
                out.append((sheet, [_jsonable(x) for x in r]))
        return out

    def load(self, cur, rows):
        aliases = _aliases(cur)
        seen = changed = 0
        for sheet, r in rows:
            n = int(str(r[0]).strip())
            issues = []
            if sheet == "ao":
                method_raw, proc_raw, fund_raw, dates = r[4], r[5], r[6], r[7:16]
                method = "call_for_tenders"
                funding = _funding(fund_raw)
                if method_raw and "ميزانية" in str(method_raw):
                    issues.append(f"funding typed in method column: '{method_raw}'")
                steps = PLAN_STEPS_AO
                procedure = _procedure(proc_raw)
            else:
                fund_raw, dates = r[4], r[5:14]
                method, procedure, funding, steps = None, None, _funding(fund_raw), PLAN_STEPS_CS
            planned = {}
            for step, txt in zip(steps, dates):
                iso, issue = parse_month(txt)
                planned[step] = {"text": (str(txt).strip() if txt else None), "month": iso}
                if issue:
                    issues.append(f"{step}: {issue}")
            months = [planned[s]["month"] for s in steps if planned[s]["month"]]
            if months != sorted(months):
                issues.append("planned dates not in order")
            issues.append("cost: excl./incl. tax not stated")
            row = dict(id=f"{'ao' if sheet == 'ao' else 'cs'}-{n}", sheet=sheet, row_no=n, subject=(r[1] or "").strip(),
                       cost_kdt=r[2], duration_days=r[3] if isinstance(r[3], (int, float)) else None,
                       method=method, procedure=procedure, funding=funding,
                       raw={"cells": r[:16]}, planned=planned, code_zone=match_zone(r[1], aliases), issues=issues)
            seen += 1
            changed += upsert(cur, "procurement.plan_2026", "id", row, self.id)
        return seen, changed


def _date(v):
    if v is None or v == "":
        return None
    if isinstance(v, dt.datetime):
        return v.date()
    if isinstance(v, dt.date):
        return v
    d = _dt(v)
    return d.date() if d else None


def _dt(v):
    if isinstance(v, dt.datetime):
        return v
    if isinstance(v, dt.date):
        return dt.datetime(v.year, v.month, v.day)
    iso = re.match(r"(\d{4})-(\d{2})-(\d{2})(?:[T ](\d{2}):(\d{2}))?", str(v or ""))
    if iso:
        g = iso.groups()
        return dt.datetime(int(g[0]), int(g[1]), int(g[2]), int(g[3] or 0), int(g[4] or 0))
    m = re.search(r"(\d{1,2})/(\d{1,2})/(\d{4})(?:\s+(\d{1,2}):(\d{2}))?", str(v or ""))
    if not m:
        return None
    return dt.datetime(int(m.group(3)), int(m.group(2)), int(m.group(1)), int(m.group(4) or 0), int(m.group(5) or 0))


def _amount(v):
    if v in (None, ""):
        return None, False
    s = str(v)
    if "مثمر" in s:
        return None, True
    try:
        return float(s.replace(" ", "").replace(",", ".")), False
    except ValueError:
        return None, False


class Tracker(Source):
    category = "procurement"

    def fetch(self):
        path = AFI_SOURCE_DIR / self.conf["location"]
        ws = openpyxl.load_workbook(path, data_only=True).worksheets[0]
        return [[_jsonable(x) for x in r] for r in ws.iter_rows(min_row=5, max_row=46, values_only=True)]

    def load(self, cur, rows):
        aliases = _aliases(cur)
        seen = changed = 0
        parent, started = None, False
        cur.execute("DELETE FROM procurement.alerts")      # alerts are derived: rebuilt below
        cur.execute("DELETE FROM procurement.tenders")
        for i, r in enumerate(rows, start=5):
            B, C, D = r[1], r[2], r[3]
            if str(B).strip() == "1":
                started = True                      # header rows end where row number 1 starts
            if not started or not (B or C or D):
                continue
            if B is not None:
                parent = {"no": B, "subject": D, "procedure": r[5]}
            subject = D or (parent or {}).get("subject")
            awardee = r[29]
            amount, unsuccessful_amt = _amount(r[35])
            unsuccessful = unsuccessful_amt or (awardee is not None and "مثمر" in str(awardee))
            row = dict(row_no=i, ref=(str(C).strip() if C else None), subject=subject,
                       procedure=_procedure(r[5] or (parent or {}).get("procedure")),
                       contract_days=r[6] if isinstance(r[6], (int, float)) else None,
                       plan_date=_date(r[11]), tuneps_date=_date(r[13]), opening_at=_dt(r[14]),
                       sent_eval_date=_date(r[16]), report_date=_date(r[18]),
                       committee_no=(str(r[26]) if r[26] else None), committee_date=_date(r[27]), committee_note=r[28],
                       awardee=(None if unsuccessful else awardee), board_no=(str(r[30]) if r[30] else None),
                       board_date=_date(r[31]), board_note=r[32], signed_date=_date(r[33]), registered_date=_date(r[34]),
                       amount_tnd=amount, unsuccessful=bool(unsuccessful),
                       code_zone=match_zone(subject, aliases), raw={"cells": r[:38], "sheet_row": i})
            seen += 1
            changed += upsert(cur, "procurement.tenders", "row_no", row, self.id)
        refresh_alerts(cur)
        return seen, changed


def refresh_alerts(cur):
    """Alerts from the recomputed deadlines (open tenders only). Old open alerts are rebuilt."""
    cur.execute("DELETE FROM procurement.alerts WHERE status = 'open'")
    cur.execute("""INSERT INTO procurement.alerts (tender_row, kind, due_date, rule_id, message)
                   SELECT row_no, 'j120_alert', j120_alert, 'tracker-bid-validity',
                          'J120 − 45: bid validity ends on ' || j120
                   FROM procurement.tender_deadlines
                   WHERE j120_alert IS NOT NULL AND status NOT IN ('signed','unsuccessful')
                   ON CONFLICT DO NOTHING""")
    cur.execute("""INSERT INTO procurement.alerts (tender_row, kind, due_date, rule_id, message)
                   SELECT row_no, 'eval_overdue', eval_due_calendar, 'tracker-eval-15-calendar',
                          'Evaluation over 15 days: DG authorisation required (calendar vs working days: see conflict eval-15-days)'
                   FROM procurement.tender_deadlines
                   WHERE needs_dg_authorisation AND status IN ('under_evaluation')
                   ON CONFLICT DO NOTHING""")


SOURCES = {"annual_plan": Plan, "tender_tracker": Tracker}
