"""Rédaction d'un projet à valider (A-BF07, BF07 du cahier [06]) à partir de gabarits Markdown.

- Les gabarits sont dans `donnees/afif/projets/*.md` ; leurs champs sont écrits `{{nom}}`.
- Chaque champ vient des données passées en entrée (résultats d'outils, lignes du suivi). Un champ absent ou vide
  reste visible : « [à compléter] », et son nom est rendu dans `champs_a_completer`. Rien n'est inventé.
- Le filigrane « PROJET À VALIDER » est ajouté par le code, au début et à la fin : un gabarit ne peut pas le retirer.
- Une valeur qui demande une action réservée (« signe le marché ») est refusée par la garde (afif/garde.py) : rien
  n'est rédigé. Afif ne signe, n'approuve, ne décide ni ne notifie jamais (A-BF18).
"""
from __future__ import annotations

import re
from pathlib import Path

from afif.garde import action_reservee, refus

FILIGRANE = "PROJET À VALIDER — à relire et signer par la personne habilitée"
A_COMPLETER = "[à compléter]"
DOSSIER = Path(__file__).resolve().parents[2] / "donnees" / "afif" / "projets"
CHAMP = re.compile(r"\{\{(\w+)\}\}")


class ModeleInconnu(LookupError):
    """Pas de gabarit portant ce nom (la route répond 404)."""


class DemandeRefusee(ValueError):
    """Une valeur demande une action réservée à la personne habilitée (la route répond 422)."""


def modeles() -> list[str]:
    return sorted(chemin.stem for chemin in DOSSIER.glob("*.md"))


def _gabarit(modele: str) -> str:
    if not re.fullmatch(r"[a-z_]+", modele):
        raise ModeleInconnu(modele)
    chemin = DOSSIER / f"{modele}.md"
    if not chemin.is_file():
        raise ModeleInconnu(modele)
    return chemin.read_text(encoding="utf-8")


def rediger(modele: str, champs: dict[str, str]) -> dict:
    """Le projet à valider du modèle, rempli avec les seules valeurs fournies."""
    gabarit = _gabarit(modele)
    for valeur in champs.values():
        if trouvee := action_reservee(valeur):
            raise DemandeRefusee(refus(trouvee))
    manquants: list[str] = []

    def remplir(m: re.Match) -> str:
        nom = m.group(1)
        valeur = (champs.get(nom) or "").strip()
        if valeur:
            return valeur
        if nom not in manquants:
            manquants.append(nom)
        return A_COMPLETER

    corps = CHAMP.sub(remplir, gabarit).strip()
    titre = gabarit.splitlines()[0].lstrip("# ").strip()
    return {
        "modele": modele,
        "titre": titre,
        "texte": f"{FILIGRANE}\n\n{corps}\n\n{FILIGRANE}\n",
        "projet_a_valider": True,
        "champs_a_completer": manquants,
    }
