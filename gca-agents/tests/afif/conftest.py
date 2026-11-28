"""Outils de test d'Afif : un faux LLM (scénario) et la fausse plateforme (fixtures enregistrées)."""
import pytest

from afif.graphe.pipeline import Afif
from commun.config import charger_config
from commun.llm.factice import OllamaFactice
from commun.llm.passerelle import Passerelle
from commun.plateforme import ClientPlateforme

CONFIG = charger_config(env={})
PRINCIPAL = CONFIG.moteurs.llm.principal.modele
SECOURS = CONFIG.moteurs.llm.secours.modele


@pytest.fixture
def fabriquer(plateforme_enregistree):
    """fabriquer(scenario) -> (afif, faux_llm) ; la plateforme rejoue tests/fixtures/plateforme/."""
    def _fabriquer(scenario=None):
        faux = OllamaFactice(scenario or {})
        passerelle = Passerelle(CONFIG.moteurs, transport=faux.transport())
        plateforme = ClientPlateforme("afif", url="http://127.0.0.1:8800", delai_s=5,
                                      transport=plateforme_enregistree.transport())
        return Afif(config=CONFIG, passerelle=passerelle, plateforme=plateforme), faux
    return _fabriquer
