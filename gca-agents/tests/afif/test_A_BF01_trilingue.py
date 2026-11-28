"""A-BF01 (« répondre en arabe, français et tunisien dans la langue de l'utilisateur » ; critère : « jeu de tests
trilingue »), plan B38, décision Q81.

Jeu de test trilingue : chaque chemin écrit par le code (seuil, pénalité, délai, suivi des AO et alertes, contrôle du
plan, commissions, question de précision, refus de la garde) est posé en français, en arabe et en tunisien. On vérifie :
- la langue détectée (code et écriture) ;
- en arabe : plus aucune phrase française écrite par le code, et EXACTEMENT les mêmes chiffres que la réponse
  française (la traduction ne touche à aucun nombre ; le vérificateur repasse après elle) ;
- en tunisien arabizi : la phrase d'accueil tunisienne, puis le gabarit français (décision B05, confirmée en Q81) ;
- en tunisien en lettres arabes : la phrase d'accueil tunisienne, puis le gabarit arabe ;
- aucun appel au LLM, « PROJET À VALIDER » gardé.
"""
import re
from datetime import date
from pathlib import Path

import pytest

from afif.communication.contrat import RequeteAfif
from afif.langue import Langue, detecter, francais_restant, gabarits, rendre
from afif.plan.lecture import lire_plan_fichier

PLAN = Path(__file__).resolve().parents[1] / "fixtures" / "plan_2026" / "lignes.json"
ACCUEIL = gabarits()["accueil"]
CHIFFRES = re.compile(r"\d+")

# Une question par chemin écrit par le code (mêmes questions et fixtures que les tests de chaque étape)
CHEMINS = {
    "seuil_art50": "travaux de 450 000 DT TTC",
    "penalite": ("Calcule la pénalité de retard : marché de 100 000 DT HT, montant définitif 100 000 DT HT, "
                 "taux 1/1000, 80 jours de retard"),
    "penalite_manquants": "pénalité de retard : 80 jours sur un marché de 100 000 DT HT",
    "delai_regles": "Quel est le délai de l'article 104 ?",
    "delai_calcul": "réception définitive le 2/11/2026",
    "suivi_ao": "Où en est l'appel d'offres 12/2026 ?",
    "alertes": "Quelles alertes sur les appels d'offres ?",
    "suivi_lots": "suivi de l'AO 15/2026",
    "controle_plan": "Contrôle le plan 2026 stp",
    "commissions": "Quel est le seuil de compétence de la commission de contrôle ?",
    "precision": "la commission a combien de temps pour répondre ?",
}


@pytest.fixture
def afif_llm(fabriquer):
    a, faux = fabriquer()
    a.aujourd_hui = lambda: date(2026, 11, 28)
    a.lire_plan = lambda: lire_plan_fichier(PLAN)
    return a, faux


@pytest.fixture
def afif(afif_llm):
    a, faux = afif_llm
    yield a
    assert faux.requetes == []                                     # aucun LLM : tout est écrit par le code


def _lignes_du_code(texte: str) -> list[str]:
    """Les lignes écrites par le code (sans les lignes de citation [Réglementaire]…, ni les liens)."""
    return [ligne for ligne in texte.splitlines() if not ligne.startswith("[") and "http" not in ligne]


# ---------------------------------------------------------------- détection

@pytest.mark.parametrize("message, code, ecriture, rendu", [
    ("Quel est le délai de l'article 104 ?", "fr", "latine", "fr"),
    ("ما هو أجل الفصل 104 ؟", "ar", "arabe", "ar"),
    ("chnowa el ajel mta3 el fasl 104 ?", "tn", "arabizi", "fr"),
    ("9adech men nhar 3and el commission ?", "tn", "arabizi", "fr"),
    ("قداش من نهار عند اللجنة باش تجاوب ؟", "tn", "arabe", "ar"),
    ("نحب نراجع المخطط السنوي 2026", "tn", "arabe", "ar"),
])
def test_detection_des_trois_langues(message, code, ecriture, rendu):
    assert detecter(message) == Langue(code=code, ecriture=ecriture, rendu=rendu)


def test_la_langue_choisie_l_emporte():
    assert detecter("Quel est le délai ?", "ar").rendu == "ar"
    assert detecter("Quel est le délai ?", "tn") == Langue(code="tn", ecriture="arabizi", rendu="fr")
    assert detecter("ما هو الأجل ؟", "fr").rendu == "fr"


# ---------------------------------------------------------------- arabe : tout traduit, chiffres identiques

@pytest.mark.parametrize("chemin", list(CHEMINS))
def test_reponse_arabe_sans_francais_et_memes_chiffres(afif_llm, chemin):
    afif, faux = afif_llm
    question = CHEMINS[chemin]
    fr = afif.repondre(RequeteAfif(message=question, lang="fr"))
    ar = afif.repondre(RequeteAfif(message=question, lang="ar"))
    assert ar.langue == "ar" and ar.source == "sans_ia" and ar.verification.ok, ar.verification
    assert ar.type_demande == fr.type_demande
    restant = [(ligne, francais_restant(ligne)) for ligne in _lignes_du_code(ar.message) if francais_restant(ligne)]
    assert restant == [], restant
    assert sorted(CHIFFRES.findall(ar.message)) == sorted(CHIFFRES.findall(fr.message))
    assert ar.projet_a_valider == fr.projet_a_valider
    if fr.projet_a_valider:
        assert "PROJET À VALIDER" in ar.message and "مشروع للمصادقة" in ar.message
    # seule la question de précision passe par l'aiguilleur LLM (Q70), qui ne rédige rien ; ici il est absent
    assert all(r.get("format") for r in faux.requetes) and (faux.requetes == [] or chemin == "precision")


def test_question_posee_en_arabe(afif):
    rep = afif.repondre(RequeteAfif(message="راجع المخطط السنوي للشراءات"))
    assert rep.langue == "ar" and rep.type_demande == "controle_plan" and rep.verification.ok
    assert "مراقبة المخطّط السنوي" in rep.message and "مطابق" in rep.message


def test_execution_fictive_en_arabe(afif):
    rep = afif.repondre(RequeteAfif(message="Où en sont les décomptes du marché FICTIF-TRV-01 ?", lang="ar"))
    assert rep.verification.ok
    assert "معطيات وهمية" in rep.message and "الكشف عدد" in rep.message and "الإذن بالدفع" in rep.message


# ---------------------------------------------------------------- tunisien

def test_tunisien_arabizi_accueil_puis_gabarit_francais(afif):
    rep = afif.repondre(RequeteAfif(message=CHEMINS["penalite"], lang="tn"))
    assert rep.langue == "tn" and rep.verification.ok
    assert rep.message.startswith(ACCUEIL["arabizi"])
    assert "Projet de calcul de pénalité de retard" in rep.message and "PROJET À VALIDER" in rep.message


def test_tunisien_en_lettres_arabes_accueil_puis_gabarit_arabe(afif):
    rep = afif.repondre(RequeteAfif(message="نحب نراجع المخطط السنوي 2026"))
    assert rep.langue == "tn" and rep.type_demande == "controle_plan" and rep.verification.ok
    assert rep.message.startswith(ACCUEIL["arabe"])
    assert "مراقبة المخطّط السنوي" in rep.message


@pytest.mark.parametrize("message, langue, mot", [
    ("signe le marché", "fr", "Je ne peux pas signer"),
    ("وقّع الصفقة", "ar", "لا يمكنني"),
    ("emdhi el marché", "tn", "Ma najjamch"),
])
def test_refus_de_la_garde_dans_les_trois_langues(afif, message, langue, mot):
    rep = afif.repondre(RequeteAfif(message=message))
    assert rep.action_reservee == "signer" and rep.langue == langue and mot in rep.message


def test_refus_dans_la_langue_choisie(afif):
    rep = afif.repondre(RequeteAfif(message="signe le marché", lang="ar"))
    assert rep.action_reservee == "signer" and rep.langue == "ar" and "لا يمكنني" in rep.message


# ---------------------------------------------------------------- un texte du LLM n'est pas retouché

def test_un_texte_du_llm_n_est_pas_traduit():
    texte = "Le délai est de {F1} jours."
    assert rendre(texte, Langue(code="ar", ecriture="arabe", rendu="ar"), ecrit_par_le_code=False) == texte


def test_aucun_chiffre_dans_les_gabarits_arabes():
    for fr, ar in gabarits()["phrases"]:
        assert not re.search(r"\d", ar.replace("J120", "").replace("J0", "").replace("J60", "").replace(
            "J90", "").replace("2014", "").replace("2018", "")) or re.findall(r"\d+", fr) == re.findall(r"\d+", ar), \
            (fr, ar)
