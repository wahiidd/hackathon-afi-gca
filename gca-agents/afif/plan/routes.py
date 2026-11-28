"""Route typée `GET /afif/plan-2026/controle` (B31) : les 31 lignes du plan contrôlées, sans LLM.

La réponse est la même que celle du chat (`ReponseAfif`) : le texte sourcé dans `message`, et le détail ligne par
ligne dans `details["lignes"]` (catégorie proposée, procédure exigée, verdict, lecture HT, dates, corrections),
pour l'écran « Plan 2026 ».
"""
from __future__ import annotations

from datetime import date
from typing import Literal

from fastapi import APIRouter, Request

from afif.communication.contrat import ReponseAfif

routeur = APIRouter(tags=["plan 2026"])


@routeur.get("/afif/plan-2026/controle", response_model=ReponseAfif,
             summary="Contrôle du plan 2026, ligne par ligne (A-BF04, A-CBF1)")
def controler_plan(request: Request, lang: Literal["fr", "ar", "tn"] = "fr",
                   as_of: date | None = None) -> ReponseAfif:
    return request.app.state.afif.controler_plan(lang, as_of)
