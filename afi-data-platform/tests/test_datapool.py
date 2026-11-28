"""Data-pool checks. Run after `python -m pipelines.cli run-static`:  .venv/Scripts/python -m pytest -q"""
import datetime as dt
import re

import openpyxl
import psycopg
import pytest

from pipelines.core.anonymise import has_pii
from pipelines.core.db import AFI_SOURCE_DIR, connect, setting
from pipelines.core.score_inputs import resolve, score_inputs
from pipelines.core.search import search


@pytest.fixture(scope="module")
def cur():
    with connect() as conn, conn.cursor() as c:
        yield c


def one(cur, sql, *a):
    cur.execute(sql, a)
    return list(cur.fetchone().values())[0]


# --- counts: the pool holds exactly what AFI shared -------------------------
@pytest.mark.parametrize("sql,expected", [
    ("SELECT count(*) FROM territory.zones", 185),
    ("SELECT count(*) FROM territory.lots", 6579),
    ("SELECT count(*) FROM territory.lot_shapes", 5354),
    ("SELECT count(*) FROM territory.amenities", 1501),
    ("SELECT count(*) FROM territory.services", 1628),
    ("SELECT count(*) FROM knowledge.kb_qa", 85),
    ("SELECT count(*) FROM knowledge.questions", 214),
    ("SELECT count(*) FROM knowledge.needs", 38),
    ("SELECT count(*) FROM procurement.plan_2026 WHERE sheet='ao'", 26),
    ("SELECT count(*) FROM procurement.plan_2026 WHERE sheet='consultation'", 5),
    ("SELECT sum(cost_kdt) FROM procurement.plan_2026 WHERE sheet='ao'", 61206),
    ("SELECT sum(cost_kdt) FROM procurement.plan_2026 WHERE sheet='consultation'", 370),
    ("SELECT count(*) FROM procurement.plan_2026 WHERE procedure='simplified'", 10),
    ("SELECT count(*) FROM legal.texts WHERE kind='zone_spec'", 23),
    ("SELECT count(DISTINCT scope) FROM legal.rules WHERE kind='zone_ban' AND params->>'category'='oil_mill'", 12),
    ("SELECT count(DISTINCT scope) FROM legal.rules WHERE kind='zone_ban' AND params->>'category'='tannery'", 12),
    ("SELECT count(*) FROM territory.lot_shapes WHERE NOT ST_IsValid(geom)", 0),
])
def test_counts(cur, sql, expected):
    assert one(cur, sql) == expected


def test_official_pages_kept(cur):
    assert one(cur, "SELECT count(*) FROM knowledge.official_pages WHERE site NOT LIKE 'announce:%%'") >= 150


# --- tracker: recomputed deadlines equal AFI's own sheet --------------------
def test_tracker_deadlines_match_sheet(cur):
    ws = openpyxl.load_workbook(AFI_SOURCE_DIR / "Cycle de vie des marchés publics/use case 2/- version 1.1.xlsx",
                                data_only=True).worksheets[0]
    cur.execute("SELECT row_no, j0, j60, j90, j120, j120_alert, eval_due_calendar FROM procurement.tender_deadlines")
    ours = {r["row_no"]: r for r in cur.fetchall()}
    checked = 0
    for row_no, r in ours.items():
        sheet = {k: ws.cell(row_no, col).value for k, col in
                 (("j0", 22), ("j60", 23), ("j90", 24), ("j120", 25), ("j120_alert", 26), ("eval_due_calendar", 18))}
        for k, v in sheet.items():
            if isinstance(v, dt.datetime) and r[k] is not None:
                assert r[k] == v.date(), f"row {row_no} {k}: ours {r[k]} sheet {v.date()}"
                checked += 1
    assert checked > 50


def test_working_days_skip_weekend_and_holidays(cur):
    assert one(cur, "SELECT legal.add_working_days('2026-07-23', 2)") == dt.date(2026, 7, 27)   # Fri, (Sat, Sun) Mon
    assert one(cur, "SELECT legal.add_working_days('2026-08-12', 1)") == dt.date(2026, 8, 14)   # 13/08 Women's Day
    assert one(cur, "SELECT legal.add_working_days(NULL, 15)") is None


# --- privacy --------------------------------------------------------------
def _role_conn(role, env):
    url = setting("DATABASE_URL")
    url = re.sub(r"//[^@]+@", f"//{role}:{setting(env)}@", url)
    return psycopg.connect(url)


@pytest.mark.parametrize("table", ["territory.lots_private", "territory.lots", "knowledge.questions", "knowledge.needs",
                                   "procurement.tenders"])
def test_afifa_cannot_read_private(table):
    with _role_conn("afifa_ro", "AFIFA_RO_PASSWORD") as c:
        with pytest.raises(psycopg.errors.InsufficientPrivilege):
            c.execute(f"SELECT * FROM {table} LIMIT 1")


def test_afifa_public_views_have_no_personal_columns():
    with _role_conn("afifa_ro", "AFIFA_RO_PASSWORD") as c:
        cols = [d.name for d in c.execute("SELECT * FROM territory.public_lots LIMIT 1").description]
    assert not {"owner_name", "investor_id", "contract_date", "contract_ref"} & set(cols)


def test_afif_cannot_read_owners():
    with _role_conn("afif_ro", "AFIF_RO_PASSWORD") as c:
        with pytest.raises(psycopg.errors.InsufficientPrivilege):
            c.execute("SELECT * FROM territory.lots_private LIMIT 1")


def test_no_pii_in_learning_data(cur):
    # user-generated text only (AFI's own KB answers legitimately contain AFI's public phone numbers)
    cur.execute("SELECT question FROM knowledge.questions UNION ALL SELECT rating_comment FROM knowledge.questions "
                "UNION ALL SELECT questions::text FROM knowledge.needs")
    leaks = [r["question"] for r in cur.fetchall() if has_pii(r["question"])]
    assert not leaks, leaks[:3]


def test_owner_names_not_in_search_index(cur):
    """An owner name may appear in the index only if a public source (official page, KB, law) already contains it
    (e.g. a public body that also holds plots); lots_private itself never feeds the index."""
    cur.execute("SELECT DISTINCT owner_name FROM territory.lots_private WHERE length(owner_name) > 12 LIMIT 300")
    for n in [r["owner_name"] for r in cur.fetchall()]:
        if one(cur, "SELECT count(*) FROM knowledge.chunks WHERE text LIKE %s", f"%{n}%"):
            public = one(cur, "SELECT count(*) FROM knowledge.official_pages WHERE content LIKE %s", f"%{n}%") +                      one(cur, "SELECT count(*) FROM knowledge.kb_qa WHERE answer LIKE %s", f"%{n}%") +                      one(cur, "SELECT count(*) FROM legal.articles WHERE body LIKE %s", f"%{n}%")
            assert public, n


# --- scenarios (data level, independent of the LLM) -------------------------
def test_factory_in_carthage(cur):
    r = score_inputs("usine de plastique", "Carthage")
    assert r["activity"]["code"] == "plastics"
    assert r["place"]["industrial_ok"] is False
    assert len(r["candidates"]) >= 3 and r["candidates"][0]["distance_km"] < 30


def test_olive_oil_ban_has_citation(cur):
    cur.execute("""SELECT r.id, r.article_id, a.body FROM legal.rules r LEFT JOIN legal.articles a ON a.id=r.article_id
                   WHERE r.kind='zone_ban' AND r.params->>'category'='oil_mill'""")
    rows = cur.fetchall()
    assert len(rows) >= 12
    assert sum(1 for r in rows if r["body"] and re.search("huileri", r["body"], re.I)) >= 10


def test_olive_oil_in_banned_zone_is_flagged():
    r = score_inputs("huilerie", "Le Kef")
    assert any(c["banned"] for c in r["candidates"] if c["has_zone_spec"]) or \
        any(c["code_zone"] in ("931804", "9318300") for c in r["candidates"])


@pytest.mark.parametrize("q", ["huilerie", "olive oil mill", "معصرة", "ma3sra zit"])
def test_same_concept_in_every_language(cur, q):
    assert resolve(cur, "activity", q)["key"] == "oil_mill"


@pytest.mark.parametrize("q", ["Carthage", "قرطاج"])
def test_places_in_every_language(cur, q):
    assert resolve(cur, "place", q)["key"] == "Carthage"


def test_search_is_cross_lingual():
    ref = [r["doc_ref"] for r in search("huilerie")][:3]
    for q in ("oil mill", "معصرة", "ma3sra"):
        assert [r["doc_ref"] for r in search(q)][:3] == ref


def test_plan_links_zones(cur):
    assert one(cur, "SELECT code_zone FROM procurement.plan_2026 WHERE id='ao-18'") == "932119"   # Ras El Marj
    assert one(cur, "SELECT code_zone FROM procurement.plan_2026 WHERE id='ao-10'") == "930613"   # Kondar 2


def test_conflicts_are_recorded(cur):
    assert one(cur, "SELECT count(*) FROM legal.conflicts WHERE id='eval-15-days'") == 1


def test_penalty_cap(cur):
    cur.execute("""INSERT INTO procurement.penalty_cases (contract_ref, amount_ht, final_amount_ht, daily_rate, days_late)
                   VALUES ('TEST', 1000000, 1000000, 0.001, 100) RETURNING penalty""")
    assert float(cur.fetchone()["penalty"]) == 50000.0          # 100 000 capped at 5 % = 50 000
    cur.connection.rollback()


def test_every_enabled_source_is_declared_with_a_trigger(cur):
    cur.execute("SELECT id, trigger FROM meta.sources")
    for r in cur.fetchall():
        assert r["trigger"] == "manual" or r["trigger"] == "event" or r["trigger"].startswith("cron:")


# --- demo zones checked by a person on the PDF images (seed/zone_specs.yaml `verified:`) ----------
DEMO = ["931804", "9318300", "932119", "932128", "931301", "932114", "931208", "930207", "930208", "930209"]


def test_demo_zone_deadlines_verified(cur):
    cur.execute("SELECT scope, verified FROM legal.rules WHERE kind='zone_obligation' AND scope = ANY(%s)",
                (["zone:" + z for z in DEMO],))
    rows = cur.fetchall()
    assert rows and all(r["verified"] for r in rows)


@pytest.mark.parametrize("code,cat,banned", [
    ("931804", "oil_mill", True), ("932119", "oil_mill", True), ("931208", "oil_mill", True),
    ("930208", "oil_mill", True),                  # art. 42, heading missed by OCR before
    ("9318300", "oil_mill", False), ("931301", "oil_mill", False), ("932114", "oil_mill", False),  # centre de vie only
    ("932128", "oil_mill", False),                 # only in the classified-industries table
    ("931804", "storage", False),                  # allowed under conditions (art. 2)
])
def test_demo_zone_bans_match_pdf(cur, code, cat, banned):
    assert one(cur, "SELECT count(*) FROM legal.rules WHERE id=%s", f"zone-{code}-ban-{cat}") == int(banned)


def test_storage_ban_outside_subzone_is_conditional(cur):
    assert one(cur, "SELECT params->>'conditional' FROM legal.rules WHERE id='zone-932119-ban-storage'") == "true"


# --- RAG readiness: every chunk can be cited and dated; search works across languages -------------
def test_chunks_carry_citation_fields(cur):
    assert one(cur, "SELECT count(*) FROM knowledge.chunks WHERE citation IS NULL OR as_of IS NULL OR lang IS NULL") == 0
    assert one(cur, "SELECT count(*) FROM knowledge.chunks WHERE length(text) < 60") == 0


def test_dump_pages_keep_their_capture_date(cur):
    # pages that came only from AFI's dump are dated by AFI's crawl, never by our load time
    assert one(cur, "SELECT count(*) FROM knowledge.official_pages WHERE site='fipa' AND captured_at::date >= current_date") == 0


def test_rules_are_searchable(cur):
    assert one(cur, "SELECT count(*) FROM knowledge.chunks WHERE doc_kind='legal_rule'") == \
        one(cur, "SELECT count(*) FROM legal.rules")


@pytest.mark.parametrize("q,kind,must", [
    ("seuil appel d'offres", "legal_rule", "art50"),
    ("délai clôture Kasserine", None, "Kasserine"),
    ("huilerie Kef", "legal_", "Kef"),          # the ban rule or the article itself
    ("ma3sra zit fil Kef", "legal_", "Kef"),
    ("how to get a building permit", None, "bâtir"),
    ("what documents do I need to start a company", None, None),
    ("منحة الاستثمار", None, None),
])
def test_search_answers_common_questions(q, kind, must):
    r = search(q)
    assert r, q
    top = r[0]
    if kind:
        assert top["doc_kind"].startswith(kind), (q, top["doc_kind"])
    if must:
        assert any(must.lower() in (x["text"] + x["doc_ref"]).lower() for x in r[:3]), q
    assert top["citation"] and top["as_of"]


def test_error_checks_pass_except_freshness(cur):
    # freshness checks depend on the scheduler running; everything else must hold after run-static
    cur.execute("SELECT id FROM meta.run_checks() WHERE NOT ok AND severity='error' AND category <> 'meta'")
    assert [r["id"] for r in cur.fetchall()] == []


# --- available plots: LOT_ETAPE 1 + LOT_NATURE 1 reproduces AFI's public map (awaiting AFI confirmation) ------
@pytest.mark.parametrize("zone,available,industrial", [("930211", 17, 19), ("88888", 159, 336)])  # Oueslatia, Gabès I-III
def test_available_plots_match_afi_map(cur, zone, available, industrial):
    cur.execute("SELECT count(*) FILTER (WHERE available) a, count(*) FILTER (WHERE nature = 1) i "
                "FROM territory.public_lots WHERE code_zone = %s", (zone,))
    r = cur.fetchone()
    assert (r["a"], r["i"]) == (available, industrial)


def test_score_uses_available_plots():
    c = score_inputs("huilerie", "Le Kef")["candidates"][0]
    assert "lots_available" in c and "lots_unsold_proxy" not in c


# --- fixed tools: every number an agent says comes from here, with its source and date ------------------------
from pipelines.core import tools as T


def _sourced(r):
    assert r["sources"] and all(s["state"] for s in r["sources"]), r["tool"]
    return r["data"]


def test_tool_search_zones_near_carthage_and_only_available():
    d = _sourced(T.search_zones(near="Carthage", activity="usine plastique", limit=5))
    assert d["zones"] and all(z["lots_available"] > 0 for z in d["zones"])
    dist = [z["distance_km"] for z in d["zones"]]
    assert dist == sorted(dist)


def test_tool_zone_details_hides_owners():
    d = _sourced(T.zone_details("930211"))
    assert d["zone"]["lots_available"] == 17 and len(d["available_lots"]) == 17
    assert set(d["available_lots"][0]) == {"lot_id", "lot_num", "area_lotted_m2", "project_sector"}


@pytest.mark.parametrize("zone,activity,verdict", [
    ("931804", "tannerie", "banned"),                       # Le Kef extension, art. 1 p. 18
    ("932114", "huilerie", "not banned in the zone spec"),  # bans only in the centre de vie
    ("930211", "huilerie", "unknown: no zone spec"),
])
def test_tool_zone_rules_activity_verdict(zone, activity, verdict):
    d = _sourced(T.zone_rules(zone, activity))
    assert d["activity_check"] == verdict
    if verdict == "banned":
        assert d["activity_rule"]["article"] and d["activity_rule"]["page"]


@pytest.mark.parametrize("cat,amount,proc", [("works", 2_500_000, "call_for_tenders"), ("works", 300_000, "simplified"),
                                             ("supplies_other", 50_000, "below_simplified_range")])
def test_tool_procedure_for_amount(cat, amount, proc):
    assert _sourced(T.procedure_for_amount(cat, amount))["procedure"] == proc


def test_tool_procurement_plan_rows_sourced():
    """[A-CBF1] the 2026 plan: 26 calls for tenders + 5 consultations, cost, procedure, planned months in step
    order, import anomalies, and a dated source (annual_plan)."""
    r = T.procurement_plan(limit=200)
    rows = _sourced(r)
    assert len(rows) == 31 and {x["sheet"] for x in rows} == {"ao", "consultation"}
    assert r["sources"][0]["source_id"] == "annual_plan" and r["sources"][0]["data_as_of"]
    ao1 = T.procurement_plan(sheet="ao", row_no=1)["data"][0]
    assert ao1["cost_kdt"] > 0 and ao1["cost_tnd"] == ao1["cost_kdt"] * 1000 and ao1["cost_tax"] is None
    assert [s["step"] for s in ao1["planned"]][:3] == ["specs", "announcement", "opening"]
    assert all({"step", "text", "month"} <= set(s) for s in ao1["planned"])
    assert "cost: excl./incl. tax not stated" in ao1["issues"]
    assert any("HT or TTC" in n for n in r["notes"])


def test_tool_procurement_plan_filters_and_bad_sheet():
    assert all(x["sheet"] == "consultation" for x in T.procurement_plan(sheet="consultation")["data"])
    assert T.procurement_plan(sheet="ao", row_no=999)["data"] == []
    with pytest.raises(LookupError, match="sheet must be"):
        T.procurement_plan(sheet="plan")
def test_procedure_ht_without_vat_rate_gives_no_procedure():
    """[A-BF04] an HT amount is never compared to the TTC thresholds as is."""
    r = T.procedure_for_amount("works", 450_000, tax="HT")
    d = _sourced(r)
    assert d["procedure"] is None and d["status"] == "needs_ttc_amount" and d["compared_amount_tnd"] is None
    assert any("vat_rate" in n and "TTC" in n for n in r["notes"])


def test_procedure_ht_with_vat_rate_converts_then_compares():
    """[A-BF04] 450 000 HT at 19 % = 535 500 TTC > 500 000: call for tenders (HT alone would say simplified)."""
    r = T.procedure_for_amount("works", 450_000, tax="HT", vat_rate=19)
    d = _sourced(r)
    assert d["status"] == "ok" and d["procedure"] == "call_for_tenders"
    assert float(d["calculation"]["to"]["amount_tnd"]) == 535500.0 and d["calculation"]["to"]["tax"] == "TTC"
    assert any("535500" in n and "not checked" in n for n in r["notes"])


def test_procedure_ttc_ignores_vat_rate_and_bad_values_fail():
    d = _sourced(T.procedure_for_amount("works", 450_000, tax="TTC", vat_rate=19))
    assert d["procedure"] == "simplified" and d["calculation"] is None
    with pytest.raises(ValueError, match="percentage"):
        T.procedure_for_amount("works", 450_000, tax="HT", vat_rate=0.19)
    with pytest.raises(LookupError, match="tax must be"):
        T.procedure_for_amount("works", 450_000, tax="HTVA")


RAW_DATES = {"plan_date", "tuneps_date", "opening_at", "sent_eval_date", "report_date", "committee_no",
             "committee_date", "committee_note", "board_no", "board_date", "signed_date", "registered_date"}


def test_tool_tender_deadlines_exposes_raw_dates_not_awardee():
    """[A-BF08] the tracker's own dates and committee fields come with the computed deadlines."""
    d = _sourced(T.tender_deadlines(row_no=23))[0]
    assert RAW_DATES <= set(d) and d["committee_no"] == "06/2026" and d["committee_note"] == "Approuvé"
    assert str(d["sent_eval_date"]) == "2026-06-23" and "awardee" not in d and "amount_tnd" not in d


def test_tool_tender_deadlines_as_of():
    """[A-BF10] eval_days / needs_dg_authorisation for a given day: row 27 sent for evaluation on 19/08/2026,
    no report yet."""
    on = lambda day: _sourced(T.tender_deadlines(row_no=27, as_of=dt.date.fromisoformat(day)))[0]
    assert (on("2026-08-30")["eval_days"], on("2026-08-30")["needs_dg_authorisation"]) == (11, False)
    assert (on("2026-09-10")["eval_days"], on("2026-09-10")["needs_dg_authorisation"]) == (22, True)
    assert on("2026-08-01")["eval_days"] is None                 # not sent yet on that day
    row8 = lambda day: _sourced(T.tender_deadlines(row_no=8, as_of=dt.date.fromisoformat(day)))[0]["eval_days"]
    assert row8("2026-06-01") == 10 and row8("2026-12-01") == 45   # report on 06/07: 45 days, then frozen
    r = T.tender_deadlines(row_no=27, as_of=dt.date(2026, 9, 10))
    assert any("2026-09-10" in n for n in r["notes"]) and str(r["data"][0]["as_of"]) == "2026-09-10"

def test_kb_phone_corrected_from_a_sourced_seed(cur):
    """[D-BF24] kb_qa n° 3 gave AFI's phone with its digit groups reversed; the fix is sourced and only applies
    while AFI's text still has the error."""
    from pipelines.sources.afi_dump import correct_kb, kb_corrections
    fixes = kb_corrections()
    assert all(f["source"] and f["reason"] for f in fixes)
    assert correct_kb(3, "tél. +216 260 124 71", fixes) == "tél. +216 71 124 260"
    assert correct_kb(4, "tél. +216 260 124 71", fixes) == "tél. +216 260 124 71"     # other entries untouched
    cur.execute("SELECT answer FROM knowledge.kb_qa WHERE id = 3")
    answer = cur.fetchone()["answer"]
    assert "+216 71 124 260" in answer and "260 124 71" not in answer


def test_search_zones_unknown_activity_says_so():
    """[D-BF6] an activity outside the vocabulary is said, not silently dropped: zones still listed, no ban verdict."""
    r = T.search_zones(activity="Ölmühle", limit=3)
    d = _sourced(r)
    assert d["activity"] == {"query": "Ölmühle", "recognised": False}
    assert d["zones"] and {z["activity_check"] for z in d["zones"]} == {"unknown: activity not recognised"}
    assert any("activité non reconnue" in n and "Ölmühle" in n for n in r["notes"])
    known = T.search_zones(activity="huilerie", limit=3)
    assert known["data"]["activity"]["code"] == "oil_mill" and not any("non reconnue" in n for n in known["notes"])


def test_tool_late_penalty_capped_at_5pct():
    d = _sourced(T.late_penalty(100000, 100000, "1/1000", 80))
    assert (float(d["penalty_tnd"]), d["capped"]) == (5000.0, True)
    assert float(_sourced(T.late_penalty(100000, 100000, 0.001, 10))["penalty_tnd"]) == 1000.0


# --- A-BF02 / Q15: every cited article says its version, and an unknown version stays unknown ----------------
VERSION_KEYS = {"legal_version", "in_force_from", "stored_revision", "stored_from", "stored_to"}


@pytest.mark.parametrize("call", [lambda: T.procedure_for_amount("works", 300_000)["data"]["rule"],
                                  lambda: T.late_penalty(100000, 100000, 0.001, 10)["data"]["rule"],
                                  lambda: T.zone_rules("931804", "tannerie")["data"]["activity_rule"]])
def test_legal_tools_expose_version_fields(call):
    rule = call()
    assert VERSION_KEYS <= set(rule)
    assert rule["stored_revision"] >= 1


def test_unknown_legal_version_is_none_and_said(cur):
    # the late-penalty rule's text (AFI's contract rule) has no known legal version (the decree has one since A-BF02)
    r = T.late_penalty(100000, 100000, 0.001, 10)
    if r["data"]["rule"]["legal_version"] is not None:
        pytest.skip("a real legal version was entered for the penalty rule's text")
    assert r["data"]["rule"]["stored_revision"] >= 1           # never the stored copy counter as the version
    assert T.VERSION_NOTE in r["notes"]


def test_decree_version_and_entry_into_force_come_from_the_jort(cur):
    """[A-BF02] decree 2014-1039 as amended by 2018-416: version, entry into force (art. 193) and the official
    original, each with where it was read. The article bodies stay summaries: verified stays false."""
    cur.execute("SELECT legal_version, in_force_from, version_source, url FROM legal.texts WHERE id = 'decree-2014-1039'")
    t = cur.fetchone()
    assert "2018-416" in t["legal_version"] and "JORT n° 22 du 18 mars 2014" in t["legal_version"]
    assert str(t["in_force_from"]) == "2014-06-01" and "art. 193" in t["version_source"]
    assert t["url"].startswith("https://www.marchespublics.gov.tn/fr/legislations/")
    r = T.procedure_for_amount("works", 300_000)
    rule = r["data"]["rule"]
    assert rule["legal_version"] == t["legal_version"] and rule["text_url"] == t["url"] and rule["verified"] is False
    assert T.VERSION_NOTE not in r["notes"] and any("summary" in n for n in r["notes"])


def test_decree_passages_link_to_the_official_original():
    r = search("article 72 avis commission de contrôle", agent="afif", kinds=["legal_article"], limit=3)
    assert r and r[0]["url"].startswith("https://www.marchespublics.gov.tn/") and r[0]["verified"] is False
    assert r[0]["version_source"]


@pytest.mark.parametrize("q, number", [("Que dit l'article 72 ?", "72"), ("art. 50 seuils", "50"),
                                       ("ما ينص عليه الفصل 104", "104")])
def test_search_names_an_article_puts_it_first(q, number):
    """[A-BF17] a question naming an article number gets that decree article first, not ONMP pages."""
    r = search(q, agent="afif", limit=5)
    assert r[0]["doc_kind"] == "legal_article" and r[0]["citation"].endswith(f"— {number}")
    assert f"article:{number}" in r[0]["concepts"]


def test_search_legal_passages_carry_version_fields():
    r = search("seuil appel d'offres travaux", agent="afif", kinds=["legal_article", "legal_rule"], limit=5)
    assert r and all(VERSION_KEYS <= set(x) for x in r)
    assert any(x["stored_revision"] for x in r)
    other = search("autorisation de bâtir", agent="afifa", kinds=["kb_qa", "official_page"], limit=3)
    assert all(not (VERSION_KEYS & set(x)) for x in other)


def test_tool_tender_deadlines_with_alerts():
    d = _sourced(T.tender_deadlines(row_no=8))
    assert d[0]["j120"] == dt.date(2026, 9, 17) and d[0]["alerts"]


def test_search_zone_filter_and_tool_pointer():
    r = search("huilerie interdite", agent="afifa", code_zone="931804", limit=5)
    assert r and all(x["code_zone"] in (None, "931804") for x in r)
    assert r[0]["tool"] == "zone_rules?code_zone=931804"


# --- live sources connected 2026-11-26: BCT rates, INS indicators, OSM services ----------------------------------
def test_exchange_rate_tool():
    d = _sourced(T.exchange_rate("eur", amount_tnd=1000))
    assert 2 < float(d["tnd_per_1"]) < 6 and float(d["amount_in_currency"]) > 0


def test_region_indicators_in_zone_details():
    d = _sourced(T.zone_details("930211"))                       # Oueslatia, Kairouan
    codes = {r["code"] for r in d["region_indicators"]}
    assert {"population", "unemployment_rate"} <= codes
    assert all(0 < float(r["value"]) < 100 for r in d["region_indicators"] if r["code"] == "unemployment_rate")


def test_bad_zone_location_is_flagged_not_used(cur):
    assert one(cur, "SELECT count(*) FROM territory.zones WHERE location IS NOT NULL "
                    "AND NOT territory.zone_location_ok(location)") <= 2
    d = T.zone_details("930904")["data"]                          # Menzel Bourguiba 2: lon = lat in AFI's data
    assert d["zone"]["location_ok"] is False
    near = _sourced(T.search_zones(near="Bizerte", only_available=False, limit=50))["zones"]
    assert all(z["distance_km"] is None for z in near if z["code_zone"] == "930904")


def test_osm_services_nearby(cur):
    assert one(cur, "SELECT count(*) FROM territory.services s JOIN territory.zones z USING (code_zone) "
                    "WHERE territory.zone_location_ok(z.location) AND s.distance_km > 150") == 0


def test_unverified_jort_pages_not_indexed(cur):
    assert one(cur, "SELECT count(*) FROM knowledge.chunks c JOIN legal.articles a "
                    "ON c.doc_kind='legal_article' AND c.doc_ref=a.id::text "
                    "WHERE a.source_id='jort' AND NOT a.verified") == 0


def test_search_blocks_stale_unverified_jort_chunk(cur, monkeypatch):
    import importlib
    from contextlib import contextmanager
    module = importlib.import_module('pipelines.core.search')
    cur.execute("SELECT id FROM legal.articles WHERE source_id='jort' AND NOT verified AND valid_to IS NULL LIMIT 1")
    article = cur.fetchone()
    if not article:
        pytest.skip('No unverified JORT article loaded')
    cur.execute('SAVEPOINT jort_search_test')
    try:
        cur.execute("""INSERT INTO knowledge.chunks (doc_kind,doc_ref,category,agents,text,hash,verified)
                       VALUES ('legal_article',%s,'legal',ARRAY['afif'],%s,%s,true) RETURNING id""",
                    (str(article['id']), 'safetyuniquexxx test', 'test-jort-safety'))
        chunk_id = cur.fetchone()['id']
        class ExistingConnection:
            def __enter__(self): return self
            def __exit__(self, *args): return False
            @contextmanager
            def cursor(self): yield cur
        monkeypatch.setattr(module, 'connect', lambda: ExistingConnection())
        monkeypatch.setattr(module, '_vector_hits', lambda *a, **kw: [])
        assert not module.search('safetyuniquexxx', agent='afif')
        # Even a stale vector result cannot reintroduce the chunk during fusion.
        monkeypatch.setattr(module, '_vector_hits', lambda *a, **kw: [chunk_id])
        assert not module.search('safetyuniquexxx', agent='afif')
    finally:
        cur.execute('ROLLBACK TO SAVEPOINT jort_search_test')
        cur.execute('RELEASE SAVEPOINT jort_search_test')


def test_jort_key_accepts_duplicate_titles(cur):
    cur.execute('SAVEPOINT jort_key_test')
    try:
        cur.execute("""INSERT INTO legal.jort_texts (issue_year,issue_no,issue_date,row_no,title)
                       VALUES (9999,9999,'9999-01-01',1,'same title'), (9999,9999,'9999-01-01',2,'same title')""")
        assert one(cur, "SELECT count(*) FROM legal.jort_texts WHERE issue_year=9999 AND issue_no=9999") == 2
    finally:
        cur.execute('ROLLBACK TO SAVEPOINT jort_key_test')
        cur.execute('RELEASE SAVEPOINT jort_key_test')
