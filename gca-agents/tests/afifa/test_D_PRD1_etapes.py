"""B08 : visite issue des outils, sans chiffres ni coordonnées inventés."""
import json
from types import SimpleNamespace

import pytest

from afifa.communication.contrat import RequeteChat
from commun.contrats import EnveloppeOutil
from commun.llm.factice import outils, texte
from commun.verificateur import TableFaits, formater
from tests.afifa.conftest import PRINCIPAL


@pytest.fixture
def visite(racine):
    def construire(zones=None, langue="fr", memoire=False, choix=()):
        brut = json.loads((racine / "tests/fixtures/plateforme/search_zones_3000.json").read_text(encoding="utf-8"))
        env = EnveloppeOutil.model_validate(brut["reponse"])
        if zones is not None:
            env.data["zones"] = zones
        table = TableFaits()
        table.depuis_enveloppe(env)
        return SimpleNamespace(table=table, enveloppes=[] if memoire else [env],
                               memoire=[env] if memoire else [], langue=SimpleNamespace(code=langue),
                               choix=list(choix))
    return construire


def generer(tour, message):
    from afifa.graphe.etapes import construire_etapes
    return construire_etapes(tour, message)


def test_trois_zones_dans_l_ordre_et_faits_sources(visite):
    t = visite()
    etapes, ids = generer(t, "[[ZONE:931899:nom trompeur]] [[ZONE:931104:Gabes III]] [[ZONE:88888:Gabes]]")
    assert [e["cible"]["code_zone"] for e in etapes] == ["931899", "931104", "88888"]
    assert [e["n"] for e in etapes] == [1, 2, 3]
    for e in etapes:
        code = e["cible"]["code_zone"]
        assert e["mise_en_evidence"] == [{"type": "zone", "id": code, "style": "halo"}]
        assert e["note"] and "trompeur" not in e["note"]
        faits = [f for f in t.table.faits if f.id in ids and f.entite == "zone:" + code]
        assert faits and all(f.source_id and f.date for f in faits)
        for f in faits:
            assert formater(f.valeur, "fr") in e["note"]
    assert etapes[0]["objets"][0]["texte"] == "60 DT/m²"
    assert etapes[2]["objets"] == []
    assert etapes[0]["camera"]["position"] == [35.111004971, 9.399814746]


@pytest.mark.parametrize("coord", [{}, {"lat": None, "lon": 10},
    {"lat": 35, "lon": 10, "location_ok": False}, {"lat": 100, "lon": 10},
    {"lat": True, "lon": 10}, {"lat": float("nan"), "lon": 10}])
def test_pas_de_position_non_fiable(visite, coord):
    t = visite([{"code_zone": "demo", "name_fr": "Démo", "price_m2": 0, **coord}])
    es, _ = generer(t, "[[ZONE:demo:Démo]]")
    assert es[0]["camera"] == {"mode": "cadrer", "zoom": 13, "inclinaison": 0, "duree_ms": 1800}
    assert es[0]["objets"] == [{"type": "etiquette", "texte": "0 DT/m²"}]


@pytest.mark.parametrize("code", ["930904", "931303"])
def test_coordonnees_erronees_connues_meme_ancienne_fixture(visite, code):
    t = visite([{"code_zone": code, "name_fr": "Zone", "lat": 37.1468, "lon": 37.1468}])
    assert "position" not in generer(t, f"[[ZONE:{code}:Zone]]")[0][0]["camera"]


@pytest.mark.parametrize("message", ["Bonjour", "Contactez l'AFI.", "Cours de change", "[[ZONE:inconnu:Faux]]"])
def test_aucune_zone_connue_aucune_etape(visite, message):
    assert generer(visite(), message) == ([], set())


def test_dedoublonnage_plafond_et_choix_sur_derniere(visite):
    t = visite([{"code_zone": str(i), "name_fr": "Zone"} for i in range(7)], choix=["Comparer", "Les pièces"])
    es, _ = generer(t, "[[ZONE:0:Zone]] " + " ".join(f"[[ZONE:{i}:Zone]]" for i in range(7)))
    assert [e["cible"]["code_zone"] for e in es] == list("01234")
    assert all(e["choix"] == [] and e["avancer"] == "auto" for e in es[:-1])
    assert es[-1]["choix"] == t.choix and es[-1]["avancer"] == "choix"


@pytest.mark.parametrize("langue, mot", [("fr", "prix"), ("en", "price"), ("ar", "السعر"), ("de", "prix")])
def test_langue_et_memoire(visite, langue, mot):
    t = visite(langue=langue, memoire=True)
    es, ids = generer(t, "[[ZONE:931104:Gabes III]]")
    assert mot in es[0]["note"] and ids


def test_chaque_nombre_de_note_et_objet_vient_de_sa_zone(visite):
    import re
    t = visite([{"code_zone": "demo", "name_fr": "Démo", "price_m2": 12.5,
                 "lots_available": 7, "largest_available_m2": 1234}])
    es, ids = generer(t, "[[ZONE:demo:Démo]]")
    textes = [es[0]["note"], *[o["texte"] for o in es[0]["objets"]]]
    nombres = set(re.findall(r"\d+(?:[\u202f ,.]\d+)*", " ".join(textes)))
    assert nombres == {"12,5", "7", "1\u202f234"}
    assert {f.valeur for f in t.table.faits if f.id in ids} == {12.5, 7, 1234}


@pytest.mark.parametrize("sans_ia", [False, True])
def test_fil_complet_et_faits_des_notes_meme_absents_du_message(fabriquer, table_attendue, sans_ia):
    t = table_attendue("search_zones_3000")
    balises = " ".join("{" + t.balise_de("zone:" + c) + "}" for c in ["931899", "931104", "88888"])
    scenario = {} if sans_ia else {PRINCIPAL: [outils([("search_zones", {"min_area_m2": 3000, "limit": 5})]), texte(balises)]}
    afifa, _ = fabriquer(scenario)
    r = afifa.repondre(RequeteChat(message="Un terrain de 3000 m²", lang="fr"))
    assert r.verification.ok and r.etapes
    if sans_ia:
        assert r.source == "sans_ia"
    else:
        assert [e["cible"]["code_zone"] for e in r.etapes] == ["931899", "931104", "88888"]
    for e in r.etapes:
        for f in r.faits:
            if f.entite == "zone:" + e["cible"]["code_zone"] and f.chemin.endswith("price_m2"):
                assert formater(f.valeur, "fr") in e["note"]
    assert any(f.chemin.endswith("price_m2") for f in r.faits)


def test_relance_reelle_utilise_zone_details(fabriquer, table_attendue, plateforme_enregistree):
    t = table_attendue("zone_details")
    afifa, faux = fabriquer({PRINCIPAL: [texte("{" + t.balise_de("zone:931208") + "}")]})
    r = afifa.repondre(RequeteChat(message="Et son prix ?", lang="fr", history=[
        {"role": "user", "content": "Un terrain à Nabeul"},
        {"role": "assistant", "content": "[[ZONE:931208:Beni khalled Borj Ettoumi]]"}]))
    assert len(r.etapes) == 1 and "100 DT/m²" in r.etapes[0]["note"]
    assert len(faux.requetes) == 1
    assert [r.url.path for r in plateforme_enregistree.requetes] == ["/tools", "/tools/zone_details"]


def test_api_serialise_les_etapes_et_les_choix(fabriquer, table_attendue):
    from fastapi.testclient import TestClient
    from afifa.api import creer_app
    t = table_attendue("search_zones_3000")
    z = "{" + t.balise_de("zone:931104") + "}"
    afifa, _ = fabriquer({PRINCIPAL: [outils([
        ("search_zones", {"min_area_m2": 3000, "limit": 5}),
        ("poser_question_a_choix", {"question": "Quelle suite ?", "choix": ["Comparer", "Les pièces"]})]), texte(z)]})
    r = TestClient(creer_app(afifa)).post("/carte/chatbot", json={"message": "Un terrain de 3000 m²", "lang": "fr"})
    assert r.status_code == 200
    corps = r.json()
    assert corps["etapes"][-1]["choix"] == ["Comparer", "Les pièces"]
    assert corps["etapes"][-1]["avancer"] == "choix"
    assert "[[CHOIX:Comparer]]" in corps["message"]
    assert corps["action"] == {"ouvrir_zone": "931104"}


def test_un_signalement_de_coordonnees_prime_sur_une_recherche_sans_indicateur(visite):
    t = visite([{"code_zone": "demo", "name_fr": "Démo", "lat": 35, "lon": 10}])
    mauvais = t.enveloppes[0].model_copy(deep=True)
    mauvais.data["zones"][0]["location_ok"] = False
    t.memoire = [mauvais]
    assert "position" not in generer(t, "[[ZONE:demo:Démo]]")[0][0]["camera"]
