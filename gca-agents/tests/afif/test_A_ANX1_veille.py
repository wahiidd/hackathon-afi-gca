"""A-ANX1 (B37) : relevé de veille quotidien ONMP/HAICOP et JORT ; nouvelle règle « à valider par un juriste ».

Annexe 1 §1.3 et annexe 3 du cahier [06] :
- relevé « aucune nouvelle publication détectée » quand rien n'a changé (données réelles du 28/11/2026) ;
- test de veille : une nouveauté a son lien, sa date, un résumé (ou la raison de son absence), les dispositions
  potentiellement touchées et un statut de validation ;
- test FAQ : une question sans réponse n'est pas une position officielle ;
- une source en échec (JORT le 28/11/2026 : le numéro du jour ne liste pas encore ses textes) est dite telle
  quelle d'après /freshness, jamais présentée comme « rien de nouveau ».
Fixtures de tests/fixtures/veille/ : la fraîcheur réelle du 28/11 et des nouveautés FICTIVES (marquées).
"""
import json
from datetime import date
from pathlib import Path

import httpx
import pytest
from fastapi.testclient import TestClient

from afif.api import creer_app
from afif.communication.contrat import RequeteAfif
from afif.graphe.pipeline import Afif
from afif.veille.releve import jour_ouvrable_precedent
from afif.veille.routes import est_demande_de_veille
from afif.veille.validations import RegistreValidations
from commun.config import Secrets, charger_config
from commun.llm.factice import OllamaFactice
from commun.llm.passerelle import Passerelle
from commun.plateforme import ClientPlateforme

VEILLE = Path(__file__).resolve().parents[1] / "fixtures" / "veille"
CONFIG = charger_config(env={}).model_copy(update={"secrets": Secrets(afif_agent_password="mdp-agent-de-test")})
AGENT = {"Authorization": "Bearer mdp-agent-de-test"}
CIRCULAIRE = "https://www.marchespublics.gov.tn/fr/documentation/circulaire-fictive-delais"


class PlateformeAvecVeille:
    """La plateforme enregistrée, dont certaines réponses sont remplacées par celles de tests/fixtures/veille/."""

    def __init__(self, base, *noms):
        self.base = base
        self.cas = [json.loads((VEILLE / f"{n}.json").read_text(encoding="utf-8")) for n in noms]

    def __call__(self, requete: httpx.Request) -> httpx.Response:
        for cas in self.cas:
            if cas["chemin"] == requete.url.path and cas["params"] == dict(requete.url.params):
                return httpx.Response(cas["statut"], json=cas["reponse"])
        return self.base(requete)


@pytest.fixture
def afif_veille(plateforme_enregistree, tmp_path):
    def _fabriquer(*noms, aujourdhui=date(2026, 11, 28)):
        faux = OllamaFactice({})
        plateforme = ClientPlateforme("afif", url="http://127.0.0.1:8800", delai_s=5,
                                      transport=httpx.MockTransport(PlateformeAvecVeille(plateforme_enregistree, *noms)))
        afif = Afif(config=CONFIG, passerelle=Passerelle(CONFIG.moteurs, transport=faux.transport()),
                    plateforme=plateforme, aujourd_hui=lambda: aujourdhui)
        app = creer_app(afif)
        app.state.registre_veille = RegistreValidations(tmp_path / "veille.jsonl")
        return afif, app, faux
    return _fabriquer


def test_releve_reel_du_jour_aucune_publication_et_jort_en_echec(afif_veille):
    afif, app, faux = afif_veille("fraicheur_reelle_20261128")
    with TestClient(app) as c:
        rep = c.get("/afif/veille").json()
    m = rep["message"]
    assert "Relevé de veille du 28/11/2026 (publications depuis le 27/11/2026)" in m
    assert "Portail ONMP/HAICOP : aucune nouvelle publication détectée" in m
    assert "Jour non ouvrable" in m                                                # samedi
    assert "JORT : source en échec (dernier échec : 27/11/2026), jamais chargée" in m
    assert "ne veut donc PAS dire qu'il n'y a rien de nouveau" in m
    assert "JORT : aucune nouvelle publication" not in m                           # jamais pour une source en panne
    assert rep["type_demande"] == "veille" and rep["verification"]["ok"] and rep["source"] == "sans_ia"
    assert rep["details"]["jort"]["source_en_echec"] is True
    assert any(n.startswith("aucune nouvelle publication détectée") for n in rep["notes"])  # notes des outils transmises
    assert "PROJET À VALIDER" in m and faux.requetes == []


def test_nouveautes_lien_date_dispositions_et_statut_a_valider(afif_veille):
    afif, app, _ = afif_veille("fraicheur_reelle_20261128", "onmp_watch_nouveautes_fictives")
    with TestClient(app) as c:
        rep = c.get("/afif/veille", params={"depuis": "2026-11-20"}).json()
    m = rep["message"]
    assert "3 nouveauté(s) ou modification(s) depuis le 20/11/2026" in m
    assert "« Circulaire relative aux délais d'évaluation des offres (fictif) »" in m
    assert f"Lien : {CIRCULAIRE}" in m and "publiée le 24/11/2026" in m and "détectée le 25/11/2026" in m
    assert "Résumé : non rédigé, la veille ne lit que l'intitulé" in m
    assert "[Interne AFI]" in m                                                    # circulaire → tableau AFI (15 j)
    assert "[Réglementaire] article 72 du" in m                                    # FAQ → art. 72
    assert m.count("Statut : à valider par un juriste. Aucune règle n'est activée") == 2
    assert "pas une règle : pas de comparaison au référentiel" in m                # l'appel d'offres
    assert rep["verification"]["ok"], rep["verification"]
    nouveautes = {n["url"]: n for n in rep["details"]["onmp"]["nouveautes"]}
    assert nouveautes[CIRCULAIRE]["statut"] == "à valider" and nouveautes[CIRCULAIRE]["dispositions"]


def test_faq_une_question_sans_reponse_n_est_pas_une_position_officielle(afif_veille):
    _, app, _ = afif_veille("fraicheur_reelle_20261128", "onmp_watch_nouveautes_fictives")
    with TestClient(app) as c:
        m = c.get("/afif/veille", params={"depuis": "2026-11-20"}).json()["message"]
    assert "une question sans réponse n'est pas une position officielle de l'ONMP" in m


def test_validation_du_juriste_enregistree_jamais_activee(afif_veille):
    _, app, _ = afif_veille("fraicheur_reelle_20261128", "onmp_watch_nouveautes_fictives")
    with TestClient(app) as c:
        r = c.post("/afif/veille/validations", json={"url": CIRCULAIRE, "statut": "validé",
                                                    "juriste": "administrateur juridique", "motif": "texte vérifié"},
                   headers=AGENT)
        assert r.status_code == 200 and r.json()["regle_activee"] is False
        m = c.get("/afif/veille", params={"depuis": "2026-11-20"}).json()["message"]
        assert "Statut : validé par le juriste. Afif n'active rien lui-même" in m
        c.post("/afif/veille/validations", json={"url": CIRCULAIRE, "statut": "rejeté",
                                                "juriste": "administrateur juridique", "motif": "hors sujet"},
               headers=AGENT)
        assert "rejeté par le juriste" in c.get("/afif/veille", params={"depuis": "2026-11-20"}).json()["message"]
        for faux in ({"url": CIRCULAIRE, "statut": "activé", "juriste": "x y", "motif": "abc"},
                     {"url": "pas un lien", "statut": "validé", "juriste": "x y", "motif": "abc"}):
            assert c.post("/afif/veille/validations", json=faux, headers=AGENT).status_code == 422
    lignes = app.state.registre_veille.chemin.read_text(encoding="utf-8").splitlines()
    assert len(lignes) == 2                                                        # ajout seul


def test_jort_a_jour_texte_nouveau_compare_et_a_valider(afif_veille):
    _, app, _ = afif_veille("fraicheur_sources_ok", "jort_watch_texte_fictif")
    with TestClient(app) as c:
        rep = c.get("/afif/veille").json()
    m = rep["message"]
    assert "« Décret modifiant le décret portant réglementation des marchés publics (fictif) » — JORT n° 115 du 27/11/2026" in m
    assert "[Réglementaire] article 101 du" in m and "Statut : à valider par un juriste" in m
    assert "source en échec" not in m and rep["verification"]["ok"], rep["verification"]


def test_jort_a_jour_sans_texte_aucune_publication(afif_veille):
    _, app, _ = afif_veille("fraicheur_sources_ok")
    with TestClient(app) as c:
        m = c.get("/afif/veille").json()["message"]
    assert "JORT : aucune nouvelle publication détectée sur les marchés publics depuis le 27/11/2026" in m


def test_veille_dans_la_discussion(afif_veille):
    afif, _, faux = afif_veille("fraicheur_reelle_20261128")
    rep = afif.repondre(RequeteAfif(message="Quoi de neuf dans la veille aujourd'hui ?"))
    assert rep.type_demande == "veille" and "aucune nouvelle publication détectée" in rep.message
    assert rep.verification.ok and faux.requetes == []


@pytest.mark.parametrize("message, attendu", [
    ("La veille du jour ?", True), ("Des nouveautés sur le portail de l'ONMP ?", True), ("ما المستجدات اليوم؟", True),
    ("Que dit l'article 72 ?", False), ("travaux de 450 000 DT TTC", False)])
def test_reconnaissance_de_la_demande(message, attendu):
    assert est_demande_de_veille(message) is attendu


@pytest.mark.parametrize("jour, attendu", [(date(2026, 11, 28), date(2026, 11, 27)),     # samedi → vendredi
                                           (date(2026, 11, 30), date(2026, 11, 27)),     # lundi → vendredi
                                           (date(2026, 12, 2), date(2026, 12, 1))])
def test_depuis_le_jour_ouvrable_precedent(jour, attendu):
    assert jour_ouvrable_precedent(jour) == attendu
