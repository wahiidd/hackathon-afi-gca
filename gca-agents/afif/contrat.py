"""Contrat de l'API d'Afif (POST /afif/chat), appelée par l'ERP AFIF (dev/AFIF/afif-erp, POST /api/chat).

La réponse reprend AfifResponse du front Angular (answer, categories, sources, needsValidation) et ajoute
`propositions` : ce qu'Afif propose et qu'une personne applique ou ignore dans l'ERP (A-BF18).
"""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class Utilisateur(BaseModel):
    id: int
    role: Literal["agent", "admin", "superadmin"]
    display_name: str = ""


class AccesERP(BaseModel):
    token: str = Field(min_length=10)             # jeton de 10 minutes créé par l'ERP pour cet utilisateur


class Tour(BaseModel):
    role: Literal["u", "a", "user", "assistant"]
    text: str = Field(max_length=4000)


class RequeteChat(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    history: list[Tour] = Field(default=[], max_length=20)
    user: Utilisateur
    erp: AccesERP
    lang: str | None = None                       # langue choisie dans l'ERP (fr, ar, en, tn/tnh)


class SourceReponse(BaseModel):
    label: str
    date: str | None = None
    version: str | None = None


class Proposition(BaseModel):
    id: int
    kind: str
    label: str
    rationale: str | None = None


class ReponseChat(BaseModel):
    answer: str
    categories: list[str] = []
    sources: list[SourceReponse] = []
    needsValidation: bool = False
    propositions: list[Proposition] = []
    notes: list[str] = []
    langue: str = "fr"
    moteur: str = "sans_ia"                       # llm | llm_secours | sans_ia | regle
