"""Réglages communs à tous les tests.

Les tests sont nommés d'après l'exigence qu'ils prouvent : test_D_BNF9_… prouve D-BNF9 (voir docs/exigences.md).
"""
import json
from pathlib import Path

import httpx
import pytest

RACINE = Path(__file__).resolve().parents[1]
FIXTURES_PLATEFORME = RACINE / "tests" / "fixtures" / "plateforme"


@pytest.fixture
def racine() -> Path:
    """Dossier racine du dépôt gca-agents."""
    return RACINE


def lire_fixtures() -> dict[str, dict]:
    """Les réponses enregistrées de la plateforme (outils/enregistrer_fixtures.py), par nom de cas."""
    return {f.stem: json.loads(f.read_text(encoding="utf-8")) for f in FIXTURES_PLATEFORME.glob("*.json")}


class PlateformeEnregistree:
    """Une fausse plateforme qui rejoue les réponses enregistrées et compte les requêtes reçues."""

    def __init__(self):
        self.fixtures = lire_fixtures()
        self.requetes: list[httpx.Request] = []

    def __call__(self, requete: httpx.Request) -> httpx.Response:
        self.requetes.append(requete)
        params = dict(requete.url.params)
        for cas in self.fixtures.values():
            if cas["chemin"] == requete.url.path and cas["params"] == params:
                return httpx.Response(cas["statut"], json=cas["reponse"])
        raise AssertionError(f"aucune réponse enregistrée pour {requete.url.path} {params}")

    def transport(self) -> httpx.MockTransport:
        return httpx.MockTransport(self)


@pytest.fixture
def plateforme_enregistree() -> PlateformeEnregistree:
    return PlateformeEnregistree()
