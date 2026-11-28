"""B17 (D-BF17) : l'ontologie au service de la compréhension d'Afifa.

Afifa comprenait avec le vocabulaire de la plateforme seulement (fr, ar, en, arabizi). La campagne du 28/11 a montré
ce qui manquait : « Ölmühle », « zeytinyağı fabrikası », « Kunststofffabrik », « Karthago », « Kartaca » n'étaient
pas compris, et la plateforme renvoyait 0 zone, sans note, pour une activité qu'elle ne connaît pas.

Ici, on tire de l'ontologie un **lexique** compact (activité → tous ses libellés et synonymes, dans toutes les langues ;
lieu → tous ses noms), écrit à côté de l'export Turtle par `python -m afifa.ontologie generer`
(var/ontologie/lexique.json). Au démarrage, Afifa l'ajoute à son vocabulaire (`enrichir`) : les règles et la garde
des arguments comprennent alors ces mots, et le code envoie à la plateforme le nom qu'elle connaît (« huilerie »,
« Carthage »). Rien de chiffré dans le lexique : seulement des mots et des liens (cahier [01] IV.5).
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from pydantic import BaseModel
from rdflib import Graph, Literal
from rdflib.namespace import OWL, RDF, RDFS, SKOS

from afifa.ontologie.generer import AFI, EXPORT
from commun.llm.garde_arguments import normaliser
from commun.vocabulaire import Vocabulaire

LEXIQUE = EXPORT.with_name("lexique.json")


class ActiviteL(BaseModel):
    canonique: str              # le libellé français de l'activité (= name_fr de la plateforme)
    termes: list[str]           # tous les libellés et synonymes, toutes langues


class Lexique(BaseModel):
    version: str | None
    cree_le: datetime
    activites: dict[str, ActiviteL]          # code de la plateforme → termes
    lieux: dict[str, list[str]]              # nom français du lieu → tous ses noms

    @classmethod
    def charger(cls, chemin: Path = LEXIQUE) -> Lexique:
        return cls.model_validate_json(Path(chemin).read_text(encoding="utf-8"))

    def enregistrer(self, chemin: Path = LEXIQUE) -> Path:
        chemin.parent.mkdir(parents=True, exist_ok=True)
        chemin.write_text(self.model_dump_json(indent=1), encoding="utf-8")
        return chemin


def _termes(graphe: Graph, iri) -> list[str]:
    return sorted({str(o) for p in (RDFS.label, SKOS.altLabel) for o in graphe.objects(iri, p)
                   if isinstance(o, Literal) and str(o).strip()})


def _francais(graphe: Graph, iri) -> str | None:
    return next((str(o) for o in graphe.objects(iri, RDFS.label) if isinstance(o, Literal) and o.language == "fr"),
                None)


def lexique(graphe: Graph) -> Lexique:
    activites = {}
    for iri in graphe.subjects(RDF.type, AFI.Activite):
        code, fr = graphe.value(iri, AFI.code), _francais(graphe, iri)
        if code is not None and fr:
            activites[str(code)] = ActiviteL(canonique=fr, termes=_termes(graphe, iri))
    lieux = {}
    for classe in (AFI.Ville, AFI.Gouvernorat):
        for iri in graphe.subjects(RDF.type, classe):
            if fr := _francais(graphe, iri):
                lieux[fr] = _termes(graphe, iri)
    version = graphe.value(next(graphe.subjects(RDF.type, OWL.Ontology), None), OWL.versionInfo)
    return Lexique(version=str(version) if version else None, cree_le=datetime.now(timezone.utc),
                   activites=activites, lieux=lieux)


def enrichir(vocabulaire: Vocabulaire, lex: Lexique) -> Vocabulaire:
    """Une copie du vocabulaire avec, pour chaque activité et chaque lieu, les termes de l'ontologie que la
    plateforme ne connaît pas encore (rangés à part : la plateforme reçoit toujours son libellé à elle)."""
    def connus(textes):
        return {" ".join(normaliser(t).split()) for t in textes}
    activites = []
    for a in vocabulaire.activites:
        l = lex.activites.get(a.code)
        if l is None:
            activites.append(a)
            continue
        deja = connus(a.libelles)
        nouveaux = [t for t in l.termes if " ".join(normaliser(t).split()) not in deja]
        activites.append(a.model_copy(update={"synonymes": nouveaux, "canonique": l.canonique}))
    lieux = []
    par_nom = {" ".join(normaliser(k).split()): v for k, v in lex.lieux.items()}
    for lieu in vocabulaire.lieux:
        termes = par_nom.get(" ".join(normaliser(lieu.cle).split()), [])
        deja = connus([lieu.cle, *lieu.noms])
        lieux.append(lieu.model_copy(update={"synonymes": [t for t in termes
                                                            if " ".join(normaliser(t).split()) not in deja]}))
    return vocabulaire.model_copy(update={"activites": activites, "lieux": lieux})


def enrichir_si_possible(vocabulaire: Vocabulaire | None, chemin: Path = LEXIQUE) -> Vocabulaire | None:
    """Au démarrage d'Afifa : le vocabulaire enrichi si le lexique existe (sinon inchangé, rien ne casse)."""
    if vocabulaire is None or not Path(chemin).exists():
        return vocabulaire
    return enrichir(vocabulaire, Lexique.charger(chemin))


def resume(lex: Lexique) -> str:
    return json.dumps({"activites": len(lex.activites), "lieux": len(lex.lieux),
                       "termes": sum(len(a.termes) for a in lex.activites.values())
                       + sum(len(v) for v in lex.lieux.values())}, ensure_ascii=False)
