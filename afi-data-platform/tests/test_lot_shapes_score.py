"""PR-P6: the `lot_shapes` (map polygons, no owner) and `score_inputs` tools."""
import json

import pytest

from pipelines.core.db import connect
from pipelines.core.tools import AGENT_TOOLS, TOOLS, lot_shapes, score_inputs

ZONE = "931803"          # El Krib: one of the 10 demo zones, with plot shapes


@pytest.fixture(scope="module")
def private_columns():
    with connect() as conn, conn.cursor() as cur:
        cur.execute("""SELECT column_name FROM information_schema.columns
                       WHERE table_schema = 'territory' AND table_name = 'lots_private'""")
        cols = {r["column_name"] for r in cur.fetchall()}
    assert {"owner_name", "investor_id", "contract_ref"} <= cols
    return cols - {"lot_id", "source_id", "fetched_at", "hash"}     # the key and bookkeeping are not private


def test_registered_for_afifa_only():
    assert {"lot_shapes", "score_inputs"} <= set(TOOLS)
    assert {"lot_shapes", "score_inputs"} <= set(AGENT_TOOLS["afifa"])
    assert "lot_shapes" not in AGENT_TOOLS["afif"]


def test_lot_shapes_is_geojson():
    r = lot_shapes(ZONE)
    fc = r["data"]
    assert r["tool"] == "lot_shapes" and r["sources"][0]["source_id"] == "afi_dump"
    assert fc["type"] == "FeatureCollection" and fc["code_zone"] == ZONE
    assert fc["count"] == len(fc["features"]) > 0
    with connect() as conn, conn.cursor() as cur:
        cur.execute("SELECT count(*) n FROM territory.lot_shapes WHERE code_zone = %s", (ZONE,))
        assert fc["count"] == cur.fetchone()["n"]
    f = fc["features"][0]
    assert f["type"] == "Feature" and f["geometry"]["type"] in ("Polygon", "GeometryCollection")
    lon, lat = f["geometry"]["coordinates"][0][0]
    assert 7 < lon < 12 and 30 < lat < 38                            # WGS84 in Tunisia
    xmin, ymin, xmax, ymax = fc["bbox"]
    assert xmin <= lon <= xmax and ymin <= lat <= ymax
    assert {"lot_num", "area_lotted_m2", "available", "project_sector"} <= set(f["properties"])


def test_lot_shapes_only_available():
    all_ = lot_shapes(ZONE)["data"]["features"]
    avail = lot_shapes(ZONE, only_available=True)["data"]["features"]
    assert 0 < len(avail) < len(all_)
    assert all(f["properties"]["available"] is True for f in avail)
    assert len(avail) == sum(1 for f in all_ if f["properties"]["available"])


def test_lot_shapes_never_exposes_private_data(private_columns):
    """No field of territory.lots_private can appear, by name or by value, in any zone's output."""
    with connect() as conn, conn.cursor() as cur:
        cur.execute("""SELECT DISTINCT s.code_zone FROM territory.lot_shapes s
                       JOIN territory.lots l ON l.code_zone = s.code_zone AND l.lot_num = s.lot_num
                       JOIN territory.lots_private p USING (lot_id) WHERE p.owner_name IS NOT NULL
                       ORDER BY 1 LIMIT 5""")
        zones = [r["code_zone"] for r in cur.fetchall()] or [ZONE]
        for z in zones:
            fc = lot_shapes(z)["data"]
            keys = set(fc) | {k for f in fc["features"] for k in f["properties"]}
            assert not keys & private_columns, keys & private_columns
            blob = json.dumps(fc, ensure_ascii=False, default=str)
            cur.execute("""SELECT DISTINCT p.owner_name, p.investor_id, p.contract_ref FROM territory.lots_private p
                           JOIN territory.lots l USING (lot_id) WHERE l.code_zone = %s""", (z,))
            for row in cur.fetchall():
                for v in row.values():
                    if v and len(str(v).strip()) >= 5:
                        assert str(v).strip() not in blob, f"private value leaked in lot_shapes({z})"


def test_lot_shapes_unknown_zone():
    with pytest.raises(LookupError):
        lot_shapes("000000")


def test_score_inputs_factory_in_carthage():
    r = score_inputs("usine plastique", "Carthage")
    assert r["tool"] == "score_inputs" and {s["source_id"] for s in r["sources"]} >= {"afi_dump", "zone_specs"}
    x = r["data"]
    assert x["activity"]["code"] == "plastics"
    assert x["place"]["name_fr"] == "Carthage" and x["place"]["industrial_ok"] is False
    c = x["candidates"]
    assert len(c) >= 3 and c[0]["distance_km"] < 30
    assert {"banned", "regional_dev", "price_m2", "lots_available", "has_zone_spec", "location_ok"} <= set(c[0])
    assert any("LOT_ETAPE" in n for n in r["notes"])


def test_score_inputs_with_zone_code():
    x = score_inputs("huilerie", code_zone=ZONE, limit=5)["data"]
    assert x["activity"]["ban_category"] == "oil_mill"
    assert x["place"]["code_zone"] == ZONE and x["place"]["is_afi_zone"] is True
    assert x["candidates"][0]["code_zone"] == ZONE and x["candidates"][0]["distance_km"] == 0
    assert len(x["candidates"]) == 5


def test_score_inputs_wrong_coordinates_zone_gives_no_distance():
    x = score_inputs("huilerie", code_zone="930904", limit=3)["data"]       # lon = lat in AFI's data
    assert x["place"]["lon"] is None and all(c["distance_km"] is None for c in x["candidates"])


def test_score_inputs_errors():
    with pytest.raises(LookupError):
        score_inputs("zzqx activité inconnue", "Carthage")
    with pytest.raises(LookupError):
        score_inputs("huilerie", code_zone="000000")
    with pytest.raises(ValueError):
        score_inputs("huilerie", "Carthage", code_zone=ZONE)
