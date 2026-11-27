"""Le critère « fini quand » de B04, contre la vraie plateforme et le vrai LLM (marqueurs plateforme et llm).

« terrain 3000 m² à Sfax » donne des zones réelles avec source et date ; une question hors données donne le
contact de l'AFI. Sautés si la plateforme ou Ollama ne répondent pas.
"""
import httpx
import pytest

from commun.config import charger_config

pytestmark = [pytest.mark.plateforme, pytest.mark.llm]
CONFIG = charger_config()


@pytest.fixture(scope="module")
def afifa():
    try:
        httpx.get(f"{CONFIG.services.plateforme.url}/tools", timeout=3).raise_for_status()
        httpx.get(f"{CONFIG.moteurs.llm.url}/api/tags", timeout=3).raise_for_status()
    except httpx.HTTPError as e:
        pytest.skip(f"plateforme ou Ollama injoignable : {type(e).__name__}")
    from afifa.graphe.pipeline import Afifa
    agent = Afifa.depuis_config(CONFIG)
    agent.passerelle.prechauffer()
    return agent


def _requete(message):
    from afifa.communication.contrat import RequeteChat
    return RequeteChat(message=message)


def test_terrain_3000_m2_a_sfax_donne_des_zones_reelles_sourcees(afifa):
    reponse = afifa.repondre(_requete("terrain 3000 m² à Sfax"))
    assert reponse.verification.ok
    assert "[[ZONE:" in reponse.message
    assert any(s.source_id == "afi_dump" and s.date for s in reponse.sources)
    assert reponse.durees_ms["total"] < 35_000                               # D-BNF2


def test_une_question_hors_donnees_donne_le_contact(afifa):
    reponse = afifa.repondre(_requete("Quel temps fera-t-il demain à Tunis ?"))
    assert reponse.verification.ok
    assert CONFIG.afifa.contact_afi.texte in reponse.message
