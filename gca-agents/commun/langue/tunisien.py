"""Lexique tunisien (commun/langue/tunisien.yaml) : marqueurs pour la détection et textes des réponses du code."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import yaml

FICHIER = Path(__file__).with_name("tunisien.yaml")


@lru_cache(maxsize=1)
def lexique() -> dict:
    return yaml.safe_load(FICHIER.read_text(encoding="utf-8"))


def marqueurs_arabe() -> set[str]:
    return set(lexique()["marqueurs_arabe"])


def marqueurs_arabizi() -> set[str]:
    return {m.lower() for m in lexique()["marqueurs_arabizi"]}


def textes(ecriture: str) -> dict[str, str]:
    """Les textes tunisiens pour une écriture : « arabe » ou « arabizi » (par défaut)."""
    return lexique()["textes"]["arabe" if ecriture == "arabe" else "arabizi"]
