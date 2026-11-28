"""Contrat de `POST /carte/chatbot` (compatible Dalila) et `POST /afifa/chat` : architecture.md §7, D-FLX, D-BNF11.

Les champs de Dalila (`message`, `log_id`, `source`, `action`) sont gardés tels quels ; les nôtres s'ajoutent à côté.
Limites du cahier [01] (F01) : message ≤ 500 caractères, historique ≤ 20 messages ; elles viennent de
config/afifa.yaml. Un rôle « system » dans l'historique est refusé : le visiteur ne change pas les consignes (D-SEC).
"""
from __future__ import annotations

from datetime import date, datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from commun.config import charger_config
from commun.contrats import Fait

_CONVERSATION = charger_config(env={}).afifa.conversation
CodeLangue = Literal["tn", "fr", "en", "ar", "dz", "ly", "de", "tr"]


class MessageHistorique(BaseModel):
    model_config = ConfigDict(extra="ignore")
    role: Literal["user", "assistant"]
    content: str = Field(max_length=4000)


class RequeteChat(BaseModel):
    model_config = ConfigDict(extra="ignore")
    message: str = Field(min_length=1, max_length=_CONVERSATION.message_max)
    history: list[MessageHistorique] = Field(default_factory=list, max_length=_CONVERSATION.historique_max)
    lang: Literal["auto"] | CodeLangue = "auto"
    contexte: dict[str, Any] = Field(default_factory=dict)
    session_id: str | None = Field(None, max_length=64)
    voix: dict[str, Any] | None = None


class LangueDetectee(BaseModel):
    code: CodeLangue
    ecriture: Literal["arabe", "latine", "arabizi"]
    rtl: bool
    confiance: float


class SourceReponse(BaseModel):
    source_id: str | None = None
    citation: str | None = None
    url: str | None = None
    date: datetime | date | None = None
    verifie: bool | None = None


class VerificationReponse(BaseModel):
    ok: bool
    chiffres_controles: int = 0
    rejets: list[str] = []


class ReponseChat(BaseModel):
    # Champs de Dalila
    message: str
    log_id: str
    source: Literal["llm", "llm_secours", "sans_ia", "base_connaissances"]
    action: dict[str, Any] | None = None
    # Nos champs (architecture.md §7.2)
    langue: LangueDetectee
    intention: str | None = None
    criteres: dict[str, Any] = {}
    etapes: list[dict[str, Any]] = []            # étapes serveur B08 ; lecture par le front B12
    score: dict[str, Any] | None = None          # B13
    alternatives: list[dict[str, Any]] = []      # B13
    raisonnement: dict[str, Any] | None = None   # B20 (D-BF20) : concept, chemin, organismes, zones (afifa/ontologie/raisonner.py)
    tableau: dict[str, Any] | None = None        # D-GR2 : {colonnes, lignes} remplies (afifa/traitement/presentation.py)
    graphique: dict[str, Any] | None = None      # D-GR2 : barres, camembert ou courbe ; valeurs des faits ; `chartjs` prêt
    suggestions: list[str] = []                  # D-GR5 : questions suivantes proposées (aussi en [[CHOIX]] dans message)
    scene3d: dict[str, Any] | None = None        # B21
    faits: list[Fait] = []
    sources: list[SourceReponse] = []
    notes: list[str] = []
    voix: dict[str, Any] | None = None           # B18
    verification: VerificationReponse
    durees_ms: dict[str, float] = {}
