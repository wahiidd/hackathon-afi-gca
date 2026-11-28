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
    return DemandeExecution(liste=bool(EXECUTION.search(texte)) and "marche" in texte)
