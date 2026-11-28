"""A-BF08 (suivre publicité, réception, ouverture, évaluation, attribution : « journal d'événements complet ») et les
alertes du suivi (A-BF16 en partie, annexe 2 §2.5 : rappel, échéance, dépassement), plan B32 : « chaque alerte montre
origine, date de référence et règle ».

Trois appels d'offres du tableau de suivi (données de la plateforme enregistrées le 28/11/2026) :
- 12/2026 (ligne 30), en évaluation : alerte J120 − 45 atteinte le 05/11/2026, évaluation en retard ;
- 15/2026 (lignes 34 et 35) : lot 1 attribué, contrat en attente ; lot 2 infructueux ;
- 16/2026 (ligne 36), publié le mois dernier : aucune alerte encore.
Limite connue : la vue `tender_deadlines` n'expose pas les dates brutes (publication, envoi à l'évaluation, commission,
signature) : le journal montre les étapes par le statut et les échéances recalculées (docs/a_faire.md).
"""
from datetime import date

import pytest
from fastapi.testclient import TestClient

from afif.api import creer_app
from afif.suivi.lecture import lire_suivi
from afif.suivi.moteur import alertes, etapes

AUJOURD_HUI = date(2026, 11, 28)


@pytest.fixture
def client(fabriquer):
    afif, faux = fabriquer()
    afif.aujourd_hui = lambda: AUJOURD_HUI
    with TestClient(creer_app(afif)) as c:
        yield c, faux


def _ligne(plateforme_enregistree, nom):
    return plateforme_enregistree.fixtures[nom]["reponse"]["data"][0]


# ---------------------------------------------------------------- journal d'événements

def test_chronologie_complete_d_un_ao_en_evaluation(client):
    c, faux = client
    rep = c.post("/afif/chat", json={"message": "Où en est l'appel d'offres 12/2026 ?"}).json()
    m = rep["message"]
    assert rep["type_demande"] == "suivi_ao" and rep["source"] == "sans_ia" and faux.requetes == []
    for etape in ("Publication sur TUNEPS", "Ouverture des plis", "Évaluation des offres", "commission de contrôle",
                  "attribution", "Approbation", "Signature", "Notification", "Garantie définitive",
                  "Validité des offres"):
        assert etape in m, etape
    assert "Ouverture des plis (J0 = lendemain de l'ouverture) : fait ; J0 le 22/08/2026" in m
    assert "Évaluation des offres et rapport : en cours" in m
    assert "le 17/09/2026 ou échéance en jours ouvrables (note DG) le 23/09/2026" in m    # les deux, sans choisir
    assert "alerte J120 − 45 le 05/11/2026, J120 le 20/12/2026" in m
    assert "PROJET À VALIDER" in m and rep["projet_a_valider"] is True
    assert {"legal_seed", "tender_tracker"} <= {s["source_id"] for s in rep["sources"]}
    ao = rep["details"]["appels_d_offres"][0]
    assert ao["ref"] == "12/2026" and ao["statut"] == "under_evaluation"
    assert all(e["projet_a_valider"] for e in ao["etapes"]) and all(a["projet_a_valider"] for a in ao["alertes"])


def test_reference_a_plusieurs_lots(client):
    c, _ = client
    rep = c.post("/afif/chat", json={"message": "suivi de l'AO 15/2026"}).json()
    lots = rep["details"]["appels_d_offres"]
    assert [x["statut"] for x in lots] == ["awarded_awaiting_contract", "unsuccessful"]
    assert "infructueux" in rep["message"] and "sans objet (infructueux)" in rep["message"]


def test_ao_publie_sans_alerte(client):
    c, _ = client
    rep = c.get("/afif/suivi/ao/36").json()
    assert "Aucune alerte ouverte à la date de consultation." in rep["message"]
    assert rep["details"]["appels_d_offres"][0]["alertes"] == []


def test_ao_inconnu(client):
    c, _ = client
    assert c.get("/afif/suivi/ao/999").status_code == 404
    rep = c.post("/afif/chat", json={"message": "où en est l'appel d'offres 77/2026 ?"}).json()
    assert "Aucun appel d'offres suivi ne porte la référence 77/2026" in rep["message"]
    assert rep["projet_a_valider"] is False


# ---------------------------------------------------------------- alertes : origine, date de référence, règle

def test_alerte_j120_moins_45_avec_origine_reference_et_regle(client):
    c, _ = client
    rep = c.get("/afif/suivi/ao/30").json()
    m = rep["message"]
    assert ("[ALERTE] Alerte J120 − 45 atteinte : la validité des offres finit à J120 ; contrat à signer ou "
            "prorogation à demander ; origine : règle tracker-bid-validity (tableau de suivi des AO de l'AFI) ; "
            "date de référence : J0 le 22/08/2026 ; échéance : le 20/12/2026 ; règle : tracker-bid-validity.") in m
    alerte = next(a for a in rep["details"]["appels_d_offres"][0]["alertes"] if a["type"] == "j120_moins_45")
    assert alerte["origine"] and alerte["reference"]["valeur"] == "2026-08-22" and alerte["regle"]
    assert "[Interne AFI] Tableau de suivi des AO 2026" in m                       # A-BF03 : pas réglementaire


def test_evaluation_en_retard_selon_les_deux_lectures(client):
    c, _ = client
    m = c.get("/afif/suivi/ao/30").json()["message"]
    assert "[DÉPASSEMENT] Évaluation en retard selon le tableau de suivi AFI" in m
    assert "[DÉPASSEMENT] Évaluation en retard selon le cahier des charges de l'assistant et note DG" in m
    assert "autorisation de la Direction générale requise" in m


def test_alertes_calculees_a_la_lecture_selon_la_date(client):
    """Rien n'est stocké ni envoyé : la même ligne donne d'autres alertes à une autre date."""
    c, _ = client
    avant = c.get("/afif/suivi/ao/34", params={"a_la_date": "2026-11-09"}).json()["details"]
    pendant = c.get("/afif/suivi/ao/34", params={"a_la_date": "2026-11-28"}).json()["details"]
    apres = c.get("/afif/suivi/ao/34", params={"a_la_date": "2026-12-28"}).json()["details"]
    types = [[a["type"] for a in d["appels_d_offres"][0]["alertes"]] for d in (avant, pendant, apres)]
    assert types == [["j120_moins_45_rappel"], ["j120_moins_45"], ["validite_depassee"]]


def test_toutes_les_alertes_ouvertes(client):
    c, faux = client
    rep = c.get("/afif/suivi/alertes").json()
    refs = {x["ref"] for x in rep["details"]["appels_d_offres"]}
    assert "12/2026" in refs and "16/2026" not in refs
    assert all(a["origine"] and a["regle"] for x in rep["details"]["appels_d_offres"] for a in x["alertes"])
    assert "rien n'est envoyé" in rep["message"] and faux.requetes == []
    chat = c.post("/afif/chat", json={"message": "Quelles alertes sur les appels d'offres ?"}).json()
    assert chat["details"]["appels_d_offres"] == rep["details"]["appels_d_offres"]


def test_un_ao_clos_n_a_pas_d_alerte(plateforme_enregistree):
    ao = _ligne(plateforme_enregistree, "tender_deadlines_35")
    assert ao["status"] == "unsuccessful" and alertes(ao, AUJOURD_HUI, 5) == []
    assert all(e.statut in ("sans_objet", "fait", "non_saisi") for e in etapes(ao, AUJOURD_HUI))


# ---------------------------------------------------------------- lecture des questions

@pytest.mark.parametrize("message, ref, toutes", [
    ("Où en est l'appel d'offres 12/2026 ?", "12/2026", False),
    ("suivi AO 3/2026", "3/2026", False),
    ("متابعة طلب العروض 12/2026", "12/2026", False),
    ("Quelles alertes sur les appels d'offres ?", None, True),
    ("réception définitive le 02/11/2026", None, False),             # une date, pas une référence
    ("travaux de 450 000 DT TTC", None, False),
])
def test_lecture_du_suivi(message, ref, toutes):
    d = lire_suivi(message)
    assert d.ref == ref and d.alertes is toutes
