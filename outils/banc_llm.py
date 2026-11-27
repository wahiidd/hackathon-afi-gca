"""Banc d'essai des LLM (Q20, R16, D-BNF2) : quel modèle choisit le mieux ses outils, et en combien de temps ?

    python outils/banc_llm.py                     # toutes les variantes, sur tout le jeu de test
    python outils/banc_llm.py --sans-fil          # seulement le premier choix d'outils (plus rapide)

Variantes (lues dans config/moteurs.yaml, jamais écrites ici, D-BNF10) : le modèle principal avec et sans
réflexion, puis chaque modèle de `llm.candidats_banc`, avec les réglages du principal. Pour chaque variante :
1. premier choix d'outils de chaque question : bon outil, bons critères, aucun critère inventé (après la garde) ;
2. fil complet d'Afifa (sauf --sans-fil) : réponses réussies, part venue du LLM, temps p50 et p95.
Chaque variante tourne seule : le repli vers le modèle de secours est coupé, pour ne mesurer qu'elle.
Écrit docs/banc_llm.md.
"""
from __future__ import annotations

import argparse
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
if str(RACINE) not in sys.path:
    sys.path.insert(0, str(RACINE))

from commun.config import Config, charger_config  # noqa: E402
from commun.llm.modeles import DecisionOutils  # noqa: E402
from commun.llm.passerelle import Passerelle  # noqa: E402
from outils.mesurer import (Attendu, Question, centile, charger_jeu, criteres_trouves, evaluer,  # noqa: E402
                            inventes, _commit)

SORTIE = RACINE / "docs" / "banc_llm.md"


@dataclass(frozen=True)
class Variante:
    modele: str
    reflexion: bool = False

    @property
    def nom(self) -> str:
        return f"{self.modele}{' + réflexion' if self.reflexion else ''}"


def variantes(config: Config) -> list[Variante]:
    llm = config.moteurs.llm
    liste = [Variante(llm.principal.modele, False), Variante(llm.principal.modele, True)]
    return liste + [Variante(m, False) for m in llm.candidats_banc if m != llm.principal.modele]


def config_pour(config: Config, v: Variante) -> Config:
    """La configuration avec cette variante comme modèle principal (plus de jetons et de temps si réflexion)."""
    principal = config.moteurs.llm.principal.model_copy(update={"modele": v.modele, "reflexion": v.reflexion})
    if v.reflexion:
        principal = principal.model_copy(update={"max_jetons": 2048, "delai_s": 30})
    llm = config.moteurs.llm.model_copy(update={"principal": principal,
                                                "budget_s": 34.9 if v.reflexion else config.moteurs.llm.budget_s})
    return config.model_copy(update={"moteurs": config.moteurs.model_copy(update={"llm": llm})})


def _seule(passerelle: Passerelle) -> Passerelle:
    passerelle._niveaux = passerelle._niveaux[:1]                    # pas de secours : on mesure la variante seule
    return passerelle


def noter_decision(decision: DecisionOutils, attendu: Attendu) -> dict[str, bool]:
    """Le premier choix d'outils est-il bon ? (critères comparés seulement pour les outils appelés)"""
    appels = [(a.nom, a.arguments) for a in decision.appels]
    noms = {n for n, _ in appels}
    if attendu.question:
        outil = "poser_question_a_choix" in noms or (not appels and (decision.texte or "").rstrip().endswith("?"))
    elif attendu.contact and not attendu.outils:
        outil = "orienter_vers_afi" in noms or not (noms - {"orienter_vers_afi"})
    elif attendu.outils:
        outil = bool(noms & set(attendu.outils))
    else:
        outil = True
    return {"outil": outil, "criteres": not criteres_trouves(appels, attendu.criteres),
            "aucun_invente": not inventes(appels, attendu.criteres_absents)}


@dataclass
class LigneBanc:
    variante: Variante
    n: int = 0
    outil: float = 0.0
    criteres: float = 0.0
    aucun_invente: float = 0.0
    p50_ms: float = 0.0
    p95_ms: float = 0.0
    jetons_s: float = 0.0
    fil_reussi: float | None = None
    fil_llm: float | None = None
    fil_p50_ms: float | None = None
    fil_p95_ms: float | None = None
    erreurs: list[str] = field(default_factory=list)


def banc(questions: list[Question], liste: list[Variante], config: Config, transport=None,
         fil_complet: bool = True, afficher: bool = False) -> list[LigneBanc]:
    from afifa.graphe.langue import detecter
    from afifa.graphe.pipeline import Afifa, conversation_initiale
    lignes = []
    for v in liste:
        cfg = config_pour(config, v)
        passerelle = _seule(Passerelle(cfg.moteurs, transport=transport))
        afifa = Afifa(cfg, passerelle, None, None) if not fil_complet else None
        ligne, notes, durees, vitesses = LigneBanc(variante=v), [], [], []
        passerelle.prechauffer()
        outils = (afifa or Afifa(cfg, passerelle, None, None)).outils
        for q in questions:
            requete = q.requete()
            decision = passerelle.choisir_outils("banc", conversation_initiale(requete, detecter(requete.message)),
                                                 outils, langue=q.langue)
            if decision.source == "sans_ia":
                ligne.erreurs.append(f"{q.id} : {decision.essais[-1].erreur if decision.essais else '?'}")
            notes.append(noter_decision(decision, q.attendu))
            durees.append(decision.duree_ms)
            vitesses += [e.jetons / (e.duree_ms / 1000) for e in decision.essais if e.ok and e.jetons and e.duree_ms]
            if afficher:
                print(f"  {v.nom:24} {q.id:34} {decision.duree_ms / 1000:5.1f} s {notes[-1]}", flush=True)
        n = len(questions)
        ligne.n = n
        ligne.outil, ligne.criteres, ligne.aucun_invente = (sum(x[k] for x in notes) / n for k in
                                                            ("outil", "criteres", "aucun_invente"))
        ligne.p50_ms, ligne.p95_ms = centile(durees, 50), centile(durees, 95)
        ligne.jetons_s = sum(vitesses) / len(vitesses) if vitesses else 0.0
        if fil_complet:
            fil = Afifa.depuis_config(cfg)
            fil.passerelle = _seule(Passerelle(cfg.moteurs, transport=transport))
            resultats = []
            for q in questions:
                reponse, tour = fil.repondre_et_tracer(q.requete())
                resultats.append(evaluer(q, reponse, tour))
                if afficher:
                    print(f"  fil {v.nom:20} {q.id:34} {resultats[-1].duree_ms / 1000:5.1f} s "
                          f"{'ok' if resultats[-1].reussi else resultats[-1].echecs[:1]}", flush=True)
            ligne.fil_reussi = sum(r.reussi for r in resultats) / n
            ligne.fil_llm = sum(r.source == "llm" for r in resultats) / n
            ligne.fil_p50_ms = centile([r.duree_ms for r in resultats], 50)
            ligne.fil_p95_ms = centile([r.duree_ms for r in resultats], 95)
        lignes.append(ligne)
    return lignes


def rapport_banc(lignes: list[LigneBanc]) -> str:
    pct = lambda x: "—" if x is None else f"{100 * x:.0f} %"                         # noqa: E731
    sec = lambda x: "—" if x is None else f"{x / 1000:.1f} s"                        # noqa: E731
    sortie = ["# Banc d'essai des LLM (Q20, R16)", "",
              f"- **Date** : {time.strftime('%d/%m/%Y %H:%M')} · **Commit** : `{_commit()}` · "
              f"{lignes[0].n if lignes else 0} questions du jeu de test", "",
              "## Premier choix d'outils", "",
              "| Variante | Bon outil | Bons critères | Aucun critère inventé | p50 | p95 | Jetons/s |",
              "|---|---|---|---|---|---|---|"]
    for l in lignes:
        sortie.append(f"| `{l.variante.nom}` | {pct(l.outil)} | {pct(l.criteres)} | {pct(l.aucun_invente)} | "
                      f"{sec(l.p50_ms)} | {sec(l.p95_ms)} | {l.jetons_s:.0f} |")
    if any(l.fil_reussi is not None for l in lignes):
        sortie += ["", "## Fil complet d'Afifa", "", "| Variante | Réussies | Venues du LLM | p50 | p95 |",
                   "|---|---|---|---|---|"]
        for l in lignes:
            sortie.append(f"| `{l.variante.nom}` | {pct(l.fil_reussi)} | {pct(l.fil_llm)} | {sec(l.fil_p50_ms)} | "
                          f"{sec(l.fil_p95_ms)} |")
    erreurs = [f"- `{l.variante.nom}` : {e}" for l in lignes for e in l.erreurs]
    if erreurs:
        sortie += ["", "## Pannes (délai, modèle absent)", "", *erreurs]
    return "\n".join(sortie) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--sortie", type=Path, default=SORTIE)
    parser.add_argument("--sans-fil", action="store_true", help="seulement le premier choix d'outils")
    parser.add_argument("--variante", action="append", default=[], help="nom de modèle à garder (répétable)")
    args = parser.parse_args(argv)
    config = charger_config()
    liste = [v for v in variantes(config) if not args.variante or v.modele in args.variante]
    lignes = banc(charger_jeu(), liste, config, fil_complet=not args.sans_fil, afficher=True)
    args.sortie.write_text(rapport_banc(lignes), encoding="utf-8")
    print(f"écrit : {args.sortie}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
