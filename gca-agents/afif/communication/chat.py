"""Route `POST /afif/chat` (B05) : une question en texte libre, une réponse sourcée ou un refus (A-BF18)."""
from __future__ import annotations

from fastapi import APIRouter, Request

from afif.communication.contrat import ReponseAfif, RequeteAfif

routeur = APIRouter(tags=["discussion"])


@routeur.post("/afif/chat", response_model=ReponseAfif, summary="Discussion avec Afif (A-BF04, A-BF18)")
def discuter(requete: RequeteAfif, request: Request) -> ReponseAfif:
    return request.app.state.afif.repondre(requete)
