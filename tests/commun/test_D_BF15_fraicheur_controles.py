"""D-BF15 (base) : l'état de chaque source (dernière lecture, échec) est lisible ; règle 2 de CLAUDE.md : chaque
fait est daté. Le back-office (B53) affichera ces états ; B01 les lit et les valide.

Les tests ne supposent rien de l'état du jour des données (une source chargée hier peut ne pas l'être aujourd'hui) :
ils lisent les réponses enregistrées, puis contrôlent la logique sur des réponses fabriquées.
"""
import httpx

from commun.contrats import Controle, EtatSource
from commun.plateforme import ClientPlateforme

URL = "http://127.0.0.1:8800"


def test_l_etat_des_sources_enregistre_est_lu(plateforme_enregistree):
    etats = ClientPlateforme("afifa", url=URL, transport=plateforme_enregistree.transport()).fraicheur()
    assert len(etats) == len(plateforme_enregistree.fixtures["fraicheur"]["reponse"])
    assert all(isinstance(e, EtatSource) for e in etats)
    assert {"afi_dump", "jort", "onmp_watch"} <= {e.source_id for e in etats}


def test_source_jamais_chargee_ou_en_panne_est_signalee():
    jamais = EtatSource(source_id="onmp_watch", last_success=None, state="never loaded")
    en_panne = EtatSource(source_id="tia_pages", last_success="2026-11-20T03:10:00+00:00",
                          last_error="HTTP 503", state="failed")
    a_jour = EtatSource(source_id="afi_dump", last_success="2026-11-26T22:18:13+00:00", state="ok")
    assert jamais.jamais_chargee and jamais.a_signaler
    assert not en_panne.jamais_chargee and en_panne.a_signaler
    assert not a_jour.a_signaler


def test_les_controles_enregistres_sont_lus(plateforme_enregistree):
    controles = ClientPlateforme("afif", url=URL, transport=plateforme_enregistree.transport()).controles()
    assert len(controles) == len(plateforme_enregistree.fixtures["controles_echecs"]["reponse"])
    assert all(isinstance(c, Controle) and not c.ok for c in controles)


def test_un_controle_en_echec_est_lu():
    reponse = [{"id": "live_sources_never_loaded", "category": "meta", "severity": "error",
                "description": "Every connected live source has loaded at least once",
                "actual": 12, "op": "=", "expected": 0, "ok": False}]
    transport = httpx.MockTransport(lambda r: httpx.Response(200, json=reponse))
    controles = ClientPlateforme("afif", url=URL, transport=transport).controles()
    assert [(c.id, c.ok, c.actual) for c in controles] == [("live_sources_never_loaded", False, 12)]
