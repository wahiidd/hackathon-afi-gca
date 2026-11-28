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
           "change": "{montant} DT = {converti} {devise}, au cours BCT du {date} (conversion indicative)",
           "cours": "1 {devise} = {cours} DT, au cours BCT du {date} (indicatif)",
           "interdite": "{Z} : activité interdite par le cahier de la zone",
           "permise": "{Z} : activité non interdite par le cahier de la zone",
           "inconnue": "{Z} : pas de cahier de zone, on ne sait pas si cette activité y est interdite"},
    "en": {"intro": "Here are the AFI zones I found:",
           "elargi": "No zone meets all your criteria; here are the closest ones:",
           "aucune": "I found no matching zone in the AFI data.",
           "prix": "price {F} TND/m²", "prix_inconnu": "price unknown", "lots": "{F} free plots",
           "max": "largest free plot {F} m²",
           "change": "{montant} TND = {converti} {devise}, at the BCT rate of {date} (indicative)",
           "cours": "1 {devise} = {cours} TND, at the BCT rate of {date} (indicative)",
           "interdite": "{Z}: activity banned by the zone specification",
           "permise": "{Z}: activity not banned by the zone specification",
           "inconnue": "{Z}: no zone specification, so it is not known whether this activity is banned"},
    "ar": {"intro": "هذه المناطق الصناعية التي وجدتها في معطيات الوكالة :",
           "elargi": "لا توجد منطقة تستجيب لكل الشروط ؛ هذه الأقرب :",
           "aucune": "لم أجد أي منطقة مناسبة في معطيات الوكالة.",
           "prix": "السعر {F} دينار للمتر المربع", "prix_inconnu": "السعر غير معروف", "lots": "{F} مقاسم شاغرة",
           "max": "أكبر مقسم شاغر {F} متر مربع",
           "change": "{montant} دينار = {converti} {devise}، حسب سعر البنك المركزي ليوم {date} (تحويل تقريبي)",
           "cours": "1 {devise} = {cours} دينار، حسب سعر البنك المركزي ليوم {date} (تقريبي)",
           "interdite": "{Z} : النشاط ممنوع حسب كراس شروط المنطقة",
           "permise": "{Z} : النشاط غير ممنوع حسب كراس شروط المنطقة",
           "inconnue": "{Z} : لا يوجد كراس شروط للمنطقة، فلا نعرف إن كان هذا النشاط ممنوعا"},
}

# Campagne du 28/11 : un repli sans IA en turc ou en allemand sortait en français. Traduction de l'équipe, à relire.
TEXTES["de"] = {
    "intro": "Hier sind die AFI-Zonen, die ich gefunden habe:",
    "elargi": "Keine Zone erfüllt alle Ihre Kriterien; hier sind die nächstliegenden:",
    "aucune": "Ich habe in den Daten der AFI keine passende Zone gefunden.",
    "prix": "Preis {F} TND/m²", "prix_inconnu": "Preis unbekannt", "lots": "{F} freie Grundstücke",
    "max": "größtes freies Grundstück {F} m²",
    "change": "{montant} TND = {converti} {devise}, zum BCT-Kurs vom {date} (Richtwert)",
    "cours": "1 {devise} = {cours} TND, zum BCT-Kurs vom {date} (Richtwert)",
    "interdite": "{Z}: Tätigkeit laut Lastenheft der Zone verboten",
    "permise": "{Z}: Tätigkeit laut Lastenheft der Zone nicht verboten",
    "inconnue": "{Z}: kein Lastenheft der Zone, daher ist nicht bekannt, ob diese Tätigkeit verboten ist",
}
TEXTES["tr"] = {
    "intro": "Bulduğum AFI bölgeleri şunlar:",
    "elargi": "Tüm kriterlerinize uyan bölge yok; en yakın olanlar şunlar:",
    "aucune": "AFI verilerinde uygun bir bölge bulamadım.",
    "prix": "fiyat {F} TND/m²", "prix_inconnu": "fiyat bilinmiyor", "lots": "{F} boş arsa",
    "max": "en büyük boş arsa {F} m²",
    "change": "{montant} TND = {converti} {devise}, BCT'nin {date} kuruyla (yaklaşık)",
    "cours": "1 {devise} = {cours} TND, BCT'nin {date} kuruyla (yaklaşık)",
    "interdite": "{Z}: bölgenin şartnamesine göre bu faaliyet yasak",
    "permise": "{Z}: bölgenin şartnamesine göre bu faaliyet yasak değil",
    "inconnue": "{Z}: bölgenin şartnamesi yok, bu faaliyetin yasak olup olmadığı bilinmiyor",
}


def textes(langue: str, ecriture: str | None = None) -> dict[str, str]:
    if langue in ("tn", "dz", "ly"):                   # B10-tn : lexique tunisien, dans l'écriture du visiteur (Q63)
        from commun.langue.tunisien import textes as textes_tunisiens
        return textes_tunisiens(ecriture or "arabizi")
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
    """Le montant converti ; sans montant, le cours pour une unité de devise (étude du 27/11, C07)."""
    for e in enveloppes:
        if e.tool == "exchange_rate" and isinstance(e.data, dict):
            try:
                etiquette = lambda cle: "{" + table.trouver(None, cle).id + "}"            # noqa: E731
                devise, date = e.data.get("currency") or "", etiquette("rate_date")
                if e.data.get("amount_in_currency") is not None:
                    return "- " + t["change"].format(montant=etiquette("amount_tnd"),
                                                     converti=etiquette("amount_in_currency"), devise=devise, date=date)
                return "- " + t["cours"].format(devise=devise, cours=etiquette("rate_tnd"), date=date)
            except Exception:                                              # noqa: BLE001 - champ absent
                return None
    return None


def _lignes_regles(enveloppes: list[EnveloppeOutil], table: TableFaits, t: dict[str, str]) -> list[str]:
    """Le verdict de zone_rules pour l'activité demandée, sans l'inventer (étude du 27/11, L05)."""
    lignes = []
    for e in enveloppes:
        if e.tool != "zone_rules" or not isinstance(e.data, dict) or not e.data.get("activity"):
            continue
        try:
            balise = "{" + table.balise_de(f"zone:{e.data.get('code_zone')}") + "}"
        except KeyError:
            continue
        verdict = str(e.data.get("activity_check") or "")
        cle = "interdite" if verdict.startswith("banned") else "permise" if verdict.startswith("not banned") \
            else "inconnue"
        lignes.append("- " + t[cle].replace("{Z}", balise))
    return lignes


def gabarit_sans_ia(enveloppes: list[EnveloppeOutil], table: TableFaits, langue: str, elargi: bool,
                    zones_max: int = 5, ecriture: str | None = None) -> str | None:
    """Une liste des zones avec leurs faits (étiquettes) ; None s'il n'y a aucune zone."""
    t = textes(langue, ecriture)
    codes = zones_des_enveloppes(enveloppes)[:zones_max]
    change = _ligne_change(enveloppes, table, t)
    regles = _lignes_regles(enveloppes, table, t)
    if not codes:
        lignes = [l for l in (change, *regles) if l]
        if lignes:
            return "\n".join(lignes)
        return t["aucune"] if any(e.tool == "search_zones" for e in enveloppes) else None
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
