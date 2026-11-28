"""D-BF16 : ontologie OWL/RDF dans un graphe de connaissances ; concepts, relations et synonymes dans les 8 langues.

Critère du cahier [01] (BF16) : « Les 9 familles de concepts de la section IV.5 sont présentes, reliées aux données de
l'AFI ». Le graphe est construit depuis un instantané enregistré de la base (tests/fixtures/ontologie/, 185 zones,
lots de deux zones) ; le test marqué « plateforme » le construit depuis la vraie base.
"""
import pytest
from rdflib import Literal
from rdflib.namespace import RDF, RDFS, SKOS, XSD

from afifa.ontologie.concepts import IndexConcepts
from afifa.ontologie.controle import FAMILLES, incoherences, interroger
from afifa.ontologie.generer import AFI, construire
from afifa.ontologie.instantane import Instantane

# Les 8 langues d'Afifa en balises BCP 47 (Q11) : tunisien, algérien, libyen en arabizi
HUIT_LANGUES = ["fr", "en", "ar", "de", "tr", "aeb-Latn", "arq-Latn", "ayl-Latn"]


@pytest.fixture(scope="module")
def graphe(racine_module):
    return construire(Instantane.depuis_fichier(racine_module / "tests" / "fixtures" / "ontologie" / "instantane.json"))


@pytest.fixture(scope="module")
def racine_module():
    from pathlib import Path
    return Path(__file__).resolve().parents[2]


@pytest.mark.parametrize("famille", FAMILLES)
def test_chaque_famille_a_des_individus_et_des_libelles_dans_les_8_langues(graphe, famille):
    classe = AFI[famille]
    langues = {l.language for l in graphe.objects(classe, RDFS.label)}
    assert set(HUIT_LANGUES) <= langues, set(HUIT_LANGUES) - langues
    sous_classes = set(graphe.transitive_subjects(RDFS.subClassOf, classe))
    individus = {s for c in sous_classes for s in graphe.subjects(RDF.type, c)}
    assert individus, f"aucun individu dans {famille}"


@pytest.mark.parametrize("famille", FAMILLES)
def test_chaque_famille_est_reliee_aux_donnees_de_l_afi(graphe, famille):
    """Une requête SPARQL par famille, qui passe par les données de l'AFI (zone, lot, code, gouvernorat…)."""
    assert interroger(graphe, famille), famille


def test_les_relations_ont_leurs_libelles(graphe):
    from rdflib.namespace import OWL
    for p in graphe.subjects(RDF.type, OWL.ObjectProperty):
        if str(p).startswith(str(AFI)):
            assert {"fr", "en", "ar", "de", "tr"} <= {l.language for l in graphe.objects(p, RDFS.label)}, p


@pytest.mark.parametrize("mot", ["huilerie", "oil mill", "معصرة", "zit", "Ölmühle", "zeytinyağı fabrikası"])
def test_un_meme_concept_dans_toutes_les_langues(graphe, mot):
    """Synonymes : le mot du visiteur, dans sa langue, mène à la même activité."""
    trouves = IndexConcepts(graphe).chercher(mot)
    assert [c.iri for c in trouves] == [str(AFI.activite_oil_mill)], (mot, trouves)


@pytest.mark.parametrize("mot,attendu", [("ma9sam", "Lot"), ("Grundstück", "Lot"), ("plot", "Lot"),
                                         ("hypothèque", "ServiceAFI"), ("ipotek", "ServiceAFI"),
                                         ("APII", "Organisme"), ("port", "Commodite"), ("Sfax", "Lieu"),
                                         ("zone de développement régional", "Incitation"),
                                         ("piquetage", "Demarche"), ("مشروع", "Projet")])
def test_chaque_famille_se_trouve_par_un_mot(graphe, mot, attendu):
    assert attendu in {c.famille for c in IndexConcepts(graphe).chercher(mot)}, mot


def test_les_8_services_de_l_afi_sont_dans_le_graphe(graphe):
    services = set(graphe.subjects(RDF.type, AFI.ServiceAFI))
    assert len(services) == 8
    assert all((s, AFI.delivrePar, AFI.organisme_AFI) in graphe for s in services)


def test_aucun_prix_surface_ni_statut_dans_le_graphe(graphe):
    """Cahier [01] IV.5 : « les prix, statuts et disponibilités restent lus dans la base de l'AFI »."""
    for s, p, o in graphe:
        assert not any(m in str(p).lower() for m in ("price", "prix", "surface", "area", "statut", "state", "dispo"))
        if isinstance(o, Literal):
            assert o.datatype not in (XSD.decimal, XSD.double, XSD.float, XSD.integer), (s, p, o)


def test_le_graphe_de_l_instantane_est_coherent(graphe):
    assert incoherences(graphe) == []


@pytest.mark.plateforme
def test_l_ontologie_de_la_vraie_base_est_complete_et_coherente():
    g = construire(Instantane.depuis_base())
    assert len(set(g.subjects(RDF.type, AFI.ZoneIndustrielle))) >= 180
    assert len(set(g.subjects(RDF.type, AFI.Gouvernorat))) == 24
    assert len(set(g.subjects(RDF.type, AFI.Lot))) >= 6000
    for famille in FAMILLES:
        assert interroger(g, famille), famille
    assert incoherences(g) == []
    assert len(list(g.objects(None, SKOS.altLabel))) > 300
