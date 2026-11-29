"""Garde sur les arguments des appels d'outils : le LLM ne peut pas ajouter un critère que le visiteur n'a pas dit.

Exigences servies : D-BF10 (agent à outils) et D-BF6 (aucune invention). Constat de B02 : sur « Lot de 3000 m²
près d'un port, le moins cher possible », le modèle a ajouté « Sfax » et une activité « port ». La consigne système
ne suffit pas : ce contrôle est fait dans le code, après chaque choix d'outils (Passerelle.choisir_outils).

Règles :
- un critère (lieu, gouvernorat, activité, surface, montant, devise…) doit se retrouver dans ce que le VISITEUR a
  écrit (messages « user » de la conversation), en tenant compte des accents, de l'arabe, de l'arabizi, des
  chiffres arabes orientaux, des nombres en lettres (« trois mille », « zouz alf ») et des unités (2 ha = 20 000 m²) ;
- un identifiant (code de zone, référence d'appel d'offres) peut aussi venir d'un résultat d'outil ;
- un résultat d'outil ne justifie jamais un critère du visiteur (D-BNF14 : une donnée n'est pas une consigne) ;
- un lieu (port, aéroport…) n'est pas une activité : s'il a été dit par le visiteur et que `near` est vide, il y
  est déplacé ; sinon il est retiré ;
- un lieu de référence en partie inventé (« port de Sfax » pour « un port ») est ramené à ce qui a été dit ;
- un filtre oui/non qui réduit les résultats (regional_dev) n'est mis à « oui » que si le visiteur l'a demandé ;
- les autres réglages de l'outil (limit, only_available, topic…) ne sont pas contrôlés ;
- un critère non retrouvé est retiré et signalé dans les notes ; un appel qui perd un argument obligatoire est
  retiré en entier (l'agent demandera l'information au visiteur).

Activité traduite (décision Q31) : quand le LLM écrit l'activité dans une autre langue que le visiteur
(« usine plastique » pour « مصنع بلاستيك »), on la cherche dans le vocabulaire de la plateforme
(commun/vocabulaire.py : territory.activities et territory.labels). Si le visiteur a écrit un libellé de la même
activité, elle est gardée ; sinon elle est retirée et « activity » est ajouté aux précisions à demander au visiteur.
Les noms de lieux ci-dessous sont à remplacer par `territory.labels` quand le vocabulaire des lieux sera lu.
"""
from __future__ import annotations

import re
import unicodedata
from decimal import Decimal
from difflib import SequenceMatcher
from typing import Any, Literal

from commun.llm.modeles import AppelOutil
from commun.vocabulaire import Vocabulaire
from commun.parametres_outils import PARAMETRES
from commun.verificateur.chiffres import (CHIFFRES_ORIENTAUX, LEXIQUES_PAR_LANGUE, MOTS_NOMBRES, NOMBRE,
                                          _apres_est_un_mot, _interpretations, decimal, lire_chiffres)

Sorte = Literal["lieu", "activite", "nombre", "code", "identifiant", "drapeau"]

# Les arguments contrôlés, par outil. Les autres sont des réglages (limit, only_available, topic, status…).
CRITERES: dict[str, dict[str, Sorte]] = {
    "search_zones": {"governorate": "lieu", "near": "lieu", "activity": "activite", "min_area_m2": "nombre",
                     "regional_dev": "drapeau"},
    "score_inputs": {"activity": "activite", "place": "lieu", "code_zone": "identifiant"},
    "zone_details": {"code_zone": "identifiant"},
    "zone_rules": {"code_zone": "identifiant", "activity": "activite"},
    "exchange_rate": {"currency": "code", "amount_tnd": "nombre"},
    "procedure_for_amount": {"amount_tnd": "nombre", "tax": "code"},
    "tender_deadlines": {"ref": "identifiant", "row_no": "identifiant", "code_zone": "identifiant"},
    "late_penalty": {"amount_ht": "nombre", "final_amount_ht": "nombre", "daily_rate": "nombre",
                     "days_late": "nombre"},
    "tuneps_notices": {"ref": "identifiant"},
}

# Outils du serveur MCP de l'ERP AFIF (Afif, décision Q98) : hors de la plateforme, donc hors de PARAMETRES.
# Les chiffres d'une mise à jour viennent de l'agent, jamais du modèle (A-BF18) ; les identifiants viennent de la
# conversation ou d'un résultat d'outil de l'ERP.
CRITERES_ERP: dict[str, dict[str, Sorte]] = {
    "simulate_update": {"project_id": "identifiant", "checkpoint_id": "identifiant",
                        "actual_scope_pct": "nombre", "actual_cost_tnd": "nombre"},
    "propose_update": {"project_id": "identifiant", "checkpoint_id": "identifiant",
                       "actual_scope_pct": "nombre", "actual_cost_tnd": "nombre"},
    "propose_alert_decision": {"alert_id": "identifiant"},
    "propose_declaration": {"project_id": "identifiant"},
    "propose_task_done": {"task_id": "identifiant"},
    "project_detail": {"project_id": "identifiant"},
}

# ---------------------------------------------------------------- équivalences (à faire relire, docs/a_faire.md)

GOUVERNORATS = {
    "tunis": ["tunis", "تونس", "tounes", "tunus"],
    "ariana": ["ariana", "aryana", "أريانة"],
    "ben arous": ["ben arous", "benarous", "ben 3rous", "بن عروس"],
    "manouba": ["manouba", "mannouba", "منوبة"],
    "nabeul": ["nabeul", "nabel", "naboul", "نابل"],
    "zaghouan": ["zaghouan", "zaghwan", "zaghouen", "زغوان"],
    "bizerte": ["bizerte", "bizerta", "benzart", "bnzart", "binzart", "bizert", "بنزرت"],
    "beja": ["béja", "bja", "باجة"],
    "jendouba": ["jendouba", "jandouba", "جندوبة"],
    "kef": ["kef", "le kef", "el kef", "الكاف"],
    "siliana": ["siliana", "sliana", "سليانة"],
    "sousse": ["sousse", "soussa", "sousa", "سوسة"],
    "monastir": ["monastir", "mestir", "المنستير"],
    "mahdia": ["mahdia", "mahdiya", "المهدية"],
    "sfax": ["sfax", "sfaks", "safakis", "sfa9", "صفاقس"],
    "kairouan": ["kairouan", "qairouan", "9irwen", "kairwan", "9ayrawen", "9airouan", "القيروان"],
    "kasserine": ["kasserine", "gasrine", "9asrine", "9asserine", "القصرين"],
    "sidi bouzid": ["sidi bouzid", "sidibouzid", "sidi bou zid", "سيدي بوزيد"],
    "gabes": ["gabès", "9abes", "gabs", "قابس"],
    "medenine": ["médenine", "mednine", "مدنين", "mednin", "mednen"],
    "tataouine": ["tataouine", "tatawin", "تطاوين", "tataween", "tataouin"],
    "gafsa": ["gafsa", "9afsa", "قفصة"],
    "tozeur": ["tozeur", "touzeur", "توزر"],
    "kebili": ["kébili", "9bili", "kbeli", "قبلي"],
}
LIEUX_GENERIQUES = {
    "port": ["port", "ports", "mina", "minaa", "ميناء", "مرسى", "harbour", "harbor", "seaport", "hafen", "liman", "deniz limanı", "liman bölgesi"],
    "aeroport": ["aéroport", "airport", "matar", "mtar", "مطار", "flughafen", "havalimanı", "havaalanı"],
    "autoroute": ["autoroute", "otoroute", "highway", "motorway", "autobahn", "otoyol", "الطريق السيارة", "الطريق السيار", "tari9 sari3", "tariq sari3", "الطريق السريع", "otoban"],
    "gare": ["gare", "train station", "محطة القطار", "bahnhof", "gar", "station train", "tren garı", "tren istasyonu"],
    "frontiere": ["frontière", "border", "حدود", "hdoud", "7doud", "houdoud", "7oudoud", "grenze", "sınır", "7udud", "7dod", "gümrük kapısı"],
    "mer": ["mer", "sea", "بحر", "b7ar", "bhar", "ba7r", "meer", "deniz", "plage", "beach", "akdeniz", "sahil", "kıyı"],
}
CODES = {
    "EUR": ["eur", "euro", "euros", "€", "يورو", "ewro", "avro"],
    "USD": ["usd", "dollar", "dollars", "$", "دولار", "dolar", "abd doları"],
    "GBP": ["gbp", "livre sterling", "livres sterling", "pound", "pounds", "sterlin", "ingiliz sterlini",
            "جنيه إسترليني"],
    "CHF": ["chf", "franc suisse", "francs suisses", "franken"],
    "CAD": ["cad", "dollar canadien", "dollars canadiens"],
    "HT": ["ht", "hors taxe", "hors taxes", "hors tva", "excluding tax", "دون احتساب الأداءات",
           "kdv hariç", "kdv'siz", "vergi hariç"],
    "TTC": ["ttc", "toutes taxes comprises", "including tax", "باعتبار الأداءات", "kdv dahil", "kdv dâhil",
            "vergiler dahil"],
}
# Un filtre oui/non qui réduit les résultats : « oui » seulement si le visiteur l'a demandé.
DRAPEAUX = {
    "regional_dev": ["développement régional", "regional development", "zone de développement", "تنمية جهوية",
                     "tanmia jihawia", "tanmiya jihawia", "التنمية الجهوية", "regionalentwicklung", "bölgesel kalkınma", "tanmiya jihawiya", "tanmiya jihaweeya", "kalkınma bölgesi", "kalkınma teşvikleri"],
}
MOTS_VIDES = {"de", "du", "des", "d", "la", "le", "les", "l", "un", "une", "en", "au", "aux", "a", "the", "of", "an",
              "near", "close", "to", "pres", "proche", "et", "and", "f", "fi", "mel", "men", "el", "al", "من", "في",
              "قرب", "قريب", "zone", "region", "gouvernorat", "governorate", "ville", "city"}
MULTIPLICATEURS_ABREGES = {"k": 1000, "md": 1_000_000, "mdt": 1_000_000, "mio": 1_000_000}
UNITES_SURFACE = {"ha": 10_000, "hectare": 10_000, "hectares": 10_000, "hektar": 10_000, "هكتار": 10_000,
                  "km2": 1_000_000}
LIAISONS = {"et", "and", "w", "و", "und", "ve"}
PREFIXES_ARABES = r"(?:[وبفلك]?ال|[وبفلك])?"
ARABE = str.maketrans({"ة": "ه", "ى": "ي", "ـ": None})


def normaliser(texte: str) -> str:
    """Minuscules, sans accents ni voyelles arabes, chiffres arabes orientaux en chiffres latins."""
    t = unicodedata.normalize("NFKD", texte.translate(CHIFFRES_ORIENTAUX))
    t = "".join(c for c in t if not unicodedata.combining(c))
    return t.lower().translate(ARABE).replace("ı", "i")


def _groupes(table: dict[str, list[str]]) -> dict[str, set[str]]:
    return {cle: {normaliser(v) for v in [cle, *variantes]} for cle, variantes in table.items()}


GROUPES_LIEUX = _groupes(GOUVERNORATS) | _groupes(LIEUX_GENERIQUES)
GROUPES_GENERIQUES = _groupes(LIEUX_GENERIQUES)
GROUPES_CODES = {cle: variantes for cle, variantes in _groupes(CODES).items()}


def _dans(phrase: str, texte: str) -> bool:
    """La phrase (déjà normalisée) est dans le texte (normalisé), comme mot entier ; « بصفاقس » contient « صفاقس »."""
    if not any(c.isalnum() for c in phrase):
        return phrase in texte                                       # symboles : €, $
    arabe = any("؀" <= c <= "ۿ" for c in phrase)
    avant = rf"(?<![^\W_]){PREFIXES_ARABES}" if arabe else r"(?<![^\W_])"
    return re.search(avant + re.escape(phrase) + r"(?![^\W_])", texte) is not None


def _mots(texte: str) -> list[str]:
    return re.findall(r"[^\W_]+", texte)


def _proche(mot: str, mots_visiteur: list[str]) -> bool:
    """Le visiteur a écrit ce mot avec une faute (« bizert », « kairouen ») : mots d'au moins 5 lettres."""
    return len(mot) >= 5 and any(len(m) >= 5 and SequenceMatcher(None, mot, m).ratio() >= 0.85
                                 for m in mots_visiteur)


def _groupe_dit(valeur: str, groupes: dict[str, set[str]], texte: str, approche: bool = False) -> bool | None:
    """Vrai/faux si la valeur appartient à un groupe d'équivalences ; None sinon. `approche` : une variante écrite
    avec une faute compte aussi (lieux ; étude du 27/11, « terain a bizert »)."""
    for variantes in groupes.values():
        if valeur in variantes:
            if any(_dans(v, texte) for v in variantes):
                return True
            mots_visiteur = _mots(texte)
            return approche and any(" " not in v and _proche(v, mots_visiteur) for v in variantes)
    return None


def _mot_dit(mot: str, texte: str, mots_visiteur: list[str]) -> bool:
    if (dans_groupe := _groupe_dit(mot, GROUPES_LIEUX, texte, approche=True)) is not None:
        return dans_groupe
    if _dans(mot, texte):
        return True
    return _proche(mot, mots_visiteur)


def texte_dit(valeur: str, visiteur: str) -> bool:
    """Le texte `valeur` (lieu, activité) se retrouve-t-il dans ce qu'a écrit le visiteur ?"""
    v, texte = normaliser(valeur).strip(), normaliser(visiteur)
    if not v:
        return False
    if (dans_groupe := _groupe_dit(v, GROUPES_LIEUX, texte, approche=True)) is not None:
        return dans_groupe
    utiles = [m for m in _mots(v) if m not in MOTS_VIDES]
    mots_visiteur = _mots(texte)
    return bool(utiles) and all(_mot_dit(m, texte, mots_visiteur) for m in utiles)


def est_un_lieu(valeur: str) -> bool:
    v = normaliser(valeur)
    if any(v in variantes for variantes in GROUPES_GENERIQUES.values()):
        return True
    utiles = [m for m in _mots(v) if m not in MOTS_VIDES]
    return bool(utiles) and all(any(m in variantes for variantes in GROUPES_GENERIQUES.values()) for m in utiles)


def lieux_generiques_dits(valeur: str, visiteur: str) -> str:
    """Les mots de `valeur` qui sont des lieux génériques (port, aéroport…) dits par le visiteur."""
    texte = normaliser(visiteur)
    gardes = []
    for mot in _mots(valeur):
        for variantes in GROUPES_GENERIQUES.values():
            if normaliser(mot) in variantes and any(_dans(v, texte) for v in variantes):
                gardes.append(mot)
    return " ".join(gardes)


# ---------------------------------------------------------------- les nombres dits par le visiteur

def nombres_dits(texte: str, langue: str | None) -> set[Decimal]:
    """Tous les nombres du texte : en chiffres, en lettres (« trois mille », « zouz alf »), avec multiplicateur
    (« 1,5 million », « 1.5 MD », « 3k ») et convertis d'unité (« 2 ha » → 20 000 m²)."""
    langue = langue or "fr"
    valeurs: set[Decimal] = set()
    for n in lire_chiffres(texte, langue):
        valeurs |= n.valeurs

    lexique: dict[str, int] = {}
    for nom in LEXIQUES_PAR_LANGUE.get(langue, ["fr"]):
        lexique |= {normaliser(mot): v for mot, v in MOTS_NOMBRES[nom].items()}
    multiplicateurs = {m: v for m, v in lexique.items() if v >= 1000} | MULTIPLICATEURS_ABREGES

    # Les nombres en chiffres deviennent des jetons « §i » ; un chiffre de l'arabizi (« 9rib ») reste un mot.
    brut = texte.translate(CHIFFRES_ORIENTAUX)
    lus: list[set[Decimal]] = []

    def jeton(m: re.Match) -> str:
        if _apres_est_un_mot(m.string, m.start(1), m.end()):
            return m.group()
        lus.append(_interpretations(m.group(1), langue)[0])
        return f" §{len(lus) - 1} "

    jetons = re.findall(r"§\d+|[^\W_]+", normaliser(NOMBRE.sub(jeton, brut)))

    total = courant = Decimal(0)
    en_cours = False

    def clore() -> None:
        nonlocal total, courant, en_cours
        if en_cours:
            valeurs.add(decimal(total + courant))
        total = courant = Decimal(0)
        en_cours = False

    for i, j in enumerate(jetons):
        suivant = jetons[i + 1] if i + 1 < len(jetons) else ""
        if j.startswith("§"):
            clore()
            for v in lus[int(j[1:])]:
                if suivant in multiplicateurs:
                    valeurs.add(decimal(v * multiplicateurs[suivant]))
                if suivant in UNITES_SURFACE:
                    valeurs.add(decimal(v * UNITES_SURFACE[suivant]))
        elif j in lexique:
            v = Decimal(lexique[j])
            if v == 100:
                courant = (courant or 1) * v
            elif v >= 1000:
                total += (courant or 1) * v
                courant = Decimal(0)
            else:
                courant += v
            en_cours = True
        elif j in LIAISONS and en_cours:
            continue
        else:
            clore()
    clore()
    return valeurs


def _nombre(valeur: Any) -> Decimal | None:
    if isinstance(valeur, bool):
        return None
    if isinstance(valeur, str) and (m := re.fullmatch(r"\s*(\d+)\s*/\s*(\d+)\s*", valeur)) and int(m.group(2)):
        return decimal(Decimal(m.group(1)) / Decimal(m.group(2)))
    return decimal(valeur)


# ---------------------------------------------------------------- la garde

def activite_du_vocabulaire(valeur: str, vocabulaire: Vocabulaire | None) -> str | None:
    """Le code de l'activité que désigne `valeur`, comme la plateforme la résout : le plus long libellé contenu
    dans la valeur, ou qui la contient."""
    if vocabulaire is None:
        return None
    v = normaliser(valeur).strip()
    meilleur: tuple[int, str] | None = None
    for activite in vocabulaire.activites:
        for libelle in [*activite.libelles, *activite.synonymes]:                 # B17 : synonymes de l'ontologie
            l = normaliser(libelle).strip()
            if l and (_dans(l, v) or _dans(v, l)) and (meilleur is None or len(l) > meilleur[0]):
                meilleur = (len(l), activite.code)
    return meilleur[1] if meilleur else None


def activite_dite(valeur: str, visiteur: str, vocabulaire: Vocabulaire | None) -> bool:
    """Le visiteur a-t-il écrit un libellé (dans n'importe quelle langue) de l'activité que désigne `valeur` ?"""
    code = activite_du_vocabulaire(valeur, vocabulaire)
    if code is None:
        return False
    texte = normaliser(visiteur)
    libelles = next([*a.libelles, *a.synonymes] for a in vocabulaire.activites if a.code == code)
    return any(_dans(normaliser(l).strip(), texte) for l in libelles if normaliser(l).strip())


DEVISES_ETRANGERES = r"(?:euros?|eur|€|dollars?|usd|\$|يورو|اليورو|دولار|الدولار|dolar|avro|euro)"


def _montant_en_devise(montant: Decimal, visiteur: str) -> bool:
    """Étude du 27/11 (C07) : « كم دينار يساوي 1000 يورو؟ » ; 1000 est en euros, pas en dinars."""
    texte = normaliser(visiteur).translate(CHIFFRES_ORIENTAUX)
    nombre = re.escape(format(montant.normalize(), "f")).replace("\\.", "[.,]")
    return re.search(rf"(?<![\d.,]){nombre}\s*{DEVISES_ETRANGERES}(?![^\W_])", texte) is not None or \
        re.search(rf"{DEVISES_ETRANGERES}\s*{nombre}(?![\d.,])", texte) is not None


def _lieu_dit_autrement(valeur: str, visiteur: str, vocabulaire: Vocabulaire | None) -> bool:
    """Le visiteur a écrit ce lieu sous un autre nom de la plateforme (« رادس » pour « Radès », territory.labels)."""
    if vocabulaire is None or not vocabulaire.lieux:
        return False
    v, texte = normaliser(valeur).strip(), normaliser(visiteur)
    groupes = {lieu.cle: {normaliser(n) for n in [lieu.cle, *lieu.noms, *lieu.synonymes]} for lieu in vocabulaire.lieux}
    return bool(_groupe_dit(v, groupes, texte, approche=True))


def _zone_nommee_par_le_visiteur(outil: str, valeur: str, visiteur: str, vocabulaire: Vocabulaire | None
                                 ) -> str | None:
    """Le code de la zone si `valeur`, donnée comme lieu à search_zones, est le nom d'une zone de l'AFI écrit par le
    visiteur, et n'est ni un gouvernorat ni un lieu générique (décision Q41). Seulement pour `governorate` : la
    plateforme y refuse tout nom de zone, alors que `near` accepte les villes, dont certaines ont le nom d'une zone
    (« proches de Radès », mesure du 27/11)."""
    if outil != "search_zones" or vocabulaire is None or not vocabulaire.zones:
        return None
    if _groupe_dit(normaliser(valeur), GROUPES_LIEUX, normaliser(visiteur)) is not None:
        return None
    code = vocabulaire.zone_nommee(valeur)
    return code if code is not None and texte_dit(valeur, visiteur) else None


def garder_appel(appel: AppelOutil, *, visiteur: str, contexte: str, langue: str | None,
                 vocabulaire: Vocabulaire | None = None, precisions: list[str] | None = None
                 ) -> tuple[AppelOutil | None, list[str]]:
    """L'appel sans ses critères inventés, et les notes qui le disent. None si l'appel perd un argument obligatoire.

    visiteur : ce qu'a écrit le visiteur (messages « user ») ; contexte : toute la conversation, résultats compris.
    precisions : liste où ajouter les critères à faire préciser au visiteur (ex. « activity »)."""
    criteres = CRITERES.get(appel.nom) or CRITERES_ERP.get(appel.nom, {})
    modele = PARAMETRES.get(appel.nom)
    gardes: dict[str, Any] = {}
    notes: list[str] = []
    nombres: set[Decimal] | None = None

    for champ, valeur in appel.arguments.items():
        sorte = criteres.get(champ)
        if sorte is None or valeur is None:
            gardes[champ] = valeur                                   # réglage de l'outil
            continue
        motif = None
        if sorte == "lieu":
            code = (_zone_nommee_par_le_visiteur(appel.nom, str(valeur), visiteur, vocabulaire)
                    if champ == "governorate" else None)
            if code is not None:                                     # « Menzel Chekir » : une zone, pas un lieu
                return AppelOutil(nom="zone_details", arguments={"code_zone": code}), notes + [
                    f"{appel.nom} : « {valeur} » est le nom d'une zone de l'AFI, pas un gouvernorat ; appel remplacé par zone_details de cette zone"]
            if not texte_dit(str(valeur), visiteur) and not _lieu_dit_autrement(str(valeur), visiteur, vocabulaire):
                dits = lieux_generiques_dits(str(valeur), visiteur) if champ == "near" else ""
                if dits:                                             # « port de Sfax » → « port »
                    gardes[champ] = dits
                    notes.append(f"{appel.nom} : critère « {champ} = {valeur} » ramené à « {dits} » "
                                 f"(le reste est absent du message du visiteur)")
                    continue
                motif = "absent du message du visiteur"
        elif sorte == "activite":
            if est_un_lieu(str(valeur)):
                if ("near" in criteres and appel.arguments.get("near") is None
                        and texte_dit(str(valeur), visiteur)):
                    gardes["near"] = valeur                          # dit par le visiteur : gardé comme lieu
                    notes.append(f"{appel.nom} : « {valeur} » est un lieu, déplacé de activity vers near")
                    continue
                motif = f"« {valeur} » est un lieu, pas une activité"
            elif not texte_dit(str(valeur), visiteur) and not activite_dite(str(valeur), visiteur, vocabulaire):
                motif = "absent du message du visiteur, même dans une autre langue"
            elif vocabulaire is not None and activite_du_vocabulaire(str(valeur), vocabulaire) is None:
                motif = "aucune activité de la plateforme ne correspond"         # la plateforme la refuserait
            if motif and precisions is not None and champ not in precisions and not motif.endswith("activité"):
                precisions.append(champ)
        elif sorte == "nombre":
            nombres = nombres_dits(visiteur, langue) if nombres is None else nombres
            if (n := _nombre(valeur)) is None or n not in nombres:
                motif = "nombre absent du message du visiteur"
            elif champ == "amount_tnd" and _montant_en_devise(n, visiteur):
                motif = ("ce montant est en devise, pas en dinars : l'outil ne convertit que des dinars ; "
                         "donne le cours seulement")
        elif sorte == "code":
            dit = _groupe_dit(normaliser(str(valeur)), GROUPES_CODES, normaliser(visiteur))
            if not dit:
                motif = "absent du message du visiteur"
        elif sorte == "drapeau":
            if valeur is True and not any(_dans(normaliser(p), normaliser(visiteur)) for p in DRAPEAUX[champ]):
                motif = "filtre que le visiteur n'a pas demandé"
        elif sorte == "identifiant":
            if not _dans(normaliser(str(valeur)), normaliser(contexte)):
                motif = "identifiant absent de la conversation et des résultats des outils"
        if motif:
            notes.append(f"{appel.nom} : critère « {champ} = {valeur} » retiré ({motif})")
        else:
            gardes[champ] = valeur
            if vocabulaire is not None and isinstance(valeur, str):               # B17 : le nom que la plateforme
                nom = (vocabulaire.activite_pour_la_plateforme(valeur) if sorte == "activite"    # connaît
                       else vocabulaire.lieu_pour_la_plateforme(valeur) if sorte == "lieu" else valeur)
                if nom != valeur:
                    gardes[champ] = nom
                    notes.append(f"{appel.nom} : « {valeur} » envoyé à la plateforme comme « {nom} » (ontologie)")

    if modele is not None:
        manquants = [c for c, f in modele.model_fields.items() if f.is_required() and c not in gardes]
        if manquants:
            notes.append(f"appel {appel.nom} retiré : il lui faut {', '.join(manquants)}, que le visiteur n'a pas "
                         f"donné (le lui demander)")
            return None, notes
    return appel.model_copy(update={"arguments": gardes}), notes


def garder_appels(appels: list[AppelOutil], messages: list[dict], langue: str | None,
                  vocabulaire: Vocabulaire | None = None, precisions: list[str] | None = None
                  ) -> tuple[list[AppelOutil], list[str]]:
    """La garde sur tous les appels d'un tour, d'après la conversation envoyée au LLM."""
    def contenu(m: dict) -> str:
        return m.get("content") if isinstance(m.get("content"), str) else ""
    visiteur = "\n".join(contenu(m) for m in messages if m.get("role") == "user")
    contexte = "\n".join(contenu(m) for m in messages)
    gardes, notes = [], []
    for appel in appels:
        garde, n = garder_appel(appel, visiteur=visiteur, contexte=contexte, langue=langue,
                                vocabulaire=vocabulaire, precisions=precisions)
        notes += n
        if garde is not None:
            gardes.append(garde)
    return gardes, notes
