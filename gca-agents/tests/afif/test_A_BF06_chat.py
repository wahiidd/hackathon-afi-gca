"""A-BF06 dans le chat : « contrôle les pièces du dossier » par des règles fixes, sans LLM.

Les pièces écrites après « : » sont comparées à la liste minimale ; sans liste, Afif donne la liste et demande les
pièces. Rien n'est jamais déclaré conforme.
"""
import re

import pytest
from fastapi.testclient import TestClient

from afif import langue
from afif.api import creer_app
from afif.communication.contrat import RequeteAfif
from afif.pieces import chemin, controle

CONFORME = re.compile(r"\bconformes?\b", re.IGNORECASE)
DEMANDE = "contrôle les pièces du dossier : CPS, soumission, caution provisoire"


@pytest.fixture
def afif(fabriquer):
    a, faux = fabriquer()
    yield a
    assert faux.requetes == []                                     # aucun LLM : tout est écrit par le code


def _repondre(afif, message):
    return afif.repondre(RequeteAfif(message=message))


def _verifie(rep):
    assert rep.type_demande == "controle_pieces" and rep.source == "sans_ia", rep.type_demande
    assert rep.verification.ok, rep.verification
    assert rep.projet_a_valider and "PROJET À VALIDER" in rep.message
    assert not CONFORME.search(rep.message)


@pytest.mark.parametrize("message", [
    DEMANDE,
    "quelles pièces manquent pour ce dossier ?",
    "Peux-tu vérifier les pièces du dossier AO 07/2026 ?",
    "Quelles sont les pièces manquantes du dossier ?",
    "راقب وثائق الملف",
    "chnowa el pièces elli na9sin fel dossier ?",
])
def test_demandes_reconnues(message):
    assert chemin.demande_pieces(message)


@pytest.mark.parametrize("message", [
    "Que dit l'article 29 sur les pièces du marché ?",
    "Quel délai pour fournir les pièces manquantes d'un dossier ?",
    "Contrôle le plan 2026",
    "Où en sont les dossiers transmis aux commissions ?",
    "Quel est le seuil de compétence de la commission de contrôle ?",
    "Contrôle le stock de pièces de rechange",
    "travaux de 450 000 DT TTC",
    "Où en est l'appel d'offres 12/2026 ?",
])
def test_autre_question_pas_routee_ici(message):
    assert not chemin.demande_pieces(message)


def test_le_chat_lance_le_controle(fabriquer):
    afif, faux = fabriquer()
    with TestClient(creer_app(afif)) as client:
        r = client.post("/afif/chat", json={"message": DEMANDE})
    assert r.status_code == 200
    rep = r.json()
    assert rep["type_demande"] == "controle_pieces" and rep["verification"]["ok"], rep["verification"]
    assert rep["projet_a_valider"] is True and "PROJET À VALIDER" in rep["message"]
    assert controle.referentiel()["avertissement"] in rep["message"]
    assert faux.requetes == []


def test_piece_manquante_avec_sa_source_et_les_non_controlables(afif):
    rep = _repondre(afif, DEMANDE)
    _verifie(rep)
    ligne = next(l for l in rep.message.splitlines() if "Définition du besoin" in l)
    assert "manquante" in ligne and "art. 16" in ligne and "[06]" in ligne and ligne.startswith("- [Réglementaire]")
    assert "résumé du cahier, à vérifier sur le JORT" in ligne
    assert "non contrôlable sans CCAG" in rep.message and "sans les modèles AFI" in rep.message
    d = rep.details
    assert "allotissement" in [x["id"] for x in d["manquantes"]]
    assert [x["id"] for x in d["non_controlables"]] == ["ccag_applicable", "coherence_ccag", "modeles_afi",
                                                        "mentions_marche_ecrit"]
    # Ce qui n'est pas dans la liste minimale est dit tel quel, jamais deviné
    assert d["hors_liste"] == ["CPS", "soumission", "caution provisoire"] and d["presentes"] == []
    assert "hors de la liste minimale" in rep.message and "caution provisoire" in rep.message
    assert rep.citations and all(c.verifie is False for c in rep.citations)


def test_pieces_declarees_reconnues(afif):
    rep = _repondre(afif, "Contrôle les pièces du dossier AO 07/2026 : expression des besoins, allotissement, "
                          "critères et méthodologie d'évaluation du cahier des charges, CCAP et CCAG")
    _verifie(rep)
    d = rep.details
    assert [x["id"] for x in d["presentes"]] == ["besoin_specifications", "allotissement", "criteres_methodologie",
                                                 "pieces_particulieres"]
    assert [x["id"] for x in d["manquantes"]] == ["pieces_generales"] and d["hors_liste"] == []
    assert d["ref"] == "AO 07/2026" and "contenu et clauses non vérifiés" in rep.message


def test_une_piece_dite_absente_n_est_pas_comptee_presente(afif):
    rep = _repondre(afif, "contrôle les pièces du dossier : allotissement, pas de CCAP, il manque les pièces "
                          "générales")
    _verifie(rep)
    assert [x["id"] for x in rep.details["presentes"]] == ["allotissement"]
    assert {"pieces_particulieres", "pieces_generales"} <= {x["id"] for x in rep.details["manquantes"]}


def test_les_criteres_du_cahier_des_charges_ne_declarent_pas_le_cahier(afif):
    rep = _repondre(afif, "contrôle les pièces du dossier : critères annoncés dans le cahier des charges")
    assert [x["id"] for x in rep.details["presentes"]] == ["criteres_methodologie"]


def test_sans_liste_la_liste_minimale_est_donnee_et_les_pieces_demandees(afif):
    rep = _repondre(afif, "quelles pièces manquent pour ce dossier ?")
    _verifie(rep)
    for c in controle.referentiel()["controles"]:
        assert c["libelle"] in rep.message
    assert controle.referentiel()["avertissement"] in rep.message
    assert "Quelles pièces le dossier contient-il" in rep.message
    assert rep.details["declarees"] is None and "manquantes" not in rep.details
    assert "pièce non déclarée" not in rep.message               # rien n'est dit manquant sans déclaration


def test_en_arabe_la_reponse_est_en_arabe_avec_la_meme_reserve(afif):
    rep = _repondre(afif, "راقب وثائق الملف")
    assert rep.langue == "ar" and rep.type_demande == "controle_pieces" and rep.verification.ok
    assert "PROJET À VALIDER" in rep.message and "CCAG" in rep.message
    assert langue.francais_restant("\n".join(l for l in rep.message.splitlines()
                                             if not l.startswith("[") and "http" not in l)) == []


@pytest.mark.parametrize("message", ["راقب وثائق الملف: CCAP", "راقب وثائق الملف: soumission"])
def test_en_arabe_le_controle_est_entierement_traduit(afif, message):
    rep = _repondre(afif, message)
    assert rep.langue == "ar" and rep.verification.ok, rep.verification
    lignes = [l for l in rep.message.splitlines() if not l.startswith("[") and "http" not in l]
    assert langue.francais_restant("\n".join(lignes)) == [], rep.message
    assert not any(mot in rep.message for mot in (": manquante", "non déclarée", "non contrôlable"))
