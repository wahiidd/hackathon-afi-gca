"""Grille d'évaluation du jury (28/11) pour Afifa : D-GR1 intention, D-GR2 adaptation, D-GR3 périmètre, D-GR4 contexte.

Exemples de la grille :
- « Je cherche un terrain pour installer une usine dans la région de Sousse » : comprendre la recherche ET demander les
  informations manquantes (activité, superficie, budget) ;
- « Résume-moi les étapes sous forme de tableau » ; plus un graphique (histogramme, camembert), demandé par Wahid ;
- « Peux-tu résoudre 2x + 5 = 15 ? » : refuser poliment et rappeler le domaine ;
- « Corriger une information donnée précédemment » et « faire référence à une information déjà mentionnée ».
La plateforme est celle des fixtures enregistrées ; le LLM est factice : un tour écrit par le code ne l'appelle pas.
"""
import json

import pytest

from afifa.communication.contrat import MessageHistorique, RequeteChat
from afifa.graphe.langue import detecter
from afifa.graphe.pipeline import arabiser
from afifa.traitement import perimetre, presentation
from commun.llm.factice import outils, texte
from tests.afifa.conftest import CONFIG, PRINCIPAL

CONTACT = CONFIG.afifa.contact_afi
ZONES = ("Voici des zones : [[ZONE:931011:MENZEL CHEKIR]] et [[ZONE:931900:LASSOUDA]] et "
         "[[ZONE:931402:KAIROUAN II]].")


def _req(message, *historique, lang="auto"):
    h = [MessageHistorique(role=r, content=c) for r, c in historique]
    return RequeteChat(message=message, history=h, lang=lang)


# ---------------------------------------------------------------- D-GR3 : périmètre

def test_critere_de_la_grille_une_equation_est_refusee_poliment_sans_llm(fabriquer):
    afifa, faux = fabriquer({})
    r = afifa.repondre(_req("Peux-tu résoudre 2x + 5 = 15 ?"))
    assert r.langue.code == "fr" and r.intention == "hors_domaine" and faux.requetes == []
    assert "sort de mon domaine" in r.message and "trouver un terrain" in r.message
    assert "[[CHOIX:Je cherche un terrain industriel]]" in r.message and CONTACT.texte in r.message
    assert r.verification.ok and "15" not in r.message.replace(CONTACT.texte, "")


@pytest.mark.parametrize("message, attendu", [
    ("Peux-tu résoudre 2x + 5 = 15 ?", "fr"), ("Can you solve 2x + 5 = 15?", "en"),
    ("ما هي عاصمة فرنسا؟", "ar"), ("Wie wird das Wetter morgen?", "de"),
    ("Quel temps fera-t-il demain à Tunis ?", "fr"), ("Donne-moi une recette de couscous", "fr")])
def test_hors_domaine_dans_la_langue_du_visiteur(fabriquer, message, attendu):
    afifa, faux = fabriquer({})
    r = afifa.repondre(_req(message))
    assert r.intention == "hors_domaine" and r.langue.code == attendu and faux.requetes == []
    assert perimetre.refus(attendu, r.langue.ecriture)[0] in r.message


@pytest.mark.parametrize("message", ["Quel est le prix du terrain à Sfax ?", "Je cherche 3000 m² à Sousse",
                                     "Combien coûte un lot ?", "Quels services propose l'AFI ?",
                                     "J'ai un projet de pêche", "n7eb terrain f Sfax"])
def test_une_question_du_domaine_n_est_jamais_refusee(message):
    assert not perimetre.hors_domaine(message, False)


def test_2x_n_est_plus_de_l_arabizi_mais_n7eb_l_est_toujours():
    assert detecter("Peux-tu résoudre 2x + 5 = 15 ?").code == "fr"
    assert detecter("Je cherche un terrain de 2000 m2 à Sfax").code == "fr"
    assert detecter("n7eb terrain f Sfax").code == "tn" and detecter("3andi projet sardine").code == "tn"


# ---------------------------------------------------------------- D-GR2 : adaptation (tableau, graphique…)

def test_critere_de_la_grille_les_zones_precedentes_en_tableau(fabriquer):
    afifa, faux = fabriquer({})
    r = afifa.repondre(_req("Résume-moi ça sous forme de tableau.", ("user", "terrain industriel"),
                            ("assistant", ZONES)))
    assert faux.requetes == [] and r.verification.ok and r.intention == "presentation"
    assert "| Zone | Prix (DT/m²) | Lots libres | Plus grand lot libre (m²) |" in r.message
    assert r.tableau["colonnes"][0] == "Zone" and len(r.tableau["lignes"]) == 3
    assert [c.replace("\u202f", " ") for c in r.tableau["lignes"][0]] == ["[[ZONE:931011:MENZEL CHEKIR]]", "38", "2",
                                                                       "2 909"]
    assert {f.source_id for f in r.faits} and all(f.valeur is not None for f in r.faits)
    assert len(r.etapes) == 3                                          # la carte montre les zones du tableau


def test_un_histogramme_des_prix_avec_des_valeurs_venues_des_outils(fabriquer):
    afifa, _ = fabriquer({})
    r = afifa.repondre(_req("Fais-moi un histogramme des prix", ("assistant", ZONES)))
    g = r.graphique
    assert g["type"] == "barres" and g["chartjs"]["type"] == "bar" and g["mesure"] == "prix"
    assert g["labels"] == ["MENZEL CHEKIR", "LASSOUDA", "KAIROUAN II"] and g["valeurs"] == [38, 32, 32]
    assert g["unite"] == "DT/m²" and g["source"] and g["chartjs"]["data"]["datasets"][0]["data"] == [38, 32, 32]
    ids = {f.id for f in r.faits}
    assert set(g["faits"]) <= ids                                      # chaque valeur du graphique est un fait cité
    assert r.tableau and "graphique (barres)" in r.message


def test_un_camembert_des_lots_libres_et_en_anglais(fabriquer):
    afifa, _ = fabriquer({})
    r = afifa.repondre(_req("Show me a pie chart of the free plots", ("assistant", ZONES)))
    assert r.graphique["type"] == "camembert" and r.graphique["chartjs"]["type"] == "pie"
    assert r.graphique["valeurs"] == [2, 1, 1] and "Here is the chart (pie)" in r.message


def test_en_arabe_le_tableau_est_en_arabe(fabriquer):
    afifa, _ = fabriquer({})
    r = afifa.repondre(_req("اعرض لي جدولا", ("assistant", ZONES)))
    assert r.tableau["colonnes"][0] == "المنطقة" and r.langue.rtl and r.verification.ok


def test_en_bref_puis_en_detail(fabriquer):
    afifa, _ = fabriquer({})
    court = afifa.repondre(_req("En bref ?", ("assistant", ZONES)))
    assert court.message.startswith("En bref :") and "38 DT/m²" in court.message and court.verification.ok
    detail = afifa.repondre(_req("Plus de détails, s'il vous plaît", ("assistant", ZONES)))
    detail.message = detail.message.replace("\u202f", " ")
    assert "Le détail des zones" in detail.message and "157 909" in detail.message and "sur 21" in detail.message
    assert detail.verification.ok


def test_critere_de_la_grille_les_etapes_d_une_demarche_en_tableau(fabriquer):
    afifa, faux = fabriquer({})
    fiche = afifa.repondre(_req("Acheter un lot (demande d'acquisition)"))          # la fiche du service
    r = afifa.repondre(_req("Résume-moi les étapes sous forme de tableau.", ("assistant", fiche.message)))
    assert faux.requetes == [] and r.verification.ok and r.intention == "service_afi"
    assert r.tableau["colonnes"] == ["Rubrique", "Détail"] and len(r.tableau["lignes"]) >= 6
    assert "| Rubrique | Détail |" in r.message and any("kb_qa" in (s.citation or "") for s in r.sources)


def test_un_tableau_sans_rien_a_presenter_le_dit(fabriquer):
    afifa, faux = fabriquer({})
    r = afifa.repondre(_req("Fais-moi un tableau"))
    assert faux.requetes == [] and "Dites-moi d'abord ce que vous cherchez" in r.message


def test_un_tableau_avec_des_criteres_suit_la_recherche_du_tour(fabriquer):
    afifa, _ = fabriquer({PRINCIPAL: [outils([("search_zones", {"governorate": "Sfax", "limit": 5})]),
                                      texte("Voici les zones de l'AFI à Sfax.")]})
    r = afifa.repondre(_req("Donne-moi un tableau des zones de Sfax"))
    assert r.tableau and r.tableau["lignes"][0][0].startswith("[[ZONE:931011:")
    assert "| Zone |" in r.message and r.verification.ok


def test_lire_la_demande():
    assert presentation.lire("Résume-moi les étapes sous forme de tableau.").format == "tableau"
    assert presentation.lire("Fais un camembert").mesure == "lots"
    assert presentation.lire("Montre une courbe des prix").graphique == "courbe"
    assert presentation.lire("Je cherche un terrain de 3000 m² à Sfax") is None
    assert presentation.lire("الرسم العقاري للمقسم") is None             # « رسم » : le titre foncier


# ---------------------------------------------------------------- D-GR1 : intention et précisions

def test_critere_de_la_grille_sousse_des_zones_et_les_precisions_manquantes(fabriquer):
    afifa, _ = fabriquer({PRINCIPAL: [outils([("search_zones", {"governorate": "Sfax", "limit": 5})]),
                                      texte("Voici les zones de l'AFI à Sfax.")]})
    r = afifa.repondre(_req("Je cherche un terrain pour installer une usine dans la région de Sfax"))
    assert r.intention == "recherche_terrain"
    assert r.message.rstrip().endswith("?") and "activité" in r.message and "surface" in r.message
    assert "budget" in r.message


def test_une_surface_donnee_n_est_pas_redemandee(fabriquer):
    afifa, _ = fabriquer({PRINCIPAL: [outils([("search_zones", {"governorate": "Sfax", "min_area_m2": 3000,
                                                                "limit": 5})]),
                                      texte("Voici les zones de l'AFI à Sfax.")]})
    r = afifa.repondre(_req("Je cherche 3000 m² à Sfax"))
    assert "activité" in r.message and "surface vous faut-il" not in r.message


@pytest.mark.parametrize("message", ["Quelles sont les étapes pour obtenir un terrain ?",
                                     "Comment créer une entreprise industrielle ?"])
def test_une_procedure_generale_mene_a_la_demarche_d_achat(fabriquer, message):
    afifa, faux = fabriquer({})
    r = afifa.repondre(_req(message))
    assert faux.requetes == [] and "[[CHOIX:Acheter un lot (demande d'acquisition)]]" in r.message


# ---------------------------------------------------------------- arabe : « lots libres » laissé en français

def test_arabiser_garde_les_balises():
    assert arabiser("مع 2 lots libres في [[ZONE:1:lots]]") == "مع 2 مقاسم شاغرة في [[ZONE:1:lots]]"


def test_le_contrat_reste_du_json(fabriquer):
    afifa, _ = fabriquer({})
    r = afifa.repondre(_req("Fais un histogramme des prix", ("assistant", ZONES)))
    json.dumps(r.model_dump(mode="json"))


# ---------------------------------------------------------------- D-GR4 : références au contexte

def test_laquelle_est_la_moins_chere_reponse_par_le_code(fabriquer):
    afifa, faux = fabriquer({})
    r = afifa.repondre(_req("Laquelle est la moins chère ?", ("user", "terrain"), ("assistant", ZONES)))
    assert faux.requetes == [] and r.verification.ok
    assert "LASSOUDA" in r.message and "KAIROUAN II" in r.message and "même prix, le plus bas" in r.message
    assert "32 DT/m²" in r.message and "MENZEL CHEKIR" not in r.message


def test_et_la_plus_grande_compare_le_plus_grand_lot_libre(fabriquer):
    afifa, _ = fabriquer({})
    r = afifa.repondre(_req("Et la plus grande ?", ("assistant", ZONES)))
    assert r.message.startswith("Le plus grand lot libre est à [[ZONE:931011:MENZEL CHEKIR]]")


def test_une_comparaison_en_anglais(fabriquer):
    afifa, _ = fabriquer({})
    r = afifa.repondre(_req("Which one has the most free plots?", ("assistant", ZONES)))
    assert r.message.startswith("The zone with the most free plots is [[ZONE:931011:MENZEL CHEKIR]]")


def test_un_compte_de_lots_suivi_d_un_prix_est_refuse():
    """Campagne de la grille (F-1) : « 159 lots libres à partir de 159 DT/m² » (prix inconnu)."""
    from commun.contrats import EnveloppeOutil, SourceOutil
    from commun.verificateur import TableFaits, controler_gabarit
    env = EnveloppeOutil(tool="search_zones", params={}, data={"zones": [{"code_zone": "88888", "name_fr": "Gabes",
                                                                          "lots_available": 159, "price_m2": None}]},
                         sources=[SourceOutil(source_id="afi_dump", state="ok")])
    table = TableFaits()
    table.depuis_enveloppe(env)
    lots = table.trouver("zone:88888", "lots_available").id
    assert any("n'est pas son unité" in m for m in controler_gabarit(
        f"{{Z1}} propose {{{lots}}} lots libres à partir de {{{lots}}} DT/m².", table))
    assert controler_gabarit(f"{{Z1}} propose {{{lots}}} lots libres.", table) == []


def test_arabiser_les_mots_dialectaux_du_modele():
    assert arabiser("يوجد 2 لوت خاليين، واللوت الأكبر") == "يوجد 2 مقاسم شاغرة، والمقسم الأكبر"


def test_le_secours_cherche_avec_les_criteres_de_la_conversation(fabriquer):
    """Campagne de la grille (F-2) : la correction « En fait il me faut 5000 m² », LLM refusé ou en panne."""
    from commun.llm.factice import panne
    from tests.afifa.conftest import CONFIG as C
    afifa, _ = fabriquer({PRINCIPAL: [panne()], C.moteurs.llm.secours.modele: [panne()]})
    r = afifa.repondre(_req("En fait il me faut 3000 m²", ("user", "Je cherche un terrain à Sfax"),
                            ("assistant", "Voici [[ZONE:931011:MENZEL CHEKIR]].")))
    assert r.source == "sans_ia" and "[[ZONE:" in r.message and r.verification.ok


def test_un_nombre_de_lots_ecrit_en_clair_comme_prix_est_refuse():
    """Campagne de la grille (F-1) : le modèle écrivait « 159 DT/m² » en clair (159 = lots libres, prix inconnu)."""
    from afifa.graphe.pipeline import prix_au_m2_faux
    from commun.contrats import EnveloppeOutil, SourceOutil
    from commun.verificateur import TableFaits
    env = EnveloppeOutil(tool="search_zones", params={}, data={"zones": [
        {"code_zone": "88888", "name_fr": "Gabes", "lots_available": 159, "price_m2": None},
        {"code_zone": "931104", "name_fr": "Gabes III", "lots_available": 125, "price_m2": 50}]},
        sources=[SourceOutil(source_id="afi_dump", state="ok")])
    table = TableFaits()
    table.depuis_enveloppe(env)
    assert prix_au_m2_faux("{Z1} : 159 lots libres à partir de 159 DT/m².", table)
    assert prix_au_m2_faux("{Z2} : 50 DT/m², 125 lots libres.", table) == []
    assert prix_au_m2_faux("{Z2} : {F3} DT/m².", table) == []


# ---------------------------------------------------------------- campagne multilingue du 28/11

def test_en_tunisien_le_tableau_est_en_darija(fabriquer):
    afifa, _ = fabriquer({})
    r = afifa.repondre(_req("a3melhom fi tableau", ("user", "n7eb terrain f Sfax"), ("assistant", ZONES)))
    assert r.langue.code == "tn" and r.message.startswith("Hedha el tableau") and r.tableau["colonnes"][1] == "Soum (DT/m²)"


def test_en_libyen_la_comparaison_est_en_darija(fabriquer):
    afifa, _ = fabriquer({})
    r = afifa.repondre(_req("shni el arkhas?", ("user", "nabi ardh f Sfax"), ("assistant", ZONES)))
    assert r.langue.code == "ly" and "El zones hedhom kif kif fel soum" in r.message


@pytest.mark.parametrize("historique, message, attendu", [
    ("I'm looking for land in Sfax", "No, rather in Gabes", "en"),
    ("Ich suche ein Grundstück in Sfax", "Nein, lieber in Gabès", "de"),
    ("Sfax'ta arsa arıyorum", "Hayır, Gabès'te olsun", "tr"),
    ("I'm looking for land in Sousse", "Put them in a table", "en")])
def test_une_relance_courte_garde_la_langue_de_la_conversation(historique, message, attendu):
    assert detecter(message, "auto", [{"role": "user", "content": historique}]).code == attendu


def test_une_correction_apres_des_zones_cherche_meme_si_le_modele_pose_une_question(fabriquer):
    """Campagne multilingue (ly-correction) : « la, f Gabès » après Sfax ; le modèle reposait la question du projet."""
    afifa, _ = fabriquer({PRINCIPAL: [texte("Quelle est votre activité ?"), texte("Voici les zones de Sfax.")]})
    _, tour = afifa.repondre_et_tracer(_req("Non, plutôt à Sfax", ("user", "Je cherche un terrain à Sousse"),
                                            ("assistant", "Voici [[ZONE:930607:ENNFIDHA II]].")))
    assert ("search_zones", {"governorate": "Sfax"}) in [(n, {k: v for k, v in a.items()})
                                                                    for n, a in tour.appels]


def test_la_page_de_test_est_servie_par_afifa(fabriquer):
    from fastapi.testclient import TestClient
    from afifa.api import creer_app
    afifa, _ = fabriquer({})
    r = TestClient(creer_app(afifa)).get("/afifa/demo")
    assert r.status_code == 200 and "Afifa — page de test" in r.text and "/afifa/chat" in r.text
    assert "http" not in r.text.split("<script>")[1].replace("http-equiv", "")     # aucune ressource externe


def test_le_singulier_apres_un():
    from afifa.graphe.pipeline import accorder
    assert accorder("[[ZONE:1:Kondar 2]] : 1 lots libres ; [[ZONE:2:X]] : 21 lots libres, 1 001 lots") == \
        "[[ZONE:1:Kondar 2]] : 1 lot libre ; [[ZONE:2:X]] : 21 lots libres, 1 001 lots"
    assert accorder("1 free plots") == "1 free plot" and accorder("1 lots fer8in") == "1 lot fer8"


def test_une_question_generale_du_modele_est_remplacee_par_la_question_precise(fabriquer):
    """Campagne du 28/11 (I-1) : « Souhaitez-vous plus d'informations ? » remplaçait la question sur ce qui manque."""
    afifa, _ = fabriquer({PRINCIPAL: [outils([("search_zones", {"governorate": "Sfax", "limit": 5})]),
                                      texte("Voici les zones de l'AFI à Sfax.\n\nSouhaitez-vous plus d'informations ?")]})
    r = afifa.repondre(_req("Je cherche un terrain pour installer une usine dans la région de Sfax"))
    assert "Souhaitez-vous plus d'informations" not in r.message and "quelle est l'activité de votre projet" in r.message
