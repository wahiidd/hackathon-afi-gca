"""D-BNF5 : le français, l'anglais et l'arabe continuent de marcher (critère : aucune régression sur le jeu de test).

Le jeu figé `tests/non_regression/afifa_fr_en_ar.yaml` (13 demandes × 3 langues) est rejoué à chaque PR par
la CI : langue détectée, intention, champ rempli (tableau, graphique), zones, boutons, réponse vérifiée, aucun appel
au LLM. Une attente ne change qu'avec une décision écrite (docs/decisions.md).
"""
from pathlib import Path

import pytest
import yaml

from afifa.communication.contrat import MessageHistorique, RequeteChat

JEU = yaml.safe_load((Path(__file__).resolve().parents[1] / "non_regression" / "afifa_fr_en_ar.yaml")
                     .read_text(encoding="utf-8"))
ZONES = ("Voici des zones : [[ZONE:931011:MENZEL CHEKIR]] et [[ZONE:931900:LASSOUDA]] et "
         "[[ZONE:931402:KAIROUAN II]].")


def test_le_jeu_couvre_les_trois_langues_a_egalite():
    langues = [c["langue"] for c in JEU]
    assert sorted(set(langues)) == ["ar", "en", "fr"] and langues.count("fr") == langues.count("en") == langues.count("ar")


@pytest.mark.parametrize("cas", JEU, ids=[f"{c['langue']}-{i}" for i, c in enumerate(JEU)])
def test_pas_de_regression(fabriquer, cas):
    afifa, faux = fabriquer({})
    historique = [MessageHistorique(role="assistant", content=ZONES)] if cas.get("contexte") == "zones" else []
    r = afifa.repondre(RequeteChat(message=cas["message"], history=historique))
    attendu_langue = cas["langue"]
    assert r.langue.code == attendu_langue, r.langue
    assert r.intention == cas["intention"], (r.intention, r.message[:160])
    assert r.verification.ok, r.verification.rejets
    if champ := cas.get("champ"):
        assert getattr(r, champ), f"champ {champ} vide"
    if cas.get("zones"):
        assert "[[ZONE:" in r.message
    if cas.get("choix"):
        assert "[[CHOIX:" in r.message
    assert faux.requetes == []                                           # chemins écrits par le code
    assert (r.langue.ecriture == "arabe") is (attendu_langue == "ar")
