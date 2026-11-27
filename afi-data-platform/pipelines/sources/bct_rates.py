"""BCT exchange rates -> knowledge.fx_rates (weekdays).

Reads the public page https://www.bct.gov.tn/bct/siteprod/cours.jsp, which shows the latest published day:
  - "Cours Moyens des Devises Cotées en dinar tunisien" (interbank market)  -> kind interbank_avg
  - "Cours Moyens en dinar tunisien pour le Change Manuel"                  -> kind manual_change
For foreign investors comparing costs. Informative only: Afifa never converts a price into a promise.
"""
import datetime as dt
import re

from bs4 import BeautifulSoup

from ..core import fetch
from ..core.source import Source

KINDS = [("Change Manuel", "manual_change"), ("Devises Cot", "interbank_avg")]


def _num(s):
    return float(s.replace("\xa0", "").replace(" ", "").replace(",", "."))


class Src(Source):
    category = "knowledge"

    def fetch(self):
        return fetch.get(self.conf.get("url", "https://www.bct.gov.tn/bct/siteprod/cours.jsp"))

    def parse(self, html):
        soup = BeautifulSoup(html, "html.parser")
        text = soup.get_text(" ", strip=True)
        dates = re.findall(r"\b(\d{2})/(\d{2})/(\d{4})\b", text)
        if not dates:
            raise ValueError("BCT page: no rate date found")
        d, m, y = dates[0]
        day = dt.date(int(y), int(m), int(d))
        self.data_as_of = dt.datetime(day.year, day.month, day.day, tzinfo=dt.timezone.utc)
        rows = []
        for tb in soup.find_all("table"):
            head = [r.get_text(" ", strip=True) for r in tb.find_all("tr")[:1]]
            if not head or "Sigle" not in head[0]:
                continue
            title = " ".join(s.strip() for s in tb.find_all_previous(string=re.compile(r"Cours Moyens"), limit=1))
            kind = next((k for key, k in KINDS if key.lower() in title.lower()), None)
            if not kind:
                continue
            for tr in tb.find_all("tr")[1:]:
                c = [x.get_text(" ", strip=True) for x in tr.find_all("td")]
                if len(c) >= 4 and re.fullmatch(r"[A-Z]{3}", c[1]):
                    rows.append({"rate_date": day, "kind": kind, "currency": c[1], "name": c[0].replace("(*)", "").strip(),
                                 "unit": int(c[2]), "rate_tnd": _num(c[3])})
        if not any(r["currency"] == "EUR" for r in rows):
            raise ValueError("BCT page: rate tables not found (layout changed?)")
        return rows

    def load(self, cur, rows):
        changed = 0
        for r in rows:
            cur.execute("""INSERT INTO knowledge.fx_rates (rate_date, kind, currency, name, unit, rate_tnd, source_id)
                           VALUES (%(rate_date)s, %(kind)s, %(currency)s, %(name)s, %(unit)s, %(rate_tnd)s, %(sid)s)
                           ON CONFLICT (rate_date, kind, currency) DO UPDATE SET rate_tnd = EXCLUDED.rate_tnd,
                             unit = EXCLUDED.unit, name = EXCLUDED.name, fetched_at = now()
                           WHERE knowledge.fx_rates.rate_tnd IS DISTINCT FROM EXCLUDED.rate_tnd""",
                        dict(r, sid=self.id))
            changed += cur.rowcount
        return len(rows), changed
