"""Commandes de l'apprentissage (B19), depuis gca-agents/ : voir afifa/apprentissage/__init__.py."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path


def _vocabulaires():
    from afifa.apprentissage import appliquer, charger
    from afifa.ontologie.comprendre import enrichir_si_possible
    from commun.vocabulaire import charger_vocabulaire
    avant = enrichir_si_possible(charger_vocabulaire())
    return avant, appliquer(avant, charger().publies())


def rapport_mesure(res: dict, publies: list, n: int) -> str:
    """D-BNF17 : le tableau avant / après, langue par langue, sur le même jeu de questions."""
    from datetime import datetime
    l = [f"# Gain de l'apprentissage ({datetime.now():%d/%m/%Y %H:%M})", "",
         f"Jeu de questions : {n} questions réelles notées comme mal comprises (journal anonymisé, "
         "`var/apprentissage/questions.jsonl`). Compréhension par le code seul, sans LLM : au moins un critère reconnu "
         "(une activité hors du vocabulaire ne compte pas). Avant = vocabulaire de la plateforme ; après = avec les "
         f"ajouts publiés ({len(publies)} : {', '.join(f'« {x.terme} »' for x in publies) or 'aucun'}).", "",
         "| Langue | Questions | Comprises avant | Comprises après | Gain |", "|---|---|---|---|---|"]
    for lg, r in sorted(res.items()):
        l.append(f"| {lg} | {r['questions']} | {r['avant']} | {r['apres']} | {r['apres'] - r['avant']:+d} |")
    t = {k: sum(r[k] for r in res.values()) for k in ("questions", "avant", "apres")}
    l.append(f"| **Total** | {t['questions']} | {t['avant']} | {t['apres']} | {t['apres'] - t['avant']:+d} |")
    return "\n".join(l) + "\n"


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="python -m afifa.apprentissage")
    sous = p.add_subparsers(dest="commande", required=True)
    c = sous.add_parser("cycle")
    c.add_argument("--questions", help="journal des questions (par défaut var/apprentissage/questions.jsonl)")
    sous.add_parser("journal")
    sous.add_parser("annuler").add_argument("id")
    sous.add_parser("revenir").add_argument("version", type=int)
    m = sous.add_parser("mesurer")
    m.add_argument("--questions", help="journal des questions à mesurer")
    m.add_argument("--sortie", help="écrit aussi le tableau dans ce fichier Markdown (ex. docs/mesures_apprentissage.md)")
    a = p.parse_args(argv)

    from afifa import apprentissage as ap
    if a.commande == "journal":
        for e in ap.lire_journal():
            print(e)
        return 0
    if a.commande == "annuler":
        x = ap.annuler(a.id)
        print(f"annulé : {x.id} « {x.terme} » → {x.cible.nom} ; il ne sera plus chargé par Afifa")
        return 0
    if a.commande == "revenir":
        r = ap.revenir(a.version)
        print(f"retour à la version {a.version} : {len(r.publies())} ajout(s) publiés (nouvelle version {r.version})")
        return 0

    from commun.config import charger_config
    config = charger_config().afifa.apprentissage
    questions = ap.lire(Path(a.questions) if a.questions else ap.QUESTIONS)
    if a.commande == "cycle":
        from rdflib import Graph

        from afifa.ontologie.comprendre import enrichir_si_possible
        from afifa.ontologie.generer import EXPORT
        from commun.vocabulaire import charger_vocabulaire
        graphe = Graph().parse(EXPORT, format="turtle") if EXPORT.exists() else None
        traites = ap.cycle_complet(questions, enrichir_si_possible(charger_vocabulaire()),
                                   config.sessions_distinctes_min, config.similarite_min, graphe)
        print(f"{len(questions)} question(s) mal comprise(s) lue(s) ; {len(traites)} proposition(s) nouvelle(s)")
        for x in traites:
            echecs = [k.nom for k in x.controles if not k.ok]
            print(f"  {x.statut:7} {x.id} « {x.terme} » → {x.cible.sorte} {x.cible.nom} ({x.conversations} conv.)"
                  + (f" ; échoue : {', '.join(echecs)}" if echecs else ""))
        return 0
    if a.commande == "mesurer":
        avant, apres = _vocabulaires()
        res = ap.mesurer([q.question for q in questions], [q.langue for q in questions], avant, apres)
        for lg, r in sorted(res.items()):
            print(f"{lg:3} {r['questions']:4} questions : comprises {r['avant']} → {r['apres']}")
        if a.sortie:
            from afifa.apprentissage import charger
            Path(a.sortie).write_text(rapport_mesure(res, charger().publies(), len(questions)), encoding="utf-8")
            print(f"écrit : {a.sortie}")
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
