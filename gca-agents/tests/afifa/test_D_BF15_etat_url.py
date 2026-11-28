"""D-BF15 : l'état de chaque source pour l'agent de l'AFI ; relance.

Critère du cahier [01] (BF15) : « une URL en panne est visible et sa relance fonctionne ». L'état enregistré vient de
la plateforme réelle du 28/11 (tests/fixtures/backoffice/etat_plateforme_28-11.json) : jort et afi_map en échec,
tender_step et lot_status jamais lues.
"""
import copy
import json
from datetime import datetime, timezone

import httpx
import pytest
from fastapi.testclient import TestClient

from afifa.api import creer_app
from afifa.backoffice import sources as bo
from afifa.graphe.pipeline import Afifa
from commun.config import charger_config
from commun.contrats import Controle, EtatSource
from commun.llm.passerelle import Passerelle
from commun.plateforme import ClientPlateforme


@pytest.fixture
def etat_reel(racine):
    return json.loads((racine / "tests" / "fixtures" / "backoffice" / "etat_plateforme_28-11.json").read_text(
        encoding="utf-8"))


class FaussePlateforme:
    """Rejoue l'état enregistré ; `POST /run/<id>` remet la source à jour (la relance a marché)."""
    def __init__(self, etat):
        self.etat = copy.deepcopy(etat)
        self.relances: list[str] = []

    def __call__(self, requete: httpx.Request) -> httpx.Response:
        chemin = requete.url.path
        if requete.method == "POST" and chemin.startswith("/run/"):
            sid = chemin.removeprefix("/run/")
            if sid not in {s["source_id"] for s in self.etat["freshness"]}:
                return httpx.Response(404, json={"detail": sid})
            self.relances.append(sid)
            for s in self.etat["freshness"]:
                if s["source_id"] == sid:
                    s.update(state="ok", last_success=datetime.now(timezone.utc).isoformat(), last_error=None)
            return httpx.Response(200, json={"source": sid, "status": "ok", "rows": 12})
        if chemin == "/freshness":
            return httpx.Response(200, json=self.etat["freshness"])
        if chemin == "/jobs":
            return httpx.Response(200, json=self.etat["jobs"])
        if chemin == "/checks":
            return httpx.Response(200, json=self.etat["checks_failed"])
        return httpx.Response(404, json={"detail": chemin})


def _client(etat, mot_de_passe="change-me-essai"):
    fausse = FaussePlateforme(etat)
    config = charger_config(env={"AFIFA_ADMIN_PASSWORD": mot_de_passe} if mot_de_passe else {})
    plateforme = ClientPlateforme("afifa", url="http://127.0.0.1:8800", delai_s=5, transport=httpx.MockTransport(fausse))
    afifa = Afifa(config=config, passerelle=Passerelle(config.moteurs), plateforme=plateforme)
    return TestClient(creer_app(afifa)), fausse


ENTETE = {"Authorization": "Bearer change-me-essai"}


def test_les_etats_sont_classes_comme_l_agent_de_l_afi_les_lit(etat_reel):
    etats = {e["source_id"]: bo.etat(EtatSource.model_validate(e)) for e in etat_reel["freshness"]}
    assert etats["jort"] == etats["afi_map"] == "echec_derniere_lecture"
    assert etats["tender_step"] == etats["lot_status"] == "jamais_lue"
    assert etats["apii_pages"] == "a_jour"


def test_le_tableau_montre_d_abord_les_pannes_avec_une_erreur_lisible(etat_reel):
    t = bo.tableau([EtatSource.model_validate(e) for e in etat_reel["freshness"]],
                   {j["source"]: j["next_run"] for j in etat_reel["jobs"]},
                   [Controle.model_validate(c) for c in etat_reel["checks_failed"]], agent=None)
    assert [s.id for s in t.sources[:2]] == ["afi_map", "jort"]
    jort = next(s for s in t.sources if s.id == "jort")
    assert jort.erreur.startswith("ValueError: IORT") and "Traceback" not in jort.erreur
    assert t.resume["echec_derniere_lecture"] == 2 and t.resume["jamais_lue"] == 2
    assert t.controles_en_echec[0].id == "live_sources_last_run_failed"
    assert next(s for s in t.sources if s.id == "afi_map").prochaine_lecture


def test_critere_bf15_une_url_en_panne_est_visible_et_sa_relance_fonctionne(etat_reel):
    client, fausse = _client(etat_reel)
    tableau = client.get("/afifa/admin/sources?tous=true", headers=ENTETE).json()
    assert next(s for s in tableau["sources"] if s["id"] == "afi_map")["etat"] == "echec_derniere_lecture"
    r = client.post("/afifa/admin/sources/afi_map/relancer?attendre=true", headers=ENTETE)
    assert r.status_code == 202 and fausse.relances == ["afi_map"] and r.json()["relance"]["statut"] == "terminee"
    apres = next(s for s in client.get("/afifa/admin/sources?tous=true", headers=ENTETE).json()["sources"]
                 if s["id"] == "afi_map")
    assert apres["etat"] == "a_jour" and apres["relance"]["statut"] == "terminee"


def test_une_relance_longue_ne_bloque_pas_l_ecran(etat_reel):
    """28/11 : la relance réelle d'afi_map a dépassé 120 s (site injoignable) ; la route répond tout de suite."""
    import threading
    feu = threading.Event()

    class Lente(FaussePlateforme):
        def __call__(self, requete):
            if requete.method == "POST":
                feu.wait(5)                                   # la plateforme relit encore la source
            return super().__call__(requete)
    config = charger_config(env={"AFIFA_ADMIN_PASSWORD": "change-me-essai"})
    plateforme = ClientPlateforme("afifa", url="http://127.0.0.1:8800", delai_s=5,
                                  transport=httpx.MockTransport(Lente(etat_reel)))
    client = TestClient(creer_app(Afifa(config=config, passerelle=Passerelle(config.moteurs), plateforme=plateforme)))
    r = client.post("/afifa/admin/sources/jort/relancer", headers=ENTETE)
    assert r.status_code == 202 and r.json()["relance"]["statut"] == "en_cours"
    jort = next(s for s in client.get("/afifa/admin/sources", headers=ENTETE).json()["sources"] if s["id"] == "jort")
    assert jort["relance"]["statut"] == "en_cours"
    feu.set()


def test_par_defaut_seulement_les_sources_d_afifa(etat_reel):
    client, _ = _client(etat_reel)
    ids = {s["id"] for s in client.get("/afifa/admin/sources", headers=ENTETE).json()["sources"]}
    afifa = {e["source_id"] for e in etat_reel["freshness"] if not e["agents"] or "afifa" in e["agents"]}
    assert ids == afifa and len(ids) < len(etat_reel["freshness"])


def test_une_source_inconnue_n_est_pas_relancee(etat_reel):
    client, fausse = _client(etat_reel)
    assert client.post("/afifa/admin/sources/inconnue/relancer", headers=ENTETE).status_code == 404
    assert fausse.relances == []


@pytest.mark.parametrize("entete, code", [({}, 401), ({"Authorization": "Bearer faux"}, 401)])
def test_le_back_office_exige_le_mot_de_passe(etat_reel, entete, code):
    client, fausse = _client(etat_reel)
    assert client.get("/afifa/admin/sources", headers=entete).status_code == code
    assert client.post("/afifa/admin/sources/jort/relancer", headers=entete).status_code == code
    assert fausse.relances == []


def test_sans_mot_de_passe_configure_le_back_office_reste_ferme(etat_reel):
    client, _ = _client(etat_reel, mot_de_passe=None)
    assert client.get("/afifa/admin/sources", headers=ENTETE).status_code == 503


def test_le_front_de_la_carte_peut_appeler_l_api(etat_reel):
    client, _ = _client(etat_reel)
    r = client.options("/afifa/admin/sources", headers={"Origin": "http://localhost:5173",
                                                        "Access-Control-Request-Method": "GET",
                                                        "Access-Control-Request-Headers": "Authorization"})
    assert r.headers.get("access-control-allow-origin") == "http://localhost:5173"


def test_le_contrat_est_publie_pour_le_front(etat_reel):
    client, _ = _client(etat_reel)
    chemins = client.get("/openapi.json").json()["paths"]
    assert "/afifa/admin/sources" in chemins and "/afifa/admin/sources/{source_id}/relancer" in chemins
