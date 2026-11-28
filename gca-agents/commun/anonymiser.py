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


# B19 (campagne du 28/11) : dans les vraies questions, un prénom et un nom écrits seuls (« Prénom Nom formation… »)
# passaient. Deux ou trois mots à majuscule qui se suivent sont un nom, sauf s'ils forment un nom connu (lieu, zone,
# organisme : « Sidi Bouzid », « Menzel Chekir ») : la règle ne s'applique qu'avec la liste des noms connus.
NOM_PROPRE = re.compile(r"\b[A-ZÀ-ÖØ-Þ][a-zß-öø-ÿ'’-]+(?:\s+[A-ZÀ-ÖØ-Þ][a-zß-öø-ÿ'’-]+){1,2}\b")


def _forme(texte: str) -> str:
    import unicodedata
    t = unicodedata.normalize("NFKD", texte.lower())
    return " ".join("".join(c for c in t if not unicodedata.combining(c)).split())


def anonymiser(texte: str, connus: set[str] | None = None) -> str:
    """Le texte sans ses données personnelles (les marques [nom], [telephone]… restent à leur place).

    connus : noms propres connus (formes minuscules sans accents) ; s'il est donné, toute suite de 2 ou 3 mots à
    majuscule qui n'en est pas un est aussi retirée (apprentissage, D-BNF16)."""
    for motif, remplacement in REGLES:
        texte = motif.sub(remplacement, texte)
    if connus is not None:
        def remplacer(m: re.Match) -> str:
            groupe = _forme(m.group(0))
            mots = groupe.split()
            if groupe in connus or all(mot in connus for mot in mots):
                return m.group(0)
            return "[nom]"
        texte = NOM_PROPRE.sub(remplacer, texte)
    return texte
