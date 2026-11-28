"""A-BF10 (B35) : transmissions aux commissions, dossiers incomplets, réserves et avis ; délai de l'art. 72.

Critère du cahier [06] (BF10) : « historique des dates et pièces ». Et §2.1 : le délai de l'avis court « à partir
d'un dossier complet, sans confondre réception initiale et complétude ». Échéance calculée par l'outil `deadline`
(`deadline-art72-opinion`, données du 27/11/2026) : dossier complet le 16/11/2026 → 06/12/2026.
Les dossiers de démonstration sont FICTIFS (afif/commissions/demo.yaml, Q17).
"""
from datetime import date

import pytest
from fastapi.testclient import TestClient

from afif.api import creer_app
from afif.commissions import suivi
from afif.communication.contrat import RequeteAfif
from commun.config import Secrets


@pytest.fixture
def client(fabriquer, tmp_path):
    afif, faux = fabriquer()
    afif.aujourd_hui = lambda: date(2026, 11, 28)
    afif.config = afif.config.model_copy(update={"secrets": Secrets(afif_agent_password="mdp-agent-de-test")})
    app = creer_app(afif)
    app.state.registre_commissions = suivi.RegistreCommissions(tmp_path / "commissions.jsonl")
    with TestClient(app, headers={"Authorization": "Bearer mdp-agent-de-test"}) as c:
        yield c, app.state.registre_commissions, faux


def _par_ref(dossiers):
    return {d["ref"]: d for d in dossiers}


def test_echeance_depuis_le_dossier_complet_jamais_depuis_la_transmission(client):
    c, _, faux = client
    d = _par_ref(c.get("/afif/commissions/dossiers").json())["FICTIF-AO-01/2026"]
    assert d["statut"] == "complet_avis_attendu"
    ech = d["echeance_art72"]
    assert ech["declencheur"] == "2026-11-16" and ech["echeance"] == "2026-12-06"   # pas le 02/11 (transmis)
    assert "16/11/2026" in d["texte"] and "06/12/2026" in d["texte"]
    assert "[Réglementaire]" in d["texte"] and "à vérifier sur l'original" in d["texte"]
    assert [e["type"] for e in d["historique"]] == ["transmis", "complement_demande", "complet"]
    assert d["pieces_demandees"] == ["rapport d'évaluation signé"]
    assert d["verifie"] and d["projet_a_valider"] and "PROJET À VALIDER" in d["texte"]
    assert any("jour non ouvrable" in n for n in d["notes"])                        # notes de l'outil gardées
    assert faux.requetes == []


def test_transmis_sans_completude_le_delai_ne_court_pas(client):
    c, _, _ = client
    d = _par_ref(c.get("/afif/commissions/dossiers").json())["FICTIF-AO-03/2026"]
    assert d["statut"] == "transmis_completude_non_constatee"
    assert d["echeance_art72"]["echeance"] is None
    assert "ne court qu'à partir du dossier complet" in d["texte"]


def test_reserves_non_levees_et_avis(client):
    c, _, _ = client
    d = _par_ref(c.get("/afif/commissions/dossiers").json())["FICTIF-AO-02/2026"]
    assert d["statut"] == "avis_rendu" and d["avis"] == "avis favorable sous réserve"
    assert d["reserves_ouvertes"] == ["caution provisoire"] and "Réserves non levées" in d["texte"]
    assert d["alertes"] == []                                                     # avis avant l'échéance


def test_une_personne_enregistre_les_evenements_registre_en_ajout_seul(client):
    c, registre, _ = client
    base = {"ref": "AO 07/2026", "commission": "controle", "objet": "essai"}
    r = c.post("/afif/commissions/evenements", json=base | {"evenement": {
        "type": "transmis", "date": "2026-11-25", "auteur": "service des marchés", "piece": "dossier"}})
    assert r.status_code == 200 and r.json()["statut"] == "transmis_completude_non_constatee"
    r = c.post("/afif/commissions/evenements", json=base | {"evenement": {
        "type": "complet", "date": "2026-12-01", "auteur": "secrétariat de la commission"}})
    d = r.json()
    assert d["statut"] == "complet_avis_attendu" and d["echeance_art72"]["echeance"] == "2026-12-21"
    assert d["fictif"] is False and d["verifie"]
    lignes = registre.chemin.read_text(encoding="utf-8").splitlines()
    assert len(lignes) == 2 and '"type": "transmis"' in lignes[0]                 # rien n'est réécrit
    r = c.post("/afif/commissions/evenements", json=base | {"evenement": {
        "type": "reserve", "date": "2026-12-05", "auteur": "commission de contrôle", "piece": "PV d'ouverture"}})
    assert r.json()["reserves_ouvertes"] == ["PV d'ouverture"]
    r = c.post("/afif/commissions/evenements", json=base | {"evenement": {
        "type": "reserve_levee", "date": "2026-12-08", "auteur": "service des marchés", "piece": "PV d'ouverture"}})
    assert r.json()["reserves_ouvertes"] == []
    assert "AO 07/2026" in _par_ref(c.get("/afif/commissions/dossiers").json())


@pytest.mark.parametrize("saisie", [
    {"ref": "X", "commission": "inconnue", "evenement": {"type": "transmis", "date": "2026-11-25", "auteur": "rôle"}},
    {"ref": "X", "commission": "controle", "evenement": {"type": "signe", "date": "2026-11-25", "auteur": "rôle"}},
    {"ref": "X", "commission": "controle", "evenement": {"type": "avis", "date": "25/11/2026", "auteur": "rôle"}},
    {"ref": "X", "commission": "controle", "evenement": {"type": "avis", "date": "2026-11-25", "auteur": "rôle",
                                                         "notifier": True}},
], ids=["commission_inconnue", "type_interdit", "date_mal_ecrite", "champ_inconnu"])
def test_saisie_invalide_refusee_et_rien_n_est_ecrit(client, saisie):
    c, registre, _ = client
    assert c.post("/afif/commissions/evenements", json=saisie).status_code in (400, 422)
    assert not registre.chemin.exists()


def test_alerte_si_echeance_depassee_sans_avis(fabriquer):
    afif, _ = fabriquer()
    d = next(x for x in suivi.dossiers_demo() if x.ref == "FICTIF-AO-01/2026")
    s = suivi.suivre(d, afif.plateforme, lambda: date(2026, 12, 10))
    assert s.alertes and "dépassée" in s.alertes[0] and s.verifie


def test_suivi_dans_la_discussion_donnees_fictives_dites(fabriquer):
    afif, faux = fabriquer()
    afif.aujourd_hui = lambda: date(2026, 11, 28)
    rep = afif.repondre(RequeteAfif(message="Où en sont les dossiers transmis aux commissions ?"))
    assert rep.type_demande == "suivi_commissions" and rep.verification.ok, rep.verification
    assert "06/12/2026" in rep.message and "Données fictives" in rep.message
    assert rep.message.count("PROJET À VALIDER") == 1 and rep.projet_a_valider
    assert suivi.FICTIF in rep.notes and faux.requetes == []
