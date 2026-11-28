"""Commandes de l'ontologie (B16), depuis gca-agents/ :

    python -m afifa.ontologie generer              # base de l'AFI → var/ontologie/afi.ttl (+ copie datée), contrôlé
    python -m afifa.ontologie generer --depuis tests/fixtures/ontologie/instantane.json
    python -m afifa.ontologie controler            # owlrl + contrôles codés + HermiT s'il est installé
    python -m afifa.ontologie chercher "huilerie"  # le concept d'un mot, dans n'importe quelle langue
    python -m afifa.ontologie interroger           # la requête SPARQL de chaque famille et son nombre de réponses
    python -m afifa.ontologie instantane CHEMIN --zones 930902 931208   # enregistre un instantané pour les tests
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

from rdflib import Graph

from afifa.ontologie.concepts import IndexConcepts
from afifa.ontologie.controle import FAMILLES, hermit, incoherences, interroger
from afifa.ontologie.generer import EXPORT, construire, exporter
from afifa.ontologie.instantane import Instantane


def _graphe(depuis: str | None) -> Graph:
    if depuis is None and EXPORT.exists():
        return Graph().parse(EXPORT, format="turtle")
    return construire(Instantane.depuis_fichier(Path(depuis)) if depuis else Instantane.depuis_base())


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="python -m afifa.ontologie")
    sous = p.add_subparsers(dest="commande", required=True)
    g = sous.add_parser("generer")
    g.add_argument("--depuis", help="instantané JSON au lieu de la base")
    g.add_argument("--sortie", default=str(EXPORT))
    for nom in ("controler", "interroger"):
        sous.add_parser(nom).add_argument("--depuis")
    c = sous.add_parser("chercher")
    c.add_argument("mot")
    c.add_argument("--depuis")
    i = sous.add_parser("instantane")
    i.add_argument("chemin")
    i.add_argument("--zones", nargs="*", default=[], help="garder les lots de ces zones seulement")
    a = p.parse_args(argv)

    if a.commande == "instantane":
        inst = Instantane.depuis_base()
        if a.zones:
            inst = inst.model_copy(update={"lots": [l for l in inst.lots if l.zone in a.zones]})
        inst.enregistrer(Path(a.chemin))
        print(f"instantané écrit : {a.chemin} ({len(inst.zones)} zones, {len(inst.lots)} lots)")
        return 0

    if a.commande == "generer":
        t = time.perf_counter()
        inst = Instantane.depuis_fichier(Path(a.depuis)) if a.depuis else Instantane.depuis_base()
        graphe = construire(inst)
        motifs = incoherences(graphe)
        if motifs:
            print("✗ ontologie incohérente, rien n'est exporté :", *motifs[:10], sep="\n  ")
            return 1
        sortie = exporter(graphe, Path(a.sortie))
        version = sortie.with_name(f"afi_{inst.lu_le:%Y%m%dT%H%M}.ttl")
        version.write_bytes(sortie.read_bytes())                     # version datée : retour possible (D-BNF15)
        from afifa.ontologie.comprendre import lexique, resume
        lex = lexique(graphe)
        lex.enregistrer(sortie.with_name("lexique.json"))                # B17 : lu par Afifa au démarrage
        print(f"lexique : {resume(lex)}")
        print(f"✓ {len(graphe)} triplets, cohérent (owlrl + contrôles), {time.perf_counter() - t:.1f} s → {sortie}")
        return 0

    graphe = _graphe(a.depuis)
    if a.commande == "controler":
        motifs = incoherences(graphe)
        print("owlrl + contrôles :", "cohérent" if not motifs else f"{len(motifs)} incohérence(s)")
        for m in motifs[:20]:
            print("  ✗", m)
        h = hermit(graphe)
        print("HermiT :", {True: "cohérent", False: "INCOHÉRENT", None: "non installé (owlready2 + Java)"}[h])
        return 1 if motifs or h is False else 0
    if a.commande == "interroger":
        for f in FAMILLES:
            lignes = interroger(graphe, f)
            print(f"{f:16} {len(lignes):5} réponse(s)  ex. {lignes[0] if lignes else '—'}")
        return 0
    if a.commande == "chercher":
        concepts = IndexConcepts(graphe).chercher(a.mot)
        for c_ in concepts:
            print(f"{c_.famille} / {c_.classe} : {c_.nom}  ({c_.iri.split('#')[-1]}, trouvé en {c_.langue_trouvee})")
        if not concepts:
            print("aucun concept")
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
