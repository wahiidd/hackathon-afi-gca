"""A-BF15 (réceptions et règlement définitif, art. 104) sur DONNÉES FICTIVES (B39, décision Q50) : la soumission du
règlement définitif (90 jours après la réception définitive) et son examen par la commission (20 jours après le
dossier complet), chacun avec son déclencheur, son échéance (outil `deadline`) et son état.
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


def test_90_jours_depuis_la_reception_definitive(client):
    c, _ = client
    m = c.get("/afif/execution/FICTIF-FRN-02").json()["message"]
    assert "Réceptions : provisoire le 15/06/2026, définitive le 02/11/2026." in m
    assert ("Soumission du règlement définitif à la commission de contrôle (art. 104, 90 jours calendaires) ; "
            "déclencheur le 02/11/2026 ; échéance le 31/01/2027 ; à venir.") in m
    assert "Article 104 du décret n° 2014-1039" in m


def test_20_jours_depuis_le_dossier_complet_et_rappel(client):
    c, faux = client
    rep = c.get("/afif/execution/FICTIF-ETU-03").json()
    m = rep["message"]
    assert ("Soumission du règlement définitif à la commission de contrôle (art. 104, 90 jours calendaires) ; "
            "déclencheur le 01/07/2026 ; échéance le 29/09/2026 ; fait le 20/09/2026 : fait dans les délais.") in m
    assert ("Examen du règlement définitif par la commission (art. 104, 20 jours calendaires) ; déclencheur le "
            "10/11/2026 ; échéance le 30/11/2026 ; RAPPEL : l'échéance approche.") in m
    examen = rep["details"]["marches"][0]["controles"][-1]
    assert (examen["regle"], examen["echeance"], examen["etat"]) == ("deadline-art104-exam", "2026-11-30", "rappel")
    assert faux.requetes == []


def test_sans_reception_rien_n_est_calcule(client):
    c, _ = client
    m = c.get("/afif/execution/FICTIF-TRV-01").json()["message"]
    assert "Réceptions : provisoire : non saisie, définitive : non saisie." in m
    assert ("Soumission du règlement définitif à la commission de contrôle (deadline-art104-file) : déclencheur "
            "non saisi.") in m


def test_par_le_chat(client):
    c, faux = client
    rep = c.post("/afif/chat", json={"message": "Où en est l'exécution du marché FICTIF-ETU-03 ?"}).json()
    assert rep["message"].startswith("⚠ DONNÉES FICTIVES")
    assert "échéance le 30/11/2026 ; RAPPEL" in rep["message"]
    assert faux.requetes == []
