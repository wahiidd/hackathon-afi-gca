"""Reconnaître une question juridique et une question sur le délai d'évaluation, par des règles fixes (Q37).

Pas de LLM ici : une demande typée doit être reconnue de la même façon à chaque fois, en moins d'une seconde.
Les listes de mots arabes et tunisiens sont à faire relire (docs/a_faire.md).
"""
from __future__ import annotations

import re
from datetime import date

# A-BF02 : ce qui fait d'un message une question juridique (texte, article, règle, obligation)
JURIDIQUE = re.compile(
    r"\b(?:articles?|art\.|d[ée]crets?|lois?|arr[êe]t[ée]s?|circulaires?|ccag|ccap|r[èe]glementaires?|"
    r"r[ée]glementation|juridiques?|l[ée]gale?s?|l[ée]galement|textes?|dispositions?|obligatoires?|"
    r"a-t-on le droit|peut-on|doit-on|faut-il|est-il permis|que dit|que pr[ée]voit|selon (?:le|la|les)|"
    r"onmp|haicop|jort|abrog[ée]e?s?|modifi[ée]e? par|en vigueur|commissions?)\b"
    r"|الفصل|الأمر|قانون|القانون|منشور|كراس الشروط العامة|لجنة|اللجنة|الرائد الرسمي|ساري المفعول"
    r"|\b(?:9anoun|el fasl|lfasl|l9anoun)\b",
    re.IGNORECASE)

# A-REC (test des délais internes) : le délai d'évaluation des offres, 15 jours calendaires ou ouvrables
EVALUATION = re.compile(r"[ée]valuation|d[ée]pouillement|rapport d'[ée]valuation|تقييم|الفرز|fourz|ta9yim",
                        re.IGNORECASE)
QUINZE = re.compile(r"\b15\b|quinze|١٥|خمسة عشر|5omst[a]?ch|khmosta?ch", re.IGNORECASE)
DELAI = re.compile(r"d[ée]lai|jours?|échéance|أجل|آجال|يوم|ajal|nhar", re.IGNORECASE)

MOIS = {"janvier": 1, "février": 2, "fevrier": 2, "mars": 3, "avril": 4, "mai": 5, "juin": 6, "juillet": 7,
        "août": 8, "aout": 8, "septembre": 9, "octobre": 10, "novembre": 11, "décembre": 12, "decembre": 12}
DATE_JMA = re.compile(r"\b(\d{1,2})[/.-](\d{1,2})[/.-](\d{4})\b")
DATE_ISO = re.compile(r"\b(\d{4})-(\d{2})-(\d{2})\b")
DATE_MOT = re.compile(r"\b(\d{1,2})(?:er)?\s+(" + "|".join(MOIS) + r")\s+(\d{4})\b", re.IGNORECASE)


def est_question_juridique(message: str) -> bool:
    return JURIDIQUE.search(message) is not None


def est_question_delai_evaluation(message: str) -> bool:
    """« Le rapport d'évaluation doit être rendu en combien de jours ? », « délai de 15 jours d'évaluation »."""
    return EVALUATION.search(message) is not None and (QUINZE.search(message) is not None
                                                        or DELAI.search(message) is not None)


def lire_date(message: str) -> date | None:
    """La première date du message (30/11/2026, 2026-11-30, 30 novembre 2026), ou None."""
    candidats: list[tuple[int, tuple[int, int, int]]] = []
    for m in DATE_ISO.finditer(message):
        candidats.append((m.start(), (int(m.group(1)), int(m.group(2)), int(m.group(3)))))
    for m in DATE_JMA.finditer(message):
        candidats.append((m.start(), (int(m.group(3)), int(m.group(2)), int(m.group(1)))))
    for m in DATE_MOT.finditer(message):
        candidats.append((m.start(), (int(m.group(3)), MOIS[m.group(2).lower()], int(m.group(1)))))
    for _, (a, mo, j) in sorted(candidats):
        try:
            return date(a, mo, j)
        except ValueError:
            continue
    return None
