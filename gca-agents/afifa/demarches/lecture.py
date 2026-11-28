"""B15 : reconnaître une question d'aides, de délais, ou une demande de conseiller (D-PRD5, D-PRD7). Sans LLM.

    lire("Et combien de temps faut-il ? Quelles aides ?", historique)  # → Lecture(sorte="aides", aides=True, delais=True)
    lire("Parler à un conseiller", historique)                         # → Lecture(sorte="conseiller")
    lire("terrain 3000 m² à Sfax", historique)                         # → None : le reste d'Afifa répond

Prudence : « j'ai besoin d'aide pour trouver un terrain » ou « pouvez-vous me conseiller une zone ? » ne sont ni
des aides ni un relais : seuls les mots qui désignent une aide financière (aides, subvention, APII…), un délai
(délai, combien de temps…) ou un conseiller comme personne (« un conseiller », « an advisor ») comptent.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date
from typing import Literal

from afifa.demarches.textes import boutons_conseiller
from commun.llm.garde_arguments import normaliser

def _arabe(*mots: str) -> str:
    """Les mots arabes, normalisés comme le message (hamza, alif…), en un groupe sans \\b (écriture arabe)."""
    return "(" + "|".join(re.escape(normaliser(m)) for m in mots) + ")"


# Mots des 8 langues, appliqués au texte normalisé (minuscules, sans accents ni voyelles arabes)
AIDES = re.compile(
    r"\b(aides|aide (?:de l'etat|financiere|a l'investissement|de l'apii|apii|publique)|subventions?|avantages?|"
    r"incitations?|primes? (?:d'investissement|de l'etat)|apii|apia|tia|"
    r"incentives?|subsid(?:y|ies)|grants?|(?:financial|state|government|public) (?:aid|support)|benefits|"
    r"forderung(?:en)?|zuschuss|zuschusse|subvention(?:en)?|tesvik\w*|hibe\w*|devlet destegi|"
    r"man7a|imtiyaz\w*|7awafe?z|i3anat?)\b|" + _arabe("حوافز", "منحة", "منح", "امتيازات", "تشجيعات", "دعم الدولة",
                                                  "إعانات"))
DELAIS = re.compile(
    r"\b(delais?|combien de temps|en combien de|duree|lettre d'affectation|clotur\w*|echeances?|"
    r"how long|time ?limits?|deadlines?|time ?frame|timeline|how much time|allocation letter|"
    r"wie lange|fristen?|ne kadar sur\w*|kac ay|"
    r"9ade[hc]h? men wa9t|9add?ech? men wa9t|9adech yesta7\w*)\b|"
    + _arabe("كم من الوقت", "المدة", "مدة", "الآجال", "آجال", "الأجل", "رسالة التخصيص", "قداش من وقت", "قداه من وقت"))
CONSEILLER = re.compile(
    r"\b(?:(?:un|une|le|la|au|a un|a une|votre|d'un|d'une|avec un|m3a|m3a el|ma3) conseill(?:er|ere)|"
    r"(?:an?|the|to|with) advis[eo]r|human agent|(?:speak|talk) (?:to|with) (?:someone|a person|a human)|"
    r"berater(?:in)?|danisman\w*|mustashar)\b|" + _arabe("مستشار"))
# Une recherche de terrain qui cite les aides (« des lots avec des aides à Kasserine ? ») reste une recherche de zones
RECHERCHE = re.compile(r"\b(terrains?|lots?|parcelles?|plots?|land|grundstuck\w*|arsa\w*|ardh?|9a3a)\b|"
                       + _arabe("أرض", "مقسم", "مقاسم", "قطعة"))
DATE_FR = re.compile(r"\b(\d{1,2})[/.-](\d{1,2})[/.-](\d{4})\b")
DATE_ISO = re.compile(r"\b(\d{4})-(\d{2})-(\d{2})\b")


@dataclass
class Lecture:
    sorte: Literal["aides", "conseiller"]
    aides: bool = False
    delais: bool = False
    date: str | None = None          # date écrite par le visiteur (AAAA-MM-JJ), pour l'outil deadline


def _date(message: str) -> str | None:
    for motif, ordre in ((DATE_ISO, (0, 1, 2)), (DATE_FR, (2, 1, 0))):
        if (m := motif.search(message)) is not None:
            a, mo, j = (int(m.group(i + 1)) for i in ordre)
            try:
                return date(a, mo, j).isoformat()
            except ValueError:
                return None
    return None


def lire(message: str, historique: list) -> Lecture | None:
    """Ce que B15 fait de ce message, ou None : le reste d'Afifa répond, comme avant."""
    texte = re.sub(r"\s+", " ", normaliser(message.replace("’", "'"))).strip()
    if texte.strip(" ?!.؟") in boutons_conseiller() or CONSEILLER.search(texte):
        return Lecture("conseiller")
    aides, delais = bool(AIDES.search(texte)), bool(DELAIS.search(texte))
    if not (aides or delais) or (not delais and RECHERCHE.search(texte)):
        return None
    return Lecture("aides", aides=aides, delais=delais, date=_date(message))
