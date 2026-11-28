"""JORT legal watch -> legal.jort_texts (+ legal.texts / legal.articles for the relevant texts). Daily.

The Imprimerie Officielle site (www.iort.gov.tn) is a WinDev application: every link is a form submission
(`_JSL(_PAGE_,'<button>')` = POST the page form with WD_BUTTON_CLICK_=<button>). We replay what a visitor's
clicks send, with plain HTTP and one session, no browser:
  CONNECT/SITEIORT -> M32 (French) -> A5 (latest issue) -> A21 "Recherche journal" (the 5 latest issues)
  -> A7=row + A14 (open issue): every text with ministry and title -> A12=n + A6 "PDF-texte": that text's PDF.
Each listed text is recorded; matching titles are downloaded as PDF extracts (which can include adjacent
content). The extracts are unverified and must be checked against the official original.
Each daily run reads the 5 latest issues and skips those already read in full, so a few missed days lose
nothing (JORT appears about twice a week). Older issues are not backfilled.
"""
import datetime as dt
import html as htmlmod
import re
import time
import unicodedata

import pymupdf as fitz
import requests
from bs4 import BeautifulSoup

from ..core.db import connect, row_hash, upsert
from ..core.fetch import UA
from ..core.source import Source

BASE = "http://www.iort.gov.tn"
START = BASE + "/WD120AWP/WD120Awp.exe/CONNECT/SITEIORT"
ISSUE_RE = re.compile(r"JORT n°\s*:?\s*(\d+)\s+du\s+(\d{2})/(\d{2})/(\d{4})")
LIST_RE = re.compile(r"A7\.value=(\d+);javascript:\{_JSL\(_PAGE_,'A14'[^>]*>JORT n&deg;: (\d+) du \d{2}/\d{2}/(\d{4})")

# topic -> words (accents removed, lower case). A text is relevant if its title matches at least one topic.
TOPICS = {
    "procurement": ["marches publics", "marche public", "commande publique", "achat public", "achats publics",
                    "haute instance de la commande", "tuneps", "observatoire national des marches"],
    "industrial_land": ["agence fonciere industrielle", "zone industrielle", "zones industrielles", "zones d'activites",
                        "terrains industriels", "lotissement industriel", "parc d'activites", "technopole"],
    "investment": ["investissement", "incitations", "avantages fiscaux", "agence de promotion de l'industrie",
                   "apii", "fipa", "instance tunisienne de l'investissement", "code des investissements"],
    "regional_development": ["developpement regional", "zones de developpement regional", "fonds de developpement"],
    "industry": ["ministere de l'industrie", "secteur industriel", "entreprises industrielles", "huileries",
                 "tanneries", "etablissements dangereux"],
}
KINDS = [("loi", "loi"), ("décret", "decret"), ("decret", "decret"), ("arrêté", "arrete"), ("arrete", "arrete"),
         ("avis", "avis")]


def _plain(s):
    s = unicodedata.normalize("NFD", (s or "").replace("’", "'").replace("\x92", "'"))
    return "".join(c for c in s if unicodedata.category(c) != "Mn").lower()


def topics_of(title):
    t = _plain(title)
    return sorted(k for k, words in TOPICS.items() if any(w in t for w in words))


def _pdf_button(page):
    link = next((a for a in BeautifulSoup(page.content, 'html.parser').find_all('a')
                 if a.get_text(' ', strip=True) == 'PDF-texte'), None)
    match = re.search(r"_JSL\(_PAGE_,'(\w+)'", link.get('href', '')) if link else None
    if not match:
        raise ValueError('IORT: PDF-texte button not found (layout changed?)')
    return match.group(1)


class Src(Source):
    category = "legal"

    def _click(self, resp, button, extra=None):
        form = BeautifulSoup(resp.content, "html.parser").find("form")
        if form is None:
            raise ValueError(f"IORT: no form on the page before '{button}' (site changed?)")
        data = {i.get("name"): i.get("value") or "" for i in form.find_all("input") if i.get("name")}
        data.update({"WD_BUTTON_CLICK_": button, "WD_ACTION_": ""}, **(extra or {}))
        time.sleep(1.0)
        r = self.s.post(BASE + form.get("action"), data=data, timeout=40)
        r.raise_for_status()
        return r

    def _open_listing(self):
        """New WinDev session -> page listing the 5 latest issues."""
        self.s = requests.Session()
        self.s.headers["User-Agent"] = UA
        home = self.s.get(START, timeout=40)
        home.raise_for_status()
        latest = self._click(self._click(home, "M32"), "A5")
        return self._click(latest, "A21")

    def _open_issue(self, row):
        """Fresh WinDev context, then open the issue at `row`. IORT sometimes answers a page without a form
        when sessions are opened quickly: one retry after a pause."""
        for attempt in (1, 2):
            try:
                return self._click(self._open_listing(), "A14", {"A7": str(row)})
            except ValueError as e:
                if attempt == 2 or "no form on the page" not in str(e):
                    raise
                time.sleep(5)

    @staticmethod
    def _issue(page, allow_empty=False):
        """One issue page -> number, date and every text (ministry, title, looper row).

        A just-published issue can show only its header and PDF button before IORT lists its texts:
        with `allow_empty` (the newest issue only) it comes back with no items instead of failing."""
        soup = BeautifulSoup(page.content, "html.parser")
        m = ISSUE_RE.search(soup.get_text(" ", strip=True))
        if not m:
            raise ValueError("IORT: issue number/date not found (layout changed?)")
        items, ministry = [], None
        for row in soup.select("div[id^=A12_]"):
            head = row.find(id=re.compile(r"_\d+_A3$"))
            ministry = head.get_text(" ", strip=True) if head and head.get_text(strip=True) else ministry
            a = row.find("a", attrs={"name": "A2"})
            if a:
                title = htmlmod.unescape(a.get_text(" ", strip=True))
                t = _plain(title)
                items.append({"row_no": int(row["id"].split("_")[1]), "ministry": ministry, "title": title,
                              "topics": topics_of(title), "pdf_text": None,
                              "doc_kind": next((k for w, k in KINDS if t.startswith(_plain(w))), "other")})
        if not items and not allow_empty:
            raise ValueError("IORT: issue contains no text rows (layout changed?)")
        return {"issue_no": int(m.group(1)), "issue_date": dt.date(int(m.group(4)), int(m.group(3)), int(m.group(2))),
                "items": items}

    def fetch(self):
        with connect() as conn, conn.cursor() as cur:       # issues already read, every relevant text in full
            cur.execute("""SELECT i.issue_year, i.issue_no FROM legal.jort_issues i
                           JOIN legal.jort_texts t USING (issue_year, issue_no)
                           GROUP BY i.issue_year, i.issue_no, i.item_count
                           HAVING count(*) = i.item_count AND bool_and(NOT t.relevant OR t.text_id IS NOT NULL)""")
            done = {(r["issue_year"], r["issue_no"]) for r in cur.fetchall()}
        listing = self._open_listing()
        dates = ISSUE_RE.findall(BeautifulSoup(listing.content, 'html.parser').get_text(' ', strip=True))
        if dates:
            self.data_as_of = max(dt.datetime(int(y), int(m), int(d), tzinfo=dt.timezone.utc)
                                  for _, d, m, y in dates)
        rows = [(int(r), int(n), int(y)) for r, n, y in LIST_RE.findall(listing.content.decode("latin-1"))]
        if not rows:
            raise ValueError("IORT: list of latest issues not found (layout changed?)")
        newest = max((year, no) for _, no, year in rows)
        issues = []
        for row, no, year in rows:
            if (year, no) in done:
                continue
            page = self._open_issue(row)
            issue = self._issue(page, allow_empty=(year, no) == newest)
            if (issue["issue_date"].year, issue["issue_no"]) != (year, no):
                raise ValueError("IORT: issue list changed during fetch; retry")
            if not issue["items"]:                           # newest issue, texts not listed yet: retried next run
                self.notes.append(f"JORT n° {no} du {issue['issue_date']:%d/%m/%Y}: no text listed yet on IORT, "
                                  "skipped; retried at the next run")
                older = [dt.datetime(int(y), int(m), int(d), tzinfo=dt.timezone.utc) for n, d, m, y in dates
                         if (int(y), int(n)) != newest]
                self.data_as_of = max(older, default=None)   # the skipped issue is not in our data
                continue
            pdf_btn = _pdf_button(page)  # A6 on the latest-issue page; A11 on past-issue pages
            for it in issue["items"]:
                if not it["topics"]:
                    continue
                try:
                    r = self._click(page, pdf_btn, {"A12": str(it["row_no"])})
                    if r.headers.get("content-type", "").startswith("application/pdf"):
                        with fitz.open(stream=r.content, filetype="pdf") as doc:
                            it["pdf_text"] = "\n".join(p.get_text() for p in doc).replace("\x00", "").strip()
                except (requests.RequestException, RuntimeError, ValueError):
                    pass                                     # recorded without full text; retried next run
            issues.append(issue)
        return {"issues": issues, "checked": rows}

    def load(self, cur, data):
        seen = changed = 0
        for issue in data["issues"]:
            n, c = self._load_issue(cur, issue)
            seen, changed = seen + n, changed + c
        return seen, changed

    def _load_issue(self, cur, issue):
        no, day, changed = issue["issue_no"], issue["issue_date"], 0
        cite = f"JORT n° {no} du {day:%d/%m/%Y}"
        cur.execute("SELECT row_no, title FROM legal.jort_texts WHERE issue_year=%s AND issue_no=%s", (day.year, no))
        old_titles = {r['row_no']: r['title'] for r in cur.fetchall()}
        for it in issue["items"]:
            if it['row_no'] in old_titles and old_titles[it['row_no']] != it['title']:
                raise ValueError(f"IORT: row {it['row_no']} in {cite} changed identity; manual reconciliation needed")
            text_id = None
            if it["pdf_text"]:
                text_id = f"jort-{day.year}-{no}-{it['row_no']}"
                changed += upsert(cur, "legal.texts", "id", dict(
                    id=text_id, title=it["title"], kind={"loi": "law", "decret": "decree"}.get(it["doc_kind"], "jort_text"),
                    rank=1, lang="fr", location=f"{cite} — {it['ministry'] or ''} (www.iort.gov.tn)",
                    in_force_from=None, scope="jort"), self.id)
                cur.execute("SELECT id, hash FROM legal.articles WHERE text_id = %s AND valid_to IS NULL", (text_id,))
                old = cur.fetchone()
                h = row_hash(it["pdf_text"])
                if not old or old["hash"] != h:
                    if old:
                        cur.execute("UPDATE legal.articles SET valid_to = current_date WHERE id = %s", (old["id"],))
                    cur.execute("""INSERT INTO legal.articles (text_id, number, title, body, lang, valid_from, verified,
                                                               tags, source_id, hash)
                                   VALUES (%s, 'texte PDF extrait', %s, %s, 'fr', %s, false, %s, %s, %s)""",
                                (text_id, it["title"], it["pdf_text"], None, it["topics"], self.id, h))
                    changed += 1
            cur.execute("""INSERT INTO legal.jort_texts (issue_year, issue_no, issue_date, row_no, ministry, title, doc_kind,
                                                         topics, relevant, text_id, source_id)
                           VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                           ON CONFLICT (issue_year, issue_no, row_no) DO UPDATE SET title = EXCLUDED.title, topics = EXCLUDED.topics,
                             relevant = EXCLUDED.relevant, ministry = EXCLUDED.ministry,
                             text_id = coalesce(EXCLUDED.text_id, legal.jort_texts.text_id), fetched_at = now()
                           WHERE (legal.jort_texts.topics, legal.jort_texts.text_id) IS DISTINCT FROM
                                 (EXCLUDED.topics, coalesce(EXCLUDED.text_id, legal.jort_texts.text_id))""",
                        (day.year, no, day, it["row_no"], it["ministry"], it["title"], it["doc_kind"], it["topics"],
                         bool(it["topics"]), text_id, self.id))
            changed += cur.rowcount
        cur.execute("""INSERT INTO legal.jort_issues (issue_year, issue_no, issue_date, item_count)
                       VALUES (%s,%s,%s,%s) ON CONFLICT (issue_year,issue_no) DO UPDATE
                       SET issue_date=EXCLUDED.issue_date, item_count=EXCLUDED.item_count, fetched_at=now()""",
                    (day.year, no, day, len(issue['items'])))
        return len(issue["items"]), changed
