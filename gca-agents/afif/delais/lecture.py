"""Lecture par règles d'une question de délai (A-ANX2) : quelle règle, quelle date de déclencheur, quelle unité. Sans LLM.

    lire_delai("réception définitive le 02/11/2026 : délai de l'article 104 ?")
    # DemandeDelai(regles=["deadline-art104-file"], declencheur=date(2026, 11, 2), unite=None)

- La règle est reconnue par les groupes de mots du référentiel (donnees/afif/referentiel_delais.yaml) : la règle qui
  a le plus de groupes reconnus gagne ; à égalité, toutes sont rendues et Afif demande de préciser.
- La date : 02/11/2026, 2-11-2026, 2026-11-02, « 2 novembre 2026 », « 2 نوفمبر 2026 », ou « aujourd'hui ».
- L'unité : « jours ouvrables » ou « calendaires », si la question en impose une (lecture d'une règle contestée).
"""
from __future__ import annotations

import re
from datetime import date

from pydantic import BaseModel

from afif.garde import normaliser
from afif.delais.referentiel import Referentiel, charger_referentiel, contient, mots_normalises
from afif.graphe.regles import CHIFFRES_ORIENTAUX

MOIS = {
    "janvier": 1, "fevrier": 2, "mars": 3, "avril": 4, "mai": 5, "juin": 6, "juillet": 7, "aout": 8,
    "septembre": 9, "octobre": 10, "novembre": 11, "decembre": 12,
    # arabe (Tunisie et Machrek), à faire relire
    "جانفي": 1, "يناير": 1, "فيفري": 2, "فبراير": 2, "مارس": 3, "افريل": 4, "ابريل": 4, "ماي": 5, "مايو": 5,
    "جوان": 6, "يونيو": 6, "جويليه": 7, "يوليو": 7, "اوت": 8, "اغسطس": 8, "سبتمبر": 9, "اكتوبر": 10,
    "نوفمبر": 11, "ديسمبر": 12,
}
DATE_ISO = re.compile(r"(?<!\d)(\d{4})-(\d{1,2})-(\d{1,2})(?!\d)")
DATE_NUM = re.compile(r"(?<!\d)(\d{1,2})[/.-](\d{1,2})[/.-](\d{4})(?!\d)")
DATE_MOIS = re.compile(r"(?<!\d)(\d{1,2})(?:er)?\s+(" + "|".join(MOIS) + r")\s+(\d{4})(?!\d)")
AUJOURD_HUI = re.compile(r"aujourd.?hui|\bce jour\b|اليوم|lyoum|lyouma")
OUVRABLES = re.compile(r"ouvrables?|ايام (?:ال)?عمل|\bworking\b")
CALENDAIRES = re.compile(r"calendaires?|ايام كامله|\bcalendar\b")


class DemandeDelai(BaseModel):
    regles: list[str] = []
    declencheur: date | None = None
    unite: str | None = None              # « working » ou « calendar » si la question l'impose

    @property
    def reconnue(self) -> bool:
        return bool(self.regles)


def _date(texte: str, aujourd_hui: date) -> date | None:
    for motif, ordre in ((DATE_ISO, (1, 2, 3)), (DATE_NUM, (3, 2, 1))):
        if m := motif.search(texte):
            try:
                return date(int(m.group(ordre[0])), int(m.group(ordre[1])), int(m.group(ordre[2])))
            except ValueError:
                return None
    if m := DATE_MOIS.search(texte):
        try:
            return date(int(m.group(3)), MOIS[m.group(2)], int(m.group(1)))
        except ValueError:
            return None
    return aujourd_hui if AUJOURD_HUI.search(texte) else None


def _regles(texte: str, referentiel: Referentiel) -> list[str]:
    scores: dict[str, tuple[int, int]] = {}
    for rule_id, fiche in referentiel.regles.items():
        groupes = [g for g in fiche.mots if g and all(contient(texte, mot) for mot in g)]
        if groupes:
            scores[rule_id] = (len(groupes), max(len(g) for g in groupes))
    if not scores:
        return []
    meilleur = max(scores.values())
    return [r for r, s in scores.items() if s == meilleur]


def lire_delai(message: str, aujourd_hui: date | None = None, referentiel: Referentiel | None = None) -> DemandeDelai:
    referentiel = referentiel or charger_referentiel()
    brut = message.translate(CHIFFRES_ORIENTAUX)
    texte = mots_normalises(brut)
    declencheur = _date(normaliser(brut), aujourd_hui or date.today())
    unite = "working" if OUVRABLES.search(texte) else ("calendar" if CALENDAIRES.search(texte) else None)
    return DemandeDelai(regles=_regles(texte, referentiel), declencheur=declencheur, unite=unite)
