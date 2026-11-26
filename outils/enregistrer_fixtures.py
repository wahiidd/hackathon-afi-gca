"""Enregistre les réponses de la plateforme dans tests/fixtures/plateforme/, pour tester sans elle.

Lit la liste des cas dans tests/fixtures/plateforme/cas.yaml et écrit un fichier JSON par cas :
    {"chemin": ..., "params": {...}, "statut": 200, "reponse": {...}}

À relancer quand la plateforme change (nouvel outil, nouveau champ), puis relancer les tests :
    python outils/enregistrer_fixtures.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import httpx
import yaml

RACINE = Path(__file__).resolve().parents[1]
if str(RACINE) not in sys.path:
    sys.path.insert(0, str(RACINE))

from commun.config import charger_config  # noqa: E402

DOSSIER = RACINE / "tests" / "fixtures" / "plateforme"


def lire_cas() -> list[dict]:
    return yaml.safe_load((DOSSIER / "cas.yaml").read_text(encoding="utf-8"))


def main() -> int:
    url = charger_config().services.plateforme.url
    with httpx.Client(base_url=url, timeout=30) as client:
        for cas in lire_cas():
            params = cas.get("params", {})
            reponse = client.get(cas["chemin"], params=params)
            contenu = {"chemin": cas["chemin"], "params": params, "statut": reponse.status_code,
                       "reponse": reponse.json()}
            (DOSSIER / f"{cas['nom']}.json").write_text(
                json.dumps(contenu, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            print(f"{reponse.status_code}  {cas['nom']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
