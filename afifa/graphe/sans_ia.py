"""Réponse écrite par le code, sans LLM (D-BNF4) : un gabarit tiré des seuls résultats d'outils.

Elle sert quand le LLM est coupé, et après deux rejets du contrôle (décision Q29). Elle passe par le même
contrôle que la réponse du LLM. Textes en fr, en et ar ; les autres langues reçoivent le français, en attendant
B10 (docs/a_faire.md).
"""
from __future__ import annotations

from commun.contrats import EnveloppeOutil
from commun.verificateur import TableFaits

TEXTES = {
    "fr": {"intro": "Voici les zones de l'AFI que j'ai trouvées :",
           "elargi": "Aucune zone ne remplit tous vos critères ; voici les plus proches :",
           "aucune": "Je n'ai trouvé aucune zone qui corresponde dans les données de l'AFI.",
           "prix": "prix {F} DT/m²", "prix_inconnu": "prix non connu", "lots": "{F} lots libres",
           "max": "plus grand lot libre {F} m²",
           "change": "{montant} DT = {converti} {devise}, au cours BCT du {date} (conversion indicative)"},
    "en": {"intro": "Here are the AFI zones I found:",
           "elargi": "No zone meets all your criteria; here are the closest ones:",
           "aucune": "I found no matching zone in the AFI data.",
           "prix": "price {F} TND/m²", "prix_inconnu": "price unknown", "lots": "{F} free plots",
           "max": "largest free plot {F} m²",
           "change": "{montant} TND = {converti} {devise}, at the BCT rate of {date} (indicative)"},
    "ar": {"intro": "هذه المناطق الصناعية التي وجدتها في معطيات الوكالة :",
           "elargi": "لا توجد منطقة تستجيب لكل الشروط ؛ هذه الأقرب :",
           "aucune": "لم أجد أي منطقة مناسبة في معطيات الوكالة.",
           "prix": "السعر {F} دينار للمتر المربع", "prix_inconnu": "السعر غير معروف", "lots": "{F} مقاسم شاغرة",
           "max": "أكبر مقسم شاغر {F} متر مربع",
           "change": "{montant} دينار = {converti} {devise}، حسب سعر البنك المركزي ليوم {date} (تحويل تقريبي)"},
}


def textes(langue: str) -> dict[str, str]:
    return TEXTES.get(langue if langue != "tn" else "fr", TEXTES["fr"])


def zones_des_enveloppes(enveloppes: list[EnveloppeOutil]) -> list[str]:
    """Les codes des zones trouvées par search_zones ou détaillées par zone_details, sans doublon, dans l'ordre."""
    codes: list[str] = []
    for e in enveloppes:
        if not isinstance(e.data, dict):
            continue
        if e.tool == "search_zones":
            zones = e.data.get("zones") or []
        elif e.tool == "zone_details" and isinstance(e.data.get("zone"), dict):
            zones = [e.data["zone"]]
        else:
            zones = []
        for z in zones:
            if z.get("code_zone") and str(z["code_zone"]) not in codes:
                codes.append(str(z["code_zone"]))
    return codes


def _ligne_change(enveloppes: list[EnveloppeOutil], table: TableFaits, t: dict[str, str]) -> str | None:
    for e in enveloppes:
        if e.tool == "exchange_rate" and isinstance(e.data, dict) and e.data.get("amount_in_currency") is not None:
            try:
                etiquette = lambda cle: "{" + table.trouver(None, cle).id + "}"            # noqa: E731
                return "- " + t["change"].format(montant=etiquette("amount_tnd"),
                                                 converti=etiquette("amount_in_currency"),
                                                 devise=e.data.get("currency") or "", date=etiquette("rate_date"))
            except Exception:                                              # noqa: BLE001 - champ absent
                return None
    return None


def gabarit_sans_ia(enveloppes: list[EnveloppeOutil], table: TableFaits, langue: str, elargi: bool,
                    zones_max: int = 5) -> str | None:
    """Une liste des zones avec leurs faits (étiquettes) ; None s'il n'y a aucune zone."""
    t = textes(langue)
    codes = zones_des_enveloppes(enveloppes)[:zones_max]
    change = _ligne_change(enveloppes, table, t)
    if not codes:
        return change
    lignes = [t["elargi"] if elargi else t["intro"]]
    for code in codes:
        entite = f"zone:{code}"
        morceaux = []
        for cle, gabarit in (("price_m2", "prix"), ("lots_available", "lots"), ("largest_available_m2", "max")):
            try:
                morceaux.append(t[gabarit].replace("{F}", "{" + table.trouver(entite, cle).id + "}"))
            except Exception:                                              # noqa: BLE001 - valeur absente
                if cle == "price_m2":
                    morceaux.append(t["prix_inconnu"])
        lignes.append(f"- {{{table.balise_de(entite)}}} : {', '.join(morceaux)}")
    if change:
        lignes.append(change)
    return "\n".join(lignes)
