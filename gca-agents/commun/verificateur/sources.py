"""Sources, mentions et étiquettes (règle 2 de CLAUDE.md, A-BF02, A-BF03), et promesses interdites (règle 3).

Textes en langues à faire relire par des locuteurs : voir docs/a_faire.md.
"""
from __future__ import annotations

import re

from commun.contrats import MENTION_A_VERIFIER

# « à vérifier sur l'original », dans les 8 langues ; le français est toujours accepté (le tunisien le mêle souvent).
MENTIONS_A_VERIFIER = {
    "fr": MENTION_A_VERIFIER,
    "en": "to be checked against the original",
    "ar": "يجب التحقق منه في النص الأصلي",
    "tn": "lazem tet2akked mel asl",
    "dz": "lazem tet2akked men l'original",
    "ly": "lazem tet2akked min el asl",
    "de": "am Original zu prüfen",
    "tr": "orijinal belgeyle doğrulanmalıdır",
}

# A-BF03 : étiquette de chaque rang de source (legal.texts.rank de la plateforme : 1 décret ou loi,
# 3 note interne, 4 règle contractuelle) ; 2 pour la doctrine ONMP/HAICOP ([06] II), 5 pour notre recommandation.
ETIQUETTES_RANG = {
    1: "[Réglementaire]",
    2: "[Doctrine ONMP]",
    3: "[Interne AFI]",
    4: "[Contractuel]",
    5: "[Recommandation]",
}

# Règle 3 de CLAUDE.md : on ne promet jamais un prix ni une attribution.
PROMESSES = [re.compile(motif, re.IGNORECASE) for motif in (
    r"\bje vous garantis\b", r"\bnous vous garantissons\b", r"\bprix garanti", r"\bgaranti(?:e|s|es)? (?:ce|le|votre) prix\b",
    r"\bréservée? pour vous\b", r"\bvous (?:est|sera) attribuée?\b",
    r"\bguaranteed\b", r"\bwe guarantee\b", r"\breserved for you\b", r"\bwill be allocated to you\b",
)]


def contient_mention(texte: str) -> bool:
    bas = texte.lower()
    return any(m.lower() in bas for m in MENTIONS_A_VERIFIER.values())


NEGATION = re.compile(r"\b(?:not|no|never|non|pas|jamais|aucun|aucune)\b|\bn['’]|ليس|غير|لا", re.IGNORECASE)


def promesses_trouvees(texte: str) -> list[str]:
    """Les promesses de prix ou d'attribution ; « not a guaranteed price » n'en est pas une (mesure B07)."""
    trouvees = []
    for motif in PROMESSES:
        for m in motif.finditer(texte):
            if not NEGATION.search(texte[max(0, m.start() - 25):m.start()]):
                trouvees.append(m.group())
                break
    return trouvees
