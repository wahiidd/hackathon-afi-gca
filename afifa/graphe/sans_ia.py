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
           "max": "plus grand lot libre {F} m²"},
    "en": {"intro": "Here are the AFI zones I found:",
           "elargi": "No zone meets all your criteria; here are the closest ones:",
           "aucune": "I found no matching zone in the AFI data.",
           "prix": "price {F} TND/m²", "prix_inconnu": "price unknown", "lots": "{F} free plots",
           "max": "largest free plot {F} m²"},
    "ar": {"intro": "هذه المناطق الصناعية التي وجدتها في معطيات الوكالة :",
           "elargi": "لا توجد منطقة تستجيب لكل الشروط ؛ هذه الأقرب :",
           "aucune": "لم أجد أي منطقة مناسبة في معطيات الوكالة.",
           "prix": "السعر {F} دينار للمتر المربع", "prix_inconnu": "السعر غير معروف", "lots": "{F} مقاسم شاغرة",
           "max": "أكبر مقسم شاغر {F} متر مربع"},
}


def textes(langue: str) -> dict[str, str]:
    return TEXTES.get(langue if langue != "tn" else "fr", TEXTES["fr"])


def zones_des_enveloppes(enveloppes: list[EnveloppeOutil]) -> list[str]:
    """Les codes des zones trouvées par search_zones, sans doublon, dans l'ordre."""
    codes: list[str] = []
    for e in enveloppes:
        if e.tool == "search_zones" and isinstance(e.data, dict):
            for z in e.data.get("zones") or []:
                if z.get("code_zone") and z["code_zone"] not in codes:
                    codes.append(str(z["code_zone"]))
    return codes


def gabarit_sans_ia(enveloppes: list[EnveloppeOutil], table: TableFaits, langue: str, elargi: bool,
                    zones_max: int = 5) -> str | None:
    """Une liste des zones avec leurs faits (étiquettes) ; None s'il n'y a aucune zone."""
    t = textes(langue)
    codes = zones_des_enveloppes(enveloppes)[:zones_max]
    if not codes:
        return None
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
    return "\n".join(lignes)
