"""Announcement watcher: reads news pages, keeps the links whose text matches the keywords
(décret, incitations, منحة, ...). When a NEW matching item appears, it fires its event:
every source whose `on_event` lists that event is re-run (e.g. APII, TIA, APIA after a minister's decree).

Memory of seen items: rows in knowledge.official_pages with site 'announce:<id>' and url '<site>|<link>', so they
never collide with the real page at the same link (chunks skips them). If no news page can be read at all, the run
fails (it must not show as "ok" in meta.freshness).
"""
import json

from ..core import fetch
from ..core.db import row_hash
from ..core.source import Source
from ..core.text import norm


class Src(Source):
    category = "legal"

    def fetch(self):
        kws = [norm(k) for k in self.conf.get("keywords", [])]
        items, errors = [], []
        urls = self.conf.get("urls", [])
        for url in urls:
            try:
                html = fetch.get(url)
            except Exception as e:  # noqa: BLE001 - one site down does not stop the watch
                errors.append(f"{url}: {type(e).__name__}")
                continue
            for link, text in fetch.links(html, url, same_host=False):
                if text and any(k in norm(text) for k in kws):
                    items.append({"url": link, "text": text[:300], "page": url})
        if urls and len(errors) == len(urls):
            raise ConnectionError("no news page could be read: " + "; ".join(errors))
        self.errors = errors
        return items

    def load(self, cur, items):
        # memory of already-seen items = knowledge.official_pages rows with site 'announce:<id>'
        site = f"announce:{self.id}"
        cur.execute("UPDATE knowledge.official_pages SET url = site || '|' || url WHERE site=%s AND url NOT LIKE 'announce:%%'",
                    (site,))                       # rows stored before the '<site>|<link>' key
        cur.execute("SELECT count(*) AS n FROM knowledge.official_pages WHERE site=%s", (site,))
        baseline = cur.fetchone()["n"] == 0          # first run: remember what exists, fire nothing
        new = []
        for it in items:
            h = row_hash(it["url"], it["text"])
            cur.execute("""INSERT INTO knowledge.official_pages (site, url, title, content, hash, source_id)
                           VALUES (%s,%s,%s,%s,%s,%s) ON CONFLICT (url) DO NOTHING RETURNING id""",
                        (site, f"{site}|{it['url']}", it["text"], json.dumps(it, ensure_ascii=False), h, self.id))
            if cur.fetchone():
                new.append(it)
        self.fired = self.conf.get("fires") if (new and not baseline) else None
        self.new_items = new
        return len(items), len(new)

    def after_success(self):
        """Called by the scheduler: run the dependent sources when something new was announced."""
        if not getattr(self, "fired", None):
            return []
        from ..core.registry import get_source, load_conf
        conf = load_conf()
        out = []
        for sid, c in conf.items():
            if self.fired in (c.get("on_event") or []) and c.get("enabled", True):
                out.append(get_source(sid, conf).run(triggered_by=f"event:{self.fired}"))
        return out
