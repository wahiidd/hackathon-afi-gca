"""Routes du contrôle des pièces (A-BF06).

- `GET /afif/pieces` : la liste minimale (contrôle, source, rang) et son avertissement ;
- `POST /afif/pieces/controle` : une PERSONNE déclare les pièces présentes ; Afif rend les manquantes avec leur
  source et ce qui n'est pas contrôlable. Rien n'est enregistré, rien n'est validé (A-BF18).
"""
from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from afif.pieces import controle

routeur = APIRouter(tags=["pièces"])


class SaisieDossier(BaseModel):
    model_config = ConfigDict(extra="forbid")
    ref: str | None = Field(None, max_length=40, description="Référence du dossier (ex. AO 07/2026)")
    pieces_presentes: list[str] = Field(max_length=50, description="Identifiants des pièces (GET /afif/pieces)")


@routeur.get("/afif/pieces", summary="Liste minimale des pièces et clauses à contrôler (A-BF06)")
def liste() -> dict:
    ref = controle.referentiel()
    return {"controles": ref["controles"], "source": ref["source"], "reserve": ref["reserve"],
            "avertissement": ref["avertissement"], "controle_partiel": True, "projet_a_valider": True,
            "mention": controle.PROJET}


@routeur.post("/afif/pieces/controle", response_model=controle.ResultatControle,
              summary="Pièces présentes, manquantes et non contrôlables d'un dossier (A-BF06)")
def controler(saisie: SaisieDossier) -> controle.ResultatControle:
    try:
        return controle.controler(saisie.pieces_presentes, saisie.ref)
    except ValueError as e:
        raise HTTPException(400, str(e)) from e
