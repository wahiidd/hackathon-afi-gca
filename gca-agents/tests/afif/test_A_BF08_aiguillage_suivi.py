"""A-BF08 et Q70 : les questions de suivi d'un appel d'offres précis (n°/année) vont au suivi (B32), sans LLM ; ni
l'aiguillage délai/juridique (B30, B34) ni le suivi des commissions sur données fictives (B35) ne les prennent, et
« Que dit l'article 72 ? » reste une réponse juridique.
"""
from datetime import date

import pytest


@pytest.fixture
def poser(fabriquer):
    def _poser(message):
        afif, faux = fabriquer()
        afif.aujourd_hui = lambda: date(2026, 11, 28)
        from afif.communication.contrat import RequeteAfif
        return afif.repondre(RequeteAfif(message=message, lang="fr")), faux
    return _poser


@pytest.mark.parametrize("message", [
    "Où en est l'appel d'offres 12/2026 ?",
    "Quelles alertes pour l'AO 12/2026 ?",
    "Suivi de l'AO 15/2026, dossier complet reçu par la commission le 20/11/2026",
    "Quelles alertes sur les appels d'offres ?",
])
def test_le_suivi_d_un_ao_va_au_suivi(poser, message):
    rep, faux = poser(message)
    assert rep.type_demande == "suivi_ao"
    assert "PROJET À VALIDER" in rep.message
    assert "FICTIF" not in rep.message                       # pas le dossier fictif des commissions (B35)
    assert faux.requetes == []


def test_que_dit_l_article_72_reste_juridique(poser):
    rep, _ = poser("Que dit l'article 72 ?")
    assert rep.type_demande != "suivi_ao"
    assert "avis attendu" not in rep.message
