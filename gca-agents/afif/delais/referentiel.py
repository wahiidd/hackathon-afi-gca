"""Le référentiel des délais d'Afif (A-ANX2) : les règles de la plateforme, complétées par donnees/afif/referentiel_delais.yaml.

La plateforme donne les chiffres (durée, unité, article, statut) ; le fichier YAML donne ce qu'elle ne porte pas encore :
catégorie (réglementaire, interne, contractuel, indicatif), phase, déclencheur en français, pièce justificative,
responsable, et les mots qui font reconnaître la règle dans une question. Modifier ce fichier ne demande aucun code.
"""
from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field

from afif.garde import normaliser

FICHIER = Path(__file__).resolve().parents[2] / "donnees" / "afif" / "referentiel_delais.yaml"
Categorie = Literal["reglementaire", "interne", "contractuel", "indicatif", "a_qualifier"]

# A-BF03 : rang de la source, comme legal.texts.rank (1 décret, 3 note interne, 4 contractuel)
RANG = {"reglementaire": 1, "interne": 3, "indicatif": 3, "contractuel": 4}
LIBELLES_CATEGORIE = {
    "reglementaire": "délai réglementaire",
    "interne": "délai interne AFI (jamais un délai légal)",
    "contractuel": "délai contractuel",
    "indicatif": "délai indicatif de pilotage (indicateur de gestion, pas une obligation juridique)",
    "a_qualifier": "délai à qualifier (catégorie inconnue)",
}
# Type de document de la plateforme → catégorie, pour une règle absente du fichier YAML
PAR_DOCUMENT = {"decree": "reglementaire", "law": "reglementaire", "internal_note": "interne",
                "zone_spec": "contractuel", "contract": "contractuel"}


class FicheDelai(BaseModel):
    model_config = ConfigDict(extra="forbid", coerce_numbers_to_str=True)   # « 104 » écrit sans guillemets
    categorie: Categorie
    phase: str
    declencheur: str
    piece: str
    responsable: str
    mots: list[list[str]] = Field(default_factory=list)


class Referentiel(BaseModel):
    model_config = ConfigDict(extra="forbid")
    regles: dict[str, FicheDelai]

    def fiche(self, rule_id: str, document_kind: str | None = None) -> FicheDelai:
        """La fiche de la règle ; à défaut, une fiche minimale déduite du type de document."""
        if rule_id in self.regles:
            return self.regles[rule_id]
        categorie = PAR_DOCUMENT.get(document_kind or "", "contractuel" if rule_id.startswith("zone-") else
                                     "a_qualifier")
        return FicheDelai(categorie=categorie, phase="(non renseignée)", declencheur="(voir la règle)",
                          piece="(non renseignée)", responsable="(non renseigné)")


def mots_normalises(texte: str) -> str:
    """Le texte sans accents ni majuscules, la ponctuation remplacée par des espaces (« l'art. 104 » → « l art 104 »)."""
    return " " + re.sub(r"[^\w]+", " ", normaliser(texte)).strip() + " "


def contient(texte_normalise: str, mot: str) -> bool:
    """Le mot (ou l'expression) commence au début d'un mot du texte : « soumi » trouve « soumission »."""
    return re.search(r"(?<!\w)" + re.escape(mots_normalises(mot).strip()), texte_normalise) is not None


@lru_cache(maxsize=1)
def charger_referentiel(fichier: Path = FICHIER) -> Referentiel:
    return Referentiel.model_validate(yaml.safe_load(fichier.read_text(encoding="utf-8")))
