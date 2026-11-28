"""Routes du suivi des commissions (B35 : A-BF05, A-BF09, A-BF10).

- `GET /afif/commissions` : le référentiel des commissions (dénomination exacte, rôle, fondement) ; les seuils de
  compétence sont dits absents (Q16) ;
- `GET /afif/commissions/dossiers` : le suivi de chaque dossier (démo fictive + registre) ;
- `POST /afif/commissions/evenements` : une PERSONNE enregistre un événement daté (transmis, complément demandé,
  dossier complet constaté, réserve, réserve levée, avis). Afif l'ajoute au registre (ajout seul) et rend le
  suivi du dossier ; il ne transmet, ne notifie et ne décide rien (A-BF18). Mot de passe d'un profil exigé
  (afif/acces.py, A-SEC).
Le registre est `app.state.registre_commissions` s'il existe (tests), sinon `var/afif/commissions.jsonl`.
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field

from afif.acces import exiger_profil
from afif.commissions import suivi

routeur = APIRouter(tags=["commissions"])


class SaisieEvenement(BaseModel):
    model_config = ConfigDict(extra="forbid")
    ref: str = Field(min_length=1, max_length=40, description="Référence du dossier (ex. AO 07/2026)")
    commission: str = Field(description="Identifiant de la commission (GET /afif/commissions)")
    objet: str | None = Field(None, max_length=200)
    evenement: suivi.Evenement


def _registre(request: Request) -> suivi.RegistreCommissions:
    registre = getattr(request.app.state, "registre_commissions", None)
    return registre if registre is not None else suivi.RegistreCommissions()


@routeur.get("/afif/commissions", summary="Référentiel des commissions (A-BF05)")
def commissions() -> dict:
    ref = suivi.referentiel()
    return {"commissions": ref["commissions"], "seuils_competence": None, "seuils_manquants": ref["seuils_manquants"],
            "source": ref["source"], "projet_a_valider": True, "mention": suivi.PROJET}


@routeur.get("/afif/commissions/dossiers", response_model=list[suivi.SuiviDossier],
             summary="Suivi des dossiers transmis aux commissions (A-BF10, A-BF09)")
def dossiers(request: Request) -> list[suivi.SuiviDossier]:
    afif = request.app.state.afif
    tous = [*suivi.dossiers_demo(), *_registre(request).dossiers()]
    return [suivi.suivre(d, afif.plateforme, afif.aujourd_hui) for d in tous]


@routeur.post("/afif/commissions/evenements", response_model=suivi.SuiviDossier, dependencies=[Depends(exiger_profil())],
              summary="Enregistrer un événement saisi par une personne (A-BF10)")
def enregistrer(saisie: SaisieEvenement, request: Request) -> suivi.SuiviDossier:
    if saisie.commission not in suivi.identifiants():
        raise HTTPException(400, f"commission inconnue : {saisie.commission} ; permises : {suivi.identifiants()}")
    registre = _registre(request)
    registre.ajouter(saisie.ref, saisie.commission, saisie.evenement, saisie.objet)
    dossier = next(d for d in registre.dossiers() if d.ref == saisie.ref)
    afif = request.app.state.afif
    return suivi.suivre(dossier, afif.plateforme, afif.aujourd_hui)
