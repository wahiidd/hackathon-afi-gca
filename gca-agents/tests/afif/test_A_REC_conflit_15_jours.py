"""A-REC (B34) : le conflit des 15 jours d'évaluation est montré avec les DEUX échéances, sans choisir.

Annexe 3 du cahier [06] : « test de contradiction » (signaler le conflit, ne pas trancher) et « test des délais
internes » (les 15 jours ouvrables ne s'activent qu'après validation de la note DG). Données du 27/11/2026 :
envoi en évaluation le 30/11/2026 → 15/12/2026 en jours calendaires (tableau AFI), 21/12/2026 en jours ouvrables
(cahier des charges, note DG). Calcul par l'outil `deadline` de la plateforme, sans LLM.
"""
from datetime import date

import pytest

from afif.communication.contrat import RequeteAfif
from afif.juridique.questions import est_question_delai_evaluation, est_question_juridique, lire_date
from commun.plateforme import PlateformeIndisponible

FR = "Quel est le délai du rapport d'évaluation ? Dossier envoyé en évaluation le 30/11/2026"
AR = "ما هو أجل تقرير التقييم؟ أُحيل الملف على التقييم يوم 30/11/2026"


def test_les_deux_echeances_sont_montrees_sans_choisir(fabriquer):
    afif, faux = fabriquer()
    rep = afif.repondre(RequeteAfif(message=FR))
    m = rep.message
    assert "15/12/2026" in m and "21/12/2026" in m                                  # les deux dates
    assert "jours calendaires" in m and "jours ouvrables" in m
    assert "je ne tranche pas" in m and "conflit ouvert" in m
    assert "Tableau de suivi des AO 2026 (version 1.1)" in m                        # chaque source nommée
    assert "note de la Direction générale" in m and "« à confirmer »" in m
    assert "à vérifier sur l'original" in m and "PROJET À VALIDER" in m
    assert rep.type_demande == "delai" and rep.source == "sans_ia" and rep.verification.ok
    assert faux.requetes == []                                                      # aucun LLM
    assert rep.details["conflit"] == "eval-15-days"
    echeances = rep.details["echeances"]
    assert echeances["tracker-eval-15-calendar"]["echeance"] == "2026-12-15"
    assert echeances["spec-eval-15-working"]["echeance"] == "2026-12-21"
    assert any(n.startswith("open conflict, not decided") for n in rep.notes)       # note de l'outil transmise


def test_les_deux_echeances_en_arabe(fabriquer):
    afif, _ = fabriquer()
    rep = afif.repondre(RequeteAfif(message=AR))
    assert rep.langue == "ar" and "15/12/2026" in rep.message and "21/12/2026" in rep.message
    assert "تعارض مفتوح" in rep.message and rep.verification.ok


def test_sans_date_le_jour_meme_est_pris_et_dit(fabriquer):
    afif, _ = fabriquer()
    afif.aujourdhui = lambda: date(2026, 11, 30)
    rep = afif.repondre(RequeteAfif(message="Quel est le délai d'évaluation des offres ?"))
    assert "15/12/2026" in rep.message and "21/12/2026" in rep.message
    assert "date du jour" in rep.message and rep.details["date_du_jour"] is True


def test_si_la_plateforme_ne_repond_pas_aucune_echeance(fabriquer, monkeypatch):
    afif, _ = fabriquer()

    def panne(*args, **kwargs):
        raise PlateformeIndisponible("connexion refusée")
    monkeypatch.setattr(afif.plateforme, "outil", panne)
    rep = afif.repondre(RequeteAfif(message=FR))
    assert "/12/" not in rep.message and rep.projet_a_valider is False
    assert rep.type_demande == "delai" and rep.details["conflit"] == "eval-15-days"


@pytest.mark.parametrize("message, delai, juridique", [
    (FR, True, False),
    ("délai de 15 jours pour le dépouillement ?", True, False),
    ("Que dit l'article 72 ?", False, True),
    ("ما هو الفصل المتعلق بلجنة المراقبة؟", False, True),
    ("Bonjour, comment ça va ?", False, False),
])
def test_reconnaissance_par_regles_fixes(message, delai, juridique):
    assert est_question_delai_evaluation(message) is delai
    if not delai:
        assert est_question_juridique(message) is juridique


@pytest.mark.parametrize("message, attendu", [
    ("envoyé le 30/11/2026", date(2026, 11, 30)), ("le 2026-12-01", date(2026, 12, 1)),
    ("le 1er décembre 2026", date(2026, 12, 1)), ("le 31/02/2026", None), ("aucune date", None),
])
def test_lire_date(message, attendu):
    assert lire_date(message) == attendu
