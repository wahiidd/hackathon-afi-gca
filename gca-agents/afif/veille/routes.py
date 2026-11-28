"""Routes de la veille (B37, A-ANX1).

- `GET /afif/veille?depuis=AAAA-MM-JJ` : le relevé (par défaut depuis le jour ouvrable précédent) ;
- `POST /afif/veille/validations` : un juriste enregistre « validé » ou « rejeté » pour une nouveauté (registre en
  ajout seul). Rien n'est activé : la réponse le dit. Mot de passe d'un profil exigé (afif/acces.py, A-SEC).
Registre : `app.state.registre_veille` s'il existe (tests), sinon `var/afif/veille.jsonl`.
"""
from __future__ import annotations

import re
import time
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, Request

from afif.acces import exiger_profil
from afif.communication.contrat import ReponseAfif, RequeteAfif
from afif.veille import releve as releve_module
from afif.veille.validations import Decision, RegistreValidations

routeur = APIRouter(tags=["veille"])
VEILLE = re.compile(r"\bveille\b|nouveaut[ée]s?|quoi de neuf|nouvelles? publications?|\brelev[ée] (?:du jour|de veille)|"
                    r"رصد|المستجدات|الجديد|jdid", re.IGNORECASE)


def est_demande_de_veille(message: str) -> bool:
    return VEILLE.search(message) is not None


def _registre(request: Request) -> RegistreValidations:
    registre = getattr(request.app.state, "registre_veille", None)
    return registre if registre is not None else RegistreValidations()


@routeur.get("/afif/veille", response_model=ReponseAfif, summary="Relevé de veille ONMP/HAICOP et JORT (A-ANX1)")
def veille(request: Request, depuis: str | None = Query(None, pattern=r"^\d{4}-\d{2}-\d{2}$")) -> ReponseAfif:
    from afif.graphe.pipeline import Tour
    afif = request.app.state.afif
    try:
        jour = date.fromisoformat(depuis) if depuis else None
    except ValueError:
        raise HTTPException(400, f"date invalide : {depuis}") from None
    tour = Tour(requete=RequeteAfif(message="relevé de veille"), langue="fr", echeance=0)
    return releve_module.releve(afif, tour, time.monotonic(), _registre(request), depuis=jour)


@routeur.post("/afif/veille/validations", summary="Décision d'un juriste sur une nouveauté (A-ANX1)",
              dependencies=[Depends(exiger_profil())])
def valider(decision: Decision, request: Request) -> dict:
    ligne = _registre(request).ajouter(decision)
    return {"enregistre": ligne, "regle_activee": False,
            "message": "Décision enregistrée au registre de veille. Afif n'active aucune règle ni aucun délai : "
                       "le paramétrage reste une action humaine."}
