"""D-BNF2 (première mesure) et Q26, contre le vrai Ollama : le modèle principal répond vite, choisit le bon outil,
et ne laisse aucune trace de réflexion. Sautés si Ollama ou le modèle sont absents. Les lancer : pytest -m llm
"""
import httpx
import pytest

from commun.config import charger_config
from commun.llm.passerelle import Passerelle
from commun.plateforme import schema_outil

pytestmark = pytest.mark.llm

MOTEURS = charger_config().moteurs


@pytest.fixture(scope="module")
def passerelle():
    try:
        modeles = {m["name"] for m in httpx.get(f"{MOTEURS.llm.url}/api/tags", timeout=3).json()["models"]}
    except (httpx.HTTPError, ValueError, KeyError):
        pytest.skip(f"Ollama injoignable à {MOTEURS.llm.url}")
    if MOTEURS.llm.principal.modele not in modeles:
        pytest.skip(f"modèle {MOTEURS.llm.principal.modele} absent : ollama pull {MOTEURS.llm.principal.modele}")
    return Passerelle(MOTEURS)


def test_reponse_courte_du_modele_principal(passerelle):
    sortie = passerelle.generer("redaction", [{"role": "user", "content": "Dis bonjour en une phrase courte."}],
                                langue="fr")
    assert sortie.source == "llm" and sortie.texte
    assert "<think" not in sortie.texte
    assert sortie.duree_ms < 15_000          # cible de l'architecture : p95 ≤ 15 s pour une réponse complète


def test_le_modele_choisit_search_zones(passerelle):
    decision = passerelle.choisir_outils(
        "agent_outils", [{"role": "user", "content": "Je cherche un terrain de 3000 m2 à Sfax"}],
        [schema_outil("search_zones"), schema_outil("zone_details")], langue="fr")
    assert decision.source == "llm"
    assert [a.nom for a in decision.appels] == ["search_zones"]
    assert decision.appels[0].arguments.get("min_area_m2") == 3000
