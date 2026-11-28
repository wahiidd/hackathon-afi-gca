"""Les textes de B15 (donnees/afifa/aides_demarches.yaml) : aucun chiffre, seulement des phrases à trous."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import yaml

from commun.llm.garde_arguments import normaliser

FICHIER = Path(__file__).resolve().parents[2] / "donnees" / "afifa" / "aides_demarches.yaml"


@lru_cache(maxsize=1)
def donnees() -> dict:
    return yaml.safe_load(FICHIER.read_text(encoding="utf-8"))


def langue_contenu(code: str, ecriture: str) -> str:
    """fr, en ou ar : la langue du contenu (comme les fiches de B14) ; de et tr lisent l'anglais."""
    if code == "ar" or ecriture == "arabe":
        return "ar"
    return "en" if code in ("en", "de", "tr") else "fr"


def cle_dialecte(code: str, ecriture: str) -> str:
    """La clé d'un texte écrit dans chaque langue : « tn_ar » pour le tunisien en lettres arabes."""
    return f"{code}_ar" if code in ("tn", "dz", "ly") and ecriture == "arabe" else code


def bouton_conseiller(code: str, ecriture: str) -> str:
    boutons = donnees()["conseiller"]["bouton"]
    return boutons.get(cle_dialecte(code, ecriture)) or boutons[langue_contenu(code, ecriture)]


def reponse_conseiller(code: str, ecriture: str) -> str:
    reponses = donnees()["conseiller"]["reponse"]
    return reponses.get(cle_dialecte(code, ecriture)) or reponses[langue_contenu(code, ecriture)]


@lru_cache(maxsize=1)
def boutons_conseiller() -> frozenset[str]:
    """Les libellés du bouton, normalisés : le front renvoie le libellé cliqué comme message."""
    return frozenset(" ".join(normaliser(b).split()).strip(" ?!.؟") for b in donnees()["conseiller"]["bouton"].values())
