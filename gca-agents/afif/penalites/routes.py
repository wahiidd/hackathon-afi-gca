"""Route typée `POST /afif/penalites` (B33, A-BF14) : un projet de pénalité de retard, formule et plafond montrés.

Afif calcule ; il n'applique rien (A-BF18). Les montants sont HT (assiette HTVA de la règle de l'AFI).
"""
from __future__ import annotations

from typing import Literal

from fastapi import APIRouter, Request
from pydantic import BaseModel, ConfigDict, Field

from afif.communication.contrat import ReponseAfif

routeur = APIRouter(tags=["pénalités"])


class RequetePenalite(BaseModel):
    model_config = ConfigDict(extra="forbid")
    montant_ht: float = Field(ge=0, description="Montant du marché HT, en dinars (assiette)")
    montant_definitif_ht: float = Field(ge=0, description="Montant définitif du marché HT, en dinars (plafond)")
    taux_journalier: str | float = Field(description="Taux du marché : « 1/1000 » ou 0.001 ; aucune valeur par défaut")
    jours_retard: int = Field(ge=0, description="Nombre de jours de retard")
    lang: Literal["fr", "ar", "tn"] = "fr"


@routeur.post("/afif/penalites", response_model=ReponseAfif,
              summary="Projet de pénalité de retard, formule et plafond (A-BF14)")
def calculer_penalite(requete: RequetePenalite, request: Request) -> ReponseAfif:
    return request.app.state.afif.calculer_penalite(
        montant_ht=requete.montant_ht, montant_definitif_ht=requete.montant_definitif_ht,
        taux=requete.taux_journalier, jours=requete.jours_retard, langue=requete.lang)
