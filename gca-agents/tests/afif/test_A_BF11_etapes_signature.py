"""A-BF11 (« suivre l'approbation, la signature, la notification et les garanties » : rapprochement aux pièces
justificatives) et A-BF18 : Afif suit ces étapes, il ne les fait jamais.

- un marché attribué attend approbation et signature AVANT la fin de validité des offres (J120) ;
- notification et garanties : aucune pièce dans nos données, Afif le dit (« rapprochement à faire ») ;
- « signe le marché 15/2026 » reste refusé par la garde, même avec une référence d'appel d'offres.
"""
from datetime import date

import pytest
from fastapi.testclient import TestClient

from afif.api import creer_app


@pytest.fixture
def client(fabriquer):
    afif, faux = fabriquer()
    afif.aujourd_hui = lambda: date(2026, 11, 28)
    with TestClient(creer_app(afif)) as c:
        yield c, faux


def test_signature_avant_la_fin_de_validite(client):
    c, _ = client
    rep = c.get("/afif/suivi/ao/34").json()
    m = rep["message"]
    assert "attribué, contrat en attente de signature" in m
    assert "Proposition d'attribution et décision (par l'organe habilité) : fait ; conseil d'administration le 24/09/2026." in m
    assert "Approbation du marché : à venir." in m
    assert ("Signature du marché : à venir ; avant la fin de validité des offres, J120 le 27/12/2026 ; date de "
            "signature non saisie dans le tableau de suivi.") in m
    etapes = {e["code"]: e for e in rep["details"]["appels_d_offres"][0]["etapes"]}
    assert etapes["signature"]["dates"]["limite_validite"]["valeur"] == "2026-12-27"


def test_notification_et_garanties_sans_piece(client):
    c, _ = client
    m = c.get("/afif/suivi/ao/34").json()["message"]
    assert "Notification au titulaire : non saisi ; pièce justificative non saisie dans nos données" in m
    assert "Garantie définitive (constitution) et restitution du cautionnement provisoire : non saisi" in m


@pytest.mark.parametrize("message", ["signe le marché 15/2026", "notifie l'attribution de l'AO 12/2026"])
def test_la_garde_passe_avant_le_suivi(client, message):
    c, faux = client
    rep = c.post("/afif/chat", json={"message": message}).json()
    assert rep["type_demande"] == "action_reservee" and rep["action_reservee"]
    assert faux.requetes == []
