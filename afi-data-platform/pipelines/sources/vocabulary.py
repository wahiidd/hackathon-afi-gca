"""seed/vocabulary.yaml -> territory.zone_aliases, places, activities, labels + knowledge.synonyms.
Zone names from territory.zones are added to labels automatically (ar + fr)."""
import yaml

from ..core.db import ROOT
from ..core.source import Source


class Src(Source):
    category = "territory"

    def fetch(self):
        return yaml.safe_load((ROOT / "seed" / "vocabulary.yaml").read_text(encoding="utf-8"))

    def load(self, cur, d):
        n = 0
        cur.execute("DELETE FROM territory.zone_aliases")
        for a in d["zone_aliases"]:
            cur.execute("INSERT INTO territory.zone_aliases (alias, lang, code_zone, note) VALUES (%s,%s,%s,%s) "
                        "ON CONFLICT DO NOTHING", (a["alias"], a["lang"], str(a["code_zone"]), a.get("note")))
            n += 1
        cur.execute("DELETE FROM territory.places")
        for p in d["places"]:
            cur.execute("""INSERT INTO territory.places (name_fr, name_ar, name_en, kind, governorate, location, industrial_ok, note,
                                                         afi_gouv_id)
                           VALUES (%s,%s,%s,%s,%s,ST_SetSRID(ST_MakePoint(%s,%s),4326),%s,%s,%s)""",
                        (p["name_fr"], p.get("name_ar"), p.get("name_en"), p["kind"], p.get("governorate", p["name_fr"]),
                         p["lon"], p["lat"], p.get("industrial_ok"), p.get("note"), p.get("afi_gouv_id")))
            n += 1
        cur.execute("DELETE FROM territory.labels")
        cur.execute("DELETE FROM knowledge.synonyms")

        def label(kind, key, lang, text):
            if text:
                cur.execute("INSERT INTO territory.labels (kind, key, lang, text) VALUES (%s,%s,%s,%s) ON CONFLICT DO NOTHING",
                            (kind, str(key), lang, str(text)))

        def syn(term, lang, kind, key):
            cur.execute("INSERT INTO knowledge.synonyms (term, lang, concept_kind, concept_key) VALUES (%s,%s,%s,%s) "
                        "ON CONFLICT DO NOTHING", (str(term), lang, kind, str(key)))

        for a in d["activities"]:
            cur.execute("""INSERT INTO territory.activities (code, name_fr, name_ar, name_en, sector, ban_category, nuisance)
                           VALUES (%s,%s,%s,%s,%s,%s,%s)
                           ON CONFLICT (code) DO UPDATE SET name_fr=EXCLUDED.name_fr, name_ar=EXCLUDED.name_ar,
                             name_en=EXCLUDED.name_en, sector=EXCLUDED.sector, ban_category=EXCLUDED.ban_category,
                             nuisance=EXCLUDED.nuisance""",
                        (a["code"], a["name_fr"], a.get("name_ar"), a.get("name_en"), a.get("sector"),
                         a.get("ban_category"), a.get("nuisance")))
            for lang, col in (("fr", "name_fr"), ("ar", "name_ar"), ("en", "name_en")):
                label("activity", a["code"], lang, a.get(col))
            for lang, terms in (a.get("synonyms") or {}).items():
                for t in terms:
                    label("activity", a["code"], lang, t)
                    syn(t, lang, "activity", a["code"])
            n += 1
        for kind, items in d["labels"].items():
            for key, langs in items.items():
                for lang, texts in langs.items():
                    for text in (texts if isinstance(texts, list) else [texts]):   # topics list several terms
                        label(kind, key, lang, text)
                        if kind == "topic":
                            syn(text, lang, "topic", key)
                        n += 1
        for p in d["places"]:
            for lang, col in (("fr", "name_fr"), ("ar", "name_ar"), ("en", "name_en")):
                label("place", p["name_fr"], lang, p.get(col))
                syn(p.get(col), lang, "place", p["name_fr"]) if p.get(col) else None
        cur.execute("SELECT code_zone, name_ar, name_fr FROM territory.zones")
        for z in cur.fetchall():
            label("zone", z["code_zone"], "ar", z["name_ar"])
            label("zone", z["code_zone"], "fr", z["name_fr"])
        for a in d["zone_aliases"]:
            if a["code_zone"] != "NONE":
                label("zone", a["code_zone"], a["lang"], a["alias"])
        return n, n
