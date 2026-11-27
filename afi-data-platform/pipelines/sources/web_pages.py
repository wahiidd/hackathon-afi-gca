"""Generic institutional-site fetcher (AFI, AFI map, APII, TIA, APIA, SICAD, formalities, ONMP).

Re-fetches the pages already known for the site (from the dump) + the home page and its same-site links,
compares a hash, and only updates pages whose text changed (changed_at). Changed pages are re-chunked
by the `chunks` source, which the scheduler runs after any change.
"""
import urllib.parse

from ..core import fetch
from ..core.db import row_hash
from ..core.source import Source


class Src(Source):
    category = "knowledge"

    def fetch(self):
        root = self.conf["location"]
        host = urllib.parse.urlparse(root).netloc.replace("www.", "")
        limit = int(self.conf.get("max_pages", 60))
        from ..core.db import connect
        with connect() as conn, conn.cursor() as cur:
            cur.execute("SELECT url FROM knowledge.official_pages WHERE url ILIKE %s ORDER BY id", (f"%{host}%",))
            known = [r["url"] for r in cur.fetchall()]
        pages, errors = [], []
        urls = [root] + known
        try:
            home = fetch.get(root)
            urls += [u for u, _ in fetch.links(home, root)][: max(0, limit - len(known))]
        except Exception as e:  # noqa: BLE001 - site down: keep going with known pages
            errors.append(f"{root}: {type(e).__name__}: {e}")
        for u in list(dict.fromkeys(urls))[: max(limit, len(known) + 1)]:
            try:
                title, text, lang = fetch.page_text(fetch.get(u))
                if len(text) > 80:
                    pages.append({"url": u, "title": title, "content": text, "lang": lang or None})
            except Exception as e:  # noqa: BLE001
                errors.append(f"{u}: {type(e).__name__}")
        if not pages:
            raise ConnectionError("no page could be fetched: " + "; ".join(errors[:3]))
        self.errors = errors
        return pages

    def load(self, cur, pages):
        changed = 0
        site = self.conf.get("site", self.id)
        for p in pages:
            h = row_hash(p["title"], p["content"])
            cur.execute(
                """INSERT INTO knowledge.official_pages (site, url, title, content, lang, hash, source_id, fetched_at, captured_at)
                   VALUES (%s,%s,%s,%s,%s,%s,%s,now(),now())
                   ON CONFLICT (url) DO UPDATE SET fetched_at = now(), captured_at = now(),
                     title = CASE WHEN knowledge.official_pages.hash IS DISTINCT FROM EXCLUDED.hash THEN EXCLUDED.title ELSE knowledge.official_pages.title END,
                     content = CASE WHEN knowledge.official_pages.hash IS DISTINCT FROM EXCLUDED.hash THEN EXCLUDED.content ELSE knowledge.official_pages.content END,
                     changed_at = CASE WHEN knowledge.official_pages.hash IS DISTINCT FROM EXCLUDED.hash THEN now() ELSE knowledge.official_pages.changed_at END,
                     hash = EXCLUDED.hash
                   RETURNING (xmax = 0) AS inserted, changed_at > now() - interval '1 second' AS changed""",
                (site, p["url"], p["title"], p["content"], p["lang"], h, self.id))
            r = cur.fetchone()
            changed += 1 if (r["inserted"] or r["changed"]) else 0
        return len(pages), changed
