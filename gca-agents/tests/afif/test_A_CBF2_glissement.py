"""A-CBF2 (« Comparer dates prévues et dates réelles », [05] 3.1), plan B36 : l'indicateur « glissement » du tableau
de bord de la Direction Générale.

Données : `tender_deadlines` enregistré le 28/11/2026 (tests/fixtures/plateforme/tender_deadlines_tous.json) :
39 appels d'offres, dont 30 avec un écart calculé par la plateforme (`plan_slip_days`, date réelle − date prévue ;
migration afi-data-platform/db/migrations/005_procurement.sql) et 9 sans écart (date réelle absente).

Règles prouvées :
- l'écart est celui que la plateforme donne, ligne par ligne, sans recalcul ni LLM ;
- un écart positif = en retard ; un écart nul ou négatif = à temps ;
- un appel d'offres sans date réelle est compté « date réelle absente », jamais « à temps ».
"""
import statistics
from datetime import date
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from afif.api import creer_app
from afif.plan.lecture import lire_plan_fichier
from afif.tableau.indicateurs import CALCULS, fiches

AUJOURD_HUI = date(2026, 11, 28)
PLAN = Path(__file__).resolve().parents[1] / "fixtures" / "plan_2026" / "lignes.json"
CAS = "tender_deadlines_tous"


@pytest.fixture
def client(fabriquer, plateforme_enregistree):
    afif, faux = fabriquer()
    afif.aujourd_hui = lambda: AUJOURD_HUI
    afif.lire_plan = lambda: lire_plan_fichier(PLAN)
    with TestClient(creer_app(afif)) as c:
        yield c, faux, plateforme_enregistree


def _lignes_enregistrees(plateforme_enregistree) -> list[dict]:
    return plateforme_enregistree.fixtures[CAS]["reponse"]["data"]


def _glissement(c) -> dict:
    reponse = c.get("/afif/tableau-de-bord/donnees")
    assert reponse.status_code == 200
    return next(i for i in reponse.json()["indicateurs"] if i["id"] == "glissement_ecarts")


# ---------------------------------------------------------------- l'écart par appel d'offres

def test_ecart_exact_par_appel_d_offres(client):
    c, faux, plateforme = client
    ind = _glissement(c)
    assert faux.requetes == []                                  # aucun LLM : l'écart vient de l'outil
    assert len(ind["elements"]) == 39                           # chaque appel d'offres suivi a sa ligne
    attendu = {x["row_no"]: x["plan_slip_days"] for x in _lignes_enregistrees(plateforme)}
    for e in ind["elements"]:
        assert e["ecart_jours"] == attendu[e["row_no"]], e


def test_sens_de_l_ecart(client):
    c, _, _ = client
    par_ligne = {e["row_no"]: e for e in _glissement(c)["elements"]}
    assert par_ligne[8]["ecart_jours"] == 45                    # 01/2025 : 45 jours de retard
    assert par_ligne[8]["statut_date"]["fr"] == "en retard"
    assert par_ligne[9]["ecart_jours"] == -49                   # 02/2026 : en avance de 49 jours
    assert par_ligne[9]["statut_date"]["fr"] == "à temps"


# ---------------------------------------------------------------- les totaux recomptés dans la fixture

def test_nombre_en_retard_et_mediane(client):
    c, _, plateforme = client
    ind = _glissement(c)
    ecarts = [x["plan_slip_days"] for x in _lignes_enregistrees(plateforme) if x["plan_slip_days"] is not None]
    assert ind["denominateur"] == len(ecarts) == 30              # appels d'offres avec les deux dates
    assert ind["numerateur"] == sum(1 for x in ecarts if x > 0) == 28   # en retard
    assert ind["valeur"] == round(statistics.median(ecarts), 1) == 45.0  # médiane du glissement, en jours
    assert ind["unite"] == "jours"


def test_ventilation_couvre_les_39_appels_d_offres(client):
    c, _, _ = client
    ventilation = {v["cle"]: v["valeur"] for v in _glissement(c)["ventilation"]}
    assert ventilation == {"en_retard": 28, "a_temps": 2, "date_reelle_absente": 9}
    assert sum(ventilation.values()) == 39


# ---------------------------------------------------------------- date réelle absente

def test_date_reelle_absente_n_est_pas_a_temps(client):
    c, _, plateforme = client
    lignes = _lignes_enregistrees(plateforme)
    # On retire l'écart de l'appel d'offres 9 (02/2026, à temps de 49 jours) : sa date réelle est absente.
    cible = next(x for x in lignes if x["row_no"] == 9)
    cible["plan_slip_days"] = None
    ind = _glissement(c)
    ventilation = {v["cle"]: v["valeur"] for v in ind["ventilation"]}
    assert ventilation == {"en_retard": 28, "a_temps": 1, "date_reelle_absente": 10}
    assert ind["denominateur"] == 29
    restants = [x["plan_slip_days"] for x in lignes if x["plan_slip_days"] is not None]
    assert ind["valeur"] == round(statistics.median(restants), 1)
    absente = next(e for e in ind["elements"] if e["row_no"] == 9)
    assert absente["ecart_jours"] is None
    assert absente["statut_date"]["fr"] == "date réelle absente"
    assert any("date réelle absente" in n["fr"] for n in ind["notes"])


def test_aucune_date_donne_indisponible_sans_chiffre_invente(client):
    c, _, plateforme = client
    for x in _lignes_enregistrees(plateforme):
        x["plan_slip_days"] = None
    ind = _glissement(c)
    assert ind["valeur"] is None and ind["denominateur"] in (None, 0)
    assert ventilation_absente(ind) == 39


def ventilation_absente(ind: dict) -> int:
    return {v["cle"]: v["valeur"] for v in ind["ventilation"]}.get("date_reelle_absente", 0)


# ---------------------------------------------------------------- la fiche est traçable

def test_fiche_donne_formule_et_source(client):
    fiche = next(f for f in fiches()["indicateurs"] if f["id"] == "glissement_ecarts")
    assert "glissement_ecarts" in CALCULS
    assert fiche["outil"] == "tender_deadlines" and fiche["nature"] == "fait" and fiche["unite"] == "jours"
    assert "plan_slip_days" in fiche["calcul"]["fr"] and "plan_slip_days" in fiche["calcul"]["ar"]
    assert "médiane" in fiche["calcul"]["fr"].lower()
    assert all(fiche[champ][langue].strip() for champ in ("libelle", "definition", "calcul")
               for langue in ("fr", "ar"))
    assert any("؀" <= ch <= "ۿ" for ch in fiche["libelle"]["ar"])


def test_source_datee_affichee(client):
    c, _, _ = client
    ind = _glissement(c)
    assert ind["sources"] and all(s["date"] for s in ind["sources"])
    assert {s["source_id"] for s in ind["sources"]} == {"legal_seed", "tender_tracker"}
    assert ind["date"] == "2026-11-28"


def test_page_du_tableau_de_bord_affiche_l_indicateur_en_fr_et_ar(client):
    c, _, _ = client
    page = c.get("/afif/tableau-de-bord")
    assert page.status_code == 200
    assert 'lang="fr"' in page.text and "ar:" in page.text and "rtl" in page.text
    ind = _glissement(c)
    assert ind["libelle"]["ar"] and ind["libelle"]["fr"]
