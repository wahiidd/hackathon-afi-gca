"""D-BNF1, Q32 : faux rejets trouvés par la première mesure du banc (B07, 27/11/2026), corrigés sans relâcher
la règle « chiffre inventé = rejet ».

1. Un fait texte (numéro d'article « Titre II art. 1 (5) ») permet les chiffres qu'il contient.
2. « not a guaranteed price » n'est pas une promesse ; « price guaranteed » en est une.
3. Rattachement (Q30, « même paragraphe que la balise ») : une ligne de liste SANS balise appartient à la
   dernière balise écrite au-dessus d'elle dans le paragraphe ; une ligne avec sa propre balise reste à part.
4. Un chiffre écrit en clair est accepté s'il est un fait sans entité, ou un fait de l'entité dont la balise est
   dans son bloc : il n'est ni inventé ni mal attribué.
"""
import json

import pytest

from commun.contrats import EnveloppeOutil, ReponseAgent
from commun.verificateur import TableFaits, controler_gabarit, remplir, verifier
from commun.verificateur.sources import promesses_trouvees


def _env(racine, nom):
    brut = json.loads((racine / "tests" / "fixtures" / "plateforme" / f"{nom}.json").read_text(encoding="utf-8"))
    return EnveloppeOutil.model_validate(brut["reponse"])


@pytest.fixture
def zones(racine):
    t = TableFaits()
    t.depuis_enveloppe(_env(racine, "search_zones"))
    return t


def _F(t, e, c):
    return "{" + t.trouver(e, c).id + "}"


def _Z(t, e):
    return "{" + t.balise_de(e) + "}"


def test_les_chiffres_d_un_numero_d_article_sont_permis(racine):
    env = _env(racine, "zone_rules")
    t = TableFaits()
    t.depuis_enveloppe(env)
    article = next(f for f in t.faits if f.chemin.endswith("article"))
    gabarit = f"{_Z(t, 'zone:931208')} : voir l'article {{{article.id}}}."
    assert controler_gabarit(gabarit, t) == []
    texte = remplir(gabarit, t, "fr")
    v = verifier(ReponseAgent(texte=texte, faits=t.faits, notes=env.notes + ["à vérifier sur l'original"]),
                 enveloppes=[env], langue="fr")
    assert v.ok, v.motifs


@pytest.mark.parametrize("texte, promesse", [
    ("This is an indicative conversion and not a guaranteed price.", False),
    ("Ce prix n'est pas garanti.", False),
    ("This price is guaranteed.", True),
    ("Je vous garantis ce prix.", True),
])
def test_une_negation_n_est_pas_une_promesse(texte, promesse):
    assert bool(promesses_trouvees(texte)) is promesse


def test_une_liste_sous_la_ligne_de_sa_zone_lui_appartient(zones):
    t = zones
    gabarit = (f"Beni Khalled ({_Z(t, 'zone:931208')})\n- {_F(t, 'zone:931208', 'price_m2')} DT/m²\n"
               f"- {_F(t, 'zone:931208', 'lots_available')} lots libres")
    assert controler_gabarit(gabarit, t) == []


def test_une_liste_herite_de_la_derniere_balise_pas_d_une_autre(zones):
    t = zones
    faux = (f"{_Z(t, 'zone:931208')} puis {_Z(t, 'zone:930508')} :\n- {_F(t, 'zone:931208', 'price_m2')} DT/m²")
    assert controler_gabarit(faux, t)
    lignes = (f"Les zones :\n- {_Z(t, 'zone:931208')} : {_F(t, 'zone:931208', 'price_m2')} DT/m²\n"
              f"- {_Z(t, 'zone:930508')} : {_F(t, 'zone:931208', 'lots_available')} lots libres")
    assert len(controler_gabarit(lignes, t)) == 1


def test_un_fait_sans_entite_peut_etre_ecrit_en_clair(racine):
    t = TableFaits()
    t.depuis_enveloppe(_env(racine, "exchange_rate"))                  # unit = 1, rate_tnd = 3,3973
    assert controler_gabarit("Le cours est de {" + t.trouver(None, "rate_tnd").id + "} DT pour 1 EUR.", t) == []


def test_un_chiffre_en_clair_de_la_zone_de_son_bloc_est_accepte(zones):
    t = zones
    assert controler_gabarit(f"{_Z(t, 'zone:931208')} : 100 DT/m².", t) == []
    assert controler_gabarit(f"{_Z(t, 'zone:931208')} : 120 DT/m².", t)          # 120 est le prix de l'autre zone
    assert controler_gabarit(f"{_Z(t, 'zone:931208')} : 90 DT/m².", t)           # 90 n'existe nulle part


def test_la_numerotation_d_une_liste_n_est_pas_un_chiffre(zones):
    t = zones
    gabarit = (f"1. {_Z(t, 'zone:931208')} : {_F(t, 'zone:931208', 'price_m2')} DT/m²\n"
               f"2) {_Z(t, 'zone:930508')} : {_F(t, 'zone:930508', 'price_m2')} DT/m²")
    assert controler_gabarit(gabarit, t) == []


def test_le_nombre_de_zones_trouvees_est_un_fait_sans_entite(zones):
    """Q30 : les totaux sont des faits sans entité. « ثلاث مناطق », « 2 zones » viennent alors d'un outil."""
    nombre = zones.trouver(None, "nombre_de_zones")
    assert nombre.valeur == 2
    assert controler_gabarit("J'ai trouvé 2 zones.", zones) == []


def test_le_motif_dit_de_retirer_un_chiffre_qui_ne_vient_d_aucun_outil(zones):
    motifs = controler_gabarit("Le délai est de 4 mois.", zones)
    assert motifs and "retire" in motifs[0]


@pytest.mark.parametrize("annonce", ["Beni Khalled ({Z}) :", "في بنزرت، وجدنا منطقة {Z}:", "Zone {Z} ："])
def test_une_liste_annoncee_par_deux_points_apres_une_ligne_vide_appartient_a_l_annonce(zones, annonce):
    """Mesure finale B07 (qwen3:14b, T-D-BF2-ar-activite-01) : « …منطقة {Z1}: », une ligne vide, puis la liste
    de ses chiffres. Le même texte revenait au second essai : repli sans IA pour un faux rejet."""
    t = zones
    tete = annonce.replace("{Z}", _Z(t, "zone:931208"))
    gabarit = (f"{tete}\n\n- {_F(t, 'zone:931208', 'price_m2')} DT/m²\n"
               f"- {_F(t, 'zone:931208', 'lots_available')} lots libres\n\nUne remarque générale.")
    assert controler_gabarit(gabarit, t) == []


def test_sans_deux_points_le_paragraphe_suivant_reste_a_part(zones):
    t = zones
    gabarit = f"Voici {_Z(t, 'zone:931208')}.\n\n- {_F(t, 'zone:931208', 'price_m2')} DT/m²"
    assert controler_gabarit(gabarit, t)
    faux = f"{_Z(t, 'zone:930508')} :\n\n- {_F(t, 'zone:931208', 'price_m2')} DT/m²"   # liste d'une autre zone
    assert controler_gabarit(faux, t)
