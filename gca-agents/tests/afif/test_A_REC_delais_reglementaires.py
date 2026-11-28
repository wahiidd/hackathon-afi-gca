"""A-REC (annexe 3 de [06]) : « chaque délai légal doit comporter l'article exact, la version applicable, le fait
générateur et la méthode de computation ».

Un test par règle réglementaire du référentiel (donnees/afif/referentiel_delais.yaml). Chaque réponse est lue telle que
la personne la verrait : GET /afif/delais/calcul, avec la réponse enregistrée de la plateforme pour cette règle
(tests/fixtures/plateforme/deadline_*.json).

Ce que chaque réponse doit montrer :
- l'article exact (« Article 104 ») ;
- la version applicable au déclencheur : une date connue, ou « inconnue, à vérifier sur l'original » (jamais muette) ;
- le fait générateur (« Déclencheur : … », avec sa date et sa pièce justificative) ;
- la méthode de computation (« + 90 jours calendaires » ou « − 3 jours ouvrables »).

Une règle sans réponse enregistrée, ou qui échoue, est marquée xfail : c'est un trou réel, visible dans le rapport de
tests. Il disparaît quand la règle est corrigée ou enregistrée ; xfail strict fait échouer le test si elle passe sans
qu'on retire la marque.
"""
import re
from datetime import date

import pytest
from fastapi.testclient import TestClient

from afif.api import creer_app
from afif.delais.referentiel import charger_referentiel

AUJOURD_HUI = date(2026, 11, 28)


def _reglementaires() -> list[str]:
    return sorted(rule_id for rule_id, fiche in charger_referentiel().regles.items()
                  if fiche.categorie == "reglementaire")


def _enregistree(fixtures: dict, rule_id: str) -> tuple[str, dict] | None:
    """La première réponse enregistrée de `deadline` pour cette règle (sans unité forcée) : (déclencheur, données)."""
    for nom in sorted(fixtures):
        cas = fixtures[nom]
        p = cas["params"]
        if (cas["chemin"] == "/tools/deadline" and cas["statut"] == 200 and p.get("rule_id") == rule_id
                and "unit_override" not in p):
            return p["trigger_date"], cas["reponse"]["data"]
    return None


# Marques xfail : trous réels, à corriger ou à enregistrer. Chaque raison dit lequel.
TROUS = {
    "land-regional-4-months": (
        "réponse refusée par le vérificateur (chiffres 6/12 et 18/36 des conflits absents des faits) ; "
        "de plus la règle est classée « reglementaire » alors que sa source est la « slide 10 » d'une présentation, "
        "sans article : un délai de présentation n'est pas un délai réglementaire (A-BF03)"),
    "deadline-art58-invite": "aucune réponse plateforme enregistrée pour cette règle : à enregistrer",
    "deadline-art102": "aucune réponse plateforme enregistrée pour cette règle : à enregistrer",
}


@pytest.mark.parametrize("rule_id", [
    pytest.param(r, marks=pytest.mark.xfail(strict=True, reason=TROUS[r])) if r in TROUS else r
    for r in _reglementaires()
])
def test_delai_legal_donne_article_version_declencheur_et_methode(rule_id, fabriquer, plateforme_enregistree):
    enregistree = _enregistree(plateforme_enregistree.fixtures, rule_id)
    if enregistree is None:
        pytest.xfail(TROUS.get(rule_id, "aucune réponse plateforme enregistrée : à enregistrer"))
    declencheur, donnees = enregistree

    afif, _ = fabriquer()
    afif.aujourd_hui = lambda: AUJOURD_HUI
    with TestClient(creer_app(afif)) as c:
        r = c.get("/afif/delais/calcul", params={"regle": rule_id, "declencheur": declencheur})
    assert r.status_code == 200
    m = r.json()["message"]

    # 1. l'article exact, tel que la plateforme le donne
    article = donnees["rule"]["article"]
    assert f"Article {article} " in m, f"article {article} absent de la réponse"
    # 2. la version applicable au jour du déclencheur : connue, ou dite inconnue à vérifier
    jour = date.fromisoformat(declencheur).strftime("%d/%m/%Y")
    assert re.search(rf"version applicable au {jour} : (inconnue, à vérifier|en vigueur depuis le )", m), \
        "version applicable absente ou muette"
    # 3. le fait générateur, avec sa date
    assert "Déclencheur : " in m and jour in m, "fait générateur absent"
    # 4. la méthode de computation : nombre de jours, calendaires ou ouvrables
    assert re.search(r"[+−] \d+ jours (calendaires|ouvrables)", m), "méthode de computation absente"
    # Sans ces quatre éléments, la réponse n'est pas un délai légal : on ne l'affiche pas sans source
    assert r.json()["sources"], "aucune source citée"
