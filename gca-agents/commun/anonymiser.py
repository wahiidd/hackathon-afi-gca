"""Retirer les données personnelles d'une question avant de la garder pour l'analyse (D-BNF16, D-BNF9, règle 4).

Mêmes règles que l'anonymiseur de la plateforme (afi-data-platform/pipelines/core/anonymise.py), recopiées ici car
les agents n'importent pas le code de la plateforme. Un nom présenté (« je m'appelle… ») perd jusqu'à trois mots :
mieux vaut effacer un mot de trop que garder un nom de famille. Retire : e-mails, téléphones (+216, 8 chiffres),
CIN, RNE / matricule fiscal, noms présentés ou précédés d'une civilité.
"""
from __future__ import annotations

import re

_MOT = r"[^\s,.;:!?]+"
REGLES = [
    (re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"), "[email]"),
    (re.compile(r"(?:\+|00)\s?216[\s.-]?\d{2}[\s.-]?\d{3}[\s.-]?\d{3}"), "[telephone]"),
    (re.compile(r"\b\d{7}\s?[A-Za-z](?:/[A-Za-z]/[A-Za-z]/\d{3})?\b"), "[rne]"),
    (re.compile(r"\b[2-9]\d[\s.-]?\d{3}[\s.-]?\d{3}\b"), "[telephone]"),
    (re.compile(r"\b[01]\d{7}\b"), "[cin]"),
    (re.compile(rf"(?i)(je m'appelle|mon nom est|my name is|i am called|ich heiße|ich heisse|mein name ist|"
                rf"benim adım|adım|ana esmi|esmi|ismi|اسمي|انا اسمي)\s+{_MOT}(?:\s+{_MOT}){{0,2}}"), r"\1 [nom]"),
    (re.compile(r"(?i)\b(M\.|Mr\.?|Mme\.?|Mlle\.?|Monsieur|Madame|Herr|Frau|Bay|Bayan|السيد|السيدة)\s+"
                r"[A-ZÀ-ÖØ-Þ؀-ۿ][^\s,.;!?]*"), r"\1 [nom]"),
]


def anonymiser(texte: str) -> str:
    """Le texte sans ses données personnelles (les marques [nom], [telephone]… restent à leur place)."""
    for motif, remplacement in REGLES:
        texte = motif.sub(remplacement, texte)
    return texte
