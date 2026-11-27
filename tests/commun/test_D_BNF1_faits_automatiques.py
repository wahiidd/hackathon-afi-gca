"""D-BNF1 (décision Q30) : les faits sont déclarés automatiquement depuis les résultats des outils.

Chaque valeur renvoyée par un outil devient un fait étiqueté, rattaché à son entité (zone, lot). Le LLM écrit
l'étiquette du fait près de la balise de son entité : même paragraphe, ou même ligne d'un tableau. Le prix de la
zone 2 ne peut donc pas être écrit sous la zone 1. Les faits sans entité (taux de change, totaux) sont libres.
Un chiffre écrit en clair dans le gabarit, au lieu de son étiquette, est refusé (sauf s'il vient du visiteur).
"""
import json

import pytest

from commun.contrats import EnveloppeOutil
from commun.verificateur import TableFaits, controler_gabarit, remplir


def _enveloppe(racine, nom) -> EnveloppeOutil:
    brut = json.loads((racine / "tests" / "fixtures" / "plateforme" / f"{nom}.json").read_text(encoding="utf-8"))
    return EnveloppeOutil.model_validate(brut["reponse"]).model_copy(update={"appel_id": f"appel-{nom}"})


@pytest.fixture
def table(racine):
    t = TableFaits()
    t.depuis_enveloppe(_enveloppe(racine, "search_zones"))         # 931208 (100 DT/m²) et 930508 (120 DT/m²)
    return t


def _etiquette(table, entite, cle):
    return "{" + table.trouver(entite, cle).id + "}"


def _balise(table, entite):
    return "{" + table.balise_de(entite) + "}"


# ---------------------------------------------------------------- la déclaration automatique

def test_chaque_chiffre_d_une_zone_devient_un_fait_rattache_a_sa_zone(table):
    prix = table.trouver("zone:931208", "price_m2")
    assert (prix.valeur, prix.unite, prix.entite) == (100, "DT/m²", "zone:931208")
    assert table.trouver("zone:930508", "price_m2").valeur == 120
    assert table.trouver("zone:931208", "largest_available_m2").valeur == 12530


def test_les_identifiants_et_les_coordonnees_ne_sont_pas_des_faits(table):
    cles = {f.chemin.rsplit(".", 1)[-1] for f in table.faits}
    assert not cles & {"code_zone", "lat", "lon", "lot_id"}
    assert all(not isinstance(f.valeur, bool) for f in table.faits)


def test_une_valeur_absente_n_est_pas_un_fait(table):
    assert all(f.valeur is not None for f in table.faits)


def test_chaque_zone_a_une_balise_que_le_llm_peut_ecrire(table):
    texte = remplir(_balise(table, "zone:931208"), table, "fr")
    assert texte == "[[ZONE:931208:Beni khalled Borj Ettoumi]]"


def test_les_faits_sont_presentes_au_llm_groupes_par_zone(table):
    texte = table.pour_llm()
    assert "Beni khalled Borj Ettoumi" in texte and _balise(table, "zone:931208") in texte
    assert _etiquette(table, "zone:931208", "price_m2") in texte


def test_les_lots_d_une_zone_sont_rattaches_a_leur_lot(racine):
    t = TableFaits()
    t.depuis_enveloppe(_enveloppe(racine, "zone_details"))
    surface = t.trouver("lot:5135", "area_lotted_m2")
    assert surface.valeur == 12530 and t.trouver("zone:931208", "price_m2").valeur == 100


def test_un_fait_sans_entite_est_libre(racine):
    t = TableFaits()
    t.depuis_enveloppe(_enveloppe(racine, "exchange_rate"))
    assert t.faits and all(f.entite is None for f in t.faits)
    gabarit = "Au cours du jour : {" + t.faits[0].id + "}."
    assert controler_gabarit(gabarit, t) == []


# ---------------------------------------------------------------- le rattachement

def test_un_fait_ecrit_pres_de_la_balise_de_sa_zone_passe(table):
    gabarit = (f"{_balise(table, 'zone:931208')} : {_etiquette(table, 'zone:931208', 'price_m2')} DT/m².\n\n"
               f"{_balise(table, 'zone:930508')} : {_etiquette(table, 'zone:930508', 'price_m2')} DT/m².")
    assert controler_gabarit(gabarit, table) == []


def test_le_prix_de_la_zone_2_sous_la_zone_1_est_refuse(table):
    gabarit = f"{_balise(table, 'zone:931208')} : {_etiquette(table, 'zone:930508', 'price_m2')} DT/m²."
    motifs = controler_gabarit(gabarit, table)
    assert motifs and "Sidi Achour" in motifs[0]          # le nom, pas l'identifiant (le LLM le recopiait)


def test_un_fait_de_zone_sans_aucune_balise_est_refuse(table):
    assert controler_gabarit(f"Le m² y coûte {_etiquette(table, 'zone:931208', 'price_m2')} DT.", table)


def test_la_meme_ligne_d_un_tableau_suffit(table):
    gabarit = ("| Zone | Prix (DT/m²) |\n|---|---|\n"
               f"| {_balise(table, 'zone:931208')} | {_etiquette(table, 'zone:931208', 'price_m2')} |\n"
               f"| {_balise(table, 'zone:930508')} | {_etiquette(table, 'zone:930508', 'price_m2')} |")
    assert controler_gabarit(gabarit, table) == []
    inverse = ("| Zone | Prix |\n|---|---|\n"
               f"| {_balise(table, 'zone:931208')} | {_etiquette(table, 'zone:930508', 'price_m2')} |\n"
               f"| {_balise(table, 'zone:930508')} | {_etiquette(table, 'zone:931208', 'price_m2')} |")
    assert len(controler_gabarit(inverse, table)) == 2


def test_un_chiffre_ecrit_en_clair_au_lieu_de_son_etiquette_est_refuse(table):
    gabarit = f"{_balise(table, 'zone:931208')} : 120 DT/m²."
    assert any("étiquette" in m for m in controler_gabarit(gabarit, table))


def test_un_chiffre_du_visiteur_peut_etre_ecrit_en_clair(table):
    gabarit = f"Pour vos 3000 m², {_balise(table, 'zone:931208')} a un lot de " \
              f"{_etiquette(table, 'zone:931208', 'largest_available_m2')} m²."
    assert controler_gabarit(gabarit, table, message_visiteur="Je cherche 3000 m2") == []


def test_une_etiquette_inconnue_est_refusee(table):
    assert any("F99" in m for m in controler_gabarit("Prix : {F99} DT.", table))


def test_les_numeros_d_article_et_les_dates_citees_sont_des_faits(racine):
    t = TableFaits()
    t.depuis_enveloppe(_enveloppe(racine, "zone_rules"))
    cles = {f.chemin.rsplit(".", 1)[-1] for f in t.faits}
    assert "article" in cles


def test_une_sous_ligne_de_liste_appartient_a_la_ligne_de_sa_zone(table):
    """Essai réel : le LLM écrit la zone, puis ses chiffres en sous-liste indentée. C'est la même entrée."""
    gabarit = (f"- {_balise(table, 'zone:931208')} :\n  - {_etiquette(table, 'zone:931208', 'price_m2')} DT/m²\n"
               f"- {_balise(table, 'zone:930508')} :\n  - {_etiquette(table, 'zone:930508', 'price_m2')} DT/m²")
    assert controler_gabarit(gabarit, table) == []
    inverse = (f"- {_balise(table, 'zone:931208')} :\n  - {_etiquette(table, 'zone:930508', 'price_m2')} DT/m²\n"
               f"- {_balise(table, 'zone:930508')} :\n  - {_etiquette(table, 'zone:931208', 'price_m2')} DT/m²")
    assert len(controler_gabarit(inverse, table)) == 2
