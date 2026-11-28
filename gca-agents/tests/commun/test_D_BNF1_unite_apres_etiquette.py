"""B09, D-BNF1 : une étiquette suivie d'une unité qui n'est pas la sienne est refusée.

Essai réel du 27/11 (qwen3:14b) : « dont le plus grand mesure {F2} m² », où {F2} est le nombre de lots libres
(2), et « Il y a {F3} zone trouvée », où {F3} est le plus grand lot (2 909 m²). Le chiffre était bien celui de la
zone, donc le vérificateur le laissait passer, mais la phrase était fausse. On refuse seulement une unité d'une
autre famille (surface, prix, distance, nombre de lots ou de zones), en français, en anglais et en arabe ; une
étiquette sans unité derrière reste permise.
"""
import json

import pytest

from commun.contrats import EnveloppeOutil
from commun.verificateur import TableFaits, controler_gabarit


@pytest.fixture
def t(racine):
    brut = json.loads((racine / "tests" / "fixtures" / "plateforme" / "search_zones.json").read_text(encoding="utf-8"))
    table = TableFaits()
    table.depuis_enveloppe(EnveloppeOutil.model_validate(brut["reponse"]))
    return table


def _g(t, texte):
    z = "{" + t.balise_de("zone:931208") + "}"
    f = {cle: "{" + t.trouver("zone:931208", cle).id + "}" for cle in ("price_m2", "lots_available",
                                                                        "largest_available_m2")}
    return z + " : " + texte.format(prix=f["price_m2"], lots=f["lots_available"], grand=f["largest_available_m2"])


@pytest.mark.parametrize("texte", [
    "{prix} DT/m², {lots} lots libres, plus grand lot {grand} m².",
    "prix {prix} DT/m² ; {lots} lots ; jusqu'à {grand} m2.",
    "السعر {prix} دينار للمتر المربع، {lots} مقاسم شاغرة، أكبر مقسم {grand} متر مربع",
    "{prix} TND per m², {lots} free plots, largest {grand} m².",
    "{lots} lots libres ; le plus grand fait {grand}.",                     # pas d'unité : permis
])
def test_une_etiquette_suivie_de_sa_propre_unite_passe(t, texte):
    assert controler_gabarit(_g(t, texte), t) == []


@pytest.mark.parametrize("texte, fautive", [
    ("{prix} DT/m², 2 lots, dont le plus grand mesure {lots} m².", "lots"),
    ("Il y a {grand} zone trouvée.", "grand"),
    ("Le plus grand lot fait {prix} m².", "prix"),
    ("أكبر مقسم {lots} متر مربع", "lots"),
])
def test_une_etiquette_suivie_d_une_autre_unite_est_refusee(t, texte, fautive):
    motifs = controler_gabarit(_g(t, texte), t)
    cles = {"prix": "price_m2", "lots": "lots_available", "grand": "largest_available_m2"}
    ident = t.trouver("zone:931208", cles[fautive]).id
    assert any(ident in m and "unité" in m for m in motifs), motifs
