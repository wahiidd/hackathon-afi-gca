"""Commun (B34, B37) : la version d'un passage juridique est gardée ; `onmp_watch` a ses paramètres validés.

A-BF02 / A-BF17 (Q15) : `Passage.legal_version` et `in_force_from` viennent de la plateforme ; `stored_revision`
(numéro de notre copie) n'est jamais repris comme version. A-ANX1 : les paramètres de `onmp_watch` sont vérifiés
avant tout appel (un argument faux n'atteint pas la plateforme).
"""
import pytest
from pydantic import ValidationError

from commun.contrats import Passage
from commun.parametres_outils import PARAMETRES

BRUT = {"id": 2061, "doc_kind": "legal_rule", "doc_ref": "deadline-art72-opinion", "text": "…",
        "citation": "Décret n° 2014-1039 — 72", "stored_revision": 1, "stored_from": "2026-11-27"}


def test_passage_sans_version_reste_sans_version_meme_avec_stored_revision():
    p = Passage.model_validate(BRUT | {"legal_version": None, "in_force_from": None})
    assert p.legal_version is None and p.in_force_from is None
    assert not hasattr(p, "stored_revision")


def test_passage_garde_la_version_du_texte():
    p = Passage.model_validate(BRUT | {"legal_version": "consolidée 2018-416", "in_force_from": "2018-05-01"})
    assert p.legal_version == "consolidée 2018-416" and p.in_force_from == "2018-05-01"


def test_onmp_watch_parametres_valides_et_refus():
    modele = PARAMETRES["onmp_watch"]
    assert modele.model_validate({"since": "2026-11-27", "kind": "faq", "limit": 5}).since == "2026-11-27"
    for faux in ({"since": "27/11/2026"}, {"kind": "inconnu"}, {"limit": 0}, {"autre": 1}):
        with pytest.raises(ValidationError):
            modele.model_validate(faux)
