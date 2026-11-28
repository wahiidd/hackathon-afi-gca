"""D-LIV3 (tableau de mesures), D-BNF2 (temps de réponse), D-BNF17 (base du jeu de test) : outils/mesurer.py.

Le jeu de test (tests/jeu_test/afifa/*.yaml) suit le format de architecture.md §10.1. mesurer.py le rejoue contre
Afifa et écrit docs/mesures.md avec la date, la machine, les modèles et le commit ; il juge les seuils fixés
avant la mesure (décision Q32) : ≤ 10 % de rejets au premier essai, ≤ 3 % de replis sans IA après le nouvel
essai, ≤ 1 faux rejet sur 5 (à étiqueter à la main).
"""
import re
from pathlib import Path

import pytest

from commun.config import charger_config
from commun.llm.factice import outils, panne, texte
from outils.mesurer import Question, charger_jeu, evaluer, mesurer, rapport

CONFIG = charger_config(env={})
PRINCIPAL, SECOURS = CONFIG.moteurs.llm.principal.modele, CONFIG.moteurs.llm.secours.modele
LANGUES = {"fr", "en", "ar", "tn", "dz", "ly", "de", "tr"}


@pytest.fixture
def jeu():
    return charger_jeu()


# ---------------------------------------------------------------- le jeu de test

def test_le_jeu_de_test_a_au_moins_30_questions_dans_les_8_langues(jeu):
    assert len(jeu) >= 30
    assert {q.langue for q in jeu} == LANGUES
    assert len({q.id for q in jeu}) == len(jeu)


def test_chaque_question_cite_des_exigences_de_la_matrice(jeu, racine):
    matrice = (racine / "docs" / "exigences.md").read_text(encoding="utf-8")
    connues = set(re.findall(r"^\| \**([A-Z]-[A-Z0-9-]+?)\** \|", matrice, re.MULTILINE))
    for q in jeu:
        assert q.exigences and set(q.exigences) <= connues, (q.id, set(q.exigences) - connues)


def test_le_jeu_couvre_recherche_qualification_hors_domaine_et_questions(jeu):
    intentions = [q.attendu.intention for q in jeu]
    assert intentions.count("hors_domaine") >= 3
    assert "qualification_projet" in intentions and "recherche_terrain" in intentions
    assert sum(1 for q in jeu if q.attendu.question) >= 2


def test_un_champ_attendu_inconnu_est_refuse():
    with pytest.raises(ValueError):
        Question.model_validate({"id": "x", "exigences": ["D-BF4"], "langue": "fr", "question": "?",
                                 "attendu": {"zone": ["931011"]}})


# ---------------------------------------------------------------- l'évaluation d'une réponse

def _question(jeu, ident):
    return next(q for q in jeu if q.id == ident)


def test_une_bonne_reponse_passe_tous_les_controles(fabriquer, jeu):
    q = _question(jeu, "T-D-BF4-fr-recherche-02")
    # Bizerte n'est pas enregistré dans les fixtures : on rejoue avec Sfax et on adapte l'attendu
    q = q.model_copy(update={"question": "Je cherche un lot industriel à Sfax", "attendu": q.attendu.model_copy(
        update={"criteres": {"governorate": "Sfax"}, "zones": []})})
    afifa, _ = fabriquer({PRINCIPAL: [outils([("search_zones", {"governorate": "Sfax", "limit": 5})]),
                                      texte("Voici une zone : {Z1}.")]})
    resultat = evaluer(q, *afifa.repondre_et_tracer(q.requete()))
    assert resultat.reussi, resultat.echecs


def test_un_critere_invente_ou_un_outil_manquant_est_compte(fabriquer, jeu):
    q = _question(jeu, "T-D-BF5-fr-question-01")                   # « Je veux un terrain » : rien à inventer
    afifa, _ = fabriquer({PRINCIPAL: [outils([("search_zones", {"limit": 5})]), texte("Voici des zones.")]})
    reponse, tour = afifa.repondre_et_tracer(q.requete())
    tour.appels.append(("search_zones", {"governorate": "Sfax"}))   # comme si la garde l'avait laissé passer
    resultat = evaluer(q, reponse, tour)
    assert not resultat.reussi
    assert any("governorate" in e for e in resultat.echecs) and any("question" in e for e in resultat.echecs)


def test_le_contact_attendu_est_verifie(fabriquer, jeu):
    q = _question(jeu, "T-D-BF6-fr-hors-01")
    afifa, _ = fabriquer({PRINCIPAL: [outils([("orienter_vers_afi", {"motif": "météo"})]),
                                      texte("Je ne sais pas.")]})
    assert evaluer(q, *afifa.repondre_et_tracer(q.requete())).reussi


def test_un_rejet_au_premier_essai_est_compte(fabriquer, table_attendue, jeu):
    q = _question(jeu, "T-D-BF4-fr-recherche-01")
    t = table_attendue("search_zones_sfax_3000", "search_zones_sfax")
    z, f = "{" + t.balise_de("zone:931011") + "}", "{" + t.trouver("zone:931011", "price_m2").id + "}"
    afifa, _ = fabriquer({PRINCIPAL: [outils([("search_zones", {"governorate": "Sfax", "min_area_m2": 3000,
                                                                "limit": 5})]),
                                      outils([("search_zones", {"governorate": "Sfax", "limit": 5})]),
                                      texte(f"{z} : 45 DT/m²."), texte(f"{z} : {f} DT/m².")]})
    resultat = evaluer(q, *afifa.repondre_et_tracer(q.requete()))
    assert resultat.rejet_premier_essai and not resultat.repli_apres_rejet and resultat.chiffres_ok


# ---------------------------------------------------------------- la mesure et le rapport

def test_le_rapport_dit_date_modeles_commit_temps_et_seuils(fabriquer, jeu):
    questions = [q for q in jeu if q.id in ("T-D-BF6-fr-hors-01", "T-D-BF4-fr-salutation-01")]
    afifa, _ = fabriquer({PRINCIPAL: [outils([("orienter_vers_afi", {"motif": "hors domaine"})]),
                                      texte("Je ne sais pas."), texte("Bonjour ! Que cherchez-vous ?")]})
    resultats = mesurer(afifa, questions)
    texte_rapport = rapport(resultats, CONFIG)
    for attendu in ("Date", "Commit", PRINCIPAL, "p50", "p95", "Rejets au premier essai", "Repli sans IA",
                    "Faux rejets", "≤ 10 %", "≤ 3 %", "35 s"):
        assert attendu in texte_rapport, attendu
    assert "T-D-BF6-fr-hors-01" in texte_rapport


def test_sans_llm_la_mesure_compte_le_repli_sans_planter(fabriquer, jeu):
    afifa, _ = fabriquer({PRINCIPAL: [panne()], SECOURS: [panne()]})
    # depuis D-GR3 (grille du jury), la question hors domaine du jeu est refusée par le code, sans LLM : la panne
    # se mesure sur une salutation, qui passe toujours par le LLM
    resultats = mesurer(afifa, [q for q in jeu if q.id == "T-D-BF4-fr-salutation-01"])
    assert resultats[0].source in ("sans_ia", "base_connaissances")   # accueil sans LLM (D-GR5)
    assert "sans_ia" in rapport(resultats, CONFIG)


def test_le_rapport_s_ecrit_dans_un_fichier(fabriquer, jeu, tmp_path):
    from outils.mesurer import ecrire
    afifa, _ = fabriquer({PRINCIPAL: [texte("Bonjour ! Que cherchez-vous ?")]})
    chemin = ecrire(mesurer(afifa, [q for q in jeu if q.id == "T-D-BF4-fr-salutation-01"]), CONFIG,
                    tmp_path / "mesures.md")
    assert Path(chemin).read_text(encoding="utf-8").startswith("# Mesures")
