"""Routes du tableau de bord de la Direction Générale (B36, A-BF16, A-UI), sans LLM.

- `GET /afif/tableau-de-bord` : la page HTML (français et arabe de droite à gauche, barres en CSS, sans réseau) ;
- `GET /afif/tableau-de-bord/donnees?a_la_date=AAAA-MM-JJ` : les indicateurs en JSON, chacun avec sa fiche
  (définition, calcul, sources datées, date, fictif, nature) ; la page ne lit que cette route.
Rien n'est stocké : tout est recalculé à chaque appel (décision Q80).
"""
from __future__ import annotations

from datetime import date
from pathlib import Path

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse

from afif.tableau.indicateurs import TableauDeBord, calculer

routeur = APIRouter(tags=["tableau de bord DG"])
PAGE = Path(__file__).resolve().parent / "page.html"


@routeur.get("/afif/tableau-de-bord/donnees", response_model=TableauDeBord,
             summary="Indicateurs de la Direction Générale, chacun avec sa fiche (A-BF16)")
def donnees(request: Request, a_la_date: date | None = None) -> TableauDeBord:
    return calculer(request.app.state.afif, a_la_date)


@routeur.get("/afif/tableau-de-bord", response_class=HTMLResponse,
             summary="Tableau de bord de la Direction Générale, en français et en arabe (A-BF16, A-UI)")
def page() -> HTMLResponse:
    return HTMLResponse(PAGE.read_text(encoding="utf-8"))
