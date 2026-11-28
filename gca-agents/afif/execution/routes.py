"""Routes typées du suivi d'exécution sur DONNÉES FICTIVES (B39 : A-BF12, A-BF13, A-BF15), sans LLM.

- `GET /afif/execution?a_la_date=…` : les marchés fictifs et leurs alertes ;
- `GET /afif/execution/{ref}?a_la_date=…` : un marché fictif : décomptes (art. 101, 103), avenants et avis préalables,
  réceptions et règlement définitif (art. 104). Chaque réponse porte `details.donnees_fictives: true` et commence par
  « DONNÉES FICTIVES ».
"""
from __future__ import annotations

from datetime import date

from fastapi import APIRouter, HTTPException, Path, Request

from afif.communication.contrat import ReponseAfif

routeur = APIRouter(tags=["exécution (données fictives)"])


@routeur.get("/afif/execution", response_model=ReponseAfif,
             summary="Marchés en exécution (DONNÉES FICTIVES) et leurs alertes (A-BF12, A-BF13, A-BF15)")
def liste(request: Request, a_la_date: date | None = None) -> ReponseAfif:
    return request.app.state.afif.execution(None, a_la_date)


@routeur.get("/afif/execution/{ref}", response_model=ReponseAfif,
             summary="Suivi d'exécution d'un marché (DONNÉES FICTIVES) : décomptes, avenants, art. 104")
def marche(request: Request, ref: str = Path(pattern=r"^[A-Za-z]{6}-[A-Za-z]{3}-\d{2}$"),
           a_la_date: date | None = None) -> ReponseAfif:
    reponse = request.app.state.afif.execution(ref.upper(), a_la_date)
    if reponse.details.get("erreur") == "marche_inconnu":
        raise HTTPException(404, f"marché fictif inconnu : {ref}")
    return reponse
