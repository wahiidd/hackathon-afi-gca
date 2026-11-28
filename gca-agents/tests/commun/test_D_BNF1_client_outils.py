"""D-BNF1 : tout chiffre vient des données de l'AFI, par les outils de la plateforme (règle 1 de CLAUDE.md).

Ce que B01 prouve, sans plateforme (réponses enregistrées) :
- les 10 outils (5 d'Afifa, 5 d'Afif, jort_watch partagé) rendent une enveloppe validée par Pydantic,
  avec ses sources datées et ses notes, et un identifiant d'appel pour le vérificateur (B03) ;
- un agent ne peut appeler que ses outils, avec des paramètres valides (barrières de la décision Q26) ;
- une panne ou une réponse inattendue de la plateforme devient une erreur typée, jamais un chiffre inventé.
"""
from datetime import datetime

import httpx
import pytest

from commun.contrats import EnveloppeOutil
from commun.plateforme import (ClientPlateforme, ErreurOutil, OutilNonAutorise, ParametresInvalides,
                               PlateformeIndisponible, ReponsePlateformeInvalide, schema_outil)

URL = "http://127.0.0.1:8800"

LES_10_OUTILS = [
    ("afifa", "search_zones", {"activity": "usine plastique", "near": "Carthage", "limit": 2}),
    ("afifa", "zone_details", {"code_zone": "931208"}),
    ("afifa", "zone_rules", {"code_zone": "931208", "activity": "huilerie"}),
    ("afifa", "exchange_rate", {"currency": "EUR", "amount_tnd": 100000}),
    ("afifa", "jort_watch", {"limit": 3}),
    ("afif", "procedure_for_amount", {"category": "works", "amount_tnd": 500000, "tax": "TTC"}),
    ("afif", "tender_deadlines", {"row_no": 8}),
    ("afif", "late_penalty", {"amount_ht": 100000, "final_amount_ht": 100000, "daily_rate": "1/1000",
                              "days_late": 80}),
    ("afif", "tuneps_notices", {"limit": 2}),
    ("afif", "jort_watch", {"limit": 3}),
]


def _client(plateforme, agent="afifa", **options):
    return ClientPlateforme(agent, url=URL, transport=plateforme.transport(), **options)


@pytest.mark.parametrize("agent, nom, params", LES_10_OUTILS, ids=[f"{a}-{n}" for a, n, _ in LES_10_OUTILS])
def test_les_10_outils_rendent_une_enveloppe_validee(plateforme_enregistree, agent, nom, params):
    enveloppe = _client(plateforme_enregistree, agent).outil(nom, **params)

    assert isinstance(enveloppe, EnveloppeOutil)
    assert enveloppe.tool == nom
    assert enveloppe.sources, "un résultat sans source ne peut pas être cité"
    assert all(s.source_id for s in enveloppe.sources)
    assert enveloppe.appel_id
    assert enveloppe.params == params


def test_les_notes_des_outils_sont_gardees(plateforme_enregistree):
    """Règle 2 de CLAUDE.md : les notes (prix inconnu, règle à confirmer…) sont transmises à l'utilisateur."""
    attendu = plateforme_enregistree.fixtures["search_zones"]["reponse"]["notes"]
    enveloppe = _client(plateforme_enregistree).outil("search_zones", activity="usine plastique", near="Carthage",
                                                      limit=2)
    assert enveloppe.notes == attendu and len(attendu) == 3


def test_les_dates_des_sources_sont_lues(plateforme_enregistree):
    source = _client(plateforme_enregistree).outil("zone_details", code_zone="931208").sources[0]
    assert source.source_id == "afi_dump"
    assert isinstance(source.data_as_of, datetime)


def test_chaque_appel_a_son_identifiant(plateforme_enregistree):
    client = _client(plateforme_enregistree)
    a = client.outil("zone_details", code_zone="931208")
    b = client.outil("zone_details", code_zone="931208")
    assert a.appel_id != b.appel_id


@pytest.mark.parametrize("agent, nom, params", [
    ("afifa", "late_penalty", {"amount_ht": 1, "final_amount_ht": 1, "daily_rate": "1/1000", "days_late": 1}),
    ("afif", "zone_details", {"code_zone": "931208"}),
])
def test_un_agent_n_appelle_que_ses_outils(plateforme_enregistree, agent, nom, params):
    with pytest.raises(OutilNonAutorise):
        _client(plateforme_enregistree, agent).outil(nom, **params)


def test_un_outil_inconnu_est_refuse(plateforme_enregistree):
    with pytest.raises(OutilNonAutorise):
        _client(plateforme_enregistree).outil("supprimer_tout")


@pytest.mark.parametrize("agent, nom, params", [
    ("afifa", "search_zones", {"min_area_m2": "abc"}),          # la plateforme répondrait 500
    ("afifa", "search_zones", {"min_area_m2": -10}),
    ("afifa", "zone_details", {"code_zone": "12"}),
    ("afifa", "zone_details", {"code_zone": "931208", "foo": 1}),
    ("afifa", "zone_details", {}),
    ("afif", "procedure_for_amount", {"category": "routes", "amount_tnd": 1000}),
    ("afif", "procedure_for_amount", {"category": "works", "amount_tnd": -1}),
    ("afif", "tuneps_notices", {"kind": "marché"}),
])
def test_les_parametres_sont_valides_avant_tout_appel(plateforme_enregistree, agent, nom, params):
    with pytest.raises(ParametresInvalides):
        _client(plateforme_enregistree, agent).outil(nom, **params)
    assert not [r for r in plateforme_enregistree.requetes if r.url.path.startswith("/tools/")]


def test_une_erreur_de_la_plateforme_devient_erreur_outil(plateforme_enregistree):
    with pytest.raises(ErreurOutil, match="unknown zone"):
        _client(plateforme_enregistree).outil("zone_details", code_zone="000000")


def test_plateforme_injoignable():
    client = ClientPlateforme("afifa", url="http://127.0.0.1:9", delai_s=2)
    with pytest.raises(PlateformeIndisponible):
        client.outil("zone_details", code_zone="931208")


def test_erreur_500_de_la_plateforme(plateforme_enregistree):
    def panne(requete):
        if requete.url.path == "/tools":
            return plateforme_enregistree(requete)
        return httpx.Response(500, text="Internal Server Error")
    client = ClientPlateforme("afifa", url=URL, transport=httpx.MockTransport(panne))
    with pytest.raises(PlateformeIndisponible):
        client.outil("zone_details", code_zone="931208")


@pytest.mark.parametrize("reponse", [
    {"tool": "zone_details", "data": {"x": 1}, "sources": [], "notes": []},                  # sans source
    {"tool": "autre_outil", "data": {}, "sources": [{"source_id": "afi_dump", "last_success": None,
                                                     "data_as_of": None, "state": "ok"}], "notes": []},
    {"pas": "une enveloppe"},
])
def test_une_reponse_inattendue_est_refusee(plateforme_enregistree, reponse):
    def bizarre(requete):
        if requete.url.path == "/tools":
            return plateforme_enregistree(requete)
        return httpx.Response(200, json=reponse)
    client = ClientPlateforme("afifa", url=URL, transport=httpx.MockTransport(bizarre))
    with pytest.raises(ReponsePlateformeInvalide):
        client.outil("zone_details", code_zone="931208")


def test_le_cache_evite_un_second_appel_puis_expire(plateforme_enregistree):
    maintenant = [1000.0]
    client = _client(plateforme_enregistree, horloge=lambda: maintenant[0], cache_s=60)

    client.outil("zone_details", code_zone="931208")
    client.outil("zone_details", code_zone="931208")
    appels = [r for r in plateforme_enregistree.requetes if r.url.path == "/tools/zone_details"]
    assert len(appels) == 1

    maintenant[0] += 61
    client.outil("zone_details", code_zone="931208")
    appels = [r for r in plateforme_enregistree.requetes if r.url.path == "/tools/zone_details"]
    assert len(appels) == 2


def test_la_liste_des_outils_vient_de_la_plateforme(plateforme_enregistree):
    assert set(_client(plateforme_enregistree, "afif").outils_autorises()) == {
        "procedure_for_amount", "tender_deadlines", "late_penalty", "tuneps_notices", "jort_watch", "deadline",
        "deadline_rules", "onmp_watch"}


def test_schema_d_outil_pour_l_appel_d_outils_du_llm():
    """Décision Q26 : le LLM choisit les outils ; il reçoit leur schéma au format de l'appel d'outils d'Ollama."""
    schema = schema_outil("search_zones")
    assert schema["type"] == "function"
    fonction = schema["function"]
    assert fonction["name"] == "search_zones" and fonction["description"]
    proprietes = fonction["parameters"]["properties"]
    assert proprietes["min_area_m2"]["type"] == "integer"
    assert "code_zone" in schema_outil("zone_details")["function"]["parameters"]["required"]
