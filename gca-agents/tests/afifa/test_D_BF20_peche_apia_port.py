"""D-BF20 : raisonner sur le graphe pour conseiller.

Critère du cahier [01] (BF20) : « un projet de pêche oriente vers l'APIA et des zones proches d'un port, avec
l'explication du lien ». Le graphe vient de l'instantané enregistré (tests/fixtures/ontologie/instantane.json :
185 zones et leurs distances à un port, lues dans territory.amenities) ; aucun chiffre n'entre dans le graphe.
"""
import json

import pytest
from fastapi.testclient import TestClient
from rdflib import Literal

from afifa.api import creer_app
from afifa.communication.contrat import RequeteChat
from afifa.graphe.pipeline import Afifa
from afifa.ontologie.generer import AFI, construire
from afifa.ontologie.instantane import Instantane
from afifa.ontologie.raisonner import Raisonneur
from afifa.traitement import conseil
from commun.llm.factice import OllamaFactice, texte
from commun.llm.passerelle import Passerelle
from commun.plateforme import ClientPlateforme
from tests.afifa.conftest import CONFIG, PRINCIPAL


@pytest.fixture(scope="module")
def raisonneur():
    from pathlib import Path
    racine = Path(__file__).resolve().parents[2]
    return Raisonneur(construire(Instantane.depuis_fichier(racine / "tests" / "fixtures" / "ontologie" / "instantane.json")))


def test_critere_bf20_un_projet_de_peche_oriente_vers_l_apia_et_des_zones_proches_d_un_port(raisonneur):
    c = raisonneur.conseiller("J'ai un projet de pêche", "fr")
    assert [o.id for o in c.organismes] == ["organisme_APIA"] and [x.id for x in c.commodites] == ["commodite_port"]
    assert c.zones and all("port" in z.proche_de for z in c.zones)
    assert all((AFI[f"zone_{z.code_zone}"], AFI.procheDe, AFI.commodite_port) in raisonneur.g for z in c.zones)
    relations = [(l.de, l.relation, l.vers) for l in c.chemin]                 # l'explication du lien
    assert ("pêche", "désigne", "pêche et aquaculture") in relations
    assert ("pêche et aquaculture", "relève de", "Agence de Promotion des Investissements Agricoles") in relations
    assert ("pêche et aquaculture", "a besoin de", "port") in relations
    assert any("apia.com.tn" in s for s in c.sources) and "relevantDeLOrganisme" in c.requete


@pytest.mark.parametrize("message, langue, organisme", [
    ("Fischerei-Projekt", "de", "Agentur zur Förderung landwirtschaftlicher Investitionen"),
    ("مشروع صيد بحري", "ar", "وكالة النهوض بالاستثمارات الفلاحية"),
    ("balıkçılık projesi", "tr", "Tarımsal Yatırımları Teşvik Ajansı"),
    ("fishing project", "en", "Agricultural Investment Promotion Agency"),
])
def test_le_meme_raisonnement_dans_les_autres_langues(raisonneur, message, langue, organisme):
    c = raisonneur.conseiller(message, langue)
    assert c.concept.id == "secteur_peche" and c.organismes[0].nom == organisme and c.zones


def test_le_gouvernorat_du_visiteur_restreint_les_zones(raisonneur):
    tout, sfax = raisonneur.conseiller("projet de pêche", "fr"), raisonneur.conseiller("projet de pêche", "fr", "Sfax")
    assert 0 < len(sfax.zones) < len(tout.zones)
    gouv = raisonneur._gouvernorat("Sfax")
    assert all((AFI[f"zone_{z.code_zone}"], AFI.situeDans, gouv) in raisonneur.g for z in sfax.zones)


def test_une_activite_mene_a_son_secteur_puis_a_l_apii(raisonneur):
    c = raisonneur.conseiller("une tannerie", "fr")
    assert [(l.de, l.vers) for l in c.chemin][1:] == [("tannerie", "cuir"),
                                                       ("cuir", "Agence de Promotion de l'Industrie et de l'Innovation")]


def test_le_graphe_ne_porte_aucune_distance(raisonneur):
    """Cahier IV.5 : les chiffres restent dans la base ; « proche de » est une relation, sans valeur."""
    for _, _, o in raisonneur.g.triples((None, AFI.procheDe, None)):
        assert not isinstance(o, Literal)
    assert not any("km" in str(o) for _, p, o in raisonneur.g if isinstance(o, Literal) and p == AFI.code)


def test_le_conseil_ne_se_declenche_que_pour_un_secteur_inconnu_de_la_plateforme(raisonneur, vocabulaire):
    assert conseil.declencher("J'ai un projet de pêche", "fr", raisonneur, vocabulaire) is not None
    for message in ("Je cherche un terrain pour une usine textile", "Une tannerie à Sfax ?", "Je veux ouvrir une huilerie à Sfax",
                    "Je cherche 1 hectare à Gabès pour une conserverie de poisson"):   # activité ou surface : recherche
        assert conseil.declencher(message, "fr", raisonneur, vocabulaire) is None


def test_aucun_message_des_etudes_n_est_detourne_vers_le_conseil(raisonneur, racine, vocabulaire):
    from afifa.apprentissage import messages_de_reference
    pris = [m for m in messages_de_reference(racine) if conseil.declencher(m, "fr", raisonneur, vocabulaire)]
    assert set(pris) <= {"J'ai un projet de pêche"}       # sauf l'exemple voulu de la campagne de la grille (G-1)


def _afifa(plateforme_enregistree, vocabulaire, raisonneur, scenario):
    faux = OllamaFactice(scenario)
    afifa = Afifa(config=CONFIG, passerelle=Passerelle(CONFIG.moteurs, transport=faux.transport()),
                  plateforme=ClientPlateforme("afifa", url="http://127.0.0.1:8800", delai_s=5,
                                              transport=plateforme_enregistree.transport()), vocabulaire=vocabulaire)
    afifa.raisonneur = raisonneur
    return afifa, faux


def test_fil_complet_le_projet_de_peche_dans_le_chat(plateforme_enregistree, vocabulaire, raisonneur):
    afifa, faux = _afifa(plateforme_enregistree, vocabulaire, raisonneur,
                         {PRINCIPAL: [texte("Pour la pêche, l'APIA est votre interlocuteur ; voici des zones près d'un port.")]})
    r = afifa.repondre(RequeteChat(message="J'ai un projet de pêche", lang="fr"))
    assert r.verification.ok and r.source == "llm" and r.raisonnement
    assert r.raisonnement["organismes"][0]["id"] == "organisme_APIA" and 0 < len(r.raisonnement["zones"]) <= 3
    assert "Agence de Promotion des Investissements Agricoles" in r.message and "Pourquoi" in r.message
    for z in r.raisonnement["zones"]:
        assert f"[[ZONE:{z['code_zone']}:" in r.message
    consigne = [m for m in faux.requetes[0]["messages"] if m["role"] == "tool"][-1]["content"]
    assert "{F" not in consigne and "relève de" in consigne
    json.dumps(r.model_dump(mode="json"))                                       # le contrat reste du JSON


def test_fil_complet_sans_ia_garde_le_conseil(plateforme_enregistree, vocabulaire, raisonneur):
    afifa, _ = _afifa(plateforme_enregistree, vocabulaire, raisonneur, {})
    r = afifa.repondre(RequeteChat(message="J'ai un projet de pêche", lang="fr"))
    assert r.source == "sans_ia" and r.raisonnement and "Agence de Promotion des Investissements Agricoles" in r.message


def test_les_routes_du_graphe_pour_le_front(plateforme_enregistree, vocabulaire, raisonneur):
    afifa, _ = _afifa(plateforme_enregistree, vocabulaire, raisonneur, {})
    c = TestClient(creer_app(afifa))
    assert any(x["id"] == "activite_oil_mill" for x in c.get("/afifa/graphe/concept?mot=Ölmühle&lang=de").json())
    avis = c.get("/afifa/graphe/conseil?mot=projet de pêche&lang=fr&gouvernorat=Sfax").json()
    assert avis["organismes"][0]["id"] == "organisme_APIA" and avis["chemin"]
    g = c.get("/afifa/graphe/voisins?concept=secteur_peche").json()
    assert {(l["relation"], l["vers_id"]) for l in g["liens"]} >= {("relève de", "organisme_APIA"),
                                                                   ("a besoin de", "commodite_port")}
    assert c.get("/afifa/graphe/voisins?concept=inexistant").status_code == 404
    afifa.raisonneur = None
    assert c.get("/afifa/graphe/conseil?mot=pêche").status_code == 503
