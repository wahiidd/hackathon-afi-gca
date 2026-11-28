"""D-BF17 : comprendre une question par son sens, en reliant les mots du visiteur aux concepts de l'ontologie.

Critère du cahier [01] (BF17) : « terrain », « plot », « أرض » et « 9at3a » mènent au même concept. Campagne du 28/11
(docs/campagne_afifa.md) : « Ölmühle », « zeytinyağı fabrikası », « Kunststofffabrik », « Karthago », « Kartaca »
n'étaient pas compris, et la plateforme renvoyait 0 zone, sans note, pour « Ölmühle ». Le lexique tiré de
l'ontologie (afifa/ontologie/comprendre.py) est ajouté au vocabulaire ; la plateforme reçoit toujours son nom à elle.
"""
import json

import pytest

from afifa.communication.contrat import RequeteChat
from afifa.graphe import regles
from afifa.graphe.pipeline import Afifa
from afifa.ontologie.comprendre import Lexique, enrichir, enrichir_si_possible, lexique
from afifa.ontologie.generer import construire
from afifa.ontologie.instantane import Instantane
from afifa.traitement.qualification import arguments_score
from commun.llm.factice import OllamaFactice, outils, texte
from commun.llm.garde_arguments import garder_appel
from commun.llm.modeles import AppelOutil
from commun.llm.passerelle import Passerelle
from commun.plateforme import ClientPlateforme
from tests.afifa.conftest import CONFIG, PRINCIPAL


@pytest.fixture(scope="module")
def lex(racine_module):
    graphe = construire(Instantane.depuis_fichier(racine_module / "tests" / "fixtures" / "ontologie" / "instantane.json"))
    return lexique(graphe)


@pytest.fixture(scope="module")
def racine_module():
    from pathlib import Path
    return Path(__file__).resolve().parents[2]


@pytest.fixture
def voc(vocabulaire, lex):
    return enrichir(vocabulaire, lex)


@pytest.mark.parametrize("message, attendu", [
    ("Ich möchte eine Ölmühle in Sfax eröffnen", {"governorate": "Sfax", "activity": "huilerie"}),
    ("Sfax'ta zeytinyağı fabrikası kurmak istiyorum", {"governorate": "Sfax", "activity": "huilerie"}),
    ("Gerberei in Sousse, ist das möglich?", {"governorate": "Sousse", "activity": "tannerie"}),
])
def test_un_mot_d_une_autre_langue_mene_au_concept_et_au_nom_de_la_plateforme(message, attendu, voc, vocabulaire):
    assert regles.criteres(message, "de", voc) == attendu
    assert "activity" not in regles.criteres(message, "de", vocabulaire)          # avant B17 : pas compris


def test_huilerie_dans_six_langues_et_ecritures_est_la_meme_activite(voc):
    codes = {voc.activite_pour_la_plateforme(m) for m in ("huilerie", "Ölmühle", "zeytinyağı fabrikası", "zit",
                                                           "معصرة", "Olivenölmühle")}
    assert codes <= {"huilerie", "zit", "معصرة"}
    assert voc.activite_pour_la_plateforme("Ölmühle") == "huilerie"


def test_la_garde_envoie_a_la_plateforme_le_nom_qu_elle_connait(voc):
    appel, notes = garder_appel(AppelOutil(nom="search_zones", arguments={"activity": "Ölmühle", "near": "Karthago"}),
                                visiteur="Eine Ölmühle bei Karthago", contexte="Eine Ölmühle bei Karthago",
                                langue="de", vocabulaire=voc)
    assert appel.arguments == {"activity": "huilerie", "near": "Carthage"}
    assert any("ontologie" in n for n in notes)


def test_une_activite_traduite_par_le_modele_est_acceptee_si_le_visiteur_a_dit_un_synonyme(voc):
    appel, _ = garder_appel(AppelOutil(nom="search_zones", arguments={"activity": "huilerie", "governorate": "Sfax"}),
                            visiteur="Ölmühle in Sfax", contexte="Ölmühle in Sfax", langue="de", vocabulaire=voc)
    assert appel.arguments["activity"] == "huilerie"


@pytest.mark.parametrize("message", ["Kann ich eine Kunststofffabrik in Karthago bauen?",
                                     "Kartaca'da plastik fabrikası kurabilir miyim?"])
def test_le_score_comprend_l_allemand_et_le_turc(message, voc):
    assert arguments_score(message, voc) == {"activity": "plasturgie", "place": "Carthage", "limit": 50}


def test_aucun_message_des_etudes_n_est_detourne_avec_le_vocabulaire_enrichi(racine, voc):
    import yaml
    messages = set()

    def parcourir(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if k in ("message", "question") and isinstance(v, str):
                    messages.add(v)
                else:
                    parcourir(v)
        elif isinstance(x, list):
            for v in x:
                parcourir(v)
    for p in [*(racine / "tests" / "jeu_test").rglob("*"), racine / "docs" / "etude_comportement.json",
              racine / "docs" / "etude_conversations.json"]:
        if p.suffix == ".json":
            parcourir(json.loads(p.read_text(encoding="utf-8")))
        elif p.suffix in (".yaml", ".yml"):
            parcourir(yaml.safe_load(p.read_text(encoding="utf-8")))
    assert [m for m in messages if arguments_score(m, voc)] == []


def test_sans_lexique_le_vocabulaire_est_inchange(vocabulaire, tmp_path):
    assert enrichir_si_possible(vocabulaire, tmp_path / "absent.json") is vocabulaire
    assert enrichir_si_possible(None) is None


def test_le_lexique_ne_contient_que_des_mots(lex):
    """Cahier IV.5 : aucun prix, surface ni statut ; seulement des libellés."""
    for a in lex.activites.values():
        assert a.canonique and all(not t.replace(" ", "").isdigit() for t in a.termes)
    assert "Karthago" in lex.lieux["Carthage"] and "Kartaca" in lex.lieux["Carthage"]


def test_le_lexique_se_relit(lex, tmp_path):
    assert Lexique.charger(lex.enregistrer(tmp_path / "lexique.json")) == lex


def _afifa(plateforme_enregistree, voc, scenario):
    faux = OllamaFactice(scenario)
    return Afifa(config=CONFIG, passerelle=Passerelle(CONFIG.moteurs, transport=faux.transport()),
                 plateforme=ClientPlateforme("afifa", url="http://127.0.0.1:8800", delai_s=5,
                                             transport=plateforme_enregistree.transport()),
                 vocabulaire=voc), faux


def test_fil_complet_olmuhle_trouve_les_zones_de_l_huilerie(plateforme_enregistree, voc, table_attendue):
    """Avant B17 : la plateforme recevait « Ölmühle » et renvoyait 0 zone ; maintenant elle reçoit « huilerie »."""
    t = table_attendue("search_zones_huilerie_sfax")
    z = "{" + t.balise_de("zone:931011") + "}"
    afifa, _ = _afifa(plateforme_enregistree, voc, {PRINCIPAL: [
        outils([("search_zones", {"activity": "Ölmühle", "governorate": "Sfax", "limit": 5})]),
        texte(f"In Sfax gibt es die Zone {z}.")]})
    r, tour = afifa.repondre_et_tracer(RequeteChat(message="Ich möchte eine Ölmühle in Sfax eröffnen"))
    assert ("search_zones", {"activity": "huilerie", "governorate": "Sfax", "limit": 5}) in tour.appels
    assert r.verification.ok and "931011" in r.message


def test_fil_complet_le_score_en_allemand(plateforme_enregistree, voc):
    afifa, _ = _afifa(plateforme_enregistree, voc, {PRINCIPAL: [texte("Karthago ist kein Industriegebiet.")]})
    r = afifa.repondre(RequeteChat(message="Kann ich eine Kunststofffabrik in Karthago bauen?", lang="de"))
    assert r.score and r.score["valeur"] == 0 and len(r.alternatives) == 3 and r.verification.ok


def test_critere_du_cahier_terrain_plot_ard_9at3a_menent_au_meme_concept(racine_module):
    """Critère d'acceptation de BF17, mot pour mot (et quelques formes de plus en de, tr, arabizi)."""
    from afifa.ontologie.concepts import IndexConcepts
    graphe = construire(Instantane.depuis_fichier(racine_module / "tests" / "fixtures" / "ontologie" / "instantane.json"))
    index = IndexConcepts(graphe)
    concepts = {m: {c.iri for c in index.chercher(m)} for m in ("terrain", "plot", "أرض", "9at3a", "Grundstück",
                                                                  "arsa", "ardh")}
    assert all(len(v) == 1 for v in concepts.values()) and len(set.union(*concepts.values())) == 1
