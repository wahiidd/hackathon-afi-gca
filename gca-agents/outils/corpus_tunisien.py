"""Corpus tunisien : téléchargement (hors de Git) et fréquences des mots, pour le lexique tunisien (D-BF1, D-BF2, D-BF3).

Sources (licences compatibles ; seules des fréquences de mots, pas les textes, entrent dans le dépôt) :
- TSAC, Tunisian Sentiment Analysis Corpus (Medhaffar et al., 2017), LGPL-3.0 : commentaires tunisiens en lettres
  arabes et en arabizi ; https://github.com/fbougares/TSAC
- linagora/linto-dataset-text-ar-tn, Apache-2.0 : textes tunisiens (tweets, textes en tunisien seul) ;
  https://huggingface.co/datasets/linagora/linto-dataset-text-ar-tn

    python -m outils.corpus_tunisien telecharger     # dans gca-agents/var/corpus_tunisien/ (ignoré par Git)
    python -m outils.corpus_tunisien frequences mot1 mot2 …   # combien de fois chaque forme apparaît
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
DOSSIER = RACINE / "var" / "corpus_tunisien"
TSAC = "https://raw.githubusercontent.com/fbougares/TSAC/master/{}.txt"
LINAGORA = ("https://datasets-server.huggingface.co/rows?dataset=linagora%2Flinto-dataset-text-ar-tn"
            "&config={}&split=train&offset={}&length=100")
CONFIGS_LINAGORA = ("Tweet_TN", "TunSwitchTunisiaOnly", "Derja_tunsi")
LIGNES_PAR_CONFIG = 3000
MOT = re.compile(r"[^\W_]+", re.UNICODE)


def _lire(url: str, essais: int = 6) -> bytes:
    requete = urllib.request.Request(url, headers={"User-Agent": "gca-agents-corpus"})
    for essai in range(essais):
        try:
            with urllib.request.urlopen(requete, timeout=60) as r:  # noqa: S310 - adresses fixes ci-dessus
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code != 429 or essai == essais - 1:
                raise
            time.sleep(10 * (essai + 1))                           # trop de requêtes : on attend
    raise RuntimeError(url)


def telecharger() -> None:
    DOSSIER.mkdir(parents=True, exist_ok=True)
    for nom in ("train_pos", "train_neg", "test_pos", "test_neg"):
        if (DOSSIER / f"tsac_{nom}.txt").exists():
            continue
        (DOSSIER / f"tsac_{nom}.txt").write_bytes(_lire(TSAC.format(nom)))
        print(f"TSAC {nom}")
    for config in CONFIGS_LINAGORA:
        if (DOSSIER / f"linagora_{config}.txt").exists():
            continue
        lignes = []
        for debut in range(0, LIGNES_PAR_CONFIG, 100):
            donnees = json.loads(_lire(LINAGORA.format(urllib.parse.quote(config), debut)))
            lignes += [r["row"].get("text", "") for r in donnees.get("rows", [])]
            time.sleep(1.5)
            if len(donnees.get("rows", [])) < 100:
                break
        (DOSSIER / f"linagora_{config}.txt").write_text("\n".join(lignes), encoding="utf-8")
        print(f"linagora {config} : {len(lignes)} lignes")


def compter() -> Counter:
    compte: Counter = Counter()
    for fichier in sorted(DOSSIER.glob("*.txt")):
        compte.update(m.lower() for m in MOT.findall(fichier.read_text(encoding="utf-8", errors="ignore")))
    return compte


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("action", choices=["telecharger", "frequences"])
    parser.add_argument("mots", nargs="*")
    args = parser.parse_args(argv)
    if args.action == "telecharger":
        telecharger()
        return 0
    compte = compter()
    print(f"{sum(compte.values())} mots dans le corpus")
    for mot in args.mots:
        print(f"{mot}\t{compte.get(mot.lower(), 0)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
