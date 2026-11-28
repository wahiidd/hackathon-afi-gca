"""Discussion avec Afif.

- `POST /afif/chat` (B05) : une question en texte libre, une réponse sourcée ou un refus (A-BF18) ;
- `GET /afif/` (A-UI) : la page de discussion (page.html), en français et en arabe, qui n'appelle que la route ci-dessus.
"""
from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse

from afif.communication.contrat import ReponseAfif, RequeteAfif

routeur = APIRouter(tags=["discussion"])
PAGE = Path(__file__).resolve().parent / "page.html"


@routeur.post("/afif/chat", response_model=ReponseAfif, summary="Discussion avec Afif (A-BF04, A-BF18)")
def discuter(requete: RequeteAfif, request: Request) -> ReponseAfif:
    return request.app.state.afif.repondre(requete)


@routeur.get("/afif/", response_class=HTMLResponse,
             summary="Page de discussion avec Afif, en français et en arabe (A-UI)")
def page() -> HTMLResponse:
    return HTMLResponse(PAGE.read_text(encoding="utf-8"))
