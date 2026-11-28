"""A-BF13 (« alerter avant la mise en œuvre d'un avenant qui demande un avis ou une approbation préalable »), sur
DONNÉES FICTIVES (B39, décision Q50).

Critères : un avenant dont l'avis préalable n'est pas obtenu est signalé AVANT la date de mise en œuvre prévue ; une
mise en œuvre atteinte sans avis est un dépassement ; un avis obtenu à temps est conforme ; le texte des articles sur
les avenants manque et Afif le dit ; Afif n'autorise ni ne bloque rien lui-même (« PROJET À VALIDER »).
"""
from datetime import date

import pytest
from fastapi.testclient import TestClient

from afif.api import creer_app
from afif.execution import moteur


@pytest.fixture
def client(fabriquer):
    afif, faux = fabriquer()
    afif.aujourd_hui = lambda: date(2026, 11, 28)
    with TestClient(creer_app(afif)) as c:
        yield c, faux


def test_alerte_avant_la_mise_en_oeuvre(client):
    c, faux = client
    rep = c.get("/afif/execution/FICTIF-TRV-01").json()
    m = rep["message"]
    assert ("mise en œuvre prévue le 05/12/2026 ; [ALERTE] avis préalable requis et non obtenu : ne pas mettre en "
            "œuvre avant l'avis.") in m
    assert "avis obtenu le 01/10/2026 ; mise en œuvre prévue le 15/10/2026 ; [conforme]" in m
    assert "l'avis requis est à confirmer par le juriste" in m
    assert "PROJET À VALIDER" in m
    av = rep["details"]["marches"][0]["avenants"]
    assert [(a["numero"], a["niveau"]) for a in av] == [(1, "alerte"), (2, "ok")]
    assert faux.requetes == []


def test_mise_en_oeuvre_atteinte_sans_avis_est_un_depassement():
    marche = next(m for m in moteur.charger()["marches"] if m["ref"] == "FICTIF-TRV-01")
    niveaux = [a.niveau for a in moteur.avenants(marche, date(2026, 12, 5))]
    assert niveaux == ["depassement", "ok"]


def test_la_liste_montre_l_alerte_d_avenant(client):
    c, _ = client
    m = c.get("/afif/execution").json()["message"]
    assert m.startswith("⚠ DONNÉES FICTIVES")
    assert "avenant : avis préalable requis et non obtenu" in m
    assert "- FICTIF-FRN-02 — Fourniture fictive de mobilier de bureau : aucune alerte." in m


def test_les_donnees_doivent_porter_fictif(tmp_path):
    f = tmp_path / "reel.yaml"
    f.write_text("marches: []\n", encoding="utf-8")
    with pytest.raises(ValueError):
        moteur.charger.__wrapped__(f)


@pytest.mark.parametrize("message, execution", [
    ("Que dit la loi sur les avenants d'un marché ?", False),       # question sur la règle : B34, pas la démo
    ("Quel article pour un avenant de marché ?", False),
    ("Où en est l'exécution des marchés ?", True),
    ("Quels avenants sans avis sur les marchés en cours ?", True),
    ("Suivi d'exécution du marché FICTIF-TRV-01", True),
])
def test_aiguillage_execution(message, execution):
    from afif.execution.lecture import lire_execution
    assert lire_execution(message).reconnue is execution
