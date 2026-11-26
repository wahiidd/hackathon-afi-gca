"""D-BF15 (base) : l'état de chaque source (dernière lecture, échec) est lisible ; règle 2 de CLAUDE.md : chaque
fait est daté. Le back-office (B53) affichera ces états ; B01 les lit et les valide.
"""
from commun.contrats import Controle, EtatSource
from commun.plateforme import ClientPlateforme

URL = "http://127.0.0.1:8800"


def test_l_etat_des_sources_est_lu(plateforme_enregistree):
    etats = ClientPlateforme("afifa", url=URL, transport=plateforme_enregistree.transport()).fraicheur()

    assert etats and all(isinstance(e, EtatSource) for e in etats)
    par_id = {e.source_id: e for e in etats}
    assert par_id["afi_dump"].state == "ok" and not par_id["afi_dump"].a_signaler
    assert par_id["jort"].jamais_chargee and par_id["jort"].a_signaler


def test_les_controles_en_echec_sont_lus(plateforme_enregistree):
    controles = ClientPlateforme("afif", url=URL, transport=plateforme_enregistree.transport()).controles()
    assert controles and all(isinstance(c, Controle) and not c.ok for c in controles)
