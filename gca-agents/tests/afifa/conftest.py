"""Outils de test d'Afifa : un faux LLM (scénario), la fausse plateforme (fixtures) et le vocabulaire enregistré."""
import json

import pytest

from afifa.graphe.pipeline import Afifa
from commun.config import charger_config
from commun.contrats import EnveloppeOutil
from commun.llm.factice import OllamaFactice
from commun.llm.passerelle import Passerelle
from commun.plateforme import ClientPlateforme
from commun.verificateur import TableFaits
from commun.vocabulaire import Vocabulaire

CONFIG = charger_config(env={})
PRINCIPAL = CONFIG.moteurs.llm.principal.modele
SECOURS = CONFIG.moteurs.llm.secours.modele


@pytest.fixture
def vocabulaire(racine):
    return Vocabulaire.depuis_fichier(racine / "tests" / "fixtures" / "vocabulaire" / "activites.json")


@pytest.fixture
def fabriquer(plateforme_enregistree, vocabulaire):
    """fabriquer(scenario) -> (afifa, faux_llm) ; la plateforme rejoue tests/fixtures/plateforme/."""
    def _fabriquer(scenario, redaction=False):
        # Q93 : par défaut, les tests vérifient le brouillon du code (repli) ; redaction=True : le LLM le rédige
        config = CONFIG.model_copy(update={"afifa": CONFIG.afifa.model_copy(update={"redaction_llm": redaction})})
        faux = OllamaFactice(scenario)
        passerelle = Passerelle(CONFIG.moteurs, transport=faux.transport())
        plateforme = ClientPlateforme("afifa", url="http://127.0.0.1:8800", delai_s=5,
                                      transport=plateforme_enregistree.transport())
        return Afifa(config=config, passerelle=passerelle, plateforme=plateforme, vocabulaire=vocabulaire), faux
    return _fabriquer


@pytest.fixture
def table_attendue(racine):
    """La table des faits que l'agent construit pour ces fixtures, dans cet ordre (pour écrire les gabarits)."""
    def _table(*noms):
        t = TableFaits()
        for nom in noms:
            brut = json.loads((racine / "tests" / "fixtures" / "plateforme" / f"{nom}.json").read_text(
                encoding="utf-8"))
            t.depuis_enveloppe(EnveloppeOutil.model_validate(brut["reponse"]))
        return t
    return _table

