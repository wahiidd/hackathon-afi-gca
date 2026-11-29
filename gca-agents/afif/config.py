"""Réglages d'Afif (config/afif.yaml) : adresse d'écoute, adresse du serveur MCP de l'ERP, tours d'outils, outils par rôle,
demandes de décision refusées (A-BF18). Rien de ceci n'est écrit dans le code (D-BNF10)."""
from __future__ import annotations

import os
from pathlib import Path

import yaml
from pydantic import BaseModel, ConfigDict, Field, field_validator

from commun.config import RACINE, ConfigInvalide, Ecoute, _exiger_adresse_locale, lire_env


class ERP(BaseModel):
    model_config = ConfigDict(extra="forbid")
    mcp_url: str
    delai_s: float = Field(gt=0, default=15)

    @field_validator("mcp_url")
    @classmethod
    def _locale(cls, v: str) -> str:
        return _exiger_adresse_locale(v)


class Boucle(BaseModel):
    """La boucle d'agent : le LLM répond ou appelle un outil MCP, puis répond (Q100)."""
    model_config = ConfigDict(extra="forbid")
    reserve_reponse_s: float = Field(ge=0, default=10)              # temps gardé pour écrire la réponse finale


class Plateforme(BaseModel):
    """Q101 : la plateforme de données (afi-data-platform) comme seconde boîte à outils : textes juridiques, seuils,
    délais, pénalités, veille. Accès en lecture, profil « afif » de la plateforme (commun/plateforme.py)."""
    model_config = ConfigDict(extra="forbid")
    delai_s: float = Field(gt=0, default=8)
    passages: int = Field(ge=1, le=10, default=3)                  # passages de textes rendus par search_texts
    outils_par_role: dict[str, list[str]] = {}


class ConfigAfif(BaseModel):
    model_config = ConfigDict(extra="forbid")
    afif: Ecoute                                  # adresse d'écoute de l'API d'Afif (port 8820)
    erp: ERP
    tours_outils: int = Field(ge=1, le=5, default=3)
    boucle: Boucle = Boucle()
    plateforme: Plateforme = Plateforme()
    outils_par_role: dict[str, list[str]]
    decisions_interdites: list[str]


def charger_config_afif(chemin: Path | None = None, env: dict[str, str] | None = None) -> ConfigAfif:
    """config/afif.yaml ; ERP_MCP_URL (.env ou environnement) remplace l'adresse de l'ERP."""
    chemin = chemin or RACINE / "config" / "afif.yaml"
    if not chemin.is_file():
        raise ConfigInvalide(f"{chemin.name} : fichier manquant dans {chemin.parent}")
    brut = yaml.safe_load(chemin.read_text(encoding="utf-8")) or {}
    if env is None:
        env = lire_env(RACINE / ".env")
        env.update(os.environ)
    if env.get("ERP_MCP_URL"):
        brut.setdefault("erp", {})["mcp_url"] = env["ERP_MCP_URL"]
    try:
        return ConfigAfif.model_validate(brut)
    except Exception as e:  # noqa: BLE001 - message lisible pour l'équipe
        raise ConfigInvalide(f"afif.yaml : configuration invalide ({e})") from None
