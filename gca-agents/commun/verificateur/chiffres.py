"""Lire tous les chiffres d'un texte, sous toutes leurs formes (D-BNF1, D-BNF13).

Formes reconnues : chiffres latins (12 530, 12,530, 12.530, 36,4), chiffres arabes orientaux (١٢٠, ۱۲۰),
pourcentages, fractions (1/1000), dates (17/09/2026, 2026-09-17) et nombres écrits en lettres (deux, mille,
ألف, alf, tausend…).

Ce qui n'est PAS un chiffre :
- un chiffre collé à des lettres dans un mot, comme en arabizi (« 3andi », « 9rib », « ba3d », « n7eb ») ;
- sauf s'il est suivi d'une unité (« 3000m2 », « 5km ») : là, c'est bien un nombre.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal, InvalidOperation

CHIFFRES_ORIENTAUX = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹٫٬", "01234567890123456789.,")
ESPACES = "   "

NOMBRE = re.compile(r"(?<![\w])(\d{1,3}(?:[   ]\d{3})+(?:[.,]\d+)?|\d+(?:[.,]\d+)*)(?!\d)")
FRACTION = re.compile(r"(?<![\w/])(\d+)/(\d+)(?![\w/])")
DATES = [
    (re.compile(r"(?<!\d)(\d{4})-(\d{2})-(\d{2})(?!\d)"), (1, 2, 3)),          # 2026-09-17
    (re.compile(r"(?<!\d)(\d{1,2})[/.-](\d{1,2})[/.-](\d{4})(?!\d)"), (3, 2, 1)),  # 17/09/2026
]
UNITES = {"m", "m2", "m²", "km", "km2", "ha", "dt", "tnd", "mdt", "kdt", "md", "j", "h", "mn", "min", "s",
          "eur", "usd", "k"}
SUITE_DE_LETTRES = re.compile(r"[^\W\d_]+[2²]?")
# Un mot : des lettres, avec les chiffres de l'arabizi collés (« arb3a », « 3achra », « tes3a ») ; 2=ء 3=ع 5=خ
# 6=ط 7=ح 8=غ 9=ق. Un nombre (« 3000 », « 3000m2 ») n'est pas un mot : NOMBRE le lit à part.
MOT = re.compile(r"[2356789]*[^\W\d_]+(?:[2356789]+[^\W\d_]+)*[2356789]*")

# Nombres en lettres (un seul mot). « un », « one », « ein », « bir » sont exclus : ce sont aussi des articles.
# « neuf » (aussi « nouveau ») est exclu. Lexiques à faire compléter par des locuteurs (docs/a_faire.md).
MOTS_NOMBRES: dict[str, dict[str, int]] = {
    "fr": {"deux": 2, "trois": 3, "quatre": 4, "cinq": 5, "six": 6, "sept": 7, "huit": 8, "dix": 10, "onze": 11,
           "douze": 12, "treize": 13, "quatorze": 14, "quinze": 15, "seize": 16, "vingt": 20, "trente": 30,
           "quarante": 40, "cinquante": 50, "soixante": 60, "cent": 100, "cents": 100, "mille": 1000,
           "million": 1_000_000, "millions": 1_000_000, "milliard": 1_000_000_000, "milliards": 1_000_000_000},
    "en": {"two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
           "eleven": 11, "twelve": 12, "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "hundred": 100,
           "thousand": 1000, "million": 1_000_000, "billion": 1_000_000_000},
    "ar": {"اثنان": 2, "اثنين": 2, "ثلاثة": 3, "ثلاث": 3, "أربعة": 4, "أربع": 4, "خمسة": 5, "خمس": 5, "ستة": 6,
           "سبعة": 7, "ثمانية": 8, "تسعة": 9, "عشرة": 10, "عشر": 10, "عشرون": 20, "عشرين": 20, "مئة": 100,
           "مائة": 100, "ألف": 1000, "آلاف": 1000, "مليون": 1_000_000, "ملايين": 1_000_000},
    "arabizi": {"zouz": 2, "zoz": 2, "thletha": 3, "tletha": 3, "tlatha": 3, "arb3a": 4, "khamsa": 5, "setta": 6,
                "sab3a": 7, "thmanya": 8, "tes3a": 9, "3achra": 10, "3ashra": 10, "miya": 100, "mya": 100,
                "alf": 1000, "alef": 1000, "malyoun": 1_000_000, "melyoun": 1_000_000,
                # dz (relecture D-BF3) ; « tnin », « tlata » exclus : ce sont aussi lundi et mardi.
                "zouj": 2, "zoudj": 2, "thlatha": 3, "arba3a": 4, "khemsa": 5, "sitta": 6, "sebaa": 7,
                "thmenya": 8, "3echra": 10, "mitin": 200, "miyetin": 200, "alfin": 2000, "alaf": 1000,
                "malayin": 1_000_000, "milyoun": 1_000_000, "milyar": 1_000_000_000,
                # tn (relecture D-BF3)
                "khmsa": 5, "ellef": 1000, "malayen": 1_000_000, "mleyen": 1_000_000,
                # ly (relecture D-BF3) ; « tlata » exclu : c'est aussi mardi
                "tlat": 3},
    "de": {"zwei": 2, "drei": 3, "vier": 4, "fünf": 5, "sechs": 6, "sieben": 7, "acht": 8, "neun": 9, "zehn": 10,
           "zwanzig": 20, "hundert": 100, "tausend": 1000, "million": 1_000_000, "millionen": 1_000_000},
    "tr": {"sıfır": 0, "iki": 2, "üç": 3, "dört": 4, "beş": 5, "beşer": 5, "altı": 6, "yedi": 7, "sekiz": 8,
           "dokuz": 9, "on": 10, "yirmi": 20, "otuz": 30, "kırk": 40, "elli": 50, "altmış": 60, "yetmiş": 70,
           "seksen": 80, "doksan": 90, "yüz": 100, "bin": 1000, "milyon": 1_000_000, "milyar": 1_000_000_000,
           "trilyon": 1_000_000_000_000},
}
LEXIQUES_PAR_LANGUE = {
    "fr": ["fr"], "en": ["en", "fr"], "ar": ["ar"], "de": ["de", "en"], "tr": ["tr", "en"],
    "tn": ["arabizi", "fr", "ar"], "dz": ["arabizi", "fr", "ar"], "ly": ["arabizi", "en", "ar"],
}


@dataclass
class NombreLu:
    texte: str
    valeurs: set[Decimal] = field(default_factory=set)       # interprétations possibles (12.530 → 12530 ou 12,53)
    sorte: str = "nombre"                                    # nombre | fraction | mot | date
    date: date | None = None


def decimal(valeur) -> Decimal | None:
    try:
        return Decimal(str(valeur)).normalize()
    except (InvalidOperation, ValueError):
        return None


def _interpretations(brut: str, langue: str) -> tuple[set[Decimal], Decimal | None]:
    """Toutes les lectures possibles d'un nombre écrit, et la lecture préférée dans cette langue."""
    sans_espaces = "".join(c for c in brut if c not in ESPACES)
    lectures: list[str] = []
    if "," in sans_espaces and "." in sans_espaces:
        decimal_sep = "," if sans_espaces.rfind(",") > sans_espaces.rfind(".") else "."
        milliers = "." if decimal_sep == "," else ","
        lectures.append(sans_espaces.replace(milliers, "").replace(decimal_sep, "."))
    elif "," in sans_espaces or "." in sans_espaces:
        sep = "," if "," in sans_espaces else "."
        groupes = sans_espaces.split(sep)
        if len(groupes) == 2:
            lectures.append(sans_espaces.replace(sep, "."))              # décimale
        if all(len(g) == 3 for g in groupes[1:]):
            lectures.append(sans_espaces.replace(sep, ""))               # séparateur des milliers
    else:
        lectures.append(sans_espaces)
    valeurs = {v for v in (decimal(l) for l in lectures) if v is not None}
    milliers_langue = {"en": ",", "de": ".", "tr": "."}.get(langue, ".")
    if len(valeurs) > 1:
        sep = "," if "," in sans_espaces else "."
        prefere = decimal(sans_espaces.replace(sep, "")) if sep == milliers_langue else decimal(
            sans_espaces.replace(sep, "."))
    else:
        prefere = next(iter(valeurs), None)
    return valeurs, prefere


ORDINAUX = {"er", "re", "e", "ème", "eme", "è", "nd", "nde", "st", "rd", "th"}
CHIFFRES_ARABIZI = set("2356789")      # 2=ء, 3=ع, 5=خ, 6=ط, 7=ح, 8=غ, 9=ق


def _apres_est_un_mot(texte: str, debut: int, fin: int) -> bool:
    """Vrai si ce « nombre » fait partie d'un mot et n'est pas un chiffre à contrôler :
    - un chiffre arabizi isolé suivi de lettres (« 3andi », « 9rib », « 7ma ») ;
    - un ordinal (« 1er », « 2ème », « 3rd »).
    Un nombre suivi d'une unité (« 3000m2 ») ou d'un mot quelconque (« 3000dinars ») reste un nombre."""
    m = SUITE_DE_LETTRES.match(texte, fin)
    if not m:
        return False
    suite = m.group().lower()
    if suite in UNITES:
        return False
    if suite in ORDINAUX:
        return True
    return texte[debut:fin] in CHIFFRES_ARABIZI


def lire_dates(texte: str) -> tuple[list[NombreLu], str]:
    """Les dates du texte, et le texte sans elles."""
    trouvees: list[NombreLu] = []

    def remplacer(m: re.Match, ordre: tuple[int, int, int]) -> str:
        a, mo, j = (int(m.group(i)) for i in ordre)
        try:
            trouvees.append(NombreLu(texte=m.group(), sorte="date", date=date(a, mo, j)))
        except ValueError:
            trouvees.append(NombreLu(texte=m.group(), sorte="date"))      # date impossible : rejetée plus loin
        return " "

    for motif, ordre in DATES:
        texte = motif.sub(lambda m, o=ordre: remplacer(m, o), texte)
    return trouvees, texte


def lire_chiffres(texte: str, langue: str) -> list[NombreLu]:
    """Tous les nombres d'un texte déjà débarrassé de ses balises, adresses et dates."""
    texte = texte.translate(CHIFFRES_ORIENTAUX)
    lus: list[NombreLu] = []

    def fraction(m: re.Match) -> str:
        valeur = decimal(Decimal(m.group(1)) / Decimal(m.group(2))) if int(m.group(2)) else None
        lus.append(NombreLu(texte=m.group(), valeurs={valeur} if valeur is not None else set(), sorte="fraction"))
        return " "
    texte = FRACTION.sub(fraction, texte)

    for m in NOMBRE.finditer(texte):
        if _apres_est_un_mot(texte, m.start(1), m.end()):
            continue
        valeurs, _ = _interpretations(m.group(1), langue)
        lus.append(NombreLu(texte=m.group(1).strip(), valeurs=valeurs))

    lexique: dict[str, int] = {}
    for nom in LEXIQUES_PAR_LANGUE.get(langue, ["fr"]):
        lexique.update(MOTS_NOMBRES[nom])
    for m in MOT.finditer(texte.lower()):
        if m.group() in lexique:
            lus.append(NombreLu(texte=m.group(), valeurs={Decimal(lexique[m.group()])}, sorte="mot"))
    return lus


BALISE = re.compile(r"\[\[(.*?)\]\]", re.DOTALL)
ADRESSE = re.compile(r"https?://\S+")
REPERE_J = re.compile(r"\bJ\d{1,3}\b")          # repères J0, J60, J120 d'Afif : des noms d'échéance


def nettoyer_pour_lecture(texte: str, libelles: set[str]) -> str:
    """Le texte sans ce qui n'est pas un chiffre à contrôler : balises (contrôlées à part), adresses,
    repères J0…J120, et libellés tirés des données (noms de zones, références, intitulés de textes)."""
    propre = ADRESSE.sub(" ", BALISE.sub(" ", texte))
    propre = REPERE_J.sub(" ", propre)
    for libelle in sorted(libelles, key=len, reverse=True):
        propre = propre.replace(libelle, " ")
    return propre


def chiffres_de(texte: str, langue: str) -> set[int | float]:
    """Les nombres d'un texte, lus selon les conventions de la langue (pour comparer deux langues, D-BNF13)."""
    _, propre = lire_dates(nettoyer_pour_lecture(texte, set()))
    propre = propre.translate(CHIFFRES_ORIENTAUX)
    resultat: set[int | float] = set()
    for m in NOMBRE.finditer(propre):
        if _apres_est_un_mot(propre, m.start(1), m.end()):
            continue
        _, prefere = _interpretations(m.group(1), langue)
        if prefere is not None:
            resultat.add(int(prefere) if prefere == prefere.to_integral_value() else float(prefere))
    return resultat
