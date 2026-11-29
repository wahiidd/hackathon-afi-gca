"""Plan d'outils par règles, quand le LLM ne répond pas (D-BNF4, architecture.md §5) : critères lus par le code.

Lit dans le message : la surface (« 3000 m² », « 3000 metre », « ٣٠٠٠ متر », « 2 ha »), le gouvernorat (en
français, en arabe ou en arabizi) et l'activité (libellés de la plateforme, commun/vocabulaire.py).
"""
from __future__ import annotations

import re
from decimal import Decimal

from commun.llm.garde_arguments import GOUVERNORATS, _dans, normaliser
from commun.verificateur.chiffres import CHIFFRES_ORIENTAUX, _interpretations
from commun.vocabulaire import Vocabulaire

SURFACE = re.compile(r"(\d+(?:[   ]\d{3})*(?:[.,]\d+)?)\s*(m²|m2|m\b|mètres?|metres?|meters?|metr\b|mitr|متر|م2|"
                     r"ha\b|hectares?|هكتار)", re.IGNORECASE)


def surface_m2(message: str, langue: str) -> int | None:
    texte = message.translate(CHIFFRES_ORIENTAUX)
    m = SURFACE.search(texte)
    if not m:
        return None
    _, valeur = _interpretations(m.group(1), langue)
    if valeur is None:
        return None
    if m.group(2).lower().startswith(("ha", "hect", "هكتار")):
        valeur *= Decimal(10_000)
    return int(valeur)


def gouvernorat(message: str) -> str | None:
    texte = normaliser(message)
    for nom, variantes in GOUVERNORATS.items():
        if any(_dans(normaliser(v), texte) for v in [nom, *variantes]):
            return nom.title()
    return None



def gouvernorats(message: str) -> list[str]:
    """Tous les gouvernorats cités, dans l'ordre du message (« la moins chère de Sfax, Tunis, Sousse et Kef »)."""
    texte = normaliser(message)
    trouves = []
    for nom, variantes in GOUVERNORATS.items():
        positions = [texte.find(normaliser(v)) for v in [nom, *variantes] if _dans(normaliser(v), texte)]
        if positions:
            trouves.append((min(p for p in positions if p >= 0), nom.title()))
    return [nom for _, nom in sorted(trouves)]

def activite(message: str, vocabulaire: Vocabulaire | None) -> str | None:
    """Le plus long libellé d'activité écrit par le visiteur (la plateforme sait le résoudre)."""
    if vocabulaire is None:
        return None
    texte = normaliser(message)
    trouves = [l for a in vocabulaire.activites for l in a.libelles if normaliser(l).strip()
               and _dans(normaliser(l).strip(), texte)]
    # B17 : un synonyme de l'ontologie (« Ölmühle ») donne le libellé que la plateforme connaît (« huilerie »)
    trouves += [a.canonique for a in vocabulaire.activites if a.canonique for l in a.synonymes
                if normaliser(l).strip() and _dans(normaliser(l).strip(), texte)]
    return max(trouves, key=len) if trouves else None


def criteres(message: str, langue: str, vocabulaire: Vocabulaire | None) -> dict:
    """Les arguments de search_zones que le visiteur a donnés, dans l'ordre où on les retire si rien ne sort."""
    c: dict = {}
    if (g := gouvernorat(message)) is not None:
        c["governorate"] = g
    elif vocabulaire is not None:                                        # B17, B19 : noms appris ou de l'ontologie
        texte = normaliser(message)
        g = next((l.cle for l in vocabulaire.lieux if normaliser(l.cle) in GOUVERNORATS and any(
            _dans(normaliser(n).strip(), texte) for n in l.synonymes if normaliser(n).strip())), None)
        if g is not None:
            c["governorate"] = g
    if (s := surface_m2(message, langue)) is not None:
        c["min_area_m2"] = s
    if (a := activite(message, vocabulaire)) is not None:
        c["activity"] = a
    return c
