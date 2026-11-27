"""Ce que rend la passerelle LLM : une sortie de texte (ou d'objet structuré), ou une décision d'appels d'outils.

`source` dit d'où vient la réponse (D-BNF4) : "llm" (modèle principal), "llm_secours" ou "sans_ia".
`essais` garde chaque tentative, pour le journal et pour le tableau de mesures (D-LIV3).
"""
from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel

Source = Literal["llm", "llm_secours", "sans_ia"]


class Essai(BaseModel):
    modele: str
    ok: bool
    erreur: str | None = None
    duree_ms: float = 0
    jetons: int | None = None


class SortieLLM(BaseModel):
    tache: str
    source: Source
    texte: str | None = None
    objet: Any = None                # l'objet Pydantic validé, quand un schéma est demandé
    modele: str | None = None
    essais: list[Essai] = []
    duree_ms: float = 0
    rejets: list[list[str]] = []     # raisons de chaque rejet par le contrôle (valider), pour le journal (Q29)


class AppelOutil(BaseModel):
    nom: str
    arguments: dict[str, Any] = {}


class DecisionOutils(BaseModel):
    tache: str
    source: Source
    appels: list[AppelOutil] = []
    texte: str | None = None         # le LLM peut répondre (ou poser une question) sans outil
    rejets: list[str] = []           # appels écartés : outil non proposé, arguments illisibles
    notes: list[str] = []            # critères retirés par la garde (garde_arguments.py), à journaliser
    precisions: list[str] = []       # critères à faire préciser au visiteur (ex. « activity », décision Q31)
    modele: str | None = None
    essais: list[Essai] = []
    duree_ms: float = 0
