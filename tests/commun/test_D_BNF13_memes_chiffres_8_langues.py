"""D-BNF13 (base) : la même question donne les mêmes chiffres dans les 8 langues (100 % sur le jeu de test).

B03 garantit la partie « chiffres » : une même table de faits, remplie dans chacune des 8 langues, donne des
textes qui passent tous le vérificateur et dont les chiffres, une fois lus, sont identiques.
La cohérence des zones proposées d'une langue à l'autre sera prouvée en B11, sur le vrai graphe.
"""
import json

import pytest

from commun.contrats import EnveloppeOutil, ReponseAgent
from commun.verificateur import TableFaits, chiffres_de, remplir, verifier

GABARITS = {
    "fr": "Béni Khalled : {F1} DT/m², {F2} lots libres, jusqu'à {F3} m², à {F4} km.",
    "en": "Béni Khalled: {F1} TND/m², {F2} free plots, up to {F3} m², {F4} km away.",
    "ar": "بني خلاد: {F1} دينار للمتر المربع، {F2} مقسمًا متاحًا، حتى {F3} م²، على بعد {F4} كم.",
    "tn": "Béni Khalled : {F1} DT lel metre, famma {F2} lots fer8in, l'akbar {F3} m², 3la {F4} km.",
    "dz": "Béni Khalled : {F1} DT l'metre, kayen {F2} lots, l'kbir {F3} m², 3la {F4} km.",
    "ly": "Béni Khalled : {F1} DT lel metr, fih {F2} lots, l'akbar {F3} m², 3la {F4} km.",
    "de": "Béni Khalled: {F1} TND/m², {F2} freie Grundstücke, bis zu {F3} m², {F4} km entfernt.",
    "tr": "Béni Khalled: {F1} TND/m², {F2} boş parsel, {F3} m²'ye kadar, {F4} km uzaklıkta.",
}


@pytest.fixture
def zones(racine):
    brut = json.loads((racine / "tests/fixtures/plateforme/search_zones.json").read_text(encoding="utf-8"))
    return EnveloppeOutil.model_validate(brut["reponse"]).model_copy(update={"appel_id": "appel-zones"})


@pytest.fixture
def table(zones):
    t = TableFaits()
    for chemin, libelle in [("zones[0].price_m2", "prix"), ("zones[0].lots_available", "lots libres"),
                            ("zones[0].largest_available_m2", "plus grand lot"), ("zones[0].distance_km", "distance")]:
        t.ajouter(zones, chemin, libelle)
    return t


@pytest.mark.parametrize("langue", sorted(GABARITS))
def test_la_meme_table_passe_dans_chaque_langue(table, zones, langue):
    texte = remplir(GABARITS[langue], table, langue)
    reponse = ReponseAgent(texte=texte, faits=table.faits, notes=zones.notes, source="llm")
    v = verifier(reponse, enveloppes=[zones], message_visiteur="", langue=langue)
    assert v.ok, (langue, v.motifs)


def test_les_chiffres_lus_sont_identiques_dans_les_8_langues(table):
    lus = {langue: chiffres_de(remplir(gabarit, table, langue), langue) for langue, gabarit in GABARITS.items()}
    reference = lus["fr"]
    assert reference == {100, 19, 12530, 36.4}
    assert all(valeurs == reference for valeurs in lus.values()), lus
