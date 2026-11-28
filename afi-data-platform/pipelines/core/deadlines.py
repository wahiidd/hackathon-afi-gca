"""Deadline engine (A-ANX2): pure date arithmetic, no database, no AI. The `deadline` tool in tools.py feeds it
the rule from legal.rules and the holidays from legal.holidays.

Conventions (the same as legal.add_working_days and the tracker view procurement.tender_deadlines):
- the trigger day itself is never counted: day 1 is the day after (or before, for 'before' deadlines);
- calendar days: trigger ± n; a due date on a weekend or holiday is NOT moved (no rule says so), it is flagged;
- working days: Monday to Friday, minus legal.holidays; every skipped day is listed;
- months (zone fence/build obligations): same day n months later, clamped to the month's last day.
"""
import calendar
import datetime as dt

UNITS = ("calendar", "working", "months")


def parse_date(value, name="trigger_date"):
    if isinstance(value, dt.datetime):
        return value.date()
    if isinstance(value, dt.date):
        return value
    try:
        return dt.date.fromisoformat(str(value).strip())
    except ValueError:
        raise ValueError(f"{name} must be a date YYYY-MM-DD, got {value!r}") from None


def _day_kind(d, holidays):
    """None for a working day, else why it is not one."""
    if d in holidays:
        return "holiday: " + holidays[d]
    if d.isoweekday() == 6:
        return "saturday"
    if d.isoweekday() == 7:
        return "sunday"
    return None


def add_months(start, n):
    m = start.month - 1 + n
    y, m = start.year + m // 12, m % 12 + 1
    return dt.date(y, m, min(start.day, calendar.monthrange(y, m)[1]))


def compute(start, n, unit, holidays, direction="after"):
    """-> (due_date, detail). holidays: {date: name}. direction: after | before."""
    if unit not in UNITS:
        raise ValueError(f"unit must be one of {UNITS}, got {unit!r}")
    n = int(n)
    if n < 0:
        raise ValueError("the number of days must be >= 0")
    sign = -1 if direction == "before" else 1
    if unit == "months":
        due = add_months(start, sign * n)
        return due, {"unit": unit, "months": n, "rule": "same day n months later, clamped to the month's last day",
                     "due_day_kind": _day_kind(due, holidays)}
    if unit == "calendar":
        due = start + dt.timedelta(days=sign * n)
        return due, {"unit": unit, "days_counted": n, "skipped": [],
                     "rule": "trigger date ± n calendar days, the trigger day not counted",
                     "due_day_kind": _day_kind(due, holidays)}
    d, k, skipped = start, 0, []
    while k < n:
        d += dt.timedelta(days=sign)
        why = _day_kind(d, holidays)
        if why:
            skipped.append({"day": d, "reason": why})
        else:
            k += 1
    return d, {"unit": unit, "days_counted": n, "skipped": skipped,
               "rule": "Monday to Friday, minus public holidays (legal.holidays); the trigger day not counted",
               "due_day_kind": None}

