"""A-CBF1 et A-BF04 (B31) : contrôle du plan 2026 ligne par ligne, par règles fixes, sans LLM.

Fini quand (docs/plan.md, B31) : les 31 lignes sont contrôlées ; les 10 lignes « simplifiée » sont dans les
fourchettes ; HT/TTC est montré (décision Q47 : jamais de conclusion sur un montant HT, l'outil n'est jamais
appelé avec tax=HT) ; chaque correction est un « PROJET À VALIDER » avec l'article ; la source et sa date sont
données. Plan enregistré le 28/11/2026 (tests/fixtures/plan_2026/lignes.json).
"""
import json
import re
import time
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from afif.api import creer_app
from afif.communication.contrat import RequeteAfif
from afif.plan import chemin
from afif.plan.controle import (LECTURE_HT_A_CONFIRMER, LECTURE_HT_STABLE, anomalies_dates, controler_ligne,
                                proposer_categorie)
from afif.plan.lecture import LignePlan, lire_plan_fichier
from afif.plan.rapprochement import rapprocher
from commun.contrats import EnveloppeOutil
from commun.plateforme import PlateformeIndisponible

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"
PLAN = FIXTURES / "plan_2026" / "lignes.json"


def _enveloppe(nom: str) -> EnveloppeOutil:
    cas = json.loads((FIXTURES / "plateforme" / f"{nom}.json").read_text(encoding="utf-8"))
    return EnveloppeOutil.model_validate(cas["reponse"])


def _chiffres(texte: str) -> str:
    return re.sub(r"(?<=\d)[\s  ](?=\d{3}\b)", "", texte)


@pytest.fixture
def afif_plan(fabriquer):
    def _fabriquer():
        afif, faux = fabriquer()
        afif.lire_plan = lambda: lire_plan_fichier(PLAN)
        return afif, faux
    return _fabriquer


# ---------------------------------------------------------------- les 31 lignes, par la route typée

def test_route_typee_controle_les_31_lignes_sans_llm(afif_plan, plateforme_enregistree):
    afif, faux = afif_plan()
    with TestClient(creer_app(afif)) as client:
        r = client.get("/afif/plan-2026/controle")
    assert r.status_code == 200
    rep = r.json()
    lignes, resume = rep["details"]["lignes"], rep["details"]["resume"]
    assert len(lignes) == 31 and resume["lignes"] == 31
    assert {ligne["ref"] for ligne in lignes} == {f"AO-{n}" for n in range(1, 27)} | {f"CS-{n}" for n in range(1, 6)}
    assert rep["type_demande"] == "controle_plan" and rep["source"] == "sans_ia"
    assert rep["projet_a_valider"] is True and rep["verification"]["ok"], rep["verification"]
    assert faux.requetes == []                                                 # aucun appel au LLM
    for ligne in lignes:                                                       # chaque ligne est contrôlée
        assert ligne["categorie_proposee"] and ligne["procedure_art50"] and ligne["verdict"] != "indisponible"
        assert ligne["categorie_a_confirmer"] is True                          # une personne confirme
        assert ligne["ref"] in rep["message"]


def test_les_10_lignes_simplifiees_sont_dans_les_fourchettes(afif_plan):
    afif, _ = afif_plan()
    lignes = afif.controler_plan().details["lignes"]
    simplifiees = [ligne for ligne in lignes if ligne["procedure_plan"] == "simplified"]
    assert len(simplifiees) == 10
    for ligne in simplifiees:
        plage = ligne["fourchette"]
        assert plage["min"] <= ligne["montant_tnd"] <= plage["max"], ligne["ref"]
        assert ligne["procedure_art50"] == "simplified" and ligne["verdict"] == "conforme"


def test_ht_ttc_montre_et_jamais_de_conclusion_sur_un_montant_ht(afif_plan, plateforme_enregistree):
    afif, _ = afif_plan()
    rep = afif.controler_plan()
    appels = [q for q in plateforme_enregistree.requetes if q.url.path == "/tools/procedure_for_amount"]
    assert appels and {q.url.params["tax"] for q in appels} == {"TTC"}         # Q47 : jamais tax=HT
    lignes = {ligne["ref"]: ligne for ligne in rep.details["lignes"]}
    # AO-3 : travaux, simplifiée en lecture TTC ; en HT le TTC est plus élevé → « TTC à confirmer »
    assert lignes["AO-3"]["depend_ht_ttc"] and lignes["AO-3"]["lecture_ht"] == LECTURE_HT_A_CONFIRMER
    # AO-1 : appel d'offres exigé même lu TTC ; en HT le montant monte : la conclusion ne change pas
    assert not lignes["AO-1"]["depend_ht_ttc"] and lignes["AO-1"]["lecture_ht"] == LECTURE_HT_STABLE
    assert rep.details["resume"]["dependent_ht_ttc"] == 15                     # 10 simplifiées + 5 consultations
    assert "montant HT : TTC à confirmer" in rep.message
    assert "question ouverte : Coûts du plan 2026 : HT ou TTC ?" in rep.notes      # note de l'outil transmise


def test_message_source_date_article_et_projet_a_valider(afif_plan):
    afif, _ = afif_plan()
    rep = afif.controler_plan()
    m = rep.message
    assert "Article 50" in m and "2018-416" in m and "[Réglementaire]" in m
    assert "« annual_plan » (données du 27/11/2026)" in m and "« legal_seed »" in m
    assert "PROJET À VALIDER" in m and "à vérifier sur l'original" in m
    assert chemin.NOTE_LECTURE in rep.notes                                    # lecture SQL dite à l'utilisateur
    assert {s.source_id for s in rep.sources} == {"annual_plan", "legal_seed", "tender_tracker"}
    assert all(s.date for s in rep.sources)
    assert "11500000 DT lu TTC" in _chiffres(m)                                # AO-1, montant rendu par l'outil
    # une citation par article (50, et 6 pour le fractionnement), pas une par ligne
    assert [c.article for c in rep.citations] == ["50", "6"]


def test_dates_prevues_dans_le_desordre_signalees_en_projet(afif_plan):
    afif, _ = afif_plan()
    rep = afif.controler_plan()
    lignes = {ligne["ref"]: ligne for ligne in rep.details["lignes"]}
    assert lignes["AO-24"]["anomalies_dates"] == ["« démarrage » est prévu(e) avant « notification »"]
    assert any(c.startswith("PROJET À VALIDER") for c in lignes["AO-24"]["corrections"])
    assert rep.details["resume"]["dates_incoherentes"] == 1
    assert all(not ligne["anomalies_dates"] for ref, ligne in lignes.items() if ref != "AO-24")


def test_le_controle_du_plan_repond_vite(afif_plan):
    afif, _ = afif_plan()
    afif.controler_plan()                                                      # imports, cache
    afif, _ = afif_plan()
    debut = time.perf_counter()
    afif.controler_plan()
    assert time.perf_counter() - debut < 2.0


# ---------------------------------------------------------------- rapprochement avec le suivi des appels d'offres

def test_rapprochement_seulement_sans_ambiguite(afif_plan):
    afif, faux = afif_plan()
    rep = afif.controler_plan()
    lignes = {ligne["ref"]: ligne for ligne in rep.details["lignes"]}
    attendus = {"AO-1": "01/2025", "AO-2": "05/2026", "AO-3": "07/2026", "AO-7": "08/2026", "AO-10": "02/2026",
                "AO-11": "03/2026", "AO-18": "16/2026", "AO-19": "17/2026", "AO-20": "19/2026",
                "AO-22": "18/2026"}
    for ref, ao in attendus.items():
        assert lignes[ref]["rapprochement"]["statut"] == "rapproche", ref
        assert lignes[ref]["rapprochement"]["refs_ao"] == [ao], ref
    # AO-14 : zone non reconnue ; AO-17 : autre objet dans la même zone ; consultations : pas suivies
    for ref in ("AO-14", "AO-17", "AO-25", "CS-1", "CS-3"):
        assert lignes[ref]["rapprochement"]["statut"] == "non_rapproche", ref
        assert lignes[ref]["rapprochement"]["motif"] and lignes[ref]["rapprochement"]["lignes_ao"] == []
    assert faux.requetes == [] and rep.verification.ok, rep.verification
    resume = rep.details["rapprochement"]
    assert resume["rapprochees"] + resume["non_rapprochees"] == 31
    assert "non rapproché" in rep.message and "à confirmer par une personne" in rep.message


def test_dates_reelles_qui_contredisent_le_plan(afif_plan):
    afif, _ = afif_plan()
    rep = afif.controler_plan()
    lignes = {ligne["ref"]: ligne for ligne in rep.details["lignes"]}
    ecarts = {e["etape"]: e for e in lignes["AO-1"]["rapprochement"]["ecarts"]}
    assert ecarts["announcement"]["sens"] == "apres" and str(ecarts["announcement"]["date_reelle"]) == "2026-04-17"
    assert any(c.startswith("PROJET À VALIDER") and "dates du tableau de suivi" in c
               for c in lignes["AO-1"]["corrections"])
    assert lignes["AO-18"]["rapprochement"]["ecarts"] == []            # annonce et ouverture dans le mois prévu
    assert "annonce prévue en 03/2026, publication TUNEPS le 17/04/2026 (après le mois prévu)" in rep.message
    assert "« tender_tracker »" in rep.message


def test_suivi_indisponible_le_controle_continue(afif_plan):
    afif, _ = afif_plan()
    outil = afif.plateforme.outil

    def sans_suivi(nom, **kw):
        if nom == "tender_deadlines":
            raise PlateformeIndisponible("coupée")
        return outil(nom, **kw)
    afif.plateforme.outil = sans_suivi
    rep = afif.controler_plan()
    assert len(rep.details["lignes"]) == 31 and rep.details["rapprochement"] is None
    assert "Rapprochement avec le suivi des appels d'offres impossible" in rep.message
    assert rep.verification.ok


def _ao(row_no, ref, sujet, zone="930613"):
    return {"row_no": row_no, "ref": ref, "subject": sujet, "code_zone": zone, "tuneps_date": "2026-06-10",
            "opening_at": None}


def _travaux(ident="ao-99"):
    return LignePlan(id=ident, sheet="ao", row_no=int(ident[3:]), subject="أشغال تهيئة المنطقة", code_zone="930613",
                     planned={"announcement": {"month": "2026-06-01"}})


def test_deux_candidats_ne_sont_jamais_devines():
    deux_ao = [_ao(1, "01/2026", "أشغال تهيئة المنطقة"), _ao(2, "02/2026", "أشغال تهيئة المنطقة قسط ثان")]
    r = rapprocher([_travaux()], deux_ao)["ao-99"]
    assert r.statut == "non_rapproche" and "plusieurs appels d'offres" in r.motif
    r = rapprocher([_travaux(), _travaux("ao-98")], deux_ao[:1])
    assert {x.statut for x in r.values()} == {"non_rapproche"} and "plusieurs lignes du plan" in r["ao-99"].motif


def test_les_lots_d_une_meme_reference_comptent_pour_un_appel_d_offres():
    lots = [_ao(1, "القسط 1 04/2026", "أشغال تهيئة المنطقة"), _ao(2, "القسط 2 04/2026", "أشغال تهيئة المنطقة")]
    r = rapprocher([_travaux()], lots)["ao-99"]
    assert r.statut == "rapproche" and r.lignes_ao == [1, 2] and r.ecarts == []


# ---------------------------------------------------------------- par le chat

@pytest.mark.parametrize("message", ["Contrôle le plan 2026 stp", "vérifie le plan annuel des achats",
                                     "راجع المخطط السنوي للشراءات"])
def test_le_chat_reconnait_la_demande_de_controle_du_plan(afif_plan, message):
    afif, faux = afif_plan()
    rep = afif.repondre(RequeteAfif(message=message))
    assert rep.type_demande == "controle_plan" and rep.source == "sans_ia"
    assert rep.verification.ok and rep.projet_a_valider and len(rep.details["lignes"]) == 31
    assert faux.requetes == []


def test_une_question_de_seuil_ne_part_pas_dans_le_controle_du_plan():
    assert not chemin.demande_plan("travaux de 450 000 DT TTC")
    assert not chemin.demande_plan("quel est le délai de l'article 104 ?")


def test_plan_illisible_message_poli_sans_chiffre(afif_plan):
    afif, _ = afif_plan()

    def panne():
        raise OSError("base injoignable")
    afif.lire_plan = panne
    rep = afif.controler_plan()
    assert rep.projet_a_valider is False and rep.verification.ok
    assert not re.search(r"\d", rep.message)


# ---------------------------------------------------------------- règles, sur des lignes construites

def _ligne(sujet: str, cout_kdt: float, sheet: str = "ao", procedure: str | None = "simplified", **kw) -> LignePlan:
    return LignePlan(id="ao-99", sheet=sheet, row_no=99, subject=sujet, cost_kdt=cout_kdt, procedure=procedure, **kw)


def test_simplifiee_au_dessus_de_la_fourchette_est_non_conforme_avec_correction_et_article():
    c = controler_ligne(_ligne("أشغال تهيئة", 500.001), _enveloppe("paf_borne_works_500001"))
    assert c.verdict == "non_conforme"
    assert c.corrections[0] == ("PROJET À VALIDER : prévoir « appel d'offres » au lieu de « appel d'offres en "
                                "procédure simplifiée » (article 50 [Réglementaire]).")
    assert not c.depend_ht_ttc                                                 # déjà au plus haut : HT ne change rien


def test_consultation_dans_la_fourchette_est_non_conforme():
    c = controler_ligne(_ligne("دراسة", 50, sheet="consultation", procedure=None),
                        _enveloppe("paf_borne_studies_other_50000"))
    assert c.verdict == "non_conforme" and "procédure simplifiée" in c.corrections[0]


def test_appel_d_offres_ordinaire_sous_le_plafond_est_plus_strict_mais_permis():
    c = controler_ligne(_ligne("أشغال", 200, procedure="ordinary"), _enveloppe("paf_borne_works_200000"))
    assert c.verdict == "plus_stricte" and c.corrections == []
    assert not c.depend_ht_ttc and c.lecture_ht == LECTURE_HT_STABLE


def test_intitule_inconnu_categorie_a_choisir_sans_appel_d_outil():
    c = controler_ligne(_ligne("شيء آخر", 100), None)
    assert c.verdict == "categorie_a_confirmer" and c.categorie_proposee is None


@pytest.mark.parametrize("sujet,categorie", [
    ("أشغال تهيئة المنطقة الصناعية", "works"), ("إنجاز مشروع نموذجي", "works"),
    ("دراسة تهيئة المنطقة الصناعية", "studies_other"),
    ("مهمة إدارة و تنسيق و مراقبة أشغال تهيئة", "studies_other"),          # mission de contrôle de travaux
    ("اقتناء معدات", "supplies_other"), ("اقتناء منظومة إعلامية", "it_studies_supplies")])
def test_categorie_proposee_d_apres_l_intitule(sujet, categorie):
    assert proposer_categorie(sujet)[0] == categorie


def test_ordre_des_etapes_prevues():
    ligne = _ligne("أشغال", 100, planned={"specs": {"month": "2026-03-01"}, "announcement": {"month": "2026-02-01"},
                                         "start": {"month": "2026-09-01"}})
    assert anomalies_dates(ligne) == ["« annonce » est prévu(e) avant « cahier des charges »"]
