"""A-BF05 (B35) : la commission compétente et son fondement, sans confusion ; seuils de compétence non inventés.

Critère du cahier [06] (BF05) : « pas de confusion entre commission d'achats spécifique, commission d'ouverture,
commission d'évaluation et commission de contrôle ». Les seuils de compétence des commissions de contrôle ne sont
pas dans nos données (Q16) : Afif le dit et n'écrit aucun seuil.
"""
import re

import pytest
from fastapi.testclient import TestClient

from afif.api import creer_app
from afif.commissions import suivi
from afif.commissions.chemin import est_question_referentiel
from afif.communication.contrat import RequeteAfif

NOMS = {
    "achats_specifique": "Commission d'achats spécifique aux marchés à procédure simplifiée",
    "ouverture": "Commission d'ouverture des offres",
    "evaluation": "Commission d'évaluation des offres",
    "controle": "Commission de contrôle des marchés compétente",
    "controle_interne_afi": "Commission interne de contrôle des marchés de l'AFI / secrétariat permanent",
    "conseil_administration": "Conseil d'administration",
}


def test_referentiel_denominations_exactes_et_fondement():
    ref = {c["id"]: c for c in suivi.referentiel()["commissions"]}
    assert {i: c["nom"] for i, c in ref.items()} == NOMS
    assert ref["achats_specifique"]["fondement"]["articles"] == ["50", "51"]
    assert ref["controle"]["fondement"]["articles"] == ["72"]
    assert ref["controle_interne_afi"]["fondement"]["rang"] == 3                  # interne, pas réglementaire
    assert all(c["seuils_competence"] is None for c in ref.values())             # Q16 : jamais inventés


@pytest.mark.parametrize("message, attendue", [
    ("Quelle commission est compétente pour la procédure simplifiée ?", "achats_specifique"),
    ("Quel est le rôle de la commission d'ouverture des offres ?", "ouverture"),
    ("Quel est le rôle de la commission d'évaluation ?", "evaluation"),
    ("Quel est le seuil de compétence de la commission de contrôle des marchés ?", "controle"),
    ("Quel rôle pour le conseil d'administration face à l'avis d'une commission ?", "conseil_administration"),
])
def test_aucune_confusion_entre_les_commissions(fabriquer, message, attendue):
    afif, faux = fabriquer()
    assert est_question_referentiel(message)
    rep = afif.repondre(RequeteAfif(message=message))
    assert rep.type_demande == "commissions" and rep.details["commissions"] == [attendue], rep.details
    assert NOMS[attendue] in rep.message
    for autre, nom in NOMS.items():
        if autre != attendue:
            assert f"] {nom} :" not in rep.message                              # aucune autre commission décrite
    assert rep.verification.ok and rep.projet_a_valider and "PROJET À VALIDER" in rep.message
    assert faux.requetes == []                                                  # aucun LLM


def test_seuils_de_competence_absents_dits_jamais_inventes(fabriquer):
    afif, _ = fabriquer()
    rep = afif.repondre(RequeteAfif(message="Quel est le seuil de compétence de la commission de contrôle ?"))
    assert "ne figurent ni dans la plateforme ni dans le cahier des charges" in rep.message
    assert "administrateur juridique" in rep.message
    assert not re.search(r"\d[\d  ]*\s*(?:DT|dinars|TND)", rep.message)           # aucun montant
    assert rep.details["seuils_competence"] is None
    assert "à vérifier sur l'original" in rep.message


def test_route_du_referentiel(fabriquer):
    afif, _ = fabriquer()
    with TestClient(creer_app(afif)) as c:
        r = c.get("/afif/commissions").json()
    assert r["seuils_competence"] is None and "Q16" in r["seuils_manquants"]
    assert [x["nom"] for x in r["commissions"]] == list(NOMS.values()) and r["projet_a_valider"] is True
