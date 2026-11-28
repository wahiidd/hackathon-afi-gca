"""Trouver le concept d'un mot, dans n'importe laquelle des 8 langues (D-BF16 ; base de B17, recherche par le sens).

    index = IndexConcepts(graphe)
    index.chercher("huilerie")   →  [Concept(iri=…activite_oil_mill, famille="SecteurActivite", nom="huilerie", …)]
    index.chercher("zit")        →  la même activité, par son libellé arabizi
Le mot est comparé aux libellés (rdfs:label) et aux synonymes (skos:altLabel) normalisés : minuscules, sans accents
ni voyelles arabes (commun/llm/garde_arguments.normaliser).
"""
from __future__ import annotations

from dataclasses import dataclass

from rdflib import Graph, Literal
from rdflib.namespace import RDF, RDFS, SKOS

from afifa.ontologie.controle import FAMILLES
from afifa.ontologie.generer import AFI
from commun.llm.garde_arguments import normaliser


@dataclass(frozen=True)
class Concept:
    iri: str
    famille: str
    classe: str
    nom: str                 # libellé français (ou le premier libellé)
    langue_trouvee: str      # balise de langue du libellé qui a répondu


def _forme(texte: str) -> str:
    return " ".join(normaliser(texte).split())


class IndexConcepts:
    def __init__(self, graphe: Graph):
        self.graphe = graphe
        familles = {}
        for f in FAMILLES:
            for c in graphe.transitive_subjects(RDFS.subClassOf, AFI[f]):
                familles[c] = f
        self._famille = familles
        self._index: dict[str, list[tuple]] = {}
        for prop in (RDFS.label, SKOS.altLabel):
            for s, texte in graphe.subject_objects(prop):
                if isinstance(texte, Literal) and ((s, RDF.type, None) in graphe or s in familles):
                    self._index.setdefault(_forme(str(texte)), []).append((s, texte.language or ""))

    def _concept(self, iri, langue: str) -> Concept | None:
        # une classe (« Lot », « ma9sam ») est son propre concept ; un individu, celui de sa classe la plus précise
        classes = [iri] if iri in self._famille else [c for c in self.graphe.objects(iri, RDF.type)
                                                       if c in self._famille]
        if not classes:
            return None
        classe = max(classes, key=lambda c: len(list(self.graphe.transitive_objects(c, RDFS.subClassOf))))
        noms = {l.language: str(l) for l in self.graphe.objects(iri, RDFS.label) if isinstance(l, Literal)}
        nom = noms.get("fr") or next(iter(noms.values()), str(iri))
        return Concept(str(iri), self._famille[classe], str(classe).split("#")[-1], nom, langue)

    def chercher(self, mot: str) -> list[Concept]:
        trouves = []
        for iri, langue in self._index.get(_forme(mot), []):
            if (c := self._concept(iri, langue)) is not None and c.iri not in {t.iri for t in trouves}:
                trouves.append(c)
        return trouves
