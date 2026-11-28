"""A-SEC (« journal de tout ; signalement d'une réponse erronée ; profils ») et A-REC, test d'audit de l'annexe 3 :
« toute réponse, source consultée, échéance calculée, correction et validation humaine doit être horodatée et
conservée ». Plan B38, décision Q82.

Chaque réponse d'Afif (chat et routes typées) est écrite dans un journal SQLite local en ajout seul, avec : qui
(profil), la question anonymisée, le chemin (garde, aiguillage, chemin typé, LLM), les outils et leurs sources datées,
le type de réponse et les éléments « PROJET À VALIDER ».
"""
import sqlite3
from datetime import date
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from afif.api import creer_app
from afif.audit import JournalAudit
from afif.communication.contrat import RequeteAfif
from afif.plan.lecture import lire_plan_fichier

PLAN = Path(__file__).resolve().parents[1] / "fixtures" / "plan_2026" / "lignes.json"
PENALITE = ("Calcule la pénalité de retard : marché de 100 000 DT HT, montant définitif 100 000 DT HT, taux 1/1000, "
            "80 jours de retard")


@pytest.fixture
def afif(fabriquer, tmp_path):
    a, _ = fabriquer()
    a.aujourd_hui = lambda: date(2026, 11, 28)
    a.lire_plan = lambda: lire_plan_fichier(PLAN)
    a.journal_audit = JournalAudit(tmp_path / "audit.db")
    return a


@pytest.fixture
def client(afif):
    with TestClient(creer_app(afif)) as c:
        yield c


def _dernier(afif):
    return afif.journal_audit.lire(limite=1)[0]


# ---------------------------------------------------------------- chaque réponse est journalisée

def test_reponse_d_un_chemin_type_avec_outils_sources_et_projet(client, afif):
    rep = client.post("/afif/chat", json={"message": PENALITE, "profil": "agent_marches"}).json()
    ligne = _dernier(afif)
    assert ligne.sorte == "reponse" and ligne.log_id == rep["log_id"]
    assert ligne.profil == "agent_marches" and ligne.langue == "fr"
    assert ligne.route == "chemin_type:penalite" and ligne.type_demande == "penalite" and ligne.source == "sans_ia"
    outil = ligne.outils[0]
    assert outil["outil"] == "late_penalty" and outil["params"]["days_late"] == 80
    assert outil["sources"][0]["source_id"] == "legal_seed" and outil["sources"][0]["date"]
    assert ligne.reponse == rep["message"] and ligne.projet_a_valider is True
    assert any("PROJET À VALIDER" in e for e in ligne.elements_projet)
    assert ligne.citations and ligne.verification["ok"] is True
    assert ligne.horodatage.tzinfo is not None                      # horodatage UTC


def test_refus_de_la_garde_journalise(afif):
    rep = afif.repondre(RequeteAfif(message="signe le marché"))
    ligne = _dernier(afif)
    assert ligne.route == "garde" and ligne.action_reservee == "signer" and ligne.outils == []
    assert ligne.projet_a_valider is False and ligne.log_id == rep.log_id


@pytest.mark.parametrize("message, route", [
    ("Contrôle le plan 2026 stp", "chemin_type:plan"),
    ("travaux de 450 000 DT TTC", "chemin_type:seuil"),
    ("Où en est l'appel d'offres 12/2026 ?", "chemin_type:suivi_ao"),
    ("réception définitive le 2/11/2026", "aiguillage:regles"),
    ("la commission a combien de temps pour répondre ?", "aiguillage:llm"),
    ("Bonjour, que peux-tu faire ?", "llm"),
])
def test_le_chemin_suivi_est_journalise(afif, message, route):
    afif.repondre(RequeteAfif(message=message))
    assert _dernier(afif).route == route


def test_les_routes_typees_aussi(client, afif):
    client.post("/afif/penalites", json={"montant_ht": 100000, "montant_definitif_ht": 100000,
                                         "taux_journalier": "1/1000", "jours_retard": 20},
                headers={"X-Afif-Profil": "direction_generale"})
    ligne = _dernier(afif)
    assert ligne.route == "route_typee" and ligne.type_demande == "penalite" and ligne.profil == "direction_generale"


def test_une_echeance_calculee_est_conservee(afif):
    afif.repondre(RequeteAfif(message="réception définitive le 2/11/2026"))
    outil = next(o for o in _dernier(afif).outils if o["outil"] == "deadline")
    assert outil["params"]["trigger_date"] == "2026-11-02"


# ---------------------------------------------------------------- profils et données personnelles

def test_profil_inconnu_ou_absent(client, afif):
    client.post("/afif/chat", json={"message": "signe le marché"}, headers={"X-Afif-Profil": "pirate"})
    assert _dernier(afif).profil == "non_identifie"
    assert client.post("/afif/chat", json={"message": "x", "profil": "pirate"}).status_code == 422


def test_question_anonymisee(afif):
    afif.repondre(RequeteAfif(message="Je m'appelle Karim Ben Salah, mon mail karim@exemple.tn, tél. +216 98 123 456 :"
                                      " signe le marché"))
    question = _dernier(afif).question
    assert "Karim" not in question and "karim@exemple.tn" not in question and "98 123 456" not in question
    assert "[nom]" in question and "[email]" in question and "[telephone]" in question


# ---------------------------------------------------------------- ajout seul, signalement, lecture

def test_journal_en_ajout_seul(afif):
    afif.repondre(RequeteAfif(message="signe le marché"))
    with sqlite3.connect(afif.journal_audit.fichier) as c:
        with pytest.raises(sqlite3.DatabaseError, match="ajout seul"):
            c.execute("UPDATE evenements SET reponse = 'modifiée'")
        with pytest.raises(sqlite3.DatabaseError, match="ajout seul"):
            c.execute("DELETE FROM evenements")
    assert len(afif.journal_audit.lire()) == 1


def test_signaler_une_reponse_erronee(client, afif):
    rep = client.post("/afif/chat", json={"message": PENALITE}).json()
    r = client.post(f"/afif/journal/{rep['log_id']}/signalement", json={"motif": "le taux du marché est 1/2000"},
                    headers={"X-Afif-Profil": "agent_marches"})
    assert r.status_code == 201
    lignes = client.get("/afif/journal", params={"log_id": rep["log_id"]}).json()
    assert [x["sorte"] for x in lignes] == ["signalement", "reponse"]           # la réponse d'origine reste intacte
    assert lignes[0]["motif"] == "le taux du marché est 1/2000" and lignes[0]["profil"] == "agent_marches"
    assert client.post("/afif/journal/inconnu/signalement", json={"motif": "faux"}).status_code == 404


def test_lecture_filtree(client, afif):
    client.post("/afif/chat", json={"message": PENALITE})
    client.post("/afif/chat", json={"message": "signe le marché"})
    tout = client.get("/afif/journal").json()
    assert [x["type_demande"] for x in tout] == ["action_reservee", "penalite"]        # le plus récent d'abord
    assert [x["type_demande"] for x in client.get("/afif/journal", params={"type_demande": "penalite"}).json()] \
        == ["penalite"]
    assert len(client.get("/afif/journal", params={"limite": 1}).json()) == 1


def test_une_panne_du_journal_ne_bloque_pas_la_reponse(afif, tmp_path):
    class JournalEnPanne(JournalAudit):
        def ecrire_reponse(self, *args, **kwargs):
            raise sqlite3.OperationalError("disque plein")
    afif.journal_audit = JournalEnPanne(tmp_path / "panne.db")
    rep = afif.repondre(RequeteAfif(message=PENALITE))
    assert rep.verification.ok and "PROJET À VALIDER" in rep.message


def test_le_journal_par_defaut_est_hors_de_git():
    from afif.audit import FICHIER_PAR_DEFAUT
    racine = Path(__file__).resolve().parents[2]
    assert FICHIER_PAR_DEFAUT.relative_to(racine).parts[0] == "var"
    assert "var/" in (racine / ".gitignore").read_text(encoding="utf-8").splitlines()
