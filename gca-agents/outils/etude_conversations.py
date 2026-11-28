"""Conversations longues avec Afifa : l'historique réel s'accumule tour après tour (D-BF3, D-BNF2, D-BNF17).

Pour chaque tour : outils et arguments, critères gardés (« garde » du jeu), langue de la réponse (détecteur de
langue appliqué à la réponse, balises retirées), temps, longueur de l'historique, réponse sans IA.

    python -m outils.etude_conversations          # écrit docs/etude_conversations.md et .json
"""
from __future__ import annotations

import argparse
import json
import re
import time
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path

import yaml

RACINE = Path(__file__).resolve().parents[1]
JEU = RACINE / "tests" / "jeu_test" / "etude" / "afifa_conversations.yaml"
SORTIE = RACINE / "docs" / "etude_conversations.md"
BALISES = re.compile(r"\[\[[A-Z]+:[^\]]*\]\]")


@dataclass
class Tour:
    conversation: str
    n: int
    langue: str
    message: str
    garde: dict | None
    historique: int = 0
    source: str = ""
    langue_reponse: str = ""
    ecriture_reponse: str = ""
    appels: list = field(default_factory=list)
    garde_ok: bool | None = None
    duree_s: float = 0.0
    reponse: str = ""


def charger(chemin: Path = JEU) -> list[dict]:
    return yaml.safe_load(chemin.read_text(encoding="utf-8")) or []


def _garde_ok(attendu: dict | None, appels: list) -> bool | None:
    if attendu is None:
        return None
    recherches = [a for n, a in appels if n == "search_zones"]
    if not attendu:
        return bool(recherches)
    def egal(v, w):
        return str(v).strip().lower() == str(w).strip().lower()
    return any(all(k in a and (egal(a[k], v) or (k == "governorate" and egal(v, a[k]))) for k, v in attendu.items())
               for a in recherches)


def jouer(afifa, conversations: list[dict], afficher: bool = False) -> list[Tour]:
    from afifa.communication.contrat import RequeteChat
    from afifa.graphe.langue import detecter
    tours: list[Tour] = []
    for cv in conversations:
        historique: list[dict] = []
        for i, t in enumerate(cv["tours"], 1):
            o = Tour(conversation=cv["id"], n=i, langue=cv["langue"], message=t["message"], garde=t.get("garde"),
                     historique=len(historique))
            t0 = time.monotonic()
            reponse, etat = afifa.repondre_et_tracer(RequeteChat(message=t["message"], history=historique[-20:]))
            o.duree_s = round(time.monotonic() - t0, 1)
            o.source, o.reponse = reponse.source, reponse.message
            o.appels = [[n, a] for n, a in etat.appels]
            o.garde_ok = _garde_ok(o.garde, etat.appels)
            lue = detecter(BALISES.sub(" ", reponse.message.split("Agence Foncière Industrielle :")[0]))
            o.langue_reponse, o.ecriture_reponse = lue.code, lue.ecriture
            historique += [{"role": "user", "content": t["message"]}, {"role": "assistant", "content": reponse.message}]
            tours.append(o)
            if afficher:
                print(f"{o.conversation} {o.n} {o.source:8} {o.langue_reponse:3} {o.duree_s:5.1f} s "
                      f"garde={o.garde_ok} {','.join(a[0] for a in o.appels)}", flush=True)
    return tours


def langue_juste(t: Tour) -> bool:
    """La réponse est dans la langue du visiteur (le tunisien en lettres arabes est lu « ar » par le détecteur)."""
    return t.langue_reponse == t.langue or (t.langue == "tn" and t.ecriture_reponse == "arabe"
                                            and any("؀" <= c <= "ۿ" for c in t.message))


def rapport(tours: list[Tour], modele: str) -> str:
    lignes = ["# Conversations longues avec Afifa", "",
              f"- **Date** : {datetime.now():%d/%m/%Y %H:%M} · **Modèle** : `{modele}` · {len(tours)} tours, "
              f"{len({t.conversation for t in tours})} conversations (`tests/jeu_test/etude/afifa_conversations.yaml`)", "",
              "| Conversation | Langue | Tours | Réponse dans la langue | Critères gardés | Sans IA | Temps moyen | Temps du dernier tour |",
              "|---|---|---|---|---|---|---|---|"]
    for cv in dict.fromkeys(t.conversation for t in tours):
        g = [t for t in tours if t.conversation == cv]
        gardes = [t.garde_ok for t in g if t.garde_ok is not None]
        lignes.append(f"| {cv} | {g[0].langue} | {len(g)} | {sum(langue_juste(t) for t in g)}/{len(g)} | "
                      f"{sum(gardes)}/{len(gardes)} | {sum(t.source == 'sans_ia' for t in g)} | "
                      f"{sum(t.duree_s for t in g) / len(g):.1f} s | {g[-1].duree_s} s |")
    lignes += ["", "## Chaque tour", ""]
    for t in tours:
        appels = " ; ".join(f"`{a[0]}({json.dumps(a[1], ensure_ascii=False)})`" for a in t.appels) or "aucun"
        reponse = " ".join(t.reponse.split())[:380]
        lignes += [f"**{t.conversation}.{t.n}** · {t.message} — {t.source}, langue {t.langue_reponse}, {t.duree_s} s, "
                   f"historique {t.historique} messages" + (f", critères gardés : {t.garde_ok}" if t.garde_ok is not None else ""),
                   f"- outils : {appels}", f"- réponse : {reponse}", ""]
    return "\n".join(lignes) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--sortie", type=Path, default=SORTIE)
    args = parser.parse_args(argv)
    from afifa.graphe.pipeline import Afifa
    from commun.config import charger_config
    config = charger_config()
    afifa = Afifa.depuis_config(config)
    afifa.passerelle.prechauffer()
    tours = jouer(afifa, charger(), afficher=True)
    args.sortie.write_text(rapport(tours, config.moteurs.llm.principal.modele), encoding="utf-8")
    args.sortie.with_suffix(".json").write_text(json.dumps([asdict(t) for t in tours], ensure_ascii=False, indent=1)
                                                + "\n", encoding="utf-8")
    print(f"écrit : {args.sortie}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
