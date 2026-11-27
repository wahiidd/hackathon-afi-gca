"""La table des faits et la rédaction à gabarits (docs/architecture.md §4.4, mécanisme 1).

Le code déclare chaque chiffre que la réponse peut contenir : un Fait tiré d'une EnveloppeOutil, par son chemin
dans `data`. Le LLM ne voit que des étiquettes ({F1}, {F2}…) ; le code les remplace ensuite par la valeur,
écrite selon la langue. Le LLM ne peut donc pas changer un chiffre en le recopiant (D-BNF1, D-BNF13).

    table = TableFaits()
    table.ajouter(enveloppe, "zones[0].price_m2", "prix du m²", unite="DT/m²")      # → F1
    texte = remplir("Le m² coûte {F1} DT.", table, "fr")                           # → « Le m² coûte 100 DT. »

Déclaration automatique (décision Q30) : `table.depuis_enveloppe(enveloppe)` déclare chaque chiffre et chaque
date de l'enveloppe, rattachés à leur entité (zone, lot). Chaque entité a une balise ({Z1}, {L1}) que le LLM écrit
près de ses chiffres ; `controler_gabarit` refuse un chiffre écrit loin de la balise de son entité, ou en clair.
"""
from __future__ import annotations

import re
from datetime import date, datetime
from decimal import Decimal
from typing import Any

from pydantic import BaseModel

from commun.contrats import EnveloppeOutil, Fait

ETIQUETTE = re.compile(r"\{([FZL]\d+)\}")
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


# Clés qui ne sont pas des faits à citer : identifiants, coordonnées, géométries (décision Q30)
CLES_IGNOREES = {"code_zone", "lot_id", "id", "lat", "lon", "gouv_id", "source_id", "extent", "coordinates",
                 "geometry", "location", "row_no"}
# Textes à citer tels quels, qui contiennent des chiffres : numéros d'article, de lot, références
FAITS_TEXTE = {"article", "lot_num", "ref", "version"}
UNITES = {"price_m2": "DT/m²", "largest_available_m2": "m²", "area_total_m2": "m²", "area_developed_m2": "m²",
          "area_lotted_m2": "m²", "distance_km": "km", "amount_tnd": "DT", "rate_tnd": "DT", "tnd_per_1": "DT"}
LIBELLES = {"price_m2": "prix du m²", "lots_available": "lots libres", "largest_available_m2": "plus grand lot libre",
            "area_total_m2": "surface totale", "area_developed_m2": "surface aménagée", "lot_count": "nombre de lots",
            "distance_km": "distance", "area_lotted_m2": "surface du lot", "lot_num": "numéro du lot",
            "rate_date": "date du cours", "rate_tnd": "cours en dinars", "amount_in_currency": "montant converti",
            "amount_tnd": "montant en dinars", "page": "page"}
CONTEXTE = ("category", "name", "kind", "code", "label")      # champs voisins qui disent de quoi parle le chiffre


class Entite(BaseModel):
    id: str                       # « zone:931208 », « lot:5135 »
    balise: str                   # « Z1 », « L1 »
    nom: str
    parent: str | None = None


class TableFaits:
    """Les chiffres permis dans une réponse, numérotés F1, F2… ; les entités, Z1, L1…"""

    def __init__(self) -> None:
        self.faits: list[Fait] = []
        self.entites: dict[str, Entite] = {}
        self._vus: set[tuple] = set()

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

    def _ajouter_fait(self, enveloppe, valeur, libelle, chemin, unite, verifie, entite=None) -> Fait:
        source = enveloppe.sources[0]
        fait = Fait(id=self._nouvel_id(), valeur=valeur, unite=unite, libelle=libelle,
                    appel_id=enveloppe.appel_id or "", chemin=chemin, source_id=source.source_id,
                    date=source.data_as_of or source.last_success,
                    verifie=verifie if isinstance(verifie, bool) else None, entite=entite)
        self.faits.append(fait)
        return fait

    # -------------------------------------------------- déclaration automatique (Q30)

    def _entite(self, ident: str, nom: str, parent: str | None) -> str:
        if ident not in self.entites:
            prefixe = "Z" if ident.startswith("zone:") else "L"
            numero = 1 + sum(1 for e in self.entites.values() if e.balise.startswith(prefixe))
            self.entites[ident] = Entite(id=ident, balise=f"{prefixe}{numero}", nom=nom, parent=parent)
        return ident

    def depuis_enveloppe(self, enveloppe: EnveloppeOutil) -> list[Fait]:
        """Déclare chaque chiffre, date et numéro d'article de l'enveloppe ; rend les faits ajoutés."""
        avant = len(self.faits)
        cle_appel = (enveloppe.tool, repr(sorted((enveloppe.params or {}).items())))
        code = (enveloppe.params or {}).get("code_zone")
        racine = self._entite(f"zone:{code}", f"zone {code}", None) if code else None
        self._parcourir(enveloppe, enveloppe.data, "", racine, None, cle_appel)
        return self.faits[avant:]

    def _parcourir(self, env, valeur, chemin, entite, parent_dict, cle_appel) -> None:
        if isinstance(valeur, dict):
            if valeur.get("code_zone") is not None:
                nom = valeur.get("name_fr") or valeur.get("name") or f"zone {valeur['code_zone']}"
                ident = f"zone:{valeur['code_zone']}"
                self._entite(ident, nom, None)
                if self.entites[ident].nom.startswith("zone "):            # nom provisoire (code tiré des params)
                    self.entites[ident].nom = nom
                entite = ident
            elif valeur.get("lot_id") is not None:
                nom = f"lot {valeur.get('lot_num') or valeur['lot_id']}"
                entite = self._entite(f"lot:{valeur['lot_id']}", nom, entite)
            for cle, v in valeur.items():
                if cle not in CLES_IGNOREES:
                    self._parcourir(env, v, f"{chemin}.{cle}" if chemin else cle, entite, valeur, cle_appel)
        elif isinstance(valeur, list):
            for i, v in enumerate(valeur):
                self._parcourir(env, v, f"{chemin}[{i}]", entite, parent_dict, cle_appel)
        else:
            cle = chemin.rsplit(".", 1)[-1].split("[", 1)[0]
            est_nombre = isinstance(valeur, (int, float)) and not isinstance(valeur, bool)
            est_texte = isinstance(valeur, str) and (DATE_ISO.match(valeur) or (cle in FAITS_TEXTE and
                                                                                 any(c.isdigit() for c in valeur)))
            if not (est_nombre or est_texte) or (cle_appel, chemin) in self._vus:
                return
            self._vus.add((cle_appel, chemin))
            contexte = [str(parent_dict[c]) for c in CONTEXTE if isinstance(parent_dict, dict)
                        and isinstance(parent_dict.get(c), str) and c != cle]
            libelle = LIBELLES.get(cle, cle) + (f" ({', '.join(contexte)})" if contexte else "")
            verifie = parent_dict.get("verified") if isinstance(parent_dict, dict) else None
            self._ajouter_fait(env, valeur, libelle, chemin, UNITES.get(cle), verifie, entite)

    def trouver(self, entite: str | None, cle: str) -> Fait:
        """Le premier fait de cette entité dont le chemin finit par `cle` (ex. « price_m2 »)."""
        for f in self.faits:
            if f.entite == entite and f.chemin.rsplit(".", 1)[-1] == cle:
                return f
        raise GabaritInvalide(f"aucun fait {cle} pour {entite}")

    def balise_de(self, entite: str) -> str:
        return self.entites[entite].balise

    def _balise_texte(self, balise: str) -> str:
        for e in self.entites.values():
            if e.balise == balise:
                sorte, _, code = e.id.partition(":")
                return f"[[{'ZONE' if sorte == 'zone' else 'LOT'}:{code}:{e.nom}]]"
        raise GabaritInvalide(f"balise inconnue : {{{balise}}}")

    def par_id(self, identifiant: str) -> Fait:
        for fait in self.faits:
            if fait.id == identifiant:
                return fait
        raise GabaritInvalide(f"étiquette inconnue : {{{identifiant}}}")

    def pour_llm(self, faits: list[Fait] | None = None) -> str:
        """Les faits tels que le LLM les reçoit, groupés par entité : il écrit l'étiquette, jamais le chiffre."""
        faits = self.faits if faits is None else faits
        if not faits:
            return "Aucun chiffre dans ce résultat."
        lignes = ["Faits disponibles. Écris l'étiquette entre accolades (ex. {F1}), jamais le chiffre. "
                  "Écris la balise de la zone ou du lot (ex. {Z1}) dans la même phrase, la même ligne de liste "
                  "ou la même ligne de tableau que ses chiffres."]
        groupes: dict[str | None, list[Fait]] = {}
        for f in faits:
            groupes.setdefault(f.entite, []).append(f)
        for entite, liste in groupes.items():
            if entite is None:
                lignes.append("Faits généraux (sans zone) :")
            else:
                e = self.entites[entite]
                lignes.append(f"{e.nom} ({e.id}) : balise {{{e.balise}}}")
            for f in liste:
                unite = f" {f.unite}" if f.unite else ""
                a_verifier = " (à vérifier sur l'original)" if f.verifie is False else ""
                lignes.append(f"- {{{f.id}}} = {formater(f.valeur, 'fr')}{unite} : {f.libelle}{a_verifier}")
        return "\n".join(lignes)


def remplir(gabarit: str, table: TableFaits, langue: str) -> str:
    """Remplace chaque {Fn} par la valeur du fait, écrite selon la langue, et chaque {Zn}/{Ln} par la balise de
    son entité. Une étiquette inconnue est refusée."""
    def valeur(m: re.Match) -> str:
        e = m.group(1)
        return formater(table.par_id(e).valeur, langue) if e.startswith("F") else table._balise_texte(e)
    return ETIQUETTE.sub(valeur, gabarit)


LIGNE_A_PART = re.compile(r"^\s*(\||[-*•]\s|\d+[.)]\s)")


def _blocs(gabarit: str) -> list[str]:
    """Paragraphes ; dans un paragraphe, chaque ligne de tableau ou de liste est un bloc à part, avec ses
    sous-lignes indentées (une sous-liste appartient à l'entrée au-dessus d'elle)."""
    blocs: list[str] = []
    for paragraphe in re.split(r"\n\s*\n", gabarit):
        reste: list[str] = []
        entree: list[str] | None = None
        for ligne in paragraphe.splitlines():
            if entree is not None and ligne[:1] in (" ", "\t") and ligne.strip():
                entree.append(ligne)                                     # sous-ligne de l'entrée en cours
            elif LIGNE_A_PART.match(ligne):
                entree = [ligne]
                blocs.append(entree)                                     # type: ignore[arg-type]
            else:
                entree = None
                reste.append(ligne)
        if reste:
            blocs.append("\n".join(reste))
    return ["\n".join(b) if isinstance(b, list) else b for b in blocs]


def controler_gabarit(gabarit: str, table: TableFaits, message_visiteur: str = "", langue: str = "fr") -> list[str]:
    """Les motifs de refus d'un gabarit écrit par le LLM (décision Q30) ; liste vide si tout va bien :
    - étiquette ou balise inconnue ;
    - fait d'une zone ou d'un lot écrit hors du bloc (paragraphe, ligne de liste ou de tableau) de sa balise ;
    - chiffre écrit en clair au lieu de son étiquette, sauf s'il vient du message du visiteur."""
    from commun.verificateur.chiffres import lire_chiffres, lire_dates, nettoyer_pour_lecture

    motifs: list[str] = []
    connues = {f.id for f in table.faits} | {e.balise for e in table.entites.values()}
    for inconnue in sorted({m for m in ETIQUETTE.findall(gabarit) if m not in connues}):
        motifs.append(f"étiquette inconnue : {{{inconnue}}}")

    par_id = {f.id: f for f in table.faits}
    for bloc in _blocs(gabarit):
        presentes = set(ETIQUETTE.findall(bloc))
        for e in presentes:
            fait = par_id.get(e)
            if fait is None or fait.entite is None:
                continue
            entite = table.entites[fait.entite]
            sorte, _, code = entite.id.partition(":")
            if entite.balise not in presentes and f"[[{'ZONE' if sorte == 'zone' else 'LOT'}:{code}" not in bloc:
                motifs.append(f"{{{e}}} ({fait.libelle} de {entite.nom}, {entite.id}) est écrit sans la balise "
                              f"{{{entite.balise}}} de sa {'zone' if sorte == 'zone' else 'lot'} dans la même phrase "
                              f"ou la même ligne")

    noms = {e.nom for e in table.entites.values()}
    clair = nettoyer_pour_lecture(ETIQUETTE.sub(" ", gabarit), noms)
    dates, reste = lire_dates(clair)
    permis = set()
    for n in lire_chiffres(message_visiteur, langue):
        permis |= n.valeurs
    for n in lire_chiffres(reste, langue):
        if not (n.valeurs & permis):
            motifs.append(f"chiffre écrit en clair : {n.texte} (écris l'étiquette {{F…}} du fait, jamais le chiffre)")
    for d in dates:
        motifs.append(f"date écrite en clair : {d.texte} (écris l'étiquette {{F…}} de la date)")
    return motifs
