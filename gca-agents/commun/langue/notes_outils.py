"""Les notes des outils de la plateforme, écrites en anglais, dites en français et en arabe (A-BF01, A-UI).

    traduire("special case: 45 days instead of 30", "fr")   # « cas particulier : 45 jours au lieu de 30 »

La table fixe est dans notes_outils.yaml : aucun LLM ni service de traduction. Les chiffres, dates, noms de champs
et titres cités dans une note sont recopiés tels quels. Une note inconnue n'est jamais retirée : elle reste en
anglais avec la mention NON_TRADUITE. Partagé : Afifa peut s'en servir (aucun import d'un agent ici).
"""
from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

import yaml

FICHIER = Path(__file__).with_name("notes_outils.yaml")
NON_TRADUITE = "(note de la plateforme, non traduite)"


@lru_cache(maxsize=1)
def _table() -> dict:
    t = yaml.safe_load(FICHIER.read_text(encoding="utf-8"))
    t["motifs"] = [(re.compile(m["en"]), m) for m in t["motifs"]]
    t["notes"] = {n["en"]: n for n in t["notes"]}
    return t


def traduction(note: str, langue: str) -> str | None:
    """La note en `langue` (« ar », sinon français) ; None si elle n'est pas dans la table."""
    langue = "ar" if langue == "ar" else "fr"
    t = _table()
    if note in t["notes"]:
        return t["notes"][note][langue]
    for motif, entree in t["motifs"]:
        if m := motif.fullmatch(note):
            # un groupe connu (jour de la semaine) est traduit ; le reste est recopié sans changement
            groupes = [t["mots"].get(g, {}).get(langue, g) for g in m.groups()]
            return entree[langue].format(*groupes)
    return None


def traduire(note: str, langue: str) -> str:
    """Comme `traduction`, mais une note inconnue est rendue telle quelle, avec la mention."""
    rendu = traduction(note, langue)
    return rendu if rendu is not None else f"{note} {NON_TRADUITE}"
