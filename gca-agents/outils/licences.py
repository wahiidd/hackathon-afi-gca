"""D-LIV4, D-BNF12 : relever les licences de ce qui tourne, et contrôler que docs/modeles_licences.md est complet.

    python -m outils.licences          # affiche ce qui manque ou diffère (code de sortie 1 s'il y a un écart)

Ce qui doit figurer dans le document :
- chaque modèle et chaque voix de config/moteurs.yaml (LLM principal, secours, banc, embeddings, voix) ;
- chaque dépendance de gca-agents/pyproject.toml et de afi-data-platform/requirements.txt ;
- pour un paquet Python installé, la licence écrite doit être celle de ses métadonnées.
"""
from __future__ import annotations

import re
import sys
import tomllib
from importlib.metadata import PackageNotFoundError, distribution
from pathlib import Path

import yaml

RACINE = Path(__file__).resolve().parents[1]
DOCUMENT = RACINE / "docs" / "modeles_licences.md"
MOTEURS = RACINE / "config" / "moteurs.yaml"
PYPROJECT = RACINE / "pyproject.toml"
PLATEFORME = RACINE.parent / "afi-data-platform" / "requirements.txt"
LIGNE = re.compile(r"^\|\s*`([^`]+)`\s*\|(.*)\|\s*$")
# Classifiers PyPI → identifiant SPDX, pour les paquets sans « License-Expression »
CLASSIFIERS = {"MIT License": "MIT", "BSD License": "BSD-3-Clause", "Apache Software License": "Apache-2.0",
               "Mozilla Public License 2.0 (MPL 2.0)": "MPL-2.0"}


def lire_document(chemin: Path = DOCUMENT) -> dict[str, list[str]]:
    """Élément (1re colonne, entre accents graves) → ses autres colonnes."""
    lignes: dict[str, list[str]] = {}
    for ligne in chemin.read_text(encoding="utf-8").splitlines():
        if m := LIGNE.match(ligne):
            lignes[m.group(1)] = [c.strip() for c in m.group(2).split("|")]
    return lignes


def modeles_configures(chemin: Path = MOTEURS) -> list[str]:
    m = yaml.safe_load(chemin.read_text(encoding="utf-8"))
    noms = [m["llm"]["principal"]["modele"], m["llm"]["secours"]["modele"], *m["llm"].get("candidats_banc", []),
            m["embeddings"]["modele"], m["reconnaissance"]["defaut"]["modele"],
            *(r["modele"] for r in (m["reconnaissance"].get("par_langue") or {}).values()),
            *m["synthese"]["voix"].values()]
    return list(dict.fromkeys(noms))


def dependances_agents(chemin: Path = PYPROJECT) -> list[str]:
    projet = tomllib.loads(chemin.read_text(encoding="utf-8"))["project"]
    entrees = [*projet.get("dependencies", []), *(d for groupe in projet.get("optional-dependencies", {}).values()
                                                   for d in groupe)]
    return list(dict.fromkeys(re.split(r"[\[<>=!~ ;]", e.strip(), maxsplit=1)[0] for e in entrees))


def dependances_plateforme(chemin: Path = PLATEFORME) -> list[str]:
    if not chemin.exists():
        return []
    noms = []
    for ligne in chemin.read_text(encoding="utf-8").splitlines():
        if ligne.strip() and not ligne.lstrip().startswith("#"):
            noms.append(re.split(r"[\[<>=!~ ]", ligne.strip(), maxsplit=1)[0])
    return noms


def licence_installee(paquet: str) -> str | None:
    """La licence SPDX d'un paquet installé, lue dans ses métadonnées ; None s'il n'est pas installé."""
    try:
        meta = distribution(paquet).metadata
    except PackageNotFoundError:
        return None
    if expression := meta.get("License-Expression"):
        return expression.strip()
    classifiers = [c.split("::")[-1].strip() for c in meta.get_all("Classifier") or [] if c.startswith("License")]
    for c in classifiers:
        if c in CLASSIFIERS:
            return CLASSIFIERS[c]
    return (meta.get("License") or "").strip() or None


def _present(nom: str, document: dict[str, list[str]]) -> bool:
    cle = nom.lower().replace("_", "-")
    return any(e.lower().replace("_", "-") == cle for e in document)


def ecarts(document: dict[str, list[str]] | None = None) -> list[str]:
    """Ce qui manque au document ou y est faux ; une liste vide veut dire « à jour »."""
    document = document if document is not None else lire_document()
    motifs = [f"modèle ou voix absent : {n}" for n in modeles_configures() if not _present(n, document)]
    motifs += [f"dépendance des agents absente : {n}" for n in dependances_agents() if not _present(n, document)]
    motifs += [f"dépendance de la plateforme absente : {n}" for n in dependances_plateforme()
               if not _present(n, document)]
    for element, colonnes in document.items():
        texte = " ".join(colonnes)
        if len(colonnes) >= 4 and not any("€" in c for c in colonnes):            # section 9 : éléments écartés
            motifs.append(f"{element} : coût non indiqué")
        if len(colonnes) >= 4 and re.search(r"-NC-|licence de recherche|recherche Lessac|non commercial|non déclarée",
                                            texte) and "⚠" not in texte:
            motifs.append(f"{element} : licence restrictive non signalée (⚠)")
    for element, colonnes in document.items():
        if len(colonnes) < 6 or "métadonnées du paquet" not in colonnes[-1]:
            continue
        reelle = licence_installee(element)
        if reelle is not None and colonnes[2] != reelle:
            motifs.append(f"{element} : licence écrite « {colonnes[2]} », métadonnées « {reelle} »")
    return motifs


def main() -> int:
    motifs = ecarts()
    for m in motifs:
        print("✗", m)
    print("docs/modeles_licences.md à jour." if not motifs else f"{len(motifs)} écart(s).")
    return 1 if motifs else 0


if __name__ == "__main__":
    sys.exit(main())
