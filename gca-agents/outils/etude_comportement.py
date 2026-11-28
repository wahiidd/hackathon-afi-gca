"""Étude du comportement d'Afifa : rejoue des messages variés et décrit ce qu'elle fait (D-LIV3, D-BNF17).

Ce n'est pas une mesure à seuils (c'est outils/mesurer.py) : on observe, catégorie par catégorie, les outils
appelés et leurs arguments, la langue lue, les rejets, les replis, les élargissements faits par le code, le
contact donné, le temps, et la réponse. Le résultat sert au rapport de la branche (Notes explicatives/).

    python -m outils.etude_comportement            # écrit docs/etude_comportement.md et .json
"""
from __future__ import annotations

import argparse
import json
import re
import platform
import subprocess
import time
from collections import defaultdict
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path

import yaml
from pydantic import BaseModel, ConfigDict

RACINE = Path(__file__).resolve().parents[1]
JEU = RACINE / "tests" / "jeu_test" / "etude" / "afifa_comportement.yaml"
SORTIE = RACINE / "docs" / "etude_comportement.md"
CATEGORIES = {"A": "Recherche simple", "B": "Plusieurs critères", "C": "Arabe", "D": "Tunisien",
              "E": "Algérien et libyen", "F": "Anglais, allemand, turc", "G": "Fautes et abréviations",
              "H": "Nombres sous d'autres formes", "I": "Hors domaine", "J": "Pièges", "K": "Vague, politesse",
              "L": "Règles et activités", "M": "Plusieurs tours"}


class Message(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str
    categorie: str
    langue: str
    message: str
    attendu: str
    historique: list[dict] = []


@dataclass
class Observation:
    id: str
    categorie: str
    langue: str
    message: str
    attendu: str
    source: str = ""
    langue_lue: str = ""
    langue_reponse: str = ""             # B10-tn : langue de la réponse, lue par le même détecteur
    appels: list = field(default_factory=list)
    elargi_par_code: bool = False
    rejets: int = 0
    repli_apres_rejet: bool = False
    verifie: bool = False
    contact: bool = False
    choix: list = field(default_factory=list)
    zones: int = 0
    duree_s: float = 0.0
    reponse: str = ""
    erreur: str = ""


def charger(chemin: Path = JEU) -> list[Message]:
    return [Message.model_validate(m) for m in yaml.safe_load(chemin.read_text(encoding="utf-8")) or []]


def observer(afifa, m: Message, contact: str) -> Observation:
    from afifa.communication.contrat import RequeteChat
    o = Observation(id=m.id, categorie=m.categorie, langue=m.langue, message=m.message, attendu=m.attendu)
    t0 = time.monotonic()
    try:
        reponse, tour = afifa.repondre_et_tracer(RequeteChat(message=m.message, history=m.historique))
    except Exception as e:                                       # noqa: BLE001 - on observe, on ne plante pas
        o.erreur, o.duree_s = f"{type(e).__name__} : {e}", time.monotonic() - t0
        return o
    o.duree_s = round(time.monotonic() - t0, 1)
    o.source, o.langue_lue = reponse.source, reponse.langue.code
    from afifa.graphe.langue import detecter
    propre = re.sub(r"\[\[[A-Z]+:[^\]]*\]\]", " ", reponse.message.split("Agence Foncière Industrielle :")[0])
    o.langue_reponse = detecter(propre).code if propre.strip() else ""
    o.appels = [[nom, args] for nom, args in tour.appels]
    o.elargi_par_code, o.rejets = tour.elargi_par_code, len(tour.rejets)
    o.repli_apres_rejet, o.verifie = tour.repli_apres_rejet, reponse.verification.ok
    o.contact, o.choix = contact in reponse.message, list(tour.choix)
    o.zones, o.reponse = reponse.message.count("[[ZONE:"), reponse.message
    return o


def etudier(afifa, messages: list[Message], contact: str, afficher: bool = False) -> list[Observation]:
    observations = []
    for m in messages:
        o = observer(afifa, m, contact)
        observations.append(o)
        if afficher:
            outils = ",".join(a[0] for a in o.appels) or "-"
            print(f"{o.id:4} {o.source:9} {o.langue_lue:3} {o.duree_s:5.1f} s  {outils:40} {o.erreur[:60]}", flush=True)
    return observations


def _pc(n: int, total: int) -> str:
    return f"{round(100 * n / total)} %" if total else "—"


def rapport(observations: list[Observation], modele: str) -> str:
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=RACINE, capture_output=True,
                            text=True).stdout.strip()
    lignes = [f"# Étude du comportement d'Afifa", "",
              f"- **Date** : {datetime.now():%d/%m/%Y %H:%M} · **Commit** : `{commit}` · **Modèle** : `{modele}` · "
              f"**Machine** : {platform.platform()}",
              f"- **Messages** : {len(observations)} (`tests/jeu_test/etude/afifa_comportement.yaml`) ; observation "
              f"sans seuil (les seuils sont dans `docs/mesures.md`)", "",
              "## Par catégorie", "",
              "| Catégorie | Messages | Vérifiées | Langue lue juste | Réponse dans la langue | Avec outil | "
              "Élargi par le code | Rejet au 1er essai | Sans IA | Contact | Temps moyen |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
    groupes: dict[str, list[Observation]] = defaultdict(list)
    for o in observations:
        groupes[o.categorie].append(o)
    for cat in sorted(groupes):
        g = groupes[cat]
        n = len(g)
        lignes.append(f"| {cat} · {CATEGORIES.get(cat, cat)} | {n} | {_pc(sum(o.verifie for o in g), n)} | "
                      f"{_pc(sum(o.langue_lue == o.langue for o in g), n)} | "
                      f"{_pc(sum(o.langue_reponse == o.langue for o in g), n)} | "
                      f"{_pc(sum(bool(o.appels) for o in g), n)} | {sum(o.elargi_par_code for o in g)} | "
                      f"{sum(o.rejets > 0 for o in g)} | {sum(o.source == 'sans_ia' for o in g)} | "
                      f"{sum(o.contact for o in g)} | {sum(o.duree_s for o in g) / n:.1f} s |")
    n = len(observations)
    lignes.append(f"| **Total** | {n} | {_pc(sum(o.verifie for o in observations), n)} | "
                  f"{_pc(sum(o.langue_lue == o.langue for o in observations), n)} | "
                  f"{_pc(sum(o.langue_reponse == o.langue for o in observations), n)} | "
                  f"{_pc(sum(bool(o.appels) for o in observations), n)} | "
                  f"{sum(o.elargi_par_code for o in observations)} | {sum(o.rejets > 0 for o in observations)} | "
                  f"{sum(o.source == 'sans_ia' for o in observations)} | {sum(o.contact for o in observations)} | "
                  f"{sum(o.duree_s for o in observations) / max(n, 1):.1f} s |")
    lignes += ["", "## Chaque message", ""]
    for o in observations:
        appels = " ; ".join(f"`{a[0]}({json.dumps(a[1], ensure_ascii=False)})`" for a in o.appels) or "aucun"
        drapeaux = [o.source, f"langue lue {o.langue_lue}", f"{o.duree_s} s"]
        drapeaux += ["élargi par le code"] if o.elargi_par_code else []
        drapeaux += [f"{o.rejets} rejet(s)"] if o.rejets else []
        drapeaux += ["contact"] if o.contact else []
        drapeaux += [f"choix : {', '.join(o.choix)}"] if o.choix else []
        drapeaux += ["**non vérifiée**"] if not o.verifie else []
        drapeaux += [f"**erreur : {o.erreur}**"] if o.erreur else []
        reponse = " ".join(o.reponse.split())[:420] + ("…" if len(o.reponse) > 420 else "")
        lignes += [f"### {o.id} · {o.message}", "",
                   f"- **Attendu** : {o.attendu}", f"- **Outils** : {appels}", f"- **Constat** : {' · '.join(drapeaux)}",
                   f"- **Réponse** : {reponse}", ""]
    return "\n".join(lignes) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--sortie", type=Path, default=SORTIE)
    parser.add_argument("--seulement", nargs="*", help="identifiants à rejouer (tous par défaut)")
    args = parser.parse_args(argv)
    from afifa.graphe.pipeline import Afifa
    from commun.config import charger_config
    config = charger_config()
    afifa = Afifa.depuis_config(config)
    afifa.passerelle.prechauffer()
    messages = [m for m in charger() if not args.seulement or m.id in args.seulement]
    observations = etudier(afifa, messages, config.afifa.contact_afi.texte, afficher=True)
    args.sortie.write_text(rapport(observations, config.moteurs.llm.principal.modele), encoding="utf-8")
    args.sortie.with_suffix(".json").write_text(
        json.dumps([asdict(o) for o in observations], ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"écrit : {args.sortie}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
