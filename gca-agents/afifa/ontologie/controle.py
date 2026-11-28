"""D-BNF19 : le graphe se charge, le raisonneur ne trouve aucune incohérence, une requête SPARQL répond par famille.

Décision Q12 : le raisonneur **owlrl** (OWL 2 RL, en Python, marche sous Windows sans Java) dans les tests, plus des
contrôles codés qu'owlrl ne fait pas (valeur littérale hors de la portée déclarée, individu dans deux familles) ;
**HermiT** (OWL 2 DL complet, Java, via owlready2) quand il est installé, pour la preuve « aucune incohérence ».
Le 28/11, HermiT a trouvé une incohérence qu'owlrl ne voyait pas (texte avec langue pour une portée xsd:string) :
d'où le contrôle des portées ajouté ici.
"""
from __future__ import annotations

import os
import tempfile
from itertools import combinations

import owlrl
from rdflib import Graph, Literal
from rdflib.namespace import OWL, RDF, RDFS, SKOS, XSD

from afifa.ontologie.generer import AFI

FAMILLES = ["Lieu", "Lot", "SecteurActivite", "Commodite", "Demarche", "Incitation", "Organisme", "Projet",
            "ServiceAFI"]
ERREUR_OWLRL = "agent-ont#error"          # fin de l'IRI des messages d'erreur d'owlrl

# Une requête SPARQL par famille : elle relie la famille aux données de l'AFI (D-BF16, D-BNF19)
REQUETES = {
    "Lieu": """SELECT ?zone ?gouvernorat WHERE { ?z a afi:ZoneIndustrielle ; afi:situeDans ?g ; rdfs:label ?zone .
               ?g rdfs:label ?gouvernorat . FILTER(lang(?zone) = "fr" && lang(?gouvernorat) = "fr") }""",
    "Lot": """SELECT ?lot ?zone WHERE { ?l a afi:Lot ; afi:code ?lot ; afi:appartientALaZone ?z . ?z afi:code ?zone }""",
    "SecteurActivite": """SELECT ?activite ?secteur WHERE { ?a a afi:Activite ; afi:relevantDuSecteur ?s ;
               rdfs:label ?activite . ?s rdfs:label ?secteur . FILTER(lang(?activite) = "de" && lang(?secteur) = "fr") }""",
    "Commodite": """SELECT ?zone WHERE { ?z afi:offre afi:commodite_port ; afi:code ?zone }""",
    "Demarche": """SELECT ?etape WHERE { ?e afi:etapeDe afi:demarche_acquisition ; rdfs:label ?etape .
               FILTER(lang(?etape) = "fr") }""",
    "Incitation": """SELECT ?zone ?organisme WHERE { ?z afi:beneficieDe ?i ; afi:code ?zone . ?i a afi:Incitation ;
               afi:accordePar ?o . ?o afi:code ?organisme }""",
    "Organisme": """SELECT ?service WHERE { ?s afi:delivrePar afi:organisme_AFI ; rdfs:label ?service .
               FILTER(lang(?service) = "fr") }""",
    "Projet": """SELECT ?secteur ?zone WHERE { ?p a afi:Projet ; afi:installeSur ?l ; afi:secteurDeclare ?secteur .
               ?l afi:appartientALaZone ?z . ?z afi:code ?zone }""",
    "ServiceAFI": """SELECT ?service WHERE { ?s a afi:ServiceAFI ; skos:altLabel "hypothèque"@fr ;
               rdfs:label ?service . FILTER(lang(?service) = "fr") }""",
}


def interroger(graphe: Graph, famille: str) -> list[tuple]:
    espaces = {"afi": AFI, "rdfs": RDFS, "skos": SKOS}
    return [tuple(str(v) for v in ligne) for ligne in graphe.query(REQUETES[famille], initNs=espaces)]


def _membres(graphe: Graph, famille: str) -> set:
    classes = set(graphe.transitive_subjects(RDFS.subClassOf, AFI[famille]))
    return {s for c in classes for s in graphe.subjects(RDF.type, c)}


def incoherences(graphe: Graph) -> list[str]:
    """Les incohérences trouvées par owlrl et par les contrôles codés ; une liste vide veut dire « cohérent »."""
    motifs: list[str] = []
    # 1. un individu dans deux familles (les 9 familles sont disjointes deux à deux)
    membres = {f: _membres(graphe, f) for f in FAMILLES}
    for a, b in combinations(FAMILLES, 2):
        for x in membres[a] & membres[b]:
            motifs.append(f"{x} est à la fois {a} et {b}")
    # 2. une valeur littérale hors de la portée déclarée de sa propriété (vu par HermiT, pas par owlrl)
    for prop in graphe.subjects(RDF.type, OWL.DatatypeProperty):
        for portee in graphe.objects(prop, RDFS.range):
            for s, valeur in graphe.subject_objects(prop):
                if isinstance(valeur, Literal) and (valeur.datatype or (RDF.langString if valeur.language
                                                                        else XSD.string)) != portee:
                    motifs.append(f"{s} {prop} : « {valeur} » n'est pas un {portee}")
    # 3. owlrl : fermeture OWL 2 RL sur une copie, puis lecture de ses messages d'erreur
    copie = Graph()
    for t in graphe:
        copie.add(t)
    owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(copie)
    motifs += [str(o) for _, p, o in copie if str(p).endswith(ERREUR_OWLRL)]
    return motifs


def hermit(graphe: Graph) -> bool | None:
    """True : HermiT prouve la cohérence ; False : incohérent ; None : HermiT indisponible (owlready2 ou Java)."""
    try:
        import owlready2
    except ImportError:
        return None
    with tempfile.TemporaryDirectory() as dossier:
        chemin = os.path.join(dossier, "afi.nt")
        graphe.serialize(chemin, format="nt", encoding="utf-8")
        monde = owlready2.World()
        onto = monde.get_ontology("file://" + chemin).load()
        try:
            with onto:
                owlready2.sync_reasoner_hermit(monde, infer_property_values=False, debug=0)
        except owlready2.OwlReadyInconsistentOntologyError:
            return False
        except Exception:                                                  # noqa: BLE001 - Java absent, etc.
            return None
        return not list(monde.inconsistent_classes())
