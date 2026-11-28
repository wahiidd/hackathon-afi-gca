"""Routes typées du suivi des appels d'offres (A-BF08, A-BF10, A-BF11) et des alertes (A-BF16), sans LLM (B32).

- `GET /afif/suivi/ao/{row_no}?a_la_date=…&dossier_complet_le=…` : chronologie et alertes d'un appel d'offres
  (ligne du tableau de suivi) ; avec la date du dossier complet, l'échéance de l'avis de l'art. 72 ;
- `GET /afif/suivi/alertes?a_la_date=…` : toutes les alertes ouvertes, calculées à la lecture (rien n'est envoyé).
Chaque étape et chaque alerte porte `projet_a_valider: true` : Afif ne décide, ne notifie et ne signe rien.
"""
from __future__ import annotations

from datetime import date

from fastapi import APIRouter, HTTPException, Path, Request

from afif.communication.contrat import ReponseAfif

routeur = APIRouter(tags=["suivi des appels d'offres"])


def _controler(reponse: ReponseAfif) -> ReponseAfif:
    erreur = reponse.details.get("erreur")
    if erreur == "ao_inconnu":
        raise HTTPException(404, "appel d'offres inconnu dans le tableau de suivi")
    if erreur == "plateforme":
        raise HTTPException(503, "plateforme de données indisponible")
    return reponse


@routeur.get("/afif/suivi/ao/{row_no}", response_model=ReponseAfif,
             summary="Chronologie et alertes d'un appel d'offres (A-BF08, A-BF10, A-BF11)")
def suivi_ao(request: Request, row_no: int = Path(ge=1, le=10000), a_la_date: date | None = None,
             dossier_complet_le: date | None = None) -> ReponseAfif:
    return _controler(request.app.state.afif.suivi_ao(row_no, a_la_date, dossier_complet_le))


@routeur.get("/afif/suivi/alertes", response_model=ReponseAfif,
             summary="Alertes ouvertes des appels d'offres, calculées à la lecture (A-BF16, annexe 2 §2.5)")
def alertes(request: Request, a_la_date: date | None = None) -> ReponseAfif:
    return _controler(request.app.state.afif.suivi_ao(None, a_la_date))
