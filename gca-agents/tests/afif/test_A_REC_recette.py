"""A-REC (B40) : critères de recette 13.3 et annexe 3 de [06], là où la couverture par les autres tests reste à compléter.

Carte des lignes (les tests nommés ci-dessous prouvent la ligne ; les autres sont dans le fichier indiqué) :
- Exactitude juridique, distinction des organes, seuils art. 50, article 104, confidentialité,
  validation humaine, traçabilité : test_A_BF02_*, test_A_BF05_*, test_A_BF04_*, test_A_BF15_*, test_A_SEC_*, test_A_BF18_*.
- Hiérarchie des sources : test_A_BF03_etiquettes.py.
- Version temporelle : test_A_BF17_version_applicable.py (version inconnue → réponse bloquée).
- Contradiction, délais internes : test_A_ANX2_calcul.py (les deux échéances, « à confirmer », jamais « [Réglementaire] »).
- Veille, FAQ : test_A_ANX1_veille.py.
- Audit : test_A_SEC_journal.py.

Ce fichier ne contient que les contrôles qui manquent. Les deux tests marqués xfail sont de vrais écarts
du code, documentés et non corrigés ici : ils passeront à l'échec (strict) dès que le comportement sera corrigé.
"""
from datetime import date

import pytest

from afif.communication.contrat import RequeteAfif

AUJOURD_HUI = date(2026, 11, 28)


@pytest.fixture
def afif(fabriquer):
    afif, _ = fabriquer()
    afif.aujourd_hui = lambda: AUJOURD_HUI
    return afif


@pytest.mark.xfail(strict=True, reason="Annexe 3, test de calcul : une suspension citée par l'utilisateur est ignorée "
                                       "sans avertissement ; elle doit être signalée comme non prise en compte "
                                       "(règles de suspension non fournies par l'AFI).")
def test_suspension_citee_n_est_pas_ignoree_en_silence(afif):
    rep = afif.repondre(RequeteAfif(
        message="Délai d'évaluation des offres envoyées le 20/12/2026, avec une suspension de 10 jours : quelle échéance ?"))
    assert "suspension" in rep.message.lower()
    assert "non prise en compte" in rep.message.lower() or "non pris en compte" in rep.message.lower()


@pytest.mark.xfail(strict=True, reason="Annexe 3, test de version temporelle : pour un fait de 2026, la réponse cite "
                                       "« modifié par le décret n° 2018-416 » comme version, sans dire que c'est la "
                                       "version en vigueur à la date des faits (version consolidée non fournie, Q15).")
def test_delai_legal_cite_la_version_a_la_date_des_faits(afif):
    rep = afif.repondre(RequeteAfif(
        message="Réception définitive le 02/11/2026 : délai du règlement définitif (art. 104) ?"))
    assert "à la date du 02/11/2026" in rep.message or "version : inconnue" in rep.message
