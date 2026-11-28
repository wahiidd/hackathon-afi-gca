"""A-BF10 (« suivre les transmissions aux commissions, dossiers incomplets, réserves et avis » : historique des dates et
pièces) : l'avis de la commission de contrôle (art. 72, 20 jours) part de la réception du DOSSIER COMPLET, constatée
par un agent habilité (annexe 2 §2.5 : « ne pas considérer automatiquement un dossier comme complet »).

Sans date de dossier complet, Afif ne calcule rien et demande la pièce ; avec elle, il donne l'échéance (outil
`deadline`), sa situation et l'article. Données de la plateforme enregistrées le 28/11/2026.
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


def test_sans_dossier_complet_rien_n_est_calcule(client):
    c, _ = client
    m = c.get("/afif/suivi/ao/30").json()["message"]
    assert ("Avis de la commission de contrôle (art. 72) : à venir ; délai de 20 jours (article 72) ; déclencheur "
            "à saisir : date de réception du dossier complet par la commission (complétude constatée par un agent "
            "habilité).") in m


def test_avec_dossier_complet_l_echeance_de_l_avis(client):
    c, faux = client
    rep = c.get("/afif/suivi/ao/34", params={"dossier_complet_le": "2026-11-20"}).json()
    assert ("dossier complet reçu le 20/11/2026 → avis attendu au plus tard le 10/12/2026 (échéance à venir)"
            in rep["message"])
    assert rep["details"]["art72"] == {"dossier_complet_le": "2026-11-20", "echeance": "2026-12-10",
                                       "situation": "a_venir", "regle": "deadline-art72-opinion"}
    assert "[Réglementaire] Article 72 du décret" in rep["message"]
    assert faux.requetes == []


def test_par_le_chat(client):
    c, _ = client
    rep = c.post("/afif/chat", json={"message": "Suivi de l'AO 15/2026, dossier complet reçu par la commission "
                                                "le 20/11/2026"}).json()
    assert "avis attendu au plus tard le 10/12/2026" in rep["message"]
    assert rep["message"].count("avis attendu") == 1                            # pas pour le lot infructueux
