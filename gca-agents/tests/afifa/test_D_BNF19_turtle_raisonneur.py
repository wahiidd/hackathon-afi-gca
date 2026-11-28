"""D-BNF19 : OWL 2, faits en RDF, graphe interrogé en SPARQL 1.1, synonymes en libellés avec balise de langue,
export Turtle.

Critère du cahier [01] (BNF19) : « L'export Turtle se charge sans erreur ; le raisonneur OWL ne signale aucune
incohérence ; une requête SPARQL de test répond pour chaque famille de concepts ». Raisonneur : owlrl partout
(décision Q12), HermiT en plus quand owlready2 et Java sont installés (Mac).
"""
import re
from pathlib import Path

import pytest
from rdflib import Graph, Literal
from rdflib.compare import isomorphic
from rdflib.namespace import OWL, RDF, RDFS, SKOS, XSD

from afifa.ontologie.controle import FAMILLES, hermit, incoherences, interroger
from afifa.ontologie.generer import AFI, TBOX, construire, exporter
from afifa.ontologie.instantane import Instantane

INSTANTANE = Path(__file__).resolve().parents[1] / "fixtures" / "ontologie" / "instantane.json"
BCP47 = re.compile(r"^[a-z]{2,3}(-[A-Z][a-z]{3})?$")


@pytest.fixture(scope="module")
def graphe():
    return construire(Instantane.depuis_fichier(INSTANTANE))


def test_l_export_turtle_se_recharge_sans_erreur_et_sans_perte(graphe, tmp_path):
    chemin = exporter(graphe, tmp_path / "afi.ttl")
    relu = Graph().parse(chemin, format="turtle")
    assert len(relu) == len(graphe) and isomorphic(relu, graphe)


def test_la_tbox_est_de_l_owl_2(graphe):
    assert (None, RDF.type, OWL.Ontology) in graphe
    tbox = Graph().parse(TBOX, format="turtle")
    assert len(list(tbox.subjects(RDF.type, OWL.AllDisjointClasses))) >= 1
    for f in FAMILLES:
        assert (AFI[f], RDF.type, OWL.Class) in tbox


def test_le_raisonneur_ne_signale_aucune_incoherence(graphe):
    assert incoherences(graphe) == []


def test_le_raisonneur_detecte_une_incoherence_ajoutee(graphe):
    """La preuve que le contrôle n'est pas vide : un lot qui serait aussi un projet est refusé."""
    faux = Graph()
    for t in graphe:
        faux.add(t)
    faux.add((AFI.lot_essai, RDF.type, AFI.Lot))
    faux.add((AFI.lot_essai, RDF.type, AFI.Projet))
    assert any("Lot" in m and "Projet" in m for m in incoherences(faux))


def test_une_valeur_hors_de_sa_portee_est_detectee(graphe):
    """Le cas trouvé par HermiT le 28/11 (texte avec langue pour une portée xsd:string), qu'owlrl ne voit pas."""
    faux = Graph()
    for t in graphe:
        faux.add(t)
    faux.add((AFI.zone_essai, AFI.code, Literal("930902", lang="fr")))
    assert any("n'est pas un" in m for m in incoherences(faux))


@pytest.mark.parametrize("famille", FAMILLES)
def test_une_requete_sparql_repond_pour_chaque_famille(graphe, famille):
    assert len(interroger(graphe, famille)) >= 1


def test_les_libelles_portent_une_balise_de_langue_bcp47(graphe):
    for prop in (RDFS.label, SKOS.altLabel):
        for _, libelle in graphe.subject_objects(prop):
            assert isinstance(libelle, Literal) and libelle.language and BCP47.match(libelle.language), libelle


def test_les_codes_sont_des_chaines(graphe):
    for _, code in graphe.subject_objects(AFI.code):
        assert code.datatype == XSD.string


def test_hermit_ne_signale_aucune_incoherence(graphe):
    resultat = hermit(graphe)
    if resultat is None:
        pytest.skip("HermiT non installé ici (owlready2 et Java) : preuve faite sur le Mac (note B16)")
    assert resultat is True
