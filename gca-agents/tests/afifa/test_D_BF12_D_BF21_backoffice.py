"""D-BF12 : la liste des questions mal comprises pour l'AFI ; D-BF21 : consulter ce qui est appris et l'annuler.

Critères du cahier [01] : BF12 « liste exploitable pour enrichir la base de connaissances » ; BF21 « un ajout annulé
n'est plus utilisé dans les réponses suivantes ». Le back-office est servi par l'API d'Afifa (`/afifa/admin/...`).
"""
import json
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from afifa import apprentissage as ap
from afifa.api import creer_app
from afifa.apprentissage.journal import Question, empreinte
from afifa.backoffice import questions as bo
from afifa.communication.admin import Chemins
from afifa.graphe import regles
from afifa.graphe.pipeline import Afifa
from commun.config import charger_config
from commun.llm.passerelle import Passerelle
from commun.plateforme import ClientPlateforme

ENTETE = {"Authorization": "Bearer change-me-essai"}
T0 = datetime(2026, 11, 28, 9, 0, tzinfo=timezone.utc)


def _q(texte, langue="fr", session="a", signaux=("aucun_outil",), minutes=0):
    return Question(date=T0 + timedelta(minutes=minutes), session=empreinte(session), langue=langue, question=texte,
                    signaux=list(signaux))


QUESTIONS = [
    _q("Zones disponibles ?", session="a"), _q("zones disponibles", session="b", minutes=5),
    _q("nheb ardh f jkendouba", langue="tn", session="c", signaux=("mot_inconnu",), minutes=10),
    _q("chnowa el wra9 lazmin", langue="tn", session="d", minutes=12),
    _q("wesh kayen ard f Gabès bezzaf", langue="dz", session="e", minutes=20),
    _q("Quel temps fera-t-il ?", session="f", minutes=30),
]
BESOINS = [{"date": "2026-11-28T09:40Z", "langue": "fr", "motif": "service_hors_liste",
            "question": "Comment obtenir une attestation de subvention ?"}]


@pytest.fixture
def chemins(tmp_path):
    c = Chemins(questions=tmp_path / "questions.jsonl", besoins=tmp_path / "besoins.jsonl",
                appris=tmp_path / "appris.json",
                references=["Je cherche un terrain de 3000 m² à Sousse", "Lot disponible à Jendouba"])
    c.questions.write_text("\n".join(q.model_dump_json() for q in QUESTIONS), encoding="utf-8")
    c.besoins.write_text("\n".join(json.dumps(b, ensure_ascii=False) for b in BESOINS), encoding="utf-8")
    return c


@pytest.fixture
def client(chemins, vocabulaire, monkeypatch):
    import afifa.ontologie.generer as generer
    monkeypatch.setattr(generer, "EXPORT", chemins.questions.parent / "absent.ttl")   # cycle sans raisonneur (rapide)
    config = charger_config(env={"AFIFA_ADMIN_PASSWORD": "change-me-essai"})
    afifa = Afifa(config=config, passerelle=Passerelle(config.moteurs),
                  plateforme=ClientPlateforme("afifa", url="http://127.0.0.1:8800", delai_s=5), vocabulaire=vocabulaire)
    afifa.vocabulaire_de_base = vocabulaire
    afifa.appliquer_apprentissage(chemins.appris)
    return TestClient(creer_app(afifa, chemins)), afifa


# ---------------------------------------------------------------- D-BF12

def test_les_questions_qui_se_ressemblent_sont_regroupees_et_les_dialectes_viennent_d_abord():
    liste = bo.lister(QUESTIONS, BESOINS)
    assert liste.total == 7 and liste.par_langue == {"fr": 4, "tn": 2, "dz": 1}
    assert [g.dialecte for g in liste.groupes[:3]] == [True, True, True]
    zones = next(g for g in liste.groupes if g.question.lower().startswith("zones"))
    assert zones.nombre == 2 and zones.conversations == 2 and zones.premiere == T0
    assert "service que l'AFI ne propose pas" in next(g for g in liste.groupes if "subvention" in g.question).motifs_libelles


def test_les_filtres_langue_dialectes_et_date():
    assert {g.langue for g in bo.lister(QUESTIONS, BESOINS, dialectes_seulement=True).groupes} == {"tn", "dz"}
    assert [g.langue for g in bo.lister(QUESTIONS, BESOINS, langue="dz").groupes] == ["dz"]
    assert bo.lister(QUESTIONS, BESOINS, depuis=T0 + timedelta(minutes=25)).total == 2


def test_critere_bf12_une_liste_exploitable_en_tableur():
    texte = bo.en_csv(bo.lister(QUESTIONS, BESOINS))
    lignes = texte.splitlines()
    assert lignes[0].startswith("question;langue;dialecte;motifs;nombre") and len(lignes) == 1 + 6
    assert any(l.startswith("nheb ardh f jkendouba;tn;oui;") for l in lignes)


def test_api_questions_et_export_csv(client):
    c, _ = client
    r = c.get("/afifa/admin/questions?dialectes=true", headers=ENTETE)
    assert r.status_code == 200 and {g["langue"] for g in r.json()["groupes"]} == {"tn", "dz"}
    csv = c.get("/afifa/admin/questions.csv", headers=ENTETE)
    assert csv.headers["content-type"].startswith("text/csv") and "attachment" in csv.headers["content-disposition"]
    assert c.get("/afifa/admin/questions").status_code == 401


# ---------------------------------------------------------------- D-BF21 (et BF19 par l'API)

def test_critere_bf21_un_ajout_annule_par_l_agent_n_est_plus_utilise(client, chemins):
    c, afifa = client
    trois = [_q("lot de 2000 m² a jkendouba", session=s, signaux=("mot_inconnu",)) for s in ("x", "y", "z")]
    chemins.questions.write_text("\n".join(q.model_dump_json() for q in trois), encoding="utf-8")
    publies = c.post("/afifa/admin/apprentissage/cycle", headers=ENTETE).json()
    assert [(a["terme"], a["statut"]) for a in publies] == [("jkendouba", "publie")]
    message = "lot de 2000 m² a jkendouba"
    assert regles.criteres(message, "fr", afifa.vocabulaire)["governorate"] == "Jendouba"     # utilisé tout de suite

    vue = c.get("/afifa/admin/apprentissage", headers=ENTETE).json()
    assert vue["resume"]["publie"] == 1 and vue["journal"][0]["evenement"] == "publie"
    assert len(vue["ajouts"][0]["controles"]) == 6

    r = c.post(f"/afifa/admin/apprentissage/{publies[0]['id']}/annuler", headers=ENTETE)
    assert r.status_code == 200 and r.json()["statut"] == "annule"
    assert "governorate" not in regles.criteres(message, "fr", afifa.vocabulaire)             # plus utilisé
    assert c.get("/afifa/admin/apprentissage", headers=ENTETE).json()["journal"][0]["evenement"] == "annule"


def test_les_questions_disent_ce_que_l_apprentissage_en_a_fait(client, chemins):
    c, _ = client
    une = [_q("lot a jkendouba", session="solo", signaux=("mot_inconnu",))]
    chemins.questions.write_text("\n".join(q.model_dump_json() for q in une), encoding="utf-8")
    c.post("/afifa/admin/apprentissage/cycle", headers=ENTETE)
    groupe = next(g for g in c.get("/afifa/admin/questions", headers=ENTETE).json()["groupes"]
                  if "jkendouba" in g["question"])
    assert groupe["apprentissage"][0]["statut"] == "rejete"
    assert groupe["apprentissage"][0]["raison"] == "plusieurs conversations"


def test_annuler_un_ajout_inconnu(client):
    c, _ = client
    assert c.post("/afifa/admin/apprentissage/inconnu/annuler", headers=ENTETE).status_code == 404


def test_le_contrat_du_back_office_est_publie(client):
    c, _ = client
    chemins = c.get("/openapi.json").json()["paths"]
    for p in ("/afifa/admin/questions", "/afifa/admin/questions.csv", "/afifa/admin/apprentissage",
              "/afifa/admin/apprentissage/{id_ajout}/annuler", "/afifa/admin/apprentissage/cycle"):
        assert p in chemins
