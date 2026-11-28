"""A-BF12 (« contrôler les délais de constatation, d'ordonnancement et de paiement » des décomptes, art. 101 à 103),
sur DONNÉES FICTIVES (B39, décision Q50) : la base de l'AFI ne contient aucun décompte.

Critères : chaque décompte donne ses trois délais (constatation, mandatement, paiement) avec l'article, le
déclencheur, l'échéance de l'outil `deadline` et l'état ; un délai dépassé sans réalisation est signalé ; chaque
réponse dit « DONNÉES FICTIVES » ; les données fictives ne partent jamais vers la plateforme ; aucun appel au LLM.
"""
from datetime import date

import pytest
from fastapi.testclient import TestClient

from afif.api import creer_app


@pytest.fixture
def client(fabriquer, plateforme_enregistree):
    afif, faux = fabriquer()
    afif.aujourd_hui = lambda: date(2026, 11, 28)
    with TestClient(creer_app(afif)) as c:
        yield c, faux, plateforme_enregistree


def test_trois_delais_par_decompte_avec_article_et_echeance(client):
    c, faux, _ = client
    rep = c.get("/afif/execution/FICTIF-TRV-01").json()
    m = rep["message"]
    assert m.startswith("⚠ DONNÉES FICTIVES (démonstration) : aucun marché réel de l'AFI.")
    assert ("Constatation des travaux (décompte provisoire) (art. 101, 8 jours calendaires) ; déclencheur le "
            "20/10/2026 ; échéance le 28/10/2026 ; fait le 27/10/2026 : fait dans les délais.") in m
    assert ("Mandatement (ordre de paiement) (art. 103, 30 jours calendaires) ; déclencheur le 27/10/2026 ; échéance "
            "le 26/11/2026 ; fait le 05/11/2026 : fait dans les délais.") in m
    assert ("Paiement par le comptable (art. 103, 15 jours calendaires) ; déclencheur le 05/11/2026 ; échéance le "
            "20/11/2026 ; fait le 18/11/2026 : fait dans les délais.") in m
    assert rep["details"]["donnees_fictives"] is True
    assert faux.requetes == []


def test_constatation_depassee_est_signalee(client):
    c, _, _ = client
    rep = c.get("/afif/execution/FICTIF-TRV-01").json()
    assert ("Constatation des travaux (décompte provisoire) (art. 101, 8 jours calendaires) ; déclencheur le "
            "18/11/2026 ; échéance le 26/11/2026 ; DÉPASSÉE, rien n'est enregistré.") in rep["message"]
    assert "Mandatement (ordre de paiement) (deadline-art103-order) : déclencheur non saisi." in rep["message"]
    controles = rep["details"]["marches"][0]["controles"]
    etat = {x["code"]: x["etat"] for x in controles}
    assert etat["decomptes[1].constatation"] == "depassee"
    assert all(x["projet_a_valider"] for x in controles)


def test_fournitures_regle_de_constatation_propre(client):
    c, _, _ = client
    m = c.get("/afif/execution/FICTIF-FRN-02").json()["message"]
    assert ("Constatation des fournitures ou services (art. 101, 15 jours calendaires) ; déclencheur le 02/11/2026 ; "
            "échéance le 17/11/2026 ; fait le 10/11/2026 : fait dans les délais.") in m
    assert "échéance le 10/12/2026 ; à venir." in m


def test_l_etat_suit_la_date_de_consultation(client):
    c, _, _ = client
    m = c.get("/afif/execution/FICTIF-TRV-01", params={"a_la_date": "2026-11-20"}).json()["message"]
    assert "déclencheur le 18/11/2026 ; échéance le 26/11/2026 ; à venir." in m


def test_sources_fictives_et_rien_de_fictif_vers_la_plateforme(client):
    c, _, plateforme = client
    rep = c.get("/afif/execution/FICTIF-TRV-01").json()
    assert "Source : DONNÉES FICTIVES de démonstration (gca-agents), pas la base de l'AFI." in rep["message"]
    assert "PROJET À VALIDER" in rep["message"]
    appels = [r for r in plateforme.requetes if r.url.path.startswith("/tools/")]
    assert appels and {r.url.path for r in appels} <= {"/tools/deadline"}
    for r in appels:                                   # seulement une règle et une date, jamais le marché fictif
        assert set(r.url.params) == {"rule_id", "trigger_date"}
        assert "fictif" not in str(r.url).lower()


def test_marche_inconnu_404_et_par_le_chat(client):
    c, faux, _ = client
    assert c.get("/afif/execution/FICTIF-XXX-09").status_code == 404
    rep = c.post("/afif/chat", json={"message": "Où en sont les décomptes du marché FICTIF-TRV-01 ?"}).json()
    assert "DÉPASSÉE, rien n'est enregistré" in rep["message"]
    assert rep["details"]["donnees_fictives"] is True
    assert faux.requetes == []
