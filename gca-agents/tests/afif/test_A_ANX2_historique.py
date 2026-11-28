"""A-ANX2 (annexe 2 du cahier [06], 2.5 : historique et reconstitution) et A-REC « test d'audit » : chaque échéance
calculée, et chaque RECALCUL de la même règle depuis le même déclencheur, est une nouvelle ligne datée du journal,
avec la version de la règle utilisée ; `GET /afif/journal?regle=…` donne l'historique d'une règle. Rien n'est réécrit.
"""
from datetime import date

import pytest
import yaml
from fastapi.testclient import TestClient

from afif.api import creer_app
from afif.audit import JournalAudit
from afif.communication.contrat import RequeteAfif
from afif.delais import referentiel as module_referentiel
from afif.delais.referentiel import FICHIER
from commun.config import Secrets

DG = {"Authorization": "Bearer change-me-dg"}
REGLE = "note-essai-historique"
PLATEFORME = "deadline-art104-file"


def _fiche(duree: int) -> dict:
    return {"categorie": "contractuel", "phase": "Exécution", "declencheur": "ordre de service",
            "piece": "ordre de service daté", "responsable": "maître d'œuvre",
            "calcul": [{"resume": f"Démarrage ≤ {duree} jours", "duree": duree, "unite": "calendar", "statut": "active",
                        "source": {"document": "CCAP type", "date": "2026-01-15"}}]}


@pytest.fixture
def ecrire_regle(tmp_path, monkeypatch, plateforme_enregistree):
    """(Ré)écrit la règle d'essai dans une copie du référentiel, que la plateforme ne connaît pas."""
    chemin = tmp_path / "referentiel_delais.yaml"
    plateforme_enregistree.fixtures["inconnue-historique"] = {
        "chemin": "/tools/deadline", "params": {"rule_id": REGLE, "trigger_date": "2026-11-03"}, "statut": 400,
        "reponse": {"detail": f"unknown deadline rule: {REGLE} (see the deadline_rules tool)"}}

    def _ecrire(duree: int):
        donnees = yaml.safe_load(FICHIER.read_text(encoding="utf-8")) if not chemin.exists() else \
            yaml.safe_load(chemin.read_text(encoding="utf-8"))
        donnees["regles"][REGLE] = _fiche(duree)
        chemin.write_text(yaml.safe_dump(donnees, allow_unicode=True, sort_keys=False) + f"# {duree}\n",
                          encoding="utf-8")
        monkeypatch.setattr(module_referentiel, "FICHIER", chemin)
    return _ecrire


@pytest.fixture
def afif(fabriquer, tmp_path):
    a, _ = fabriquer()
    a.aujourd_hui = lambda: date(2026, 11, 28)
    a.journal_audit = JournalAudit(tmp_path / "audit.db")
    a.config = a.config.model_copy(update={"secrets": Secrets(afif_dg_password="change-me-dg")})
    return a


@pytest.fixture
def client(afif):
    with TestClient(creer_app(afif)) as c:
        yield c


def _calcul(client, regle, declencheur, **params):
    r = client.get("/afif/delais/calcul", params={"regle": regle, "declencheur": declencheur, **params})
    assert r.status_code == 200, r.text
    return r.json()


def _historique(client, regle):
    r = client.get("/afif/journal", params={"regle": regle}, headers=DG)
    assert r.status_code == 200, r.text
    return r.json()


def _outil(ligne, regle):
    return next(o for o in ligne["outils"] if o.get("calcul", {}).get("regle") == regle)["calcul"]


def test_recalcul_a_une_autre_date_ajoute_une_ligne(client, ecrire_regle):
    ecrire_regle(10)
    _calcul(client, REGLE, "2026-11-03")
    _calcul(client, REGLE, "2026-11-03", a_la_date="2026-12-30")
    recent, ancien = _historique(client, REGLE)
    assert recent["id"] > ancien["id"] and recent["horodatage"] > ancien["horodatage"]
    assert _outil(ancien, REGLE)["a_la_date"] == "2026-11-28" and _outil(recent, REGLE)["a_la_date"] == "2026-12-30"
    for ligne in (recent, ancien):
        c = _outil(ligne, REGLE)
        assert c["declencheur"] == "2026-11-03" and c["echeance"] == "2026-11-13"


def test_regle_modifiee_dans_le_yaml_les_deux_versions_restent(client, ecrire_regle):
    ecrire_regle(10)
    _calcul(client, REGLE, "2026-11-03")
    premiere = _historique(client, REGLE)[0]
    ecrire_regle(20)
    _calcul(client, REGLE, "2026-11-03")
    recent, ancien = _historique(client, REGLE)
    assert ancien == premiere                                          # l'ancienne ligne n'a pas bougé
    avant, apres = _outil(ancien, REGLE)["version"], _outil(recent, REGLE)["version"]
    assert (avant["duree"], apres["duree"]) == (10, 20)
    assert avant["empreinte"] != apres["empreinte"]
    assert apres["unite"] == "calendar" and apres["statut"] == "active" and apres["document"] == "CCAP type"
    assert (_outil(ancien, REGLE)["echeance"], _outil(recent, REGLE)["echeance"]) == ("2026-11-13", "2026-11-23")


def test_regle_de_la_plateforme_version_et_chat(client, afif):
    afif.repondre(RequeteAfif(message="réception définitive le 2/11/2026"))
    _calcul(client, PLATEFORME, "2026-11-02")
    lignes = _historique(client, PLATEFORME)
    assert [x["route"] for x in lignes] == ["route_typee", "aiguillage:regles"]
    c = _outil(lignes[0], PLATEFORME)
    assert c["echeance"] == "2027-01-31" and c["declencheur"] == "2026-11-02" and c["a_la_date"] == "2026-11-28"
    assert c["version"]["duree"] == 90 and c["version"]["article"] == "104" and c["version"]["empreinte"]
    assert c["version"] == _outil(lignes[1], PLATEFORME)["version"]          # même règle, même empreinte


def test_filtre_par_regle_exact(client, afif):
    _calcul(client, PLATEFORME, "2026-11-02")
    afif.repondre(RequeteAfif(message="signe le marché"))
    assert len(_historique(client, PLATEFORME)) == 1
    assert _historique(client, "deadline-art104") == [] and _historique(client, "regle-jamais-calculee") == []
    assert len(client.get("/afif/journal", headers=DG).json()) == 2
    assert client.get("/afif/journal", params={"regle": "a' OR 1=1 --"}, headers=DG).status_code == 422


def test_les_anciennes_lignes_sans_version_restent_listees(client, afif):
    """Un journal écrit avant cette version (outils sans « calcul ») : l'historique les montre quand même."""
    afif.journal_audit._ajouter(sorte="reponse", log_id="ancien", profil="non_identifie",
                                outils=[{"outil": "deadline", "params": {"rule_id": PLATEFORME}}])
    assert [x["log_id"] for x in _historique(client, PLATEFORME)] == ["ancien"]
