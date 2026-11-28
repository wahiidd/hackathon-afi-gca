"""Le statut de validation des nouveautés de veille (A-ANX1, annexe 1 §1.3 et annexe 3 « test de veille »).

Chaque nouveauté est « à valider » tant qu'un juriste ne s'est pas prononcé. Sa décision (« validé » ou
« rejeté », avec un motif) est ajoutée au registre `var/afif/veille.jsonl`, en ajout seul : rien n'est réécrit.
Une nouveauté validée n'active aucune règle : son paramétrage reste une action humaine, hors d'Afif.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

REGISTRE_PAR_DEFAUT = Path(__file__).resolve().parents[2] / "var" / "afif" / "veille.jsonl"
A_VALIDER = "à valider"
StatutDecision = Literal["validé", "rejeté"]


class Decision(BaseModel):
    model_config = ConfigDict(extra="forbid")
    url: str = Field(min_length=8, max_length=500, pattern=r"^https?://")
    statut: StatutDecision
    juriste: str = Field(min_length=2, max_length=80, description="Rôle de la personne (pas un nom)")
    motif: str = Field(min_length=3, max_length=500)


class RegistreValidations:
    def __init__(self, chemin: Path = REGISTRE_PAR_DEFAUT):
        self.chemin = Path(chemin)

    def ajouter(self, decision: Decision) -> dict:
        ligne = decision.model_dump() | {"decide_le": datetime.now(timezone.utc).isoformat(timespec="seconds")}
        self.chemin.parent.mkdir(parents=True, exist_ok=True)
        with self.chemin.open("a", encoding="utf-8") as f:
            f.write(json.dumps(ligne, ensure_ascii=False) + "\n")
        return ligne

    def decisions(self) -> dict[str, dict]:
        """La dernière décision par lien."""
        if not self.chemin.exists():
            return {}
        dernieres: dict[str, dict] = {}
        for ligne in self.chemin.read_text(encoding="utf-8").splitlines():
            if ligne.strip():
                d = json.loads(ligne)
                dernieres[d["url"]] = d
        return dernieres

    def statut(self, url: str) -> str:
        d = self.decisions().get(url)
        return d["statut"] if d else A_VALIDER
