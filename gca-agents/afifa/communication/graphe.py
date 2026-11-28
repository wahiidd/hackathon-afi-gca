"""Routes du graphe de connaissances d'Afifa (`/afifa/graphe/...`), pour le front (D-BF16, D-BF17, D-BF20).

Lecture seule, sans donnée personnelle ni chiffre (le graphe n'en contient pas) : publiques comme le chat. La logique
est dans `afifa/ontologie/raisonner.py` ; le graphe est celui de `python -m afifa.ontologie generer`.
"""
from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING

from fastapi import APIRouter, HTTPException

from afifa.ontologie.raisonner import Conseil, Element, Graphe, Raisonneur

if TYPE_CHECKING:
    from afifa.graphe.pipeline import Afifa


def routes_graphe(agent: Callable[[], "Afifa"]) -> APIRouter:
    r = APIRouter(prefix="/afifa/graphe", tags=["graphe de connaissances"])

    def raisonneur() -> Raisonneur:
        x = agent().raisonneur
        if x is None:
            raise HTTPException(503, "ontologie non générée : lancer python -m afifa.ontologie generer")
        return x

    @r.get("/concept", response_model=list[Element],
           summary="D-BF17 : les concepts qu'un mot désigne, dans n'importe laquelle des 8 langues")
    def concept(mot: str, lang: str = "fr") -> list[Element]:
        x = raisonneur()
        return [x.element(c.iri, lang) for c in x.index.chercher(mot)]

    @r.get("/conseil", response_model=Conseil | None,
           summary="D-BF20 : raisonner depuis un mot (secteur, activité) : organismes, commodités utiles, zones proches, "
                   "chemin expliqué")
    def conseil(mot: str, lang: str = "fr", gouvernorat: str | None = None) -> Conseil | None:
        return raisonneur().conseiller(mot, lang, gouvernorat=gouvernorat)

    @r.get("/voisins", response_model=Graphe,
           summary="Un concept et ses voisins directs (nœuds et liens), pour dessiner le graphe")
    def voisins(concept: str, lang: str = "fr", limite: int = 40) -> Graphe:
        g = raisonneur().voisins(concept, lang, limite)
        if g is None:
            raise HTTPException(404, f"concept inconnu : {concept}")
        return g

    return r
