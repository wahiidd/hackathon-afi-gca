"""A-BF06 : les pièces d'un dossier face à la liste minimale du cahier [06], par des règles fixes, sans LLM.

Une personne déclare les pièces présentes (identifiants du référentiel) ; Afif ne lit pas leur contenu. Trois
réponses possibles : présente (déclarée), manquante (anomalie, avec sa source), non contrôlable (CCAG, modèles AFI
ou texte de l'article absents). Aucun résultat ne vaut validation du dossier, et chacun est un « PROJET À VALIDER »
(A-BF18). La liste est dans `donnees/afif/referentiel_pieces.yaml`.
"""
from __future__ import annotations

from functools import cache
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel

from commun.verificateur import ETIQUETTES_RANG

FICHIER = Path(__file__).resolve().parents[2] / "donnees" / "afif" / "referentiel_pieces.yaml"
PROJET = "PROJET À VALIDER : cette liste n'est pas une décision ; elle revient à la personne ou à l'organe habilité."


class Controle(BaseModel):
    id: str
    libelle: str
    statut: Literal["présente (déclarée)", "manquante", "non contrôlable"]
    etiquette: str                       # A-BF03
    section: str                         # d'où vient ce contrôle dans le cahier [06]
    articles: list[str]                  # tels que le cahier les cite
    reserve: str
    motif: str | None = None


class ResultatControle(BaseModel):
    ref: str | None
    presentes: list[Controle]
    manquantes: list[Controle]           # la liste d'anomalies, avec leur source (critère BF06)
    non_controlables: list[Controle]
    avertissement: str
    controle_partiel: bool = True
    projet_a_valider: bool = True
    texte: str


@cache
def referentiel() -> dict:
    return yaml.safe_load(FICHIER.read_text(encoding="utf-8"))


def identifiants() -> list[str]:
    return [c["id"] for c in referentiel()["controles"]]


def _controle(c: dict, statut: str, reserve: str) -> Controle:
    source = c["source"]
    return Controle(id=c["id"], libelle=c["libelle"], statut=statut, etiquette=ETIQUETTES_RANG[source["rang"]],
                    section=source["section"], articles=source["articles"], reserve=reserve,
                    motif=c.get("motif") if statut == "non contrôlable" else None)


def _ligne(c: Controle) -> str:
    articles = f" ; art. {', '.join(c.articles)}" if c.articles else ""
    detail = c.motif or ("déclarée au dossier, contenu et clauses non vérifiés" if c.statut == "présente (déclarée)"
                         else "pièce non déclarée au dossier")
    return f"- {c.etiquette} {c.libelle} : {c.statut} — {detail}. Source : {c.section}{articles} ({c.reserve})."


def controler(pieces_presentes: list[str], ref: str | None = None) -> ResultatControle:
    """Compare les pièces déclarées à la liste minimale. Un identifiant inconnu est refusé (jamais deviné)."""
    inconnues = sorted(set(pieces_presentes) - set(identifiants()))
    if inconnues:
        raise ValueError(f"pièce inconnue : {inconnues} ; permises : {identifiants()}")
    r = referentiel()
    presentes, manquantes, non_controlables = [], [], []
    for c in r["controles"]:
        if c["controle"] == "non_controlable":
            non_controlables.append(_controle(c, "non contrôlable", r["reserve"]))
        elif c["id"] in pieces_presentes:
            presentes.append(_controle(c, "présente (déclarée)", r["reserve"]))
        else:
            manquantes.append(_controle(c, "manquante", r["reserve"]))
    lignes = [f"Contrôle des pièces du dossier{f' {ref}' if ref else ''}", r["avertissement"]]
    for titre, groupe in (("Anomalies : pièces manquantes", manquantes), ("Pièces déclarées présentes", presentes),
                          ("Non contrôlable", non_controlables)):
        lignes.append(f"{titre} :")
        lignes += [_ligne(c) for c in groupe] or ["- aucune dans la liste minimale."]
    lignes.append(PROJET)
    return ResultatControle(ref=ref, presentes=presentes, manquantes=manquantes, non_controlables=non_controlables,
                            avertissement=r["avertissement"], texte="\n".join(lignes))
