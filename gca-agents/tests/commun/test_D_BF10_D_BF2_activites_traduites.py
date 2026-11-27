"""D-BF10, D-BF2 (décision Q31) : une activité traduite par le LLM n'est pas retirée si le visiteur l'a dite.

Le LLM écrit souvent l'activité en français (« usine plastique ») alors que le visiteur l'a écrite en arabe
(« مصنع بلاستيك »). On cherche l'activité dans le vocabulaire de la plateforme (territory.activities et
territory.labels, fr, ar, en, arabizi) : si le visiteur a écrit un libellé de la même activité, elle est gardée.
Sinon, elle est retirée ET l'agent doit demander une précision au visiteur.
"""
import pytest

from commun.config import charger_config
from commun.llm.factice import OllamaFactice, outils
from commun.llm.garde_arguments import garder_appel
from commun.llm.modeles import AppelOutil
from commun.llm.passerelle import Passerelle
from commun.plateforme import schema_outil
from commun.vocabulaire import Vocabulaire

MOTEURS = charger_config(env={}).moteurs


@pytest.fixture
def vocabulaire(racine):
    return Vocabulaire.depuis_fichier(racine / "tests" / "fixtures" / "vocabulaire" / "activites.json")


def _garder(message, activite, vocabulaire, langue="ar"):
    precisions: list[str] = []
    appel, notes = garder_appel(AppelOutil(nom="search_zones", arguments={"activity": activite}),
                                visiteur=message, contexte=message, langue=langue, vocabulaire=vocabulaire,
                                precisions=precisions)
    return appel, notes, precisions


@pytest.mark.parametrize("message, activite", [
    ("عندي مشروع مصنع بلاستيك", "usine plastique"),
    ("نحب نعمل معصرة زيتون في صفاقس", "huilerie"),
    ("n7eb n7ell ma3sra f Sfax", "huilerie"),
    ("I want to build an olive oil mill", "huilerie"),
])
def test_une_activite_traduite_dite_par_le_visiteur_est_gardee(vocabulaire, message, activite):
    appel, notes, precisions = _garder(message, activite, vocabulaire)
    assert appel.arguments == {"activity": activite}, notes
    assert precisions == []


def test_une_activite_differente_de_celle_du_visiteur_est_retiree(vocabulaire):
    """Le visiteur parle d'huilerie ; le LLM écrit « plasturgie » : ce n'est pas la même activité."""
    appel, notes, precisions = _garder("نحب نعمل معصرة زيتون", "plasturgie", vocabulaire)
    assert appel.arguments == {} and notes and precisions == ["activity"]


def test_une_activite_inventee_est_retiree_et_une_precision_est_demandee(vocabulaire):
    appel, notes, precisions = _garder("Je cherche un terrain à Sfax", "huilerie", vocabulaire, langue="fr")
    assert appel.arguments == {} and precisions == ["activity"]


def test_sans_vocabulaire_la_garde_reste_stricte():
    precisions: list[str] = []
    appel, _ = garder_appel(AppelOutil(nom="search_zones", arguments={"activity": "usine plastique"}),
                            visiteur="عندي مشروع مصنع بلاستيك", contexte="", langue="ar", precisions=precisions)
    assert appel.arguments == {} and precisions == ["activity"]


def test_la_passerelle_rend_les_precisions_a_demander(vocabulaire):
    faux = OllamaFactice({MOTEURS.llm.principal.modele: [outils([("search_zones", {"activity": "huilerie",
                                                                                     "governorate": "Sfax"})])]})
    passerelle = Passerelle(MOTEURS, transport=faux.transport())
    decision = passerelle.choisir_outils("agent_outils", [{"role": "user", "content": "Un terrain à Sfax"}],
                                         [schema_outil("search_zones")], langue="fr", vocabulaire=vocabulaire)
    assert decision.appels[0].arguments == {"governorate": "Sfax"}
    assert decision.precisions == ["activity"]


@pytest.mark.plateforme
def test_le_vocabulaire_se_lit_dans_la_base_en_lecture_seule():
    from commun.vocabulaire import charger_vocabulaire
    try:
        vocabulaire = charger_vocabulaire()
    except Exception as e:                                                  # noqa: BLE001
        pytest.skip(f"base de la plateforme injoignable : {type(e).__name__}")
    huilerie = next(a for a in vocabulaire.activites if a.code == "oil_mill")
    assert "معصرة زيتون" in huilerie.libelles and "huilerie" in huilerie.libelles


def test_une_activite_inconnue_du_vocabulaire_est_retiree_avec_une_precision(vocabulaire):
    """Mesure B07 : « projet sardine » est bien dit, mais aucune activité de la plateforme ne correspond ;
    la plateforme répondrait « unknown activity ». Décision Q31 : retirer ET demander une précision."""
    appel, notes, precisions = _garder("3andi projet sardine, n7eb terrain f Sfax", "projet sardine", vocabulaire,
                                       langue="tn")
    assert appel.arguments == {} and precisions == ["activity"]
