"""Contrat de `POST /afif/chat` (B05) : ce que reçoit et rend Afif.

- `type_demande` : le type journalisé pour les mesures (architecture.md §9.1) : seuil_art50, action_reservee,
  question_juridique, delai, penalite, suivi_ao, controle_pieces, veille… ;
- `projet_a_valider` : vrai pour toute orientation produite par Afif (A-BF18 : rien n'est une décision) ;
  faux pour un refus d'action réservée ou un message d'indisponibilité ;
- `action_reservee` : l'action bloquée par la garde, s'il y en a une ;
- `source` : « sans_ia » quand le code a tout écrit (chemin par règles, refus, repli), « llm » ou « llm_secours »
  sinon (D-BNF4) ;
- `faits`, `citations`, `sources` (avec leur date) et `notes` des outils : règle 2 de CLAUDE.md.
Limites lues dans config/afif.yaml. Un rôle « system » dans l'historique est refusé : l'utilisateur ne change
pas les consignes (A-SEC).
"""
from __future__ import annotations

from datetime import date, datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from commun.config import charger_config
from commun.contrats import Citation, Fait

_CONVERSATION = charger_config(env={}).afif.conversation
LangueAfif = Literal["fr", "ar", "tn"]


class MessageHistorique(BaseModel):
    model_config = ConfigDict(extra="ignore")
    role: Literal["user", "assistant"]
    content: str = Field(max_length=8000)


class RequeteAfif(BaseModel):
    model_config = ConfigDict(extra="ignore")
    message: str = Field(min_length=1, max_length=_CONVERSATION.message_max)
    history: list[MessageHistorique] = Field(default_factory=list, max_length=_CONVERSATION.historique_max)
    lang: Literal["auto"] | LangueAfif = "auto"
    session_id: str | None = Field(None, max_length=64)
    # Profil de démonstration (A-SEC, config/afif.yaml) : la seule donnée sur la personne gardée au journal d'audit (B38)
    profil: Literal["agent_marches", "direction_generale"] | None = None


class SourceReponse(BaseModel):
    source_id: str | None = None
    citation: str | None = None
    date: datetime | date | None = None


class VerificationReponse(BaseModel):
    ok: bool
    chiffres_controles: int = 0
    rejets: list[str] = []


class ReponseAfif(BaseModel):
    message: str
    log_id: str
    source: Literal["llm", "llm_secours", "sans_ia"]
    type_demande: str
    langue: LangueAfif
    projet_a_valider: bool
    action_reservee: str | None = None
    faits: list[Fait] = []
    citations: list[Citation] = []
    sources: list[SourceReponse] = []
    notes: list[str] = []
    verification: VerificationReponse
    details: dict[str, Any] = {}                 # ex. procédure trouvée, taxe lue (pour les écrans de B31)
    durees_ms: dict[str, float] = {}
