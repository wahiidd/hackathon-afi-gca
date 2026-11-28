"""Lecture du plan annuel 2026 (`procurement.plan_2026`, 31 lignes) avec le rôle en lecture seule `afif_ro`.

La plateforme n'a pas encore d'outil pour le plan : on lit la table en SQL, comme Afifa lit son vocabulaire
(AGENTS.md §5 de la plateforme le permet ; décision Q53, proposition d'outil dans docs/a_faire.md).
Les montants qui entrent dans une réponse ne viennent PAS d'ici : le coût de la ligne est envoyé à
`procedure_for_amount`, et c'est le montant rendu par l'outil qui est cité (règle 1 de CLAUDE.md).

    plan = lire_plan_sql()          # PlanLu(lignes=[LignePlan(id="ao-1", ...), ...], lu_le=...)
"""
from __future__ import annotations

import json
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from typing import Any

from pydantic import BaseModel

from commun.config import Config, charger_config

SOURCE_ID = "annual_plan"
REQUETE = """
SELECT id, sheet, row_no, subject, cost_kdt, duration_days, method, procedure, funding, planned, code_zone,
       coalesce(issues, '{}'), source_id, fetched_at
  FROM procurement.plan_2026
 ORDER BY sheet, row_no
"""


class LignePlan(BaseModel):
    """Une ligne du plan, telle que la plateforme l'a importée (cellules d'origine dans `raw`, non lues ici)."""
    id: str                                   # ao-<n> (appel d'offres) | cs-<n> (consultation)
    sheet: str                                # ao | consultation
    row_no: int
    subject: str                              # en arabe, tel quel
    cost_kdt: float | None = None             # milliers de dinars ; HT ou TTC non précisé
    duration_days: int | None = None
    method: str | None = None
    procedure: str | None = None              # ordinary | simplified | None (consultation)
    funding: str | None = None
    planned: dict[str, dict[str, Any]] = {}   # étape -> {"text": "...", "month": "2026-02-01"}
    code_zone: str | None = None
    issues: list[str] = []                    # anomalies relevées à l'import par la plateforme
    source_id: str = SOURCE_ID
    fetched_at: datetime | None = None

    @property
    def montant_tnd(self) -> float | None:
        """Le coût en dinars (le plan l'écrit en milliers de dinars)."""
        return None if self.cost_kdt is None else float(Decimal(str(self.cost_kdt)) * 1000)


class PlanLu(BaseModel):
    lignes: list[LignePlan]
    lu_le: datetime | None = None             # date d'import la plus récente (fetched_at)


def depuis_lignes(lignes: list[LignePlan]) -> PlanLu:
    dates = [ligne.fetched_at for ligne in lignes if ligne.fetched_at]
    return PlanLu(lignes=lignes, lu_le=max(dates) if dates else None)


def lire_plan_sql(config: Config | None = None, delai_s: int = 5) -> PlanLu:
    """Lit les lignes du plan. Lève une exception si la base est injoignable ou le mot de passe absent."""
    import psycopg

    config = config or charger_config()
    base, secret = config.services.base, config.secrets.afif_ro_password
    if secret is None:
        raise RuntimeError("AFIF_RO_PASSWORD manque dans .env (voir .env.example)")
    with psycopg.connect(host=base.hote, port=base.port, dbname=base.nom, user="afif_ro",
                         password=secret.get_secret_value(), connect_timeout=delai_s) as connexion:
        brutes = connexion.execute(REQUETE).fetchall()
    cles = ["id", "sheet", "row_no", "subject", "cost_kdt", "duration_days", "method", "procedure", "funding",
            "planned", "code_zone", "issues", "source_id", "fetched_at"]
    lignes = [LignePlan.model_validate({k: (float(v) if isinstance(v, Decimal) else v) for k, v in zip(cles, b)})
              for b in brutes]
    return depuis_lignes(lignes)


def lire_plan_fichier(chemin: Path) -> PlanLu:
    """Le plan enregistré pour les tests (tests/fixtures/plan_2026/lignes.json)."""
    return PlanLu.model_validate(json.loads(chemin.read_text(encoding="utf-8")))
