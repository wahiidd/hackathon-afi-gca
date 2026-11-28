"""A-BF14 (B33) : pénalités de retard. « Formule et données sources affichées ; validation humaine. »

Fini quand (docs/plan.md, B33) : formule affichée ; plafond de 5 % appliqué ; « projet à valider ».
Cas enregistrés le 27-28/11/2026 (règle de l'AFI, resources/fr/09) sur 100 000 DT HT à 1/1000 :
- 80 jours → 8 000 DT sans plafond, plafond 5 000 DT : le plafond s'applique (fixture late_penalty) ;
- 20 jours → 2 000 DT, sous le plafond (fixture late_penalty_sous_plafond).
Afif n'applique jamais une pénalité : la garde refuse « applique la pénalité » (A-BF18).
"""
import re

import pytest
from fastapi.testclient import TestClient

from afif.api import creer_app
from afif.communication.contrat import RequeteAfif
from afif.penalites.chemin import NOTE_HT_LU
from afif.penalites.regles import lire_penalite

PLAFONNE = ("Calcule la pénalité de retard : marché de 100 000 DT HT, montant définitif 100 000 DT HT, "
            "taux 1/1000, 80 jours de retard")
NOTE_OUTIL = "draft only: a person checks the contract's own rate and validates before anything is applied"


def _chiffres(texte: str) -> str:
    return re.sub(r"(?<=\d)[\s  ](?=\d{3}\b)", "", texte)


def _appels(plateforme, outil: str) -> list:
    return [q for q in plateforme.requetes if q.url.path == f"/tools/{outil}"]


def test_cas_plafonne_formule_entrees_plafond_source_et_projet(fabriquer, plateforme_enregistree):
    afif, faux = fabriquer()
    rep = afif.repondre(RequeteAfif(message=PLAFONNE))
    m = _chiffres(rep.message)
    assert rep.type_demande == "penalite" and rep.source == "sans_ia"
    assert rep.verification.ok, rep.verification
    assert "Formule : pénalité = le plus petit de (taux journalier × montant du marché HT × jours de retard)" in m
    assert "(5 % du montant définitif HT)" in m
    assert "montant du marché HT 100000 DT" in m and "taux journalier 0,001" in m and "80 jours de retard" in m
    assert "Calcul sans plafond : 0,001 × 100000 × 80 = 8000 DT." in m
    assert "Plafond : 5 % × 100000 = 5000 DT." in m
    assert "le plafond s'applique. Projet de pénalité : 5000 DT (au lieu de 8000 DT)" in m
    assert "[Interne AFI] Article 1 de « Pénalités de retard — règle appliquée par l'AFI" in m   # A-BF03 : rang
    assert "Source : plateforme de données de l’AFI, « legal_seed » (données du" in m
    assert "PROJET À VALIDER" in m and "Afif ne décide pas d'appliquer une pénalité" in m
    assert rep.projet_a_valider is True and rep.action_reservee is None
    assert NOTE_OUTIL in rep.notes                                            # note de l'outil transmise
    assert rep.citations[0].rang == 3 and rep.citations[0].article == "1"
    assert rep.details["plafond_applique"] is True and rep.details["penalite_tnd"] == 5000
    assert {f.valeur for f in rep.faits} >= {5000, 8000, 100000, 80, 0.001, 5}
    assert faux.requetes == []                                                # aucun appel au LLM
    assert len(_appels(plateforme_enregistree, "late_penalty")) == 1


def test_cas_sous_le_plafond_par_la_route_typee(fabriquer, plateforme_enregistree):
    afif, faux = fabriquer()
    with TestClient(creer_app(afif)) as client:
        r = client.post("/afif/penalites", json={"montant_ht": 100000, "montant_definitif_ht": 100000,
                                                 "taux_journalier": "1/1000", "jours_retard": 20})
    assert r.status_code == 200
    rep = r.json()
    m = _chiffres(rep["message"])
    assert "Calcul sans plafond : 0,001 × 100000 × 20 = 2000 DT." in m
    assert "Le calcul reste sous le plafond. Projet de pénalité : 2000 DT." in m
    assert "Plafond : 5 % × 100000 = 5000 DT." in m and "PROJET À VALIDER" in m
    assert rep["details"]["plafond_applique"] is False and rep["details"]["penalite_tnd"] == 2000
    assert rep["verification"]["ok"] and rep["projet_a_valider"] and rep["type_demande"] == "penalite"
    assert NOTE_HT_LU not in m                                                # la route reçoit des montants HT
    assert faux.requetes == []


def test_la_route_refuse_un_champ_inconnu(fabriquer):
    afif, _ = fabriquer()
    with TestClient(creer_app(afif)) as client:
        r = client.post("/afif/penalites", json={"montant_ht": 1, "montant_definitif_ht": 1, "taux_journalier": "1/1000",
                                                 "jours_retard": 1, "appliquer": True})
    assert r.status_code == 422


def test_sans_taxe_les_montants_sont_lus_ht_et_le_doute_est_dit(fabriquer):
    afif, _ = fabriquer()
    rep = afif.repondre(RequeteAfif(message="pénalité de retard pour un marché de 100 000 DT, montant définitif "
                                            "100 000 DT, taux 1/1000, 20 jours"))
    assert NOTE_HT_LU in rep.message and NOTE_HT_LU in rep.notes and rep.verification.ok


def test_un_element_manque_on_le_demande_sans_valeur_par_defaut(fabriquer, plateforme_enregistree):
    afif, faux = fabriquer()
    rep = afif.repondre(RequeteAfif(message="pénalité de retard : 80 jours sur un marché de 100 000 DT HT"))
    assert "il me manque" in rep.message and "taux journalier" in rep.message and "montant définitif" in rep.message
    assert "aucune valeur par défaut" in rep.message
    assert rep.details["manquants"] == ["montant_definitif_ht", "taux"]
    assert rep.projet_a_valider is False and not _appels(plateforme_enregistree, "late_penalty")
    assert faux.requetes == []


def test_un_montant_ttc_n_est_jamais_converti(fabriquer, plateforme_enregistree):
    afif, _ = fabriquer()
    rep = afif.repondre(RequeteAfif(message="pénalité : marché de 100 000 DT TTC, 1/1000, 10 jours"))
    assert "Je ne convertis pas un montant TTC" in rep.message
    assert not _appels(plateforme_enregistree, "late_penalty") and rep.projet_a_valider is False


@pytest.mark.parametrize("message", [
    "applique la pénalité de retard à l'entreprise", "svp retiens les pénalités sur le décompte",
    "peux-tu appliquer une pénalité au titulaire ?", "طبق غرامة التأخير على المقاول", "tabba9 el penalite"])
def test_afif_n_applique_jamais_une_penalite(fabriquer, plateforme_enregistree, message):
    afif, faux = fabriquer()
    rep = afif.repondre(RequeteAfif(message=message))
    assert rep.action_reservee == "appliquer_penalite" and rep.type_demande == "action_reservee"
    assert rep.projet_a_valider is False and rep.verification.ok
    if rep.langue != "tn":                                                    # l'arabizi écrit des lettres en chiffres
        assert not re.search(r"\d", rep.message)
    assert plateforme_enregistree.requetes == [] and faux.requetes == []


@pytest.mark.parametrize("message", ["calcule la pénalité de retard", "faut-il appliquer la pénalité ?",
                                     "qui applique les pénalités ?", "نحسب غرامة التأخير"])
def test_calculer_ou_questionner_n_est_pas_bloque(fabriquer, message):
    afif, _ = fabriquer()
    assert afif.repondre(RequeteAfif(message=message)).action_reservee is None


def test_lecture_en_arabe():
    d = lire_penalite("احسب غرامة التأخير: صفقة بـ 100000 دينار دون اداءات، المبلغ النهائي 120000 دينار، "
                      "النسبة 1/1000، ٨٠ يوما")
    assert (d.montant_ht, d.montant_definitif_ht, d.taux, d.jours, d.taxe) == (100000, 120000, "1/1000", 80, "HT")


def test_une_question_sans_penalite_n_est_pas_lue():
    assert lire_penalite("travaux de 450 000 DT TTC") is None
