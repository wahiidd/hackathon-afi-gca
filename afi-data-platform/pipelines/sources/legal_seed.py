"""seed/legal.yaml -> legal.texts, legal.articles, legal.rules, legal.conflicts, legal.holidays."""
import yaml

from ..core.db import ROOT, row_hash, upsert
from ..core.source import Source


def article_id(cur, text_id, number, subzone=None):
    cur.execute("SELECT id FROM legal.articles WHERE text_id=%s AND number=%s AND subzone IS NOT DISTINCT FROM %s "
                "ORDER BY version DESC LIMIT 1", (text_id, number, subzone))
    r = cur.fetchone()
    return r["id"] if r else None


def upsert_article(cur, sid, text_id, number, title, body, lang, verified=False, subzone=None, tags=()):
    """Insert a new version only if the body changed (history kept for legal articles)."""
    h = row_hash(title, body)
    cur.execute("SELECT id, hash, version FROM legal.articles WHERE text_id=%s AND number=%s "
                "AND subzone IS NOT DISTINCT FROM %s AND valid_to IS NULL ORDER BY version DESC LIMIT 1",
                (text_id, number, subzone))
    cur_row = cur.fetchone()
    if cur_row and cur_row["hash"] == h:
        return cur_row["id"], 0
    version = 1
    if cur_row:
        cur.execute("UPDATE legal.articles SET valid_to = current_date WHERE id=%s", (cur_row["id"],))
        version = cur_row["version"] + 1
    cur.execute("""INSERT INTO legal.articles (text_id, number, title, body, lang, version, valid_from, verified,
                     subzone, tags, source_id, hash)
                   VALUES (%s,%s,%s,%s,%s,%s,current_date,%s,%s,%s,%s,%s) RETURNING id""",
                (text_id, number, title, body, lang, version, verified, subzone, list(tags), sid, h))
    return cur.fetchone()["id"], 1


class Src(Source):
    category = "legal"

    def fetch(self):
        return yaml.safe_load((ROOT / "seed" / "legal.yaml").read_text(encoding="utf-8"))

    def load(self, cur, d):
        sid, seen, changed = self.id, 0, 0
        langs = {}
        for t in d["texts"]:
            langs[t["id"]] = t.get("lang")
            seen += 1
            changed += upsert(cur, "legal.texts", "id", dict(id=t["id"], title=t["title"], kind=t["kind"], rank=t["rank"],
                                                            lang=t.get("lang"), location=t.get("location"),
                                                            scope=t.get("scope"), url=t.get("url"),
                                                            # A-BF02: only from the original, never guessed
                                                            legal_version=t.get("legal_version"),
                                                            in_force_from=t.get("in_force_from"),
                                                            version_source=t.get("version_source")), sid)
        for a in d["articles"]:
            seen += 1
            changed += upsert_article(cur, sid, a["text"], str(a["number"]), a.get("title"), a.get("body"),
                                      "fr", verified=False)[1]
        for r in d["rules"]:
            seen += 1
            aid, tid = None, None
            if r.get("article"):
                tid, num = r["article"]
                aid = article_id(cur, tid, str(num))
            changed += upsert(cur, "legal.rules", "id", dict(id=r["id"], kind=r["kind"], scope=r["scope"], params=r["params"],
                                                            summary=r.get("summary"), text_id=tid, article_id=aid,
                                                            verified=False), sid)
        for c in d["conflicts"]:
            seen += 1
            cur.execute("""INSERT INTO legal.conflicts (id, subject, side_a, side_b, rule_a, rule_b, agents, resolution)
                           VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
                           ON CONFLICT (id) DO UPDATE SET subject=EXCLUDED.subject, side_a=EXCLUDED.side_a,
                             side_b=EXCLUDED.side_b, rule_a=EXCLUDED.rule_a, rule_b=EXCLUDED.rule_b, agents=EXCLUDED.agents""",
                        (c["id"], c["subject"], c["side_a"], c["side_b"], c.get("rule_a"), c.get("rule_b"),
                         c.get("agents", []), c.get("resolution_hint")))
        for h in d["holidays"]:
            seen += 1
            cur.execute("""INSERT INTO legal.holidays (day, name_fr, name_ar, movable) VALUES (%s,%s,%s,%s)
                           ON CONFLICT (day) DO UPDATE SET name_fr=EXCLUDED.name_fr, name_ar=EXCLUDED.name_ar,
                             movable=EXCLUDED.movable""",
                        (h["day"], h["name_fr"], h["name_ar"], h.get("movable", False)))
        return seen, changed
