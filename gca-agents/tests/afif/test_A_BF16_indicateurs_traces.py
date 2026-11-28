"""A-BF16 (« tableau de bord Direction Générale avec indicateurs vérifiables » ; critère : « chaque indicateur est
défini et traçable ») et A-UI (arabe RTL et français), plan B36.

Données : la plateforme enregistrée le 28/11/2026 (39 appels d'offres suivis, plan 2026 de 31 lignes) et les marchés
FICTIFS de B39. Chaque valeur attendue ci-dessous se recompte à la main dans les fixtures.
"""
from datetime import date
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from afif.api import creer_app
from afif.plan.lecture import lire_plan_fichier
from afif.tableau.indicateurs import CALCULS, fiches

AUJOURD_HUI = date(2026, 11, 28)
PLAN = Path(__file__).resolve().parents[1] / "fixtures" / "plan_2026" / "lignes.json"


@pytest.fixture
def client(fabriquer):
    afif, faux = fabriquer()
    afif.aujourd_hui = lambda: AUJOURD_HUI
    afif.lire_plan = lambda: lire_plan_fichier(PLAN)
    with TestClient(creer_app(afif)) as c:
        yield c, faux, afif


@pytest.fixture
def tableau(client):
    c, faux, _ = client
    reponse = c.get("/afif/tableau-de-bord/donnees")
    assert reponse.status_code == 200
    assert faux.requetes == []                                   # aucun LLM : tout est calculé par le code
    return reponse.json()


def _ind(tableau, ident):
    return next(i for i in tableau["indicateurs"] if i["id"] == ident)


# ---------------------------------------------------------------- chaque indicateur est défini et traçable

def test_chaque_indicateur_a_sa_fiche_complete(tableau):
    assert [i["id"] for i in tableau["indicateurs"]] == [f["id"] for f in fiches()["indicateurs"]]
    assert set(CALCULS) == {f["id"] for f in fiches()["indicateurs"]}
    for ind in tableau["indicateurs"]:
        for champ in ("libelle", "definition", "calcul", "frequence"):
            assert ind[champ]["fr"].strip() and ind[champ]["ar"].strip(), (ind["id"], champ)
            assert any("؀" <= c <= "ۿ" for c in ind[champ]["ar"]), (ind["id"], champ)
        assert ind["disponible"] and ind["valeur"] is not None, ind["id"]
        assert ind["sources"] and all(s["date"] for s in ind["sources"]), ind["id"]
        assert ind["date"] == "2026-11-28"
        assert ind["nature"] in ("fait", "alerte", "recommandation")


def test_faits_alertes_et_recommandations_sont_separes(tableau):
    natures = {i["id"]: i["nature"] for i in tableau["indicateurs"]}
    assert natures["ao_suivis"] == "fait" and natures["alertes_ouvertes"] == "alerte"
    assert natures["plan_a_revoir"] == "recommandation" and natures["penalites_projets"] == "recommandation"
    for ind in tableau["indicateurs"]:
        assert ind["projet_a_valider"] == (ind["nature"] == "recommandation")
    assert tableau["projet_a_valider"] is True


# ---------------------------------------------------------------- valeurs (recomptées dans les fixtures)

def test_appels_d_offres_suivis_par_etat(tableau):
    ind = _ind(tableau, "ao_suivis")
    assert ind["valeur"] == 39
    assert {v["cle"]: v["valeur"] for v in ind["ventilation"]} == {
        "not_started": 4, "published": 9, "under_evaluation": 2, "awarded_awaiting_contract": 15, "unsuccessful": 9}
    assert {s["source_id"] for s in ind["sources"]} == {"legal_seed", "tender_tracker"}


@pytest.mark.parametrize("ident, num, den, valeur", [
    ("taux_lancement", 35, 39, 89.7),
    ("taux_attribution", 15, 35, 42.9),
    ("taux_infructueux", 9, 35, 25.7),
    ("plan_avancement_prevu", 29, 31, 93.5),
])
def test_taux(tableau, ident, num, den, valeur):
    ind = _ind(tableau, ident)
    assert (ind["numerateur"], ind["denominateur"], ind["valeur"]) == (num, den, valeur)
    assert ind["unite"] == "pourcentage"


def test_glissement_moyen(tableau, plateforme_enregistree):
    lignes = plateforme_enregistree.fixtures["tender_deadlines_tous"]["reponse"]["data"]
    avec = [x["plan_slip_days"] for x in lignes if x.get("plan_slip_days") is not None]
    ind = _ind(tableau, "glissement_moyen")
    assert ind["denominateur"] == len(avec) == 30
    assert ind["valeur"] == round(sum(avec) / len(avec), 1) == 53.8
    assert ind["elements"][0]["plan_slip_days"] == max(avec)


def test_plan_2026(tableau):
    lignes = _ind(tableau, "plan_lignes")
    assert lignes["valeur"] == 31
    assert {v["cle"]: v["valeur"] for v in lignes["ventilation"]} == {"ao": 26, "consultation": 5}
    assert lignes["sources"][0]["source_id"] == "annual_plan"
    montant = _ind(tableau, "plan_montant_categorie")
    assert montant["valeur"] == 61576.0 and montant["unite"] == "milliers_dt"
    assert sum(v["valeur"] for v in montant["ventilation"]) == 61576.0
    assert any("HT ou TTC" in n["fr"] for n in montant["notes"])


def test_alertes_ouvertes_calculees_a_la_lecture(tableau):
    ind = _ind(tableau, "alertes_ouvertes")
    assert ind["valeur"] == 24 == len(ind["elements"])
    assert {v["cle"]: v["valeur"] for v in ind["ventilation"]} == {
        "validite_depassee": 12, "j120_moins_45": 6, "evaluation_depassee": 4, "autorisation_dg": 2}
    for a in ind["elements"]:                                    # origine, règle et échéance de chaque alerte
        assert a["origine"] and a["projet_a_valider"] is True
    ao30 = [a for a in ind["elements"] if a["ref"] == "12/2026"]
    assert {a["type"] for a in ao30} >= {"j120_moins_45", "evaluation_depassee"}


def test_echeances_a_venir(tableau):
    ind = _ind(tableau, "echeances_a_venir")
    assert ind["valeur"] == 6 == len(ind["elements"])
    for e in ind["elements"]:
        assert "2026-11-28" <= e["date"] <= "2027-01-12"
    assert [e["date"] for e in ind["elements"]] == sorted(e["date"] for e in ind["elements"])


def test_recommandations_du_plan(tableau):
    ind = _ind(tableau, "plan_a_revoir")
    assert ind["valeur"] == 1
    assert all(c.startswith("PROJET À VALIDER") for e in ind["elements"] for c in e["corrections"])
    assert any("PROJET À VALIDER" in n["fr"] for n in ind["notes"])


# ---------------------------------------------------------------- données fictives (B39)

def test_penalites_fictives_par_l_outil(tableau):
    ind = _ind(tableau, "penalites_projets")
    assert ind["fictif"] is True and ind["notes"][0]["fr"].startswith("DONNÉES FICTIVES")
    par_ref = {e["ref"]: e for e in ind["elements"]}
    assert par_ref["FICTIF-TRV-01"]["penalite_tnd"] == 50000.0 and not par_ref["FICTIF-TRV-01"]["plafonnee"]
    assert par_ref["FICTIF-FRN-02"]["penalite_tnd"] == 4300.0 and par_ref["FICTIF-FRN-02"]["plafonnee"]
    assert ind["valeur"] == 54300.0
    assert {s["source_id"] for s in ind["sources"]} == {"donnees_fictives_gca", "legal_seed"}


def test_execution_fictive(tableau):
    ind = _ind(tableau, "execution_alertes")
    assert ind["fictif"] is True and ind["valeur"] == 3
    assert all(e["fictif"] and e["ref"].startswith("FICTIF-") for e in ind["elements"])


def test_seuls_les_indicateurs_fictifs_sont_marques(tableau):
    fictifs = {i["id"] for i in tableau["indicateurs"] if i["fictif"]}
    assert fictifs == {"execution_alertes", "penalites_projets"}
    for ind in tableau["indicateurs"]:
        marque = any("FICTIVES" in n["fr"] for n in ind["notes"])
        assert marque == ind["fictif"], ind["id"]


# ---------------------------------------------------------------- pannes : jamais de chiffre inventé

def test_plan_illisible(client):
    c, _, afif = client

    def panne():
        raise RuntimeError("base injoignable")
    afif.lire_plan = panne
    tableau = c.get("/afif/tableau-de-bord/donnees").json()
    for ident in ("plan_lignes", "plan_avancement_prevu", "plan_montant_categorie", "plan_a_revoir"):
        ind = _ind(tableau, ident)
        assert ind["disponible"] is False and ind["valeur"] is None
        assert any("indisponible" in n["fr"] for n in ind["notes"])
    assert _ind(tableau, "ao_suivis")["valeur"] == 39                  # le reste s'affiche


def test_date_de_consultation(client):
    c, _, _ = client
    tableau = c.get("/afif/tableau-de-bord/donnees", params={"a_la_date": "2026-06-01"}).json()
    assert tableau["a_la_date"] == "2026-06-01"
    assert _ind(tableau, "plan_avancement_prevu")["numerateur"] == 10      # annonces prévues jusqu'à juin


# ---------------------------------------------------------------- page (A-UI)

def test_page_francais_et_arabe_rtl(client):
    c, _, _ = client
    r = c.get("/afif/tableau-de-bord")
    assert r.status_code == 200 and r.headers["content-type"].startswith("text/html")
    page = r.text
    assert "cdnjs" not in page                                                 # rien d'externe (démo hors ligne)
    assert "/afif/tableau-de-bord/donnees" in page
    assert 'dir = langue === "ar" ? "rtl" : "ltr"' in page
    assert "لوحة قيادة الإدارة العامة" in page and "Tableau de bord de la Direction Générale" in page
    assert "/afif/tableau-de-bord" in c.get("/sante").json()["routes"]
