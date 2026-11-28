"""A-CBF1 : fractionnement possible, étapes déjà passées et corrections qui citent l'article, sans LLM.

Le fractionnement est un SIGNAL pour une personne, jamais une conclusion (A-BF18) ; le total est jugé par
`procedure_for_amount` (aucun seuil écrit dans le code). Réponses enregistrées de la plateforme.
"""
import json
from datetime import date
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from afif.api import creer_app
from afif.plan.controle import controler_ligne, etapes_passees
from afif.plan.fractionnement import famille_objet, groupes_candidats, signal
from afif.plan.lecture import LignePlan, lire_plan_fichier
from commun.contrats import EnveloppeOutil

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"
FIBRE = "أشغال تركيز شبكة الهندسة المدنية للألياف البصرية بالمنطقة الصناعية"


def _enveloppe(nom: str) -> EnveloppeOutil:
    cas = json.loads((FIXTURES / "plateforme" / f"{nom}.json").read_text(encoding="utf-8"))
    return EnveloppeOutil.model_validate(cas["reponse"])


def _ligne(n: int, cout_kdt: float, sujet: str = FIBRE, procedure: str = "simplified", **kw) -> LignePlan:
    return LignePlan(id=f"ao-{n}", sheet="ao", row_no=n, subject=sujet, cost_kdt=cout_kdt, procedure=procedure, **kw)


def _controle(n: int, cout_kdt: float, fixture: str, **kw):
    return controler_ligne(_ligne(n, cout_kdt, **kw), _enveloppe(fixture))


@pytest.fixture
def afif_plan(fabriquer):
    afif, faux = fabriquer()
    afif.lire_plan = lambda: lire_plan_fichier(FIXTURES / "plan_2026" / "lignes.json")
    return afif, faux


# ---------------------------------------------------------------- fractionnement : règles

def test_meme_objet_dans_des_zones_differentes_meme_famille():
    assert famille_objet(FIBRE + " بقابس") == famille_objet("أشغال تركيز الهندسة المدنية للألياف البصرية بسجنان")
    assert famille_objet("مهمة إدارة و تنسيق و مراقبة أشغال تهيئة") != famille_objet("أشغال تهيئة المنطقة")
    assert famille_objet("شيء آخر") is None


@pytest.mark.parametrize("second_kdt,total_fixture,attendu", [
    (250.0, "paf_borne_works_500000", False),      # total à la borne haute : même procédure qu'une ligne seule
    (250.001, "paf_borne_works_500001", True),     # un dinar au-dessus : le total franchit le seuil
])
def test_borne_du_seuil(second_kdt, total_fixture, attendu):
    membres = [_controle(1, 250.0, "paf_plan_works_240000"), _controle(2, second_kdt, "paf_plan_works_240000")]
    ((_, _, groupe),) = groupes_candidats(membres)
    resultat = signal("fibre_optique", "works", groupe, _enveloppe(total_fixture))
    assert (resultat is not None) is attendu


def test_pas_de_groupe_pour_un_seul_objet_ou_des_lignes_deja_en_appel_d_offres():
    seule = _controle(1, 300.0, "paf_plan_works_300000")
    ordinaire = _controle(2, 240.0, "paf_plan_works_240000", procedure="ordinary")   # déjà la plus lourde
    autre = _controle(3, 240.0, "paf_plan_works_240000", sujet="أشغال تركيز شبكة التنوير العمومي")
    assert groupes_candidats([seule, ordinaire, autre]) == []


# ---------------------------------------------------------------- sur le plan enregistré

def test_le_plan_signale_sans_conclure_et_cite_l_article(afif_plan, plateforme_enregistree):
    afif, faux = afif_plan
    rep = afif.controler_plan()
    signaux = {s["famille"]: s for s in rep.details["fractionnements"]}
    assert set(signaux) == {"fibre_optique", "controle_travaux"}
    assert signaux["fibre_optique"]["refs"] == ["AO-3", "AO-9", "AO-26", "CS-4", "CS-5"]
    assert signaux["fibre_optique"]["total_tnd"] == 1120000
    assert signaux["fibre_optique"]["procedure_total"] == "call_for_tenders"
    assert rep.details["resume"]["signaux_fractionnement"] == 2
    for s in signaux.values():
        assert s["correction"].startswith("PROJET À VALIDER")
        assert "article 6 [Réglementaire]" in s["correction"] and "à vérifier sur l'original" in s["correction"]
    m = rep.message
    assert "SIGNAL À EXAMINER" in m and "pas une conclusion" in m and "à une personne de juger" in m
    assert "Article 6 du décret" in m
    assert [c.article for c in rep.citations] == ["50", "6"]
    assert rep.verification.ok, rep.verification
    assert faux.requetes == []
    assert {q.url.params["tax"] for q in plateforme_enregistree.requetes
            if q.url.path == "/tools/procedure_for_amount"} == {"TTC"}


# ---------------------------------------------------------------- dates et correction

def test_etapes_prevues_avant_la_date_de_reference():
    ligne = _ligne(1, 100, planned={"specs": {"month": "2026-03-01"}, "announcement": {"month": "2026-11-01"},
                                    "start": {"month": "2027-01-01"}})
    assert etapes_passees(ligne, date(2026, 11, 28)) == ["cahier des charges"]   # le mois en cours n'est pas passé
    assert etapes_passees(ligne, date(2026, 3, 31)) == []
    assert etapes_passees(ligne, None) == []


def test_route_avec_date_de_reference(afif_plan):
    afif, _ = afif_plan
    with TestClient(creer_app(afif)) as client:
        avant = client.get("/afif/plan-2026/controle", params={"as_of": "2026-01-01"}).json()
        apres = client.get("/afif/plan-2026/controle", params={"as_of": "2026-11-28"}).json()
    assert avant["details"]["resume"]["lignes_etapes_passees"] == 0
    assert apres["details"]["resume"]["lignes_etapes_passees"] > 0
    assert apres["verification"]["ok"], apres["verification"]
    assert "28/11/2026" in apres["message"]
    ligne = next(x for x in apres["details"]["lignes"] if x["ref"] == "AO-1")
    assert any(c.startswith("PROJET À VALIDER") and "[Recommandation]" in c for c in ligne["corrections"])


def test_la_correction_de_procedure_cite_l_article_avec_son_rang():
    c = _controle(99, 500.001, "paf_borne_works_500001")
    assert c.verdict == "non_conforme" and "(article 50 [Réglementaire])" in c.corrections[0]
