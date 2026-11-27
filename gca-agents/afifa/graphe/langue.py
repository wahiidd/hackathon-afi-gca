"""Nœud 2 (langue), version simple de B04 : l'écriture et une langue probable. B10 le remplacera (D-BF1, D-BF3).

Règles : la langue choisie dans la bulle prime ; sinon lettres arabes → ar ; arabizi (chiffre dans un mot, comme
« n7eb », « 9rib ») ou marqueurs tunisiens → tn ; lettres et mots allemands → de ; lettres turques → tr ;
mots anglais plus nombreux que les mots français → en ; sinon fr.
"""
from __future__ import annotations

import re

from afifa.communication.contrat import LangueDetectee

ARABIZI = re.compile(r"\b[a-z]*[2356789][a-z]+\b|\b[a-z]+[2356789][a-z]*\b", re.IGNORECASE)
MARQUEURS = {
    "tn": {"n7eb", "nheb", "famma", "barcha", "chnowa", "9adech", "3andi", "fama", "mel", "9rib", "behi", "chkoun"},
    "de": {"ich", "und", "ein", "eine", "grundstück", "suche", "nicht", "wie", "viel", "kostet"},
    "en": {"the", "i", "need", "want", "land", "plot", "near", "looking", "for", "how", "much", "is", "what"},
    "fr": {"je", "un", "une", "le", "la", "de", "terrain", "cherche", "près", "pour", "bonjour", "quel", "est"},
}


def detecter(message: str, choisie: str = "auto") -> LangueDetectee:
    arabes = sum(1 for c in message if "؀" <= c <= "ۿ")
    lettres = sum(1 for c in message if c.isalpha()) or 1
    if choisie != "auto":
        ecriture = "arabe" if arabes / lettres >= 0.5 else ("arabizi" if choisie in ("tn", "dz", "ly")
                                                            and ARABIZI.search(message) else "latine")
        return LangueDetectee(code=choisie, ecriture=ecriture, rtl=ecriture == "arabe", confiance=1.0)
    if arabes / lettres >= 0.5:
        return LangueDetectee(code="ar", ecriture="arabe", rtl=True, confiance=0.7)
    mots = set(re.findall(r"[^\W\d_]+|\w+", message.lower()))
    if ARABIZI.search(message) or mots & MARQUEURS["tn"]:
        return LangueDetectee(code="tn", ecriture="arabizi", rtl=False, confiance=0.7)
    if re.search(r"[äöüß]", message.lower()) or len(mots & MARQUEURS["de"]) >= 2:
        return LangueDetectee(code="de", ecriture="latine", rtl=False, confiance=0.6)
    if re.search(r"[çğışİ]", message) and not re.search(r"[éèàù]", message.lower()):
        return LangueDetectee(code="tr", ecriture="latine", rtl=False, confiance=0.6)
    en, fr = len(mots & MARQUEURS["en"]), len(mots & MARQUEURS["fr"])
    if en > fr:
        return LangueDetectee(code="en", ecriture="latine", rtl=False, confiance=0.6)
    return LangueDetectee(code="fr", ecriture="latine", rtl=False, confiance=0.5)
