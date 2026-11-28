"""PR-P5 / A-ANX2: the deadline engine and the `deadline` / `deadline_rules` tools."""
import datetime as dt

import pytest

from pipelines.core import deadlines as D
from pipelines.core.db import connect
from pipelines.core.tools import AGENT_TOOLS, TOOLS, deadline, deadline_rules

d = dt.date


# --- pure engine (no database) -----------------------------------------------------------------------
def test_engine_calendar_does_not_move_due_date():
    due, det = D.compute(d(2026, 11, 27), 1, "calendar", {})
    assert due == d(2026, 11, 28) and det["due_day_kind"] == "saturday"


def test_engine_working_days_skip_weekend_and_holiday():
    hol = {d(2026, 12, 1): "test holiday"}
    due, det = D.compute(d(2026, 11, 27), 3, "working", hol)          # Fri -> Mon 30, (Tue 1 off), Wed 2, Thu 3
    assert due == d(2026, 12, 3)
    assert [s["day"] for s in det["skipped"]] == [d(2026, 11, 28), d(2026, 11, 29), d(2026, 12, 1)]
    assert det["skipped"][-1]["reason"] == "holiday: test holiday"


def test_engine_before_and_months():
    assert D.compute(d(2027, 1, 18), 3, "working", {}, "before")[0] == d(2027, 1, 13)
    assert D.compute(d(2026, 8, 31), 6, "months", {})[0] == d(2027, 2, 28)       # clamped to month end


def test_engine_rejects_bad_input():
    with pytest.raises(ValueError):
        D.parse_date("27/11/2026")
    with pytest.raises(ValueError):
        D.compute(d(2026, 1, 1), 3, "weeks", {})


# --- tool, on the loaded legal seed --------------------------------------------------------------------
def test_registered_for_both_agents():
    assert {"deadline", "deadline_rules"} <= set(TOOLS)
    assert "deadline" in AGENT_TOOLS["afif"] and "deadline" in AGENT_TOOLS["afifa"]


def test_art104_90_then_20_days():
    a = deadline("deadline-art104-file", "2026-11-27")
    assert a["tool"] == "deadline" and a["sources"][0]["source_id"] == "legal_seed"
    x = a["data"]
    assert (x["due_date"], x["unit"], x["duration"], x["status"]) == (d(2027, 2, 25), "calendar", 90, "active")
    assert x["rule"]["article"] == "104" and x["trigger_event"] == "final_acceptance"
    assert any("not the official JORT text" in n for n in a["notes"])
    b = deadline("deadline-art104-exam", x["due_date"])["data"]
    assert (b["due_date"], b["duration"]) == (d(2027, 3, 17), 20)


def test_working_days_across_holidays_match_sql_and_show_conflict():
    r = deadline("spec-eval-15-working", "2026-12-25")
    x = r["data"]
    assert x["due_date"] == d(2027, 1, 19) and x["unit"] == "working"
    skipped = {s["day"]: s["reason"] for s in x["calculation"]["skipped"]}
    assert skipped[d(2027, 1, 1)].startswith("holiday") and skipped[d(2027, 1, 14)].startswith("holiday")
    with connect() as conn, conn.cursor() as cur:                     # same answer as the SQL used by the tracker
        cur.execute("SELECT legal.add_working_days('2026-12-25', 15) AS due")
        assert cur.fetchone()["due"] == x["due_date"]
    # the 15 calendar vs working days conflict is shown, with the other reading's date, never decided
    assert x["status"] == "to_confirm"
    c = x["conflicts"][0]
    assert c["conflict"] == "eval-15-days" and c["other_rule"] == "tracker-eval-15-calendar"
    assert c["other_due_date"] == d(2027, 1, 9)
    assert any("open conflict" in n and "both" in n for n in r["notes"])


def test_unit_override_and_unknown_holidays():
    r = deadline("spec-eval-15-working", "2026-12-25", unit_override="calendar")
    assert r["data"]["due_date"] == d(2027, 1, 9) and r["data"]["rule_unit"] == "working"
    assert any("unit overridden" in n for n in r["notes"])
    late = deadline("spec-eval-15-working", "2027-12-20")
    assert any("holidays unknown for 2028" in n for n in late["notes"])


def test_tracker_milestones_match_view_formula():
    m = {x["label"]: x["due_date"] for x in deadline("tracker-bid-validity", "2026-11-27")["data"]["milestones"]}
    assert m["J0"] == d(2026, 11, 28) and m["J120"] == d(2026, 11, 28) + dt.timedelta(120)
    assert m["J120-45 alert"] == d(2026, 11, 28) + dt.timedelta(75)


def test_zone_obligation_in_months():
    rules = deadline_rules(scope="zone:931803")["data"]
    fence = next(r for r in rules if r["rule_id"] == "zone-931803-fence")
    assert fence["unit"] == "months"
    x = deadline("zone-931803-fence", "2026-01-31")["data"]
    assert x["due_date"] == D.add_months(d(2026, 1, 31), fence["n"])
    assert x["conflicts"][0]["conflict"] == "four-months-vs-zone-deadlines"


def test_rule_list_and_errors():
    ids = {r["rule_id"] for r in deadline_rules()["data"]}
    assert {"deadline-art104-file", "deadline-art72-opinion", "spec-eval-15-working", "land-regional-4-months"} <= ids
    assert "art50-works" not in ids and "penalty-late" not in ids
    with pytest.raises(LookupError):
        deadline("no-such-rule", "2026-11-27")
    with pytest.raises(LookupError):
        deadline("art50-works", "2026-11-27")                        # a threshold is not a deadline
    with pytest.raises(ValueError):
        deadline("deadline-art104-file", "not a date")
    with pytest.raises(ValueError):
        deadline("deadline-art104-file", "2026-11-27", unit_override="weeks")


def test_rule_list_gives_document_kind_and_only_its_own_sources():
    """[A-ANX2] each rule says what kind of document it comes from; procurement rules do not cite the zone specs."""
    r = deadline_rules(scope="procurement")
    rules = {x["rule_id"]: x for x in r["data"]}
    assert rules["deadline-art72-opinion"]["document_kind"] == "decree"
    assert rules["tracker-eval-15-calendar"]["document_kind"] == "internal_note"
    assert rules["spec-eval-15-working"]["document_kind"] is None and rules["spec-eval-15-working"]["basis"]
    assert any("spec-eval-15-working" in n for n in r["notes"])
    assert [s["source_id"] for s in r["sources"]] == ["legal_seed"]
    zone = deadline_rules(scope="zone:931803")
    assert {x["document_kind"] for x in zone["data"]} == {"zone_spec"}
    assert [s["source_id"] for s in zone["sources"]] == ["zone_specs"]
