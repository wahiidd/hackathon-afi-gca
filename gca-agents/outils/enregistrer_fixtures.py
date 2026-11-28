"""Enregistre les réponses de la plateforme dans tests/fixtures/plateforme/, pour tester sans elle.

Lit la liste des cas dans tests/fixtures/plateforme/cas.yaml et écrit un fichier JSON par cas :
    {"chemin": ..., "params": {...}, "statut": 200, "reponse": {...}}

Enregistre aussi le vocabulaire des activités (territory.activities et territory.labels, lus avec le rôle
afifa_ro) dans tests/fixtures/vocabulaire/activites.json : c'est le vocabulaire de la plateforme, sans donnée
personnelle. Il sert à la garde des arguments (décision Q31).

À relancer quand la plateforme change (nouvel outil, nouveau champ), puis relancer les tests :
    python outils/enregistrer_fixtures.py
    python outils/enregistrer_fixtures.py --seulement paf_      # seulement les cas dont le nom commence ainsi

Pour n'enregistrer que quelques cas (sans toucher aux autres fixtures ni au vocabulaire) :
    python outils/enregistrer_fixtures.py outils_liste deadline_art104_file

Le plan 2026 (B31), lu avec le rôle afif_ro, est enregistré dans tests/fixtures/plan_2026/lignes.json
(avec --seulement plan_2026, ou sans filtre).
"""
from __future__ import annotations

import argparse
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
VOCABULAIRE = RACINE / "tests" / "fixtures" / "vocabulaire" / "activites.json"
PLAN = RACINE / "tests" / "fixtures" / "plan_2026" / "lignes.json"


def lire_cas() -> list[dict]:
    return yaml.safe_load((DOSSIER / "cas.yaml").read_text(encoding="utf-8"))


def main(argv: list[str] | None = None) -> int:
    arguments = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    arguments.add_argument("noms", nargs="*", help="noms exacts des cas à enregistrer (sinon tous)")
    arguments.add_argument("--seulement", default="", help="préfixe des noms de cas à enregistrer")
    args = arguments.parse_args(argv)
    noms, prefixe = args.noms, args.seulement
    url = charger_config().services.plateforme.url
    tous = lire_cas()
    choisis = [c for c in tous if not noms or c["nom"] in noms]
    if noms and (inconnus := set(noms) - {c["nom"] for c in tous}):
        print(f"cas inconnus dans cas.yaml : {', '.join(sorted(inconnus))}")
        return 1
    with httpx.Client(base_url=url, timeout=30) as client:
        for cas in choisis:
            if not cas["nom"].startswith(prefixe):
                continue
            params = cas.get("params", {})
            reponse = client.get(cas["chemin"], params=params)
            contenu = {"chemin": cas["chemin"], "params": params, "statut": reponse.status_code,
                       "reponse": reponse.json()}
            (DOSSIER / f"{cas['nom']}.json").write_text(
                json.dumps(contenu, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            print(f"{reponse.status_code}  {cas['nom']}")
    if not noms and "plan_2026".startswith(prefixe):
        from afif.plan.lecture import lire_plan_sql
        PLAN.parent.mkdir(parents=True, exist_ok=True)
        PLAN.write_text(lire_plan_sql().model_dump_json(indent=1) + "\n", encoding="utf-8")
        print(f"plan 2026 : {PLAN.relative_to(RACINE)}")
    if noms or prefixe:
        return 0
    from commun.vocabulaire import charger_vocabulaire
    vocabulaire = charger_vocabulaire()
    VOCABULAIRE.parent.mkdir(parents=True, exist_ok=True)
    VOCABULAIRE.write_text(vocabulaire.model_dump_json(indent=1) + "\n", encoding="utf-8")
    print(f"vocabulaire : {len(vocabulaire.activites)} activités, {len(vocabulaire.zones)} zones, {len(vocabulaire.lieux)} lieux")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
