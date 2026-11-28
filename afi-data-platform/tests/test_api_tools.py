"""GET /tools/<name>: a badly typed, unknown or missing parameter is the caller's mistake -> HTTP 400 with a clear
message, never a 500. The app is called in-process through ASGI (no server, no scheduler, no extra package)."""
import asyncio
import json
from urllib.parse import urlencode

import pytest

from pipelines.core.scheduler import build_app
from pipelines.core.tools import parse_args


@pytest.fixture(scope="module")
def app():
    return build_app()


def get(app, path, **params):
    """Minimal ASGI GET -> (status, decoded JSON body)."""
    scope = {"type": "http", "asgi": {"version": "3.0"}, "http_version": "1.1", "method": "GET", "scheme": "http",
             "path": path, "raw_path": path.encode(), "root_path": "",
             "query_string": urlencode(params).encode(), "headers": [], "client": ("127.0.0.1", 1),
             "server": ("127.0.0.1", 8800)}
    out = {"status": None, "body": b""}

    async def receive():
        return {"type": "http.request", "body": b"", "more_body": False}

    async def send(msg):
        if msg["type"] == "http.response.start":
            out["status"] = msg["status"]
        elif msg["type"] == "http.response.body":
            out["body"] += msg.get("body", b"")

    asyncio.run(app(scope, receive, send))
    return out["status"], json.loads(out["body"] or b"null")


@pytest.mark.parametrize("path,params,message", [
    ("/tools/search_zones", {"min_area_m2": "abc"}, "min_area_m2 must be a number"),
    ("/tools/search_zones", {"limit": "dix"}, "limit must be a whole number"),
    ("/tools/search_zones", {"only_available": "peut-être"}, "only_available must be true or false"),
    ("/tools/search_zones", {"colour": "red"}, "unknown parameter for search_zones: colour"),
    ("/tools/zone_details", {}, "missing parameter for zone_details: code_zone"),
    ("/tools/procedure_for_amount", {"category": "works", "amount_tnd": "beaucoup"}, "amount_tnd must be a number"),
    ("/tools/late_penalty", {"amount_ht": "1000", "final_amount_ht": "inf", "daily_rate": "0.001", "days_late": "3"},
     "final_amount_ht must be a finite number"),
    ("/tools/zone_details", {"code_zone": "000000"}, "unknown zone"),
    ("/tools/tender_deadlines", {"as_of": "10/09/2026"}, "as_of must be a date YYYY-MM-DD"),

    ("/tools/procurement_plan", {"row_no": "un"}, "row_no must be a whole number"),
    ("/tools/procedure_for_amount", {"category": "works", "amount_tnd": "1", "tax": "HT", "vat_rate": "0.19"},
     "vat_rate is a percentage"),
])
def test_bad_parameters_give_400(app, path, params, message):
    status, body = get(app, path, **params)
    assert status == 400, body
    assert message in body["detail"]


def test_unknown_tool_is_404(app):
    assert get(app, "/tools/no_such_tool")[0] == 404


def test_good_parameters_still_work(app):
    status, body = get(app, "/tools/search_zones", min_area_m2="3000", only_available="true", limit="3")
    assert status == 200 and body["tool"] == "search_zones" and len(body["data"]["zones"]) <= 3
    status, body = get(app, "/tools/procedure_for_amount", category="works", amount_tnd="450000")
    assert status == 200 and body["data"]["procedure"] == "simplified"


def test_parse_args_types_and_empty_values():
    a = parse_args("search_zones", [("min_area_m2", "3000.5"), ("regional_dev", "false"), ("limit", "4"),
                                    ("governorate", "")])
    assert a == {"min_area_m2": __import__("decimal").Decimal("3000.5"), "regional_dev": False, "limit": 4}
    with pytest.raises(ValueError, match="given twice"):
        parse_args("search_zones", [("limit", "3"), ("limit", "4")])


def test_tender_deadlines_as_of_on_the_api(app):
    status, body = get(app, "/tools/tender_deadlines", row_no="27", as_of="2026-09-10")
    assert status == 200 and body["data"][0]["eval_days"] == 22 and body["data"][0]["needs_dg_authorisation"] is True

def test_procurement_plan_on_the_api(app):
    status, body = get(app, "/tools/procurement_plan", sheet="consultation")
    assert status == 200 and body["data"] and body["sources"][0]["source_id"] == "annual_plan"
