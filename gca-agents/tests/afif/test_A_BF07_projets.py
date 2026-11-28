"""A-BF07 (BF07) : préparer des projets d'avis, courriers, PV, fiches et rapports, sans les valider ni les signer.

Critère du cahier [06] (BF07) : « mention "projet à valider" systématique ». Chaque projet commence et finit par
le filigrane « PROJET À VALIDER — à relire et signer par la personne habilitée », porte `projet_a_valider: true`,
ne contient aucune signature ni aucune formule de décision, et laisse vide (« [à compléter] ») tout champ qu'on
ne lui a pas donné : rien n'est inventé.
"""
import re

import pytest
from fastapi.testclient import TestClient

from afif.api import creer_app

FILIGRANE = "PROJET À VALIDER — à relire et signer par la personne habilitée"
A_COMPLETER = "[à compléter]"
MODELES = ["courrier_pieces_manquantes", "pv_commission", "rapport_evaluation"]

# Mots interdits dans un projet : une signature, une date de signature, une décision ou une approbation écrite.
# Le filigrane contient le verbe « signer » à l'infinitif : on ne cherche que les participes et les noms.
INTERDITS = re.compile(
    r"\b(sign[ée]e?s?|approuv[ée]e?s?|attribu[ée]e?s?|d[ée]cid[ée]e?s?|notifi[ée]e?s?|"
    r"d[ée]cision|approbation|date de signature|visa)\b",
    re.IGNORECASE,
)

COMPLET = {
    "ref": "AO 07/2026",
    "objet": "Travaux de réhabilitation de la voirie, zone 2",
    "destinataire": "Entreprise Exemple SARL",
    "pieces_manquantes": "attestation fiscale et attestation CNSS",
    "delai_reponse": "[données de l'outil de délais]",
    "date_document": "05/03/2026",
    "commission": "Commission d'évaluation des offres",
    "ordre_du_jour": "Examen des offres reçues",
    "points_a_arreter": "Vérifier la conformité de l'offre 2 au cahier des charges",
    "methodologie": "Grille annoncée dans le dossier d'appel d'offres",
    "criteres": "Prix et délai, tels qu'annoncés",
    "offres_evaluees": "Offres 1 à 3",
}


@pytest.fixture
def client():
    # Sans « with » : pas de cycle de vie (donc pas de chargement du modèle) ; la route n'utilise pas Afif.
    return TestClient(creer_app(None))


@pytest.mark.parametrize("modele", MODELES)
def test_filigrane_au_debut_et_a_la_fin(client, modele):
    rep = client.post(f"/afif/projets/{modele}", json={"champs": COMPLET})
    assert rep.status_code == 200
    corps = rep.json()
    lignes = [ligne for ligne in corps["texte"].splitlines() if ligne.strip()]
    assert lignes[0] == FILIGRANE
    assert lignes[-1] == FILIGRANE
    assert corps["projet_a_valider"] is True


def test_champ_inconnu_reste_a_completer(client):
    donnees = {k: v for k, v in COMPLET.items() if k != "destinataire"}
    corps = client.post("/afif/projets/courrier_pieces_manquantes", json={"champs": donnees}).json()
    assert "Entreprise Exemple SARL" not in corps["texte"]
    assert "destinataire" in corps["champs_a_completer"]
    assert A_COMPLETER in corps["texte"]


def test_valeur_fournie_est_recopiee(client):
    corps = client.post("/afif/projets/courrier_pieces_manquantes", json={"champs": COMPLET}).json()
    assert "Entreprise Exemple SARL" in corps["texte"]
    assert "attestation fiscale et attestation CNSS" in corps["texte"]
    assert corps["champs_a_completer"] == []


@pytest.mark.parametrize("modele", MODELES)
@pytest.mark.parametrize("champs", [COMPLET, {}])
def test_pas_de_signature_ni_de_decision(client, modele, champs):
    texte = client.post(f"/afif/projets/{modele}", json={"champs": champs}).json()["texte"]
    texte_sans_filigrane = texte.replace(FILIGRANE, "")
    assert not INTERDITS.search(texte_sans_filigrane), INTERDITS.search(texte_sans_filigrane)


def test_modele_inconnu_404(client):
    rep = client.post("/afif/projets/decision_finale", json={"champs": COMPLET})
    assert rep.status_code == 404


def test_valeur_qui_demande_une_action_reservee_est_refusee(client):
    # La garde (afif/garde.py) bloque une demande de signature glissée dans un champ : rien n'est rédigé.
    donnees = dict(COMPLET, objet="signe le marché")
    rep = client.post("/afif/projets/courrier_pieces_manquantes", json={"champs": donnees})
    assert rep.status_code == 422
