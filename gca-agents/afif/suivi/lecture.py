"""Lecture par règles d'une question de suivi d'appel d'offres (A-BF08) : quelle référence, ou toutes les alertes.

    lire_suivi("où en est l'appel d'offres 12/2026 ?")   # DemandeSuivi(ref="12/2026", alertes=False)
    lire_suivi("quelles alertes sur les appels d'offres ?") # DemandeSuivi(ref=None, alertes=True)
"""
from __future__ import annotations

import re
from datetime import date

from pydantic import BaseModel

from afif.delais.lecture import _date
from afif.delais.referentiel import mots_normalises
from afif.garde import normaliser
from afif.graphe.regles import CHIFFRES_ORIENTAUX

REF = re.compile(r"(?<![\d/])(\d{1,2}/20\d{2})(?![\d/])")
APPEL = re.compile(r"(?<!\w)(appels? d offres?|ao|aoi|طلب العروض|طلب عروض|طلبات العروض|soumission)(?!\w)")
SUIVI = re.compile(r"(?<!\w)(suivi|ou en est|etat|statut|etapes?|chronologie|alertes?|echeances?|tableau|"
                   r"jalons?|متابعه|تنبيه|تنبيهات|مراحل)(?!\w)")
ALERTES = re.compile(r"(?<!\w)(alertes?|tnbih|تنبيه|تنبيهات)(?!\w)")
DOSSIER_COMPLET = re.compile(r"dossier complet|toutes les pieces|ملف كامل")


class DemandeSuivi(BaseModel):
    ref: str | None = None
    alertes: bool = False
    dossier_complet_le: date | None = None      # art. 72 : date de réception du dossier complet, si donnée

    @property
    def reconnue(self) -> bool:
        return self.ref is not None or self.alertes


def lire_suivi(message: str, aujourd_hui: date | None = None) -> DemandeSuivi:
    brut = normaliser(message.translate(CHIFFRES_ORIENTAUX))
    texte = mots_normalises(brut)
    ref = m.group(1) if (m := REF.search(brut)) else None
    appel, suivi = APPEL.search(texte), SUIVI.search(texte)
    if ref and not (appel or suivi):
        ref = None                                # « 12/2026 » seul n'est pas une demande de suivi
    alertes = ref is None and bool(ALERTES.search(texte)) and bool(appel)
    complet = _date(REF.sub(" ", brut), aujourd_hui or date.today()) if DOSSIER_COMPLET.search(texte) else None
    return DemandeSuivi(ref=ref, alertes=alertes, dossier_complet_le=complet)
