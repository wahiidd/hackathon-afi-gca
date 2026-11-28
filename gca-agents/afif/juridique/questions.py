"""Reconnaître une question juridique par des règles fixes (Q37).

Pas de LLM ici : une demande typée doit être reconnue de la même façon à chaque fois, en moins d'une seconde.
Les listes de mots arabes et tunisiens sont à faire relire (docs/a_faire.md).
"""
from __future__ import annotations

import re

# A-BF02 : ce qui fait d'un message une question juridique (texte, article, règle, obligation)
JURIDIQUE = re.compile(
    r"\b(?:articles?|art\.|d[ée]crets?|lois?|arr[êe]t[ée]s?|circulaires?|ccag|ccap|r[èe]glementaires?|"
    r"r[ée]glementation|juridiques?|l[ée]gale?s?|l[ée]galement|textes?|dispositions?|obligatoires?|"
    r"a-t-on le droit|peut-on|doit-on|faut-il|est-il permis|que dit|que pr[ée]voit|selon (?:le|la|les)|"
    r"onmp|haicop|jort|abrog[ée]e?s?|modifi[ée]e? par|en vigueur|commissions?)\b"
    r"|الفصل|الأمر|قانون|القانون|منشور|كراس الشروط العامة|لجنة|اللجنة|الرائد الرسمي|ساري المفعول"
    r"|\b(?:9anoun|el fasl|lfasl|l9anoun)\b",
    re.IGNORECASE)

def est_question_juridique(message: str) -> bool:
    return JURIDIQUE.search(message) is not None
