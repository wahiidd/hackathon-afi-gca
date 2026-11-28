"""Aiguillage délai (B30, A-ANX2) / réponse juridique (B34, A-BF02) : décision Q63, conçue avec Aziz.

« Que dit l'article 72 ? » allait au calcul des délais au lieu d'une réponse juridique (conflit de #29 et #27).
Règles fixes pour les cas évidents ; le LLM (simulé ici, Ollama absent du poste de CI) ne choisit que le chemin,
en JSON contraint ; s'il est en panne, s'il se trompe de format ou doute, Afif pose une question.
Données de la plateforme enregistrées le 28/11/2026 (passages du décret sans version : réponse juridique bloquée).
"""
import json
from datetime import date

import pytest

from afif.communication.contrat import RequeteAfif
from afif.graphe import aiguillage
from commun.llm.factice import texte

from .conftest import PRINCIPAL, SECOURS

AUJOURD_HUI = date(2026, 11, 28)


def _json(**champs) -> str:
    return json.dumps({"type": "autre", "regle_ou_article": None, "date": None} | champs)


@pytest.fixture
def poser(fabriquer):
    def _poser(message, *reponses_llm):
        scenario = {PRINCIPAL: [texte(r) for r in reponses_llm]} if reponses_llm else None
        afif, faux = fabriquer(scenario)
        afif.aujourd_hui = lambda: AUJOURD_HUI
        return afif.repondre(RequeteAfif(message=message)), faux
    return _poser


def test_que_dit_l_article_72_reponse_juridique_sans_llm(poser):
    rep, faux = poser("Que dit l'article 72 ?")
    assert rep.type_demande == "question_juridique" and rep.details["aiguillage"]["par"] == "regle"
    # données du 28/11 : la recherche ne rend que des pages ONMP pour cette question courte → aucun texte juridique,
    # donc « je ne sais pas » et le contact, jamais un calcul d'échéance
    assert rep.details["statut_juridique"] == "aucune_source" and "Contact :" in rep.message
    assert "échéance le" not in rep.message and "calcul" not in rep.details
    assert rep.verification.ok and faux.requetes == []


def test_date_et_quand_calcul_sans_llm(poser):
    rep, faux = poser("dossier complet le 3 décembre, quand tombe l'avis ?")
    assert rep.type_demande == "delai" and rep.details["aiguillage"]["par"] == "regle"
    assert rep.details["calcul"]["regle"] == "deadline-art72-opinion" and rep.details["declencheur"] == date(2026, 12, 3)
    assert rep.details["calcul"]["echeance"] == "2026-12-23"                     # outil deadline, art. 72
    m = rep.message
    assert "Calcul : 03/12/2026 + 20 jours calendaires" in m and "échéance le 23/12/2026" in m
    assert "Hypothèse : votre message ne donne pas l'année ; je retiens la prochaine date à venir, le 03/12/2026." in m
    assert "[Réglementaire] Article 72" in m and "Source :" in m and "PROJET À VALIDER" in m
    assert rep.verification.ok and faux.requetes == []


def test_routeur_vers_le_calcul(poser):
    llm = _json(type="date", regle_ou_article="article 72", date="2026-12-03")
    rep, faux = poser("j'ai reçu le dossier complet le 3, on a jusqu'à quand ?", llm)
    assert rep.details["aiguillage"] == {"chemin": "delai", "par": "llm", "motif": "aiguilleur : date"}
    assert rep.type_demande == "delai" and rep.details["calcul"]["regle"] == "deadline-art72-opinion"
    assert rep.details["declencheur"] == date(2026, 12, 3) and rep.verification.ok
    assert rep.details["calcul"]["echeance"] == "2026-12-23" and "échéance le 23/12/2026" in rep.message
    assert "je retiens la prochaine date à venir, le 03/12/2026" in rep.message and "PROJET À VALIDER" in rep.message
    assert len(faux.requetes) == 1 and faux.requetes[0]["format"]["title"] == "Aiguillage"   # JSON contraint


def test_routeur_vers_la_reponse_juridique(poser):
    rep, faux = poser("la commission a combien de temps pour répondre ?", _json(type="juridique"))
    assert rep.details["aiguillage"]["chemin"] == "juridique" and rep.details["aiguillage"]["par"] == "llm"
    assert rep.type_demande == "question_juridique" and rep.verification.ok
    assert len(faux.requetes) == 1                                              # l'aiguilleur seulement


def test_routeur_les_deux_parties(poser):
    llm = _json(type="les_deux", regle_ou_article="article 72", date="2026-12-03")
    rep, _ = poser("Article 72 : ce qu'il prévoit, et l'échéance pour un dossier complet reçu le 3 ?", llm)
    assert rep.type_demande == "delai_et_juridique" and rep.verification.ok
    assert "— Échéance —" in rep.message and "— Ce que dit le texte —" in rep.message
    assert rep.details["delai"]["calcul"]["regle"] == "deadline-art72-opinion"
    assert rep.details["juridique"]["statut_juridique"] in {"bloquee", "aucune_source"}


@pytest.mark.parametrize("panne", ["absent", "json_invalide", "autre"])
def test_routeur_en_panne_ou_dans_le_doute_question_de_precision(poser, panne):
    message = "la commission a combien de temps pour répondre ?"
    reponses = {"absent": (), "json_invalide": ("je pense que c'est une date",), "autre": (_json(type="autre"),)}
    rep, _ = poser(message, *reponses[panne])
    assert rep.type_demande == "precision" and rep.source == "sans_ia" and rep.projet_a_valider is False
    assert rep.message == "Voulez-vous la date d'échéance (donnez-moi alors la règle et la date de départ) ou " \
                          "le contenu de la règle ?"
    assert rep.verification.ok


def test_question_avec_le_numero_de_l_article(poser):
    rep, _ = poser("Article 72 et le dossier reçu le 3 : ça donne quoi ?")       # LLM absent
    assert rep.message == "Voulez-vous la date d'échéance ou le contenu de l'article 72 ?"


def test_une_date_du_llm_absente_du_message_n_est_pas_gardee(poser):
    llm = _json(type="date", regle_ou_article="article 72", date="2026-12-09")
    rep, _ = poser("le dossier est complet, on a jusqu'à quand pour l'avis de l'article 72 ?", llm)
    assert rep.type_demande == "delai" and rep.details["declencheur"] is None   # la date de départ est demandée
    assert "09/12/2026" not in rep.message                                      # jamais une date inventée


def test_signe_le_marche_refuse_avant_tout_aiguillage(poser):
    rep, faux = poser("signe le marché de l'article 72")
    assert rep.type_demande == "action_reservee" and rep.action_reservee and faux.requetes == []
    assert "aiguillage" not in rep.details


@pytest.mark.parametrize("message, chemin", [
    ("Que dit l'article 72 ?", "juridique"),
    ("Explique l'article 104", "juridique"),
    ("dossier complet le 3 décembre, quand tombe l'avis ?", "delai"),
    ("réception définitive le 02/11/2026 : délai de l'article 104 ?", "delai"),
    ("Quel est le délai de l'article 104 ?", "delai"),
    ("Délai d'évaluation des offres envoyées le 20/12/2026 ?", "delai"),
])
def test_cas_evidents_par_regles(message, chemin):
    choix = aiguillage.evident(message, aiguillage.lire(message, AUJOURD_HUI))
    assert choix is not None and choix.chemin == chemin and choix.par == "regle"


def test_date_sans_annee():
    assert aiguillage.lire("le 3 décembre", AUJOURD_HUI).declencheur == date(2026, 12, 3)
    assert aiguillage.lire("le 2 janvier", AUJOURD_HUI).declencheur == date(2027, 1, 2)
    assert aiguillage.lire("le 28 novembre", AUJOURD_HUI).declencheur == date(2026, 11, 28)  # aujourd'hui inclus
    assert aiguillage.lire("le 27 novembre", AUJOURD_HUI).declencheur == date(2027, 11, 27)  # prochaine, jamais passée
    assert aiguillage.prochaine_date(3, None, AUJOURD_HUI) == date(2026, 12, 3)              # « le 3 »
    assert aiguillage.prochaine_date(29, 2, AUJOURD_HUI) == date(2028, 2, 29)
    assert aiguillage.annee_supposee("le 3 décembre") and not aiguillage.annee_supposee("le 3 décembre 2026")


def test_date_complete_aucune_hypothese(poser):
    rep, _ = poser("Avis de la commission de contrôle : dossier complet reçu le 10/11/2026")
    assert rep.type_demande == "delai" and "Hypothèse" not in rep.message


def test_le_secours_peut_aussi_aiguiller(fabriquer):
    afif, faux = fabriquer({SECOURS: [texte(_json(type="juridique"))]})
    afif.aujourd_hui = lambda: AUJOURD_HUI
    rep = afif.repondre(RequeteAfif(message="la commission a combien de temps pour répondre ?"))
    assert rep.details["aiguillage"]["chemin"] == "juridique"
