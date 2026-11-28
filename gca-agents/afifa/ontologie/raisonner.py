"""D-BF20 : raisonner sur les relations du graphe pour conseiller, avec l'explication du lien.

Critère du cahier [01] (BF20) : « un projet de pêche oriente vers l'APIA et des zones proches d'un port, avec
l'explication du lien ». Le raisonneur part d'un mot du visiteur, dans n'importe laquelle des 8 langues, trouve le
concept (secteur ou activité), puis suit les relations du graphe par des requêtes SPARQL :

    mot ──désigne──▶ activité ──relève du secteur──▶ secteur ──relève de──▶ organisme (APIA, APII…)
                                                       └──a besoin de──▶ commodité (port…) ◀──proche de── zones

Chaque étape du chemin est rendue avec ses libellés dans la langue du visiteur, pour l'expliquer (réponse du chat,
champ `raisonnement`) et la dessiner (front). Le graphe ne contient aucun chiffre : les prix et les lots libres des
zones proposées viennent ensuite des outils de la plateforme (règle 1). Chaque lien d'un secteur porte sa source.
"""
from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

from pydantic import BaseModel
from rdflib import Graph, Literal, URIRef
from rdflib.namespace import DCTERMS, OWL, RDF, RDFS

from afifa.ontologie.concepts import IndexConcepts
from afifa.ontologie.generer import AFI, EXPORT
from commun.llm.garde_arguments import normaliser

LANGUES = {"tn": "aeb-Latn", "dz": "arq-Latn", "ly": "ayl-Latn"}
DESIGNE = {"fr": "désigne", "en": "means", "ar": "يعني", "de": "bedeutet", "tr": "anlamına gelir"}
MOT = re.compile(r"[^\W_][\w'’]*", re.UNICODE)                 # « Fischerei-Projekt » : deux mots

# La requête du cahier, lisible par l'AFI (rendue avec le conseil, pour la transparence)
REQUETE = """SELECT ?organisme ?commodite ?zone WHERE {
  VALUES ?secteur { %s }
  OPTIONAL { ?secteur afi:relevantDeLOrganisme ?organisme }
  OPTIONAL { ?secteur afi:aBesoinDe ?commodite . OPTIONAL { ?zone afi:procheDe ?commodite %s} }
}"""


class Element(BaseModel):
    id: str                 # nom local dans l'ontologie (ex. « secteur_peche », « organisme_APIA »)
    nom: str                # libellé dans la langue demandée (sinon en français)
    famille: str | None = None
    classe: str | None = None


class Lien(BaseModel):
    de: str
    relation: str
    vers: str
    de_id: str
    vers_id: str


class ZoneConseil(BaseModel):
    code_zone: str
    nom: str
    regional_dev: bool
    proche_de: list[str]    # libellés des commodités utiles dont la zone est proche


class Conseil(BaseModel):
    mot: str                # le mot du visiteur qui a mené au concept
    langue: str
    concept: Element
    secteurs: list[Element]
    organismes: list[Element]
    commodites: list[Element]
    zones: list[ZoneConseil]
    chemin: list[Lien]
    sources: list[str]
    requete: str
    ontologie: str | None   # version du graphe


class Graphe(BaseModel):
    noeuds: list[Element]
    liens: list[Lien]


def _local(iri) -> str:
    return str(iri).split("#")[-1]


class Raisonneur:
    def __init__(self, graphe: Graph):
        self.g = graphe
        self.index = IndexConcepts(graphe)
        self.familles = self.index.familles if hasattr(self.index, "familles") else {}
        onto = next(graphe.subjects(RDF.type, OWL.Ontology), None)
        self.version = str(graphe.value(onto, OWL.versionInfo)) if onto is not None else None

    @classmethod
    def charger(cls, chemin: Path = EXPORT) -> Raisonneur | None:
        return cls(Graph().parse(chemin, format="turtle")) if Path(chemin).exists() else None

    # ------------------------------------------------------------ libellés
    def nom(self, iri, langue: str = "fr") -> str:
        voulues = [LANGUES.get(langue, langue), langue, "fr", "en"]
        libelles = {o.language: str(o) for o in self.g.objects(URIRef(str(iri)), RDFS.label) if isinstance(o, Literal)}
        return next((libelles[l] for l in voulues if l in libelles), next(iter(libelles.values()), _local(iri)))

    def element(self, iri, langue: str) -> Element:
        classe = next((c for c in self.g.objects(URIRef(str(iri)), RDF.type) if str(c).startswith(str(AFI))), None)
        famille = None
        if classe is not None:
            familles = [_local(f) for f in self.g.transitive_objects(classe, RDFS.subClassOf)
                        if str(f).startswith(str(AFI)) and (f, RDF.type, OWL.Class) in self.g]
            famille = familles[-1] if familles else _local(classe)
        return Element(id=_local(iri), nom=self.nom(iri, langue), famille=famille,
                       classe=_local(classe) if classe is not None else None)

    # ------------------------------------------------------------ trouver le concept
    def concepts(self, texte: str) -> list[tuple[str, object]]:
        """(mot du visiteur, concept) pour chaque secteur ou activité nommé dans le texte (groupes de 3 à 1 mots)."""
        mots = MOT.findall(texte)
        vus, trouves = set(), []
        for taille in (3, 2, 1):
            for i in range(len(mots) - taille + 1):
                groupe = " ".join(mots[i:i + taille])
                if len(groupe) < 3:
                    continue
                for c in self.index.chercher(groupe):
                    if c.famille == "SecteurActivite" and c.iri not in vus:
                        vus.add(c.iri)
                        trouves.append((groupe, c))
        return trouves

    def _secteurs(self, iri: URIRef) -> list[URIRef]:
        """Le concept lui-même s'il est un secteur, et le secteur d'une activité."""
        return [iri, *self.g.objects(iri, AFI.relevantDuSecteur)]

    def _gouvernorat(self, nom: str | None) -> URIRef | None:
        if not nom:
            return None
        n = normaliser(nom).strip()
        for g in self.g.subjects(RDF.type, AFI.Gouvernorat):
            if any(normaliser(str(l)).strip() == n for l in self.g.objects(g, RDFS.label)):
                return g
        return None

    # ------------------------------------------------------------ conseiller
    def conseiller(self, texte: str, langue: str = "fr", gouvernorat: str | None = None,
                   zones_max: int = 50) -> Conseil | None:
        for mot, concept in self.concepts(texte):
            iri = URIRef(concept.iri)
            secteurs = self._secteurs(iri)
            gouv = self._gouvernorat(gouvernorat)
            filtre = "; afi:situeDans ?g " if gouv is not None else ""
            requete = REQUETE % (" ".join(f"<{s}>" for s in secteurs), filtre)
            liaisons = {"g": gouv} if gouv is not None else {}
            lignes = list(self.g.query(requete, initNs={"afi": AFI}, initBindings=liaisons))
            organismes = list(dict.fromkeys(l[0] for l in lignes if l[0] is not None))
            commodites = list(dict.fromkeys(l[1] for l in lignes if l[1] is not None))
            if not organismes and not commodites:
                continue
            zones_iri = list(dict.fromkeys(l[2] for l in lignes if l[2] is not None))
            zones = []
            for z in zones_iri:
                code = self.g.value(z, AFI.code)
                if code is None:
                    continue
                zones.append(ZoneConseil(
                    code_zone=str(code), nom=self.nom(z, langue),
                    regional_dev=(z, AFI.beneficieDe, AFI.incitation_regional_dev) in self.g,
                    proche_de=[self.nom(c, langue) for c in commodites if (z, AFI.procheDe, c) in self.g]))
            zones.sort(key=lambda z: (not z.regional_dev, z.nom))
            chemin = [Lien(de=mot, relation=DESIGNE.get(langue, DESIGNE["fr"]), vers=self.nom(iri, langue),
                           de_id="mot", vers_id=_local(iri))]
            for s in secteurs[1:]:
                chemin.append(Lien(de=self.nom(iri, langue), relation=self.nom(AFI.relevantDuSecteur, langue),
                                   vers=self.nom(s, langue), de_id=_local(iri), vers_id=_local(s)))
            porteur = {}
            for s in secteurs:
                for o in self.g.objects(s, AFI.relevantDeLOrganisme):
                    porteur[o] = s
                for c in self.g.objects(s, AFI.aBesoinDe):
                    porteur[c] = s
            for o in organismes:
                s = porteur.get(o, iri)
                chemin.append(Lien(de=self.nom(s, langue), relation=self.nom(AFI.relevantDeLOrganisme, langue),
                                   vers=self.nom(o, langue), de_id=_local(s), vers_id=_local(o)))
            for c in commodites:
                s = porteur.get(c, iri)
                chemin.append(Lien(de=self.nom(s, langue), relation=self.nom(AFI.aBesoinDe, langue),
                                   vers=self.nom(c, langue), de_id=_local(s), vers_id=_local(c)))
                proches = [z for z in zones if self.nom(c, langue) in z.proche_de]
                if proches:
                    chemin.append(Lien(de=self.nom(c, langue), relation=self.nom(AFI.procheDe, langue) + " (zones)",
                                       vers=", ".join(z.nom for z in proches[:3]) + (" …" if len(proches) > 3 else ""),
                                       de_id=_local(c), vers_id="zones"))
            sources = sorted({str(o) for s in secteurs for o in self.g.objects(s, DCTERMS.source)})
            return Conseil(mot=mot, langue=langue, concept=self.element(iri, langue),
                           secteurs=[self.element(s, langue) for s in secteurs],
                           organismes=[self.element(o, langue) for o in organismes],
                           commodites=[self.element(c, langue) for c in commodites], zones=zones[:zones_max],
                           chemin=chemin, sources=sources, requete=requete.strip(), ontologie=self.version)
        return None

    # ------------------------------------------------------------ pour dessiner le graphe (front)
    def voisins(self, id_local: str, langue: str = "fr", limite: int = 40) -> Graphe | None:
        """Le concept et ses voisins directs (relations entre individus, sans lots ni projets), pour le front."""
        iri = AFI[id_local]
        if (iri, None, None) not in self.g and (None, None, iri) not in self.g:
            return None
        ignores = {AFI.Lot, AFI.Projet}
        noeuds = {id_local: self.element(iri, langue)}
        liens = []
        aretes = [(iri, p, o) for p, o in self.g.predicate_objects(iri)] + \
                 [(s, p, iri) for s, p in self.g.subject_predicates(iri)]
        for s, p, o in aretes:
            if not (isinstance(o, URIRef) and str(p).startswith(str(AFI)) and str(o).startswith(str(AFI))):
                continue
            autre = o if s == iri else s
            if any((autre, RDF.type, c) in self.g for c in ignores) or (autre, RDF.type, OWL.Class) in self.g:
                continue
            if len(noeuds) >= limite and _local(autre) not in noeuds:
                continue
            noeuds.setdefault(_local(autre), self.element(autre, langue))
            liens.append(Lien(de=self.nom(s, langue), relation=self.nom(p, langue), vers=self.nom(o, langue),
                              de_id=_local(s), vers_id=_local(o)))
        return Graphe(noeuds=list(noeuds.values()), liens=liens)


@lru_cache(maxsize=1)
def raisonneur_par_defaut() -> Raisonneur | None:
    """Le graphe exporté (var/ontologie/afi.ttl), chargé une seule fois (2 à 3 s)."""
    return Raisonneur.charger()
