"""La table des faits et la rédaction à gabarits (docs/architecture.md §4.4, mécanisme 1).

Le code déclare chaque chiffre que la réponse peut contenir : un Fait tiré d'une EnveloppeOutil, par son chemin
dans `data`. Le LLM ne voit que des étiquettes ({F1}, {F2}…) ; le code les remplace ensuite par la valeur,
écrite selon la langue. Le LLM ne peut donc pas changer un chiffre en le recopiant (D-BNF1, D-BNF13).

    table = TableFaits()
    table.ajouter(enveloppe, "zones[0].price_m2", "prix du m²", unite="DT/m²")      # → F1
    texte = remplir("Le m² coûte {F1} DT.", table, "fr")                           # → « Le m² coûte 100 DT. »
"""
from __future__ import annotations

import re
from datetime import date, datetime
from decimal import Decimal
from typing import Any

from commun.contrats import EnveloppeOutil, Fait

ETIQUETTE = re.compile(r"\{(F\d+)\}")
MORCEAU_DE_CHEMIN = re.compile(r"\[(\d+)\]|\.?([^.\[\]]+)")
DATE_ISO = re.compile(r"^(\d{4})-(\d{2})-(\d{2})")

# Séparateurs des milliers et des décimales, par langue (U+202F : espace fine insécable)
SEPARATEURS = {
    "fr": (" ", ","), "tn": (" ", ","), "dz": (" ", ","), "ly": (" ", ","),
    "ar": (" ", ","), "en": (",", "."), "de": (".", ","), "tr": (".", ","),
}


class GabaritInvalide(Exception):
    """Un chemin introuvable, une valeur absente ou une étiquette inconnue."""


def valeur_au_chemin(data: Any, chemin: str) -> Any:
    """La valeur de `data` au chemin « zones[0].price_m2 », « [0].j120 » ou « rule.params.cap_pct »."""
    valeur = data
    for indice, cle in MORCEAU_DE_CHEMIN.findall(chemin):
        try:
            valeur = valeur[int(indice)] if indice else valeur[cle]
        except (KeyError, IndexError, TypeError):
            raise GabaritInvalide(f"chemin introuvable dans les données : {chemin}") from None
    return valeur


def _parent(data: Any, chemin: str) -> Any:
    morceaux = MORCEAU_DE_CHEMIN.findall(chemin)[:-1]
    valeur = data
    for indice, cle in morceaux:
        valeur = valeur[int(indice)] if indice else valeur[cle]
    return valeur


def formater(valeur: Any, langue: str) -> str:
    """Un chiffre écrit selon la langue ; une date en JJ/MM/AAAA ; un texte tel quel."""
    milliers, decimale = SEPARATEURS.get(langue, SEPARATEURS["fr"])
    if isinstance(valeur, (datetime, date)):
        return valeur.strftime("%d/%m/%Y")
    if isinstance(valeur, str):
        m = DATE_ISO.match(valeur)
        return f"{m.group(3)}/{m.group(2)}/{m.group(1)}" if m else valeur
    if isinstance(valeur, float) and valeur.is_integer():
        valeur = int(valeur)
    if isinstance(valeur, int):
        return f"{valeur:,}".replace(",", milliers)
    texte = format(Decimal(repr(valeur)), "f")                                 # jamais « 1e-05 »
    signe, texte = ("-", texte[1:]) if texte.startswith("-") else ("", texte)
    entier, _, fraction = texte.partition(".")
    return signe + f"{int(entier):,}".replace(",", milliers) + (f"{decimale}{fraction}" if fraction else "")


class TableFaits:
    """Les chiffres permis dans une réponse, numérotés F1, F2…"""

    def __init__(self) -> None:
        self.faits: list[Fait] = []

    def _nouvel_id(self) -> str:
        return f"F{len(self.faits) + 1}"

    def ajouter(self, enveloppe: EnveloppeOutil, chemin: str, libelle: str, unite: str | None = None) -> Fait:
        """Déclare la valeur de `enveloppe.data` au `chemin` comme fait citable."""
        valeur = valeur_au_chemin(enveloppe.data, chemin)
        if valeur is None:
            raise GabaritInvalide(f"{chemin} : valeur absente dans les données (dire « je ne sais pas »)")
        if isinstance(valeur, bool) or not isinstance(valeur, (int, float, str)):
            raise GabaritInvalide(f"{chemin} : ce n'est ni un nombre ni un texte")
        parent = _parent(enveloppe.data, chemin)
        verifie = parent.get("verified") if isinstance(parent, dict) else None
        return self._ajouter_fait(enveloppe, valeur, libelle, chemin, unite, verifie)

    def deriver(self, enveloppe: EnveloppeOutil, valeur: int | float, libelle: str, chemin: str,
                unite: str | None = None) -> Fait:
        """Un fait calculé par le code à partir des données (ex. le nombre de zones : chemin « len(zones) »)."""
        return self._ajouter_fait(enveloppe, valeur, libelle, chemin, unite, None)

    def _ajouter_fait(self, enveloppe, valeur, libelle, chemin, unite, verifie) -> Fait:
        source = enveloppe.sources[0]
        fait = Fait(id=self._nouvel_id(), valeur=valeur, unite=unite, libelle=libelle, appel_id=enveloppe.appel_id,
                    chemin=chemin, source_id=source.source_id, date=source.data_as_of or source.last_success,
                    verifie=verifie if isinstance(verifie, bool) else None)
        self.faits.append(fait)
        return fait

    def par_id(self, identifiant: str) -> Fait:
        for fait in self.faits:
            if fait.id == identifiant:
                return fait
        raise GabaritInvalide(f"étiquette inconnue : {{{identifiant}}}")

    def pour_llm(self) -> str:
        """Les faits tels que le LLM les reçoit : il doit écrire l'étiquette, jamais le chiffre lui-même."""
        lignes = ["Faits disponibles. Écris l'étiquette entre accolades (ex. {F1}), jamais le chiffre :"]
        for f in self.faits:
            unite = f" {f.unite}" if f.unite else ""
            lignes.append(f"- {{{f.id}}} = {formater(f.valeur, 'fr')}{unite} : {f.libelle}")
        return "\n".join(lignes)


def remplir(gabarit: str, table: TableFaits, langue: str) -> str:
    """Remplace chaque {Fn} par la valeur du fait, écrite selon la langue. Une étiquette inconnue est refusée."""
    return ETIQUETTE.sub(lambda m: formater(table.par_id(m.group(1)).valeur, langue), gabarit)
