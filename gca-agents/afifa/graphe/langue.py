"""Nœud 2 (langue), version simple de B04 : l'écriture et une langue probable. B10 le remplacera (D-BF1, D-BF3).

Règles : la langue choisie dans la bulle prime ; sinon lettres arabes → ar ; arabizi (chiffre dans un mot, comme
« n7eb », « 9rib ») ou marqueurs tunisiens → tn ; lettres et mots allemands → de ; lettres turques → tr ;
mots anglais plus nombreux que les mots français → en ; sinon fr.
"""
from __future__ import annotations

import re

from afifa.communication.contrat import LangueDetectee
from commun.langue.tunisien import marqueurs_arabe, marqueurs_arabizi

ARABIZI = re.compile(r"\b[a-z]*[2356789][a-z]+\b|\b[a-z]+[2356789][a-z]*\b", re.IGNORECASE)
MARQUEURS = {
    "tn": {"n7eb", "nheb", "famma", "barcha", "chnowa", "9adech", "3andi", "fama", "mel", "9rib", "behi", "chkoun"},
    "de": {"ich", "und", "ein", "eine", "grundstück", "suche", "nicht", "wie", "viel", "kostet"},
    "en": {"the", "i", "need", "want", "land", "plot", "near", "looking", "for", "how", "much", "is", "what", "hi",
           "hello", "thanks", "thank", "you", "please", "price", "available", "plots", "largest", "are", "here",
           "welcome", "which", "there", "any", "can", "help"},
    "fr": {"je", "un", "une", "le", "la", "de", "terrain", "cherche", "près", "pour", "bonjour", "quel", "est"},
}


def detecter(message: str, choisie: str = "auto", historique: list | None = None) -> LangueDetectee:
    """La langue et l'écriture du message. `historique` : une relance sans marqueur (« وفي بنزرت؟ ») garde le
    tunisien de la conversation (B10-tn)."""
    lue = _detecter(message, choisie)
    if choisie != "auto" or not historique or lue.code not in ("ar", "fr"):
        return lue
    precedents = [m.get("content", "") if isinstance(m, dict) else getattr(m, "content", "")
                  for m in historique if (m.get("role") if isinstance(m, dict) else getattr(m, "role", "")) == "user"]
    if not precedents or _langue_de_la_conversation(precedents) != "tn":
        return lue
    if lue.code == "ar":
        return LangueDetectee(code="tn", ecriture="arabe", rtl=True, confiance=0.6)
    mots = set(re.findall(r"[^\W\d_]+", message.lower()))
    if len(mots) <= 6 and len(mots & MARQUEURS["fr"]) < 2:                # « f Sfax », « 5000 metre » : relance courte
        return LangueDetectee(code="tn", ecriture="arabizi", rtl=False, confiance=0.6)
    return lue


def _langue_de_la_conversation(precedents: list[str]) -> str | None:
    """La langue du dernier message du visiteur qui en donne une clairement : on remonte au-delà des relances
    sans marqueur (« f Sfax » puis « 5000 metre », conversations du 28/11)."""
    for texte in reversed(precedents):
        lue = _detecter(texte, "auto")
        mots = set(re.findall(r"[^\W\d_]+", texte.lower()))
        if lue.code == "tn" or (lue.code == "fr" and len(mots & MARQUEURS["fr"]) >= 2) or lue.code not in ("fr",):
            return lue.code
    return None


def _detecter(message: str, choisie: str = "auto") -> LangueDetectee:
    arabes = sum(1 for c in message if "؀" <= c <= "ۿ")
    lettres = sum(1 for c in message if c.isalpha()) or 1
    if choisie != "auto":
        ecriture = "arabe" if arabes / lettres >= 0.5 else ("arabizi" if choisie in ("tn", "dz", "ly")
                                                            and ARABIZI.search(message) else "latine")
        return LangueDetectee(code=choisie, ecriture=ecriture, rtl=ecriture == "arabe", confiance=1.0)
    mots = set(re.findall(r"[^\W\d_]+|\w+", message.lower()))
    if arabes / lettres >= 0.5:
        if mots & marqueurs_arabe():                                     # B10-tn : tunisien en lettres arabes
            return LangueDetectee(code="tn", ecriture="arabe", rtl=True, confiance=0.7)
        return LangueDetectee(code="ar", ecriture="arabe", rtl=True, confiance=0.7)
    if ARABIZI.search(message) or mots & (MARQUEURS["tn"] | marqueurs_arabizi()):
        return LangueDetectee(code="tn", ecriture="arabizi", rtl=False, confiance=0.7)
    if re.search(r"[äöüß]", message.lower()) or len(mots & MARQUEURS["de"]) >= 2:
        return LangueDetectee(code="de", ecriture="latine", rtl=False, confiance=0.6)
    if re.search(r"[çğışİ]", message) and not re.search(r"[éèàù]", message.lower()):
        return LangueDetectee(code="tr", ecriture="latine", rtl=False, confiance=0.6)
    en, fr = len(mots & MARQUEURS["en"]), len(mots & MARQUEURS["fr"])
    if en > fr:
        return LangueDetectee(code="en", ecriture="latine", rtl=False, confiance=0.6)
    return LangueDetectee(code="fr", ecriture="latine", rtl=False, confiance=0.5)


# B10-tn : contrôles de l'écriture d'une réponse (étude du 27/11 : « لотов », « لوحات » pour « lots »)
CYRILLIQUE = re.compile(r"[Ѐ-ӿ]")
FAUX_MOTS = ("لوحات", "لوحة")                # « tableaux » : un contresens ; « لوت » (lot) reste permis


def ecriture_parasite(texte: str) -> str | None:
    """Le motif de refus si la réponse mêle un autre alphabet ou un faux mot arabe pour « lot » ; None sinon."""
    if CYRILLIQUE.search(texte):
        return "lettres d'un autre alphabet (cyrillique) dans la réponse : écris seulement dans l'écriture du visiteur"
    if any(m in texte for m in FAUX_MOTS):
        return "« لوحات » veut dire « tableaux », pas « lots » : écris « مقاسم »"
    return None


def langue_de_reponse_fausse(code: str, texte: str) -> bool:
    """Vrai si une question en anglais reçoit une réponse en français (conversations du 28/11 : « Hi » → français)."""
    if code != "en":
        return False
    mots = set(re.findall(r"[^\W\d_]+", re.sub(r"\{[A-Z]\d+\}", " ", texte).lower()))
    return len(mots & MARQUEURS["fr"]) >= 3 and len(mots & MARQUEURS["en"]) <= 1
