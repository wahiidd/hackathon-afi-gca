"""D-BNF1 et A-BF02 contre la vraie plateforme (127.0.0.1:8800) : les 10 outils répondent avec une enveloppe
valide, et les réponses enregistrées restent fidèles (aucun champ disparu depuis l'enregistrement).

Ces tests sont sautés si la plateforme ne répond pas. Les lancer seuls : pytest -m plateforme
"""
import httpx
import pytest

from commun.config import charger_config
from commun.plateforme import ClientPlateforme

pytestmark = pytest.mark.plateforme

CAS_OUTILS = ["search_zones", "zone_details", "zone_rules", "exchange_rate", "jort_watch",
              "procedure_for_amount", "tender_deadlines", "late_penalty", "tuneps_notices",
              "deadline_rules_procurement", "deadline_art104_file"]
AGENT = {"search_zones": "afifa", "zone_details": "afifa", "zone_rules": "afifa", "exchange_rate": "afifa",
         "jort_watch": "afifa", "procedure_for_amount": "afif", "tender_deadlines": "afif", "late_penalty": "afif",
         "tuneps_notices": "afif", "deadline_rules_procurement": "afif", "deadline_art104_file": "afif"}
OUTIL = {"deadline_rules_procurement": "deadline_rules", "deadline_art104_file": "deadline"}


@pytest.fixture(scope="module")
def url():
    adresse = charger_config().services.plateforme.url
    try:
        httpx.get(f"{adresse}/tools", timeout=3).raise_for_status()
    except httpx.HTTPError:
        pytest.skip(f"plateforme injoignable à {adresse}")
    return adresse


def _cles(valeur):
    """Les clés du premier niveau de `data`, ou celles du premier élément d'une liste."""
    if isinstance(valeur, list):
        return set(valeur[0]) if valeur and isinstance(valeur[0], dict) else set()
    return set(valeur) if isinstance(valeur, dict) else set()


@pytest.mark.parametrize("nom", CAS_OUTILS)
def test_chaque_outil_repond_et_garde_ses_champs(url, plateforme_enregistree, nom):
    cas = plateforme_enregistree.fixtures[nom]
    client = ClientPlateforme(AGENT[nom], url=url)
    outil = OUTIL.get(nom, nom)
    enveloppe = client.outil(outil, **cas["params"])

    assert enveloppe.tool == outil and enveloppe.sources
    disparus = _cles(cas["reponse"]["data"]) - _cles(enveloppe.data)
    assert not disparus, f"champs disparus de {nom} : {disparus} (réenregistrer les fixtures et vérifier le code)"


def test_jort_watch_est_partage(url):
    for agent in ("afifa", "afif"):
        assert "jort_watch" in ClientPlateforme(agent, url=url).outils_autorises()


@pytest.mark.parametrize("agent, question", [("afifa", "attestation hypothèque prêt banque"),
                                             ("afif", "délai avis commission de contrôle")])
def test_la_recherche_rend_des_passages_cites(url, agent, question):
    passages = ClientPlateforme(agent, url=url).chercher(question, limit=3)
    assert passages and all(p.citation and p.as_of for p in passages)


def test_fraicheur_et_controles(url):
    client = ClientPlateforme("afifa", url=url)
    assert client.fraicheur()
    assert all(not c.ok for c in client.controles())
