"""Lecture par règles d'une demande de pénalité de retard (A-BF14) : montants HT, taux, jours. Sans LLM.

    lire_penalite("pénalité : marché de 100 000 DT HT, montant définitif 100 000 DT HT, taux 1/1000, 80 jours")
    # DemandePenalite(montant_ht=100000, montant_definitif_ht=100000, taux="1/1000", jours=80, taxe="HT")

Aucune valeur par défaut (règle de l'AFI, resources/fr/09) : un élément manquant est demandé à l'utilisateur.
Un montant TTC n'est jamais converti : l'assiette de la règle est le montant HTVA.
Les mots-clés sont à faire relire (arabe, tunisien) : docs/a_faire.md.
"""
from __future__ import annotations

import re
from typing import Literal

from pydantic import BaseModel

from afif.garde import normaliser
from afif.graphe.regles import CHIFFRES_ORIENTAUX, HT, MONTANT, MULTIPLES, TTC

PENALITE = re.compile(r"penalit|amende|غرامه|غرامات|خطيه|خطايا|kh?ti(?:y|i)a|ghrama")
DEFINITIF = re.compile(r"(definiti|final|نهايي|نهائي)[^\d]{0,25}$")     # normalisé : ئ → ي
JOURS = re.compile(r"(\d+)\s*(?:jours?\b|j\b|يوما|يوم|ايام|nhar)")
FRACTION = re.compile(r"(?<![\d/])(\d+)\s*/\s*(\d+)(?![\d/])")
POUR_MILLE = re.compile(r"(\d+)\s*(?:‰|pour mille|millieme)")
TAUX_DECIMAL = re.compile(r"(?:taux|نسبه)\D{0,20}?(\d+[.,]\d+)")
ELEMENTS = {"montant_ht": "le montant du marché HT (assiette de la pénalité)",
            "montant_definitif_ht": "le montant définitif du marché HT (base du plafond)",
            "taux": "le taux journalier prévu au marché (par exemple une fraction : il n'y a aucune valeur par "
                    "défaut)",
            "jours": "le nombre de jours de retard"}


class DemandePenalite(BaseModel):
    montant_ht: float | None = None
    montant_definitif_ht: float | None = None
    taux: str | float | None = None                  # « 1/1000 » tel qu'écrit, ou 0.001
    jours: int | None = None
    taxe: Literal["HT", "TTC"] | None = None

    @property
    def manquants(self) -> list[str]:
        return [cle for cle in ELEMENTS if getattr(self, cle) is None]


def _valeur(brut: str, multiple: str | None) -> float:
    brut = re.sub(r"[   ]", "", brut)
    if re.fullmatch(r"\d{1,3}(?:\.\d{3})+", brut):
        brut = brut.replace(".", "")
    return float(brut.replace(",", ".")) * MULTIPLES.get(multiple or "", 1)


def lire_penalite(message: str) -> DemandePenalite | None:
    """La demande lue, ou None si le message ne parle pas de pénalité."""
    texte = normaliser(message).translate(CHIFFRES_ORIENTAUX)
    if not PENALITE.search(texte):
        return None
    demande = DemandePenalite(taxe="TTC" if TTC.search(texte) else ("HT" if HT.search(texte) else None))
    for m in MONTANT.finditer(texte):
        valeur = _valeur(m.group(1), m.group(2))
        if DEFINITIF.search(texte[max(0, m.start() - 40):m.start()]):
            demande.montant_definitif_ht = valeur
        elif demande.montant_ht is None:
            demande.montant_ht = valeur
    if (m := JOURS.search(texte)) is not None:
        demande.jours = int(m.group(1))
    if (m := FRACTION.search(texte)) is not None and int(m.group(2)):
        demande.taux = f"{m.group(1)}/{m.group(2)}"
    elif (m := POUR_MILLE.search(texte)) is not None:
        demande.taux = f"{m.group(1)}/1000"
    elif (m := TAUX_DECIMAL.search(texte)) is not None:
        demande.taux = float(m.group(1).replace(",", "."))
    return demande
