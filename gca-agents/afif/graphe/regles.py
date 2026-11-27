"""Lecture par règles d'une demande de seuil (A-BF04) : catégorie, montant, HT ou TTC. Sans LLM.

Quand la catégorie ET le montant sont lus, Afif appelle `procedure_for_amount` directement : la réponse est
exacte et prend moins d'une seconde. Sinon, la question passe au LLM (choix des outils).

    lire_seuil("travaux de 450 000 DT TTC")   # DemandeSeuil(categorie="works", montant=450000, taxe="TTC")

Les mots-clés sont à faire relire (arabe, tunisien) : docs/a_faire.md. La catégorie lue ici n'est qu'une
proposition : pour le contrôle du plan, une personne la confirme (B31, architecture.md §9.1).
"""
from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation
from typing import Literal

from pydantic import BaseModel

from afif.garde import normaliser

Categorie = Literal["works", "it_studies_supplies", "supplies_other", "studies_other"]
CHIFFRES_ORIENTAUX = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")

# Dans l'ordre : l'informatique d'abord (« études informatiques » n'est pas une étude « autre »)
CATEGORIES: list[tuple[Categorie, str]] = [
    ("it_studies_supplies", r"informatique|logiciel|ordinateur|serveur|اعلامي|برمجي|حاسوب|حواسيب"),
    ("works", r"\btravaux\b|\bconstruction\b|\bamenagement|\brehabilitation\b|\bchantier\b|\bvoirie\b|"
              r"اشغال|بناء|تهيئه"),
    ("studies_other", r"\betudes?\b|دراسه|دراسات"),
    ("supplies_other", r"\bfournitures?\b|\bequipements?\b|\bacquisition\b|تزويد|اقتناء|معدات|لوازم"),
]

MONNAIE = r"(?:dt|tnd|dinars?|d\.t\.?|دينار|دنانير|د\.ت|د ت)\b"
MONTANT = re.compile(
    r"(\d{1,3}(?:[   .]\d{3})+(?:,\d+)?|\d+(?:[,.]\d+)?)\s*"
    r"(mille|k|md|millions?|الف|مليون|م\.د)?\s*" + MONNAIE)
MULTIPLES = {"mille": 1000, "k": 1000, "الف": 1000, "md": 1_000_000, "million": 1_000_000,
             "millions": 1_000_000, "مليون": 1_000_000, "م.د": 1_000_000}
HT = re.compile(r"\bht\b|\bhtva\b|hors tax|دون احتساب الاداءات|بدون اداءات|دون اداءات|خارج الاداءات")
TTC = re.compile(r"\bttc\b|toutes taxes|باحتساب الاداءات|بكل الاداءات|جميع الاداءات|باحتساب كل الاداءات")


class DemandeSeuil(BaseModel):
    categorie: Categorie | None = None
    montant: float | None = None
    taxe: Literal["HT", "TTC"] | None = None

    @property
    def complete(self) -> bool:
        return self.categorie is not None and self.montant is not None


def _montant(texte: str) -> float | None:
    m = MONTANT.search(texte)
    if m is None:
        return None
    brut = re.sub(r"[   ]", "", m.group(1))
    if re.fullmatch(r"\d{1,3}(?:\.\d{3})+", brut):                     # « 450.000 » : séparateur de milliers
        brut = brut.replace(".", "")
    try:
        valeur = Decimal(brut.replace(",", "."))
    except InvalidOperation:
        return None
    valeur *= MULTIPLES.get(m.group(2) or "", 1)
    return float(valeur)


def lire_seuil(message: str) -> DemandeSeuil:
    texte = normaliser(message).translate(CHIFFRES_ORIENTAUX)
    categorie = next((c for c, motif in CATEGORIES if re.search(motif, texte)), None)
    taxe = "HT" if HT.search(texte) else ("TTC" if TTC.search(texte) else None)
    return DemandeSeuil(categorie=categorie, montant=_montant(texte), taxe=taxe)
