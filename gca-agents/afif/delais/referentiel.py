"""Le référentiel des délais d'Afif (A-ANX2) : les règles de la plateforme, complétées par donnees/afif/referentiel_delais.yaml.

La plateforme donne les chiffres (durée, unité, article, statut) ; le fichier YAML donne ce qu'elle ne porte pas encore :
catégorie (réglementaire, interne, contractuel, indicatif), phase, déclencheur en français, pièce justificative,
responsable, et les mots qui font reconnaître la règle dans une question. Modifier ce fichier ne demande aucun code.
"""
from __future__ import annotations

import re
import datetime as dt
from datetime import date
from functools import lru_cache
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, model_validator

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


class SourceRegle(BaseModel):
    """Le texte qui fonde une règle définie dans le référentiel : document, article, date du texte."""
    model_config = ConfigDict(extra="forbid", coerce_numbers_to_str=True)
    document: str = Field(min_length=3)
    article: str | None = None
    date: dt.date | None = None
    verifie: bool = False                 # lu sur l'original ? Par défaut non : « à vérifier sur l'original »


class VersionCalcul(BaseModel):
    """Une version de la règle de calcul, valable du `valide_du` au `valide_au` (bornes incluses, facultatives).

    Le moteur (afif/delais/moteur.py) ne lit QUE ces champs : changer une durée, une unité, un décompte ou un statut
    se fait ici, sans code. Une règle que la plateforme connaît reste calculée par la plateforme (outil deadline).
    """
    model_config = ConfigDict(extra="forbid")
    resume: str
    duree: int = Field(gt=0, le=3660)
    unite: Literal["calendar", "working"]
    sens: Literal["after", "before"] = "after"
    decompte: Literal["jour_declencheur_exclu", "jour_declencheur_inclus"] = "jour_declencheur_exclu"
    statut: Literal["active", "to_confirm"]
    source: SourceRegle
    valide_du: date | None = None
    valide_au: date | None = None

    @model_validator(mode="after")
    def _resume_coherent(self) -> "VersionCalcul":
        """Le résumé est montré tel quel : un nombre qu'il contient doit être la durée (sinon le vérificateur bloque)."""
        autres = {int(n) for n in re.findall(r"\d+", self.resume)} - {self.duree}
        if autres:
            raise ValueError(f"le résumé « {self.resume} » contient un nombre différent de la durée ({self.duree})")
        return self

    def valable_le(self, jour: date) -> bool:
        return (self.valide_du is None or self.valide_du <= jour) and (self.valide_au is None or jour <= self.valide_au)


class FicheDelai(BaseModel):
    model_config = ConfigDict(extra="forbid", coerce_numbers_to_str=True)   # « 104 » écrit sans guillemets
    categorie: Categorie
    phase: str
    declencheur: str
    piece: str
    responsable: str
    mots: list[list[str]] = Field(default_factory=list)
    calcul: list[VersionCalcul] = Field(default_factory=list)   # vide : la règle est calculée par la plateforme
    # Historique d'une règle de la plateforme (facultatif) : période où elle s'applique, si on la connaît
    valide_du: date | None = None
    valide_au: date | None = None

    @model_validator(mode="after")
    def _interne_jamais_en_vigueur_sans_note_datee(self) -> "FicheDelai":
        """Annexe 2, 2.1 et 2.3 : un délai interne sans note datée reste « À CONFIRMER » (jamais un délai légal)."""
        for v in self.calcul:
            if self.categorie in ("interne", "a_qualifier") and v.statut == "active" and v.source.date is None:
                raise ValueError("une règle interne sans note datée (source.date) doit rester À CONFIRMER "
                                 "(statut: to_confirm)")
        if self.categorie != "reglementaire" and any(v.source.document.lower().startswith("décret") for v in
                                                      self.calcul):
            raise ValueError("une règle fondée sur un décret doit être de catégorie « reglementaire »")
        return self

    @property
    def historique_connu(self) -> bool:
        bornes = [self.valide_du, self.valide_au] + [b for v in self.calcul for b in (v.valide_du, v.valide_au)]
        return any(b is not None for b in bornes)


class Referentiel(BaseModel):
    model_config = ConfigDict(extra="forbid")
    mis_a_jour: date | None = None                        # date de la dernière relecture du fichier
    jours_feries: dict[date, str] = Field(default_factory=dict)
    jours_feries_complets_pour: list[int] = Field(default_factory=list)   # années dont la liste est complète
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


def charger_referentiel(fichier: Path | None = None) -> Referentiel:
    """Le référentiel, relu dès que le fichier change (pas de redémarrage pour modifier une règle)."""
    fichier = Path(fichier or FICHIER)
    return _charger(fichier, fichier.stat().st_mtime_ns, fichier.stat().st_size)


@lru_cache(maxsize=8)
def _charger(fichier: Path, _mtime: int, _taille: int) -> Referentiel:
    return Referentiel.model_validate(yaml.safe_load(fichier.read_text(encoding="utf-8")))
