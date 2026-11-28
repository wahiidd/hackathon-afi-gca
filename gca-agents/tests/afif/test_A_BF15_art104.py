"""A-BF15 (calcul) et critère de recette « Article 104 » (cahier [06], 13.3) : « le calcul du délai de 90 jours et celui
de 20 jours sont testés avec leurs événements déclencheurs respectifs ».

- 90 jours calendaires à compter de la RÉCEPTION DÉFINITIVE (soumission du règlement définitif) ;
- 20 jours à compter de la réception par la commission de TOUTES LES PIÈCES (examen).
Données de la plateforme enregistrées le 28/11/2026 (tests/fixtures/plateforme/deadline_art104_*.json).
Le suivi des réceptions sur un marché (exécution fictive) viendra en B39.
"""
from datetime import date

import pytest
from fastapi.testclient import TestClient

from afif.api import creer_app


@pytest.fixture
def client(fabriquer):
    afif, faux = fabriquer()
    afif.aujourd_hui = lambda: date(2026, 11, 28)
    with TestClient(creer_app(afif)) as c:
        yield c, faux


def test_90_jours_depuis_la_reception_definitive(client):
    c, faux = client
    rep = c.post("/afif/chat", json={"message": "Réception définitive le 02/11/2026 : délai du règlement définitif "
                                                "(art. 104) ?"}).json()
    m = rep["message"]
    assert "Déclencheur : réception définitive, le 02/11/2026" in m
    assert "+ 90 jours calendaires" in m and "échéance le 31/01/2027" in m
    assert "Article 104" in m and "[Réglementaire]" in m
    assert "PROJET À VALIDER" in m and rep["projet_a_valider"] is True
    assert rep["details"]["calcul"]["regle"] == "deadline-art104-file"
    assert rep["type_demande"] == "delai" and rep["source"] == "sans_ia"
    assert faux.requetes == []                                                   # aucun appel au LLM


def test_20_jours_depuis_le_dossier_complet(client):
    c, _ = client
    rep = c.post("/afif/chat", json={"message": "Article 104 : la commission a reçu toutes les pièces, dossier complet "
                                                "le 15/02/2027. Délai d'examen ?"}).json()
    m = rep["message"]
    assert rep["details"]["calcul"]["regle"] == "deadline-art104-exam"
    assert "toutes les pièces" in m and "le 15/02/2027" in m
    assert "+ 20 jours calendaires" in m and "échéance le 07/03/2027" in m
    assert "complétude constatée par un agent habilité" in m                    # annexe 2, §2.5


def test_les_deux_declencheurs_ne_sont_pas_confondus(client):
    """« Article 104 » seul : Afif ne choisit pas le déclencheur, il décrit les deux délais et demande."""
    c, _ = client
    rep = c.post("/afif/chat", json={"message": "Quel est le délai de l'article 104 ?"}).json()
    m = rep["message"]
    assert "précisez l'événement déclencheur" in m
    assert "≤ 90 jours" in m and "« réception définitive »" in m
    assert "≤ 20 jours" in m and "toutes les pièces" in m
    assert "échéance le" not in m


def test_route_typee_art104(client):
    c, faux = client
    r = c.get("/afif/delais/calcul", params={"regle": "deadline-art104-exam", "declencheur": "2027-02-15"})
    assert r.status_code == 200
    rep = r.json()
    assert rep["details"]["calcul"]["echeance"] == "2027-03-07"
    assert rep["details"]["calcul"]["categorie"] == "reglementaire"
    assert rep["verification"]["ok"] is True and faux.requetes == []
