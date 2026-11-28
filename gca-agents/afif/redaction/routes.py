"""Route typée `POST /afif/projets/{modele}` (A-BF07) : un projet à valider, filigrane compris.

Afif prépare le texte ; il ne le valide, ne le signe ni ne l'envoie (A-BF18). Les chiffres d'un projet viennent des
champs fournis (résultats d'outils) : rien n'est calculé ni inventé ici.
"""
from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from afif.redaction import projets

routeur = APIRouter(tags=["projets"])


class RequeteProjet(BaseModel):
    model_config = ConfigDict(extra="forbid")
    champs: dict[str, str] = Field(default_factory=dict,
                                   description="Valeurs des champs du gabarit ; un champ absent reste « [à compléter] »")


@routeur.post("/afif/projets/{modele}", summary="Projet à valider : courrier, PV ou rapport (A-BF07)")
def rediger_projet(modele: str, requete: RequeteProjet) -> dict:
    try:
        return projets.rediger(modele, requete.champs)
    except projets.ModeleInconnu:
        raise HTTPException(status_code=404, detail=f"Modèle inconnu : {modele}. "
                                                    f"Modèles disponibles : {', '.join(projets.modeles())}")
    except projets.DemandeRefusee as refusee:
        raise HTTPException(status_code=422, detail=str(refusee))
