"""INS regional indicators -> territory.region_indicators (monthly).

Uses the public API of the INS data portal (http://dataportal.ins.tn/fr/API): POST an XML QueryMessage to
WebApi/GetData on the base C_NSO ("Socio-économique"), dimension RDS_DICT_REGIONS_NSO = the 24 governorates.
Indicators kept (what an investor compares between regions):
  population            11922316  Population au 1er janvier (yearly)
  active_population     27942799  Population active
  employed_population   27942809  Population occupée
  unemployment_rate     derived = (active - employed) / active x 100, same year (marked derived, with the formula)
Governorates are matched by their ISO 3166-2 code (TN-11 ...) to AFI's gouv_id.
"""
import re

import requests

from ..core.fetch import UA
from ..core.source import Source

API = "http://dataportal.ins.tn/WebApi/"
UNITS = {"population": "persons", "active_population": "thousand persons", "employed_population": "thousand persons"}
INDICATORS = {"11922316": "population", "27942799": "active_population", "27942809": "employed_population"}
# ISO 3166-2:TN -> AFI gouv_id (seed/vocabulary.yaml afi_gouv_id)
ISO_TO_AFI = {"TN-11": 1, "TN-12": 2, "TN-13": 3, "TN-14": 4, "TN-31": 5, "TN-23": 6, "TN-81": 7, "TN-71": 8,
              "TN-32": 9, "TN-41": 10, "TN-42": 11, "TN-73": 12, "TN-33": 13, "TN-53": 14, "TN-82": 15, "TN-52": 16,
              "TN-21": 17, "TN-43": 18, "TN-34": 19, "TN-61": 20, "TN-51": 21, "TN-83": 22, "TN-72": 23, "TN-22": 24}


def _post(endpoint, xml):
    r = requests.post(API + endpoint, data=xml.encode("utf-8"), timeout=180,
                      headers={"User-Agent": UA, "Content-Type": "text/xml; charset=utf-8"})
    r.raise_for_status()
    return r.text


class Src(Source):
    category = "territory"

    def fetch(self):
        regions = _post("GetDimensionElements", "<QueryMessage SourceId='C_NSO'><DataWhere><DimensionId WithData='true'>"
                                                 "RDS_DICT_REGIONS_NSO</DimensionId></DataWhere></QueryMessage>")
        govs = {k: (name, iso) for k, name, iso in
                re.findall(r'<Element KEY="(\d+)" NAME="([^"]*)" ISO="(TN-\d+)"', regions)}
        if len(govs) != 24:
            raise ValueError(f"INS: expected 24 governorates, got {len(govs)}")
        labels = {}
        ind = _post("GetDimensionElements", "<QueryMessage SourceId='C_NSO'><DataWhere><DimensionId WithData='true'>"
                                            "RDS_DICT_INDICATORS_NSO</DimensionId></DataWhere></QueryMessage>")
        for k in INDICATORS:
            m = re.search(rf'<Element KEY="{k}" NAME="([^"]*)"', ind)
            labels[k] = m.group(1) if m else INDICATORS[k]
        q = ("<QueryMessage SourceId='C_NSO'><Period From='2000' To='2100' Frequency='Y'></Period><DataWhere>"
             "<Dimension Id='RDS_DICT_INDICATORS_NSO'>" + "".join(f"<Element>{k}</Element>" for k in INDICATORS)
             + "</Dimension><Dimension Id='RDS_DICT_REGIONS_NSO'>" + "".join(f"<Element>{k}</Element>" for k in govs)
             + "</Dimension></DataWhere></QueryMessage>")
        return govs, labels, _post("GetData", q)

    def parse(self, raw):
        govs, labels, data = raw
        if 'State="Success"' not in data[:300]:
            raise ValueError("INS GetData did not succeed: " + data[:200])
        rows = {}
        for year, k, reg, v in re.findall(r'Period="YEARS:(\d{4})"[^>]*RDS_DICT_INDICATORS_NSO="(\d+)" '
                                          r'RDS_DICT_REGIONS_NSO="(\d+)">([^<]+)<', data):
            if reg not in govs:
                continue
            name, iso = govs[reg]
            rows[(ISO_TO_AFI[iso], INDICATORS[k], year)] = dict(
                gouv_id=ISO_TO_AFI[iso], governorate=name, ins_region=reg, code=INDICATORS[k], label=labels[k],
                period=year, value=round(float(v), 4), unit=UNITS[INDICATORS[k]], derived=False, note=None)
        for (gid, code, year), r in list(rows.items()):     # unemployment rate, same governorate and year
            if code != "active_population":
                continue
            emp = rows.get((gid, "employed_population", year))
            if emp and r["value"]:
                rows[(gid, "unemployment_rate", year)] = dict(
                    r, code="unemployment_rate", label="Taux de chômage (calculé)", unit="%", derived=True,
                    value=round(100 * (r["value"] - emp["value"]) / r["value"], 1),
                    note="(population active - population occupée) / population active x 100, INS C_NSO, même année")
        if not rows:
            raise ValueError("INS: no regional value returned")
        self.data_as_of = None
        return list(rows.values())

    def load(self, cur, rows):
        changed = 0
        for r in rows:
            cur.execute("""INSERT INTO territory.region_indicators (gouv_id, governorate, ins_region, code, label, period,
                                                                  value, unit, derived, note, source_id)
                           VALUES (%(gouv_id)s, %(governorate)s, %(ins_region)s, %(code)s, %(label)s, %(period)s,
                                   %(value)s, %(unit)s, %(derived)s, %(note)s, %(sid)s)
                           ON CONFLICT (gouv_id, code, period) DO UPDATE SET value = EXCLUDED.value, label = EXCLUDED.label,
                             governorate = EXCLUDED.governorate, note = EXCLUDED.note, unit = EXCLUDED.unit, fetched_at = now()
                           WHERE (territory.region_indicators.value, territory.region_indicators.unit,
                                  territory.region_indicators.label)
                                 IS DISTINCT FROM (EXCLUDED.value, EXCLUDED.unit, EXCLUDED.label)""",
                        dict(r, sid=self.id))
            changed += cur.rowcount
        return len(rows), changed
