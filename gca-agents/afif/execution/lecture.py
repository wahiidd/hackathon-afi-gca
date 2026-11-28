"""Lecture par règles d'une question de suivi d'exécution (B39) : un marché fictif nommé, ou la liste.

    lire_execution("suivi d'exécution du marché FICTIF-TRV-01")   # DemandeExecution(ref="FICTIF-TRV-01")
    lire_execution("quels marchés en exécution ?")                 # DemandeExecution(liste=True)
"""
from __future__ import annotations

import re

from pydantic import BaseModel

from afif.delais.referentiel import mots_normalises

REF = re.compile(r"(?<![\w-])(fictif-[a-z]{3}-\d{2})(?![\w-])", re.IGNORECASE)
EXECUTION = re.compile(r"(?<!\w)(execution|decomptes?|avenants?|marches? en cours|تنفيذ|ملحق|ملاحق)(?!\w)")
# la liste n'est donnée que pour une question de suivi, jamais pour une question sur la règle (B34, décision Q70)
SUIVI = re.compile(r"(?<!\w)(suivi|ou en (est|sont)|etat|liste|quels?|quelles?|alertes?|tableau|متابعة)(?!\w)")
JURIDIQUE = re.compile(r"(?<!\w)(que dit|dit la|loi|article|art|regle|texte|decret|ينص|الفصل|القانون)(?!\w)")


class DemandeExecution(BaseModel):
    ref: str | None = None
    liste: bool = False

    @property
    def reconnue(self) -> bool:
        return self.ref is not None or self.liste


def lire_execution(message: str) -> DemandeExecution:
    if m := REF.search(message):
        return DemandeExecution(ref=m.group(1).upper())
    texte = mots_normalises(message)
    liste = bool(EXECUTION.search(texte) and SUIVI.search(texte) and not JURIDIQUE.search(texte)) and "marche" in texte
    return DemandeExecution(liste=liste)
