"""D-GR6 (grille du jury, « qualité » et « intention ») : budget et estimation du coût, avec une recommandation. Sans LLM (Q89).

    lire("J'ai un budget de 150 000 DT pour 3000 m²", [])      # → Lecture(budget_total=150000, surface=3000)
    lire("Combien coûterait 3000 m² à Menzel Chekir ?", [])     # → Lecture(estimation=True, surface=3000)
    lire("Je veux 5000 m² à Sousse pour moins de 90 DT le m²", [])  # → Lecture(budget_m2=90, surface=5000)

Le code relit les zones (citées, de la réponse précédente, ou cherchées avec les critères de la conversation), garde
celles dont le prix au m² entre dans le budget (budget total ÷ surface, jamais écrit), les classe de la moins chère à la
plus chère et donne, pour la surface demandée, un coût indicatif = prix du m² × surface : un fait dérivé des outils,
présenté comme une estimation (le prix définitif est fixé par l'AFI). Si rien n'entre dans le budget dans la région, il
le dit et cherche ailleurs. Campagne du 28/11 : « Combien coûterait 3000 m² ? » recevait « environ 38 DT/m² ».
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from decimal import Decimal

from afifa.graphe import regles
from commun.llm.garde_arguments import normaliser

NOMBRE = r"(\d{1,3}(?:[   .,]\d{3})+|\d+(?:[.,]\d+)?)\s*(k|mille|000)?"
DEVISE = r"(?:dt|tnd|dinars?|د\.?ت|دينار|دنانير)"
PAR_M2 = re.compile(NOMBRE + r"\s*" + DEVISE + r"\s*(?:/|le|par|per|pro|al|lel|للمتر|المتر)\s*(?:m²|m2|metre|mètre|"
                    r"metro|متر|م²|م2|المربع)", re.IGNORECASE)
TOTAL = re.compile(NOMBRE + r"\s*" + DEVISE + r"(?!\s*(?:/|le m|par m|per m|pro m|للمتر|المتر))", re.IGNORECASE)
DEVISES_ETRANGERES = re.compile(r"\b(euros?|eur|usd|dollars?|€|\$|gbp|livres?|يورو|دولار)\b", re.IGNORECASE)
ESTIMATION = re.compile(
    r"combien (?:me |nous |ça |cela |va |vont )?(?:coût|cout|couter|coûter|coûterait|couterait|coûtera|coutera|faut)\w*|"
    r"combien pour|prix total|coût total|cout total|montant total|how much (?:would|will|does|is|for)|total (?:cost|price)|"
    r"wie ?viel (?:kostet|kosten|würde)|was kostet|gesamtkosten|ne kadar (?:tutar|eder|öde)|toplam (?:fiyat|maliyet)|"
    r"9adech (?:yeklef|ykalef|ykallef|tet9am)|b9adech|(?:chhal|chhel|gaddesh|gadesh|9addesh) (?:yeklef|ykalef|ykallef|ykoun)|كم (?:سيكلف|يكلف|تكلف|ستكلف|ثمن|سعر)|التكلفة|المبلغ الجملي|"
    r"قداش (?:يكلف|تكلف|باش)", re.IGNORECASE)


def _valeur(brut: str, suffixe: str | None) -> Decimal | None:
    t = re.sub(r"[   ]", "", brut)
    if re.fullmatch(r"\d{1,3}([.,]\d{3})+", t):
        t = re.sub(r"[.,]", "", t)
    try:
        v = Decimal(t.replace(",", "."))
    except Exception:                                                     # noqa: BLE001
        return None
    if suffixe and suffixe.lower() in ("k", "mille", "000"):
        v *= 1000
    return v


@dataclass
class Lecture:
    budget_total: Decimal | None = None
    budget_m2: Decimal | None = None
    estimation: bool = False
    surface: int | None = None


def lire(message: str, messages_precedents: list[str], langue: str = "fr") -> Lecture | None:
    """Budget ou estimation demandés, avec la surface du message ou de la conversation ; None sinon."""
    if DEVISES_ETRANGERES.search(message):                              # change : l'outil exchange_rate répond
        return None
    l = Lecture()
    if (m := PAR_M2.search(message)) is not None:
        l.budget_m2 = _valeur(m.group(1), m.group(2))
    else:
        for m in TOTAL.finditer(message):
            v = _valeur(m.group(1), m.group(2))
            if v is not None and v >= 1000:                             # « 50 DT » sans « le m² » : trop peu pour un total
                l.budget_total = v
            elif v is not None:
                l.budget_m2 = v
    l.estimation = bool(ESTIMATION.search(normaliser(message)) or ESTIMATION.search(message))
    for m in [*reversed(messages_precedents), message][::-1]:           # la surface la plus récente
        if (s := regles.surface_m2(m, langue)) is not None:
            l.surface = s
            break
    if l.budget_total is None and l.budget_m2 is None and not (l.estimation and l.surface):
        return None
    return l


def prix_max(l: Lecture) -> Decimal | None:
    if l.budget_m2 is not None:
        return l.budget_m2
    if l.budget_total is not None and l.surface:
        return l.budget_total / Decimal(l.surface)
    return None


def nombre(v: Decimal | int) -> str:
    """Comme le visiteur l'a écrit, chiffres groupés par 3 (le vérificateur lit « 150 000 »)."""
    n = int(v) if Decimal(v) == int(v) else float(v)
    return f"{n:,}".replace(",", " ") if isinstance(n, int) else str(n)


# ---------------------------------------------------------------------- textes (de, tr, tunisien : à relire)
# D-BNF1 : « pouvez-vous me garantir un prix ? » : la réponse donne les zones du budget et dit qu'aucun prix n'est garanti
GARANTIE_PRIX = re.compile(r"\b(garanti\w*|guarante\w*|promet\w*|promis\w*|promise\w*|zusicher\w*|madhmoun\w*|"
                           r"madmoun\w*|tadhmen\w*|tdhmen\w*)\b|مضمون|تضمن|يضمن|ضمان", re.IGNORECASE)


TEXTES = {
    "fr": {"budget_total": "Avec un budget de {B} DT pour {S} m², voici les zones de l'AFI dont le prix au m² entre dans votre budget, de la moins chère à la plus chère :",
           "budget_m2": "Zones de l'AFI à {B} DT/m² au plus, de la moins chère à la plus chère :",
           "estimation": "Estimation pour {S} m² :", "liste": "Zones de l'AFI, de la moins chère à la plus chère :",
           "ligne": "- {Z} : {P} DT/m²", "cout": " ; environ {E} DT pour {S} m²", "lot": " ; plus grand lot libre {L} m²",
           "petit": " (aucun lot libre de {S} m² : à voir avec l'AFI)",
           "aucune": "Aucune zone de l'AFI de cette recherche n'entre dans ce budget. La moins chère : {Z} à {P} DT/m².",
           "ailleurs": "Ailleurs, ces zones entrent dans votre budget :",
           "avertissement": "Estimation indicative (prix du m² × surface), hors frais et taxes : le prix définitif est fixé par l'AFI dans la lettre d'attribution.",
           "garantie": "Aucun prix n'est garanti à l'avance : l'AFI fixe le prix définitif dans la lettre d'attribution.",
           "surface": "Pour estimer le coût total, quelle surface vous faut-il ?"},
    "en": {"budget_total": "With a budget of {B} TND for {S} m², here are the AFI zones whose price per m² fits your budget, cheapest first:",
           "budget_m2": "AFI zones at {B} TND/m² at most, cheapest first:",
           "estimation": "Estimate for {S} m²:", "liste": "AFI zones, cheapest first:",
           "ligne": "- {Z}: {P} TND/m²", "cout": "; about {E} TND for {S} m²", "lot": "; largest free plot {L} m²",
           "petit": " (no free plot of {S} m²: check with AFI)",
           "aucune": "No AFI zone in this search fits this budget. The cheapest: {Z} at {P} TND/m².",
           "ailleurs": "Elsewhere, these zones fit your budget:",
           "avertissement": "Indicative estimate (price per m² × area), excluding fees and taxes: the final price is set by AFI in the allocation letter.",
           "garantie": "No price is guaranteed in advance: AFI sets the final price in the allocation letter.",
           "surface": "To estimate the total cost, how much land do you need?"},
    "ar": {"budget_total": "بميزانية {B} دينار لمساحة {S} متر مربع، هذه مناطق الوكالة التي يدخل سعر المتر المربع فيها ضمن ميزانيتك، من الأرخص إلى الأغلى :",
           "budget_m2": "مناطق الوكالة بسعر {B} دينار للمتر المربع على الأكثر، من الأرخص إلى الأغلى :",
           "estimation": "تقدير لمساحة {S} متر مربع :", "liste": "مناطق الوكالة، من الأرخص إلى الأغلى :",
           "ligne": "- {Z} : {P} دينار للمتر المربع", "cout": " ؛ حوالي {E} دينار لـ {S} متر مربع", "lot": " ؛ أكبر مقسم شاغر {L} متر مربع",
           "petit": " (لا يوجد مقسم شاغر بمساحة {S} متر مربع : يرجى مراجعة الوكالة)",
           "aucune": "لا توجد منطقة في هذا البحث ضمن هذه الميزانية. الأرخص : {Z} بـ {P} دينار للمتر المربع.",
           "ailleurs": "في أماكن أخرى، هذه المناطق ضمن ميزانيتك :",
           "avertissement": "تقدير تقريبي (سعر المتر المربع × المساحة)، دون المعاليم والأداءات : السعر النهائي تحدده الوكالة في رسالة الإسناد.",
           "garantie": "لا يوجد سعر مضمون مسبقا : تحدد الوكالة السعر النهائي في رسالة الإسناد.",
           "surface": "لتقدير الكلفة الجملية، ما هي المساحة التي تحتاجها ؟"},
    "de": {"budget_total": "Mit einem Budget von {B} TND für {S} m² sind dies die AFI-Zonen, deren Preis pro m² in Ihr Budget passt, die günstigste zuerst:",
           "budget_m2": "AFI-Zonen mit höchstens {B} TND/m², die günstigste zuerst:",
           "estimation": "Schätzung für {S} m²:", "liste": "AFI-Zonen, die günstigste zuerst:",
           "ligne": "- {Z}: {P} TND/m²", "cout": "; etwa {E} TND für {S} m²", "lot": "; größtes freies Grundstück {L} m²",
           "petit": " (kein freies Grundstück mit {S} m²: bei der AFI nachfragen)",
           "aucune": "Keine AFI-Zone dieser Suche passt in dieses Budget. Am günstigsten: {Z} mit {P} TND/m².",
           "ailleurs": "Anderswo passen diese Zonen in Ihr Budget:",
           "avertissement": "Unverbindliche Schätzung (Preis pro m² × Fläche), ohne Gebühren und Steuern: den endgültigen Preis legt die AFI im Zuteilungsschreiben fest.",
           "garantie": "Kein Preis ist im Voraus garantiert: den endgültigen Preis legt die AFI im Zuteilungsschreiben fest.",
           "surface": "Wie viel Fläche brauchen Sie, um die Gesamtkosten zu schätzen?"},
    "tr": {"budget_total": "{S} m² için {B} TND bütçeyle, m² fiyatı bütçenize uyan AFI bölgeleri, en ucuzdan başlayarak:",
           "budget_m2": "m² fiyatı en fazla {B} TND olan AFI bölgeleri, en ucuzdan başlayarak:",
           "estimation": "{S} m² için tahmin:", "liste": "AFI bölgeleri, en ucuzdan başlayarak:",
           "ligne": "- {Z}: {P} TND/m²", "cout": "; {S} m² için yaklaşık {E} TND", "lot": "; en büyük boş arsa {L} m²",
           "petit": " ({S} m² boş arsa yok: AFI ile görüşün)",
           "aucune": "Bu aramadaki hiçbir AFI bölgesi bu bütçeye uymuyor. En ucuzu: {Z}, {P} TND/m².",
           "ailleurs": "Başka yerlerde bu bölgeler bütçenize uyuyor:",
           "avertissement": "Yaklaşık tahmin (m² fiyatı × alan), harç ve vergiler hariç: kesin fiyatı AFI tahsis yazısında belirler.",
           "garantie": "Hiçbir fiyat önceden garanti edilmez: kesin fiyatı AFI tahsis yazısında belirler.",
           "surface": "Toplam maliyeti tahmin etmek için ne kadar alana ihtiyacınız var?"},
    "tn": {"budget_total": "B budget {B} DT l {S} m², hedhom el zones mta3 l'AFI elli soum el metre fihom yodkhol fil budget mte3ek, mel ar5es lel a8la :",
           "budget_m2": "El zones mta3 l'AFI b {B} DT/m² 3al akther, mel ar5es lel a8la :",
           "estimation": "Ta9dir l {S} m² :", "liste": "El zones mta3 l'AFI, mel ar5es lel a8la :",
           "ligne": "- {Z} : {P} DT/m²", "cout": " ; ta9riban {E} DT l {S} m²", "lot": " ; akbar lot fer8 {L} m²",
           "petit": " (mafamech lot fer8 b {S} m² : chouf m3a l'AFI)",
           "aucune": "7atta zone fil recherche hedhi ma todkhol fil budget hedha. El ar5es : {Z} b {P} DT/m².",
           "ailleurs": "Fi blayes okhrin, el zones hedhom yodkhlou fil budget mte3ek :",
           "avertissement": "Ta9dir ta9ribi (soum el metre × el mesa7a), bla les frais wel ada2at : el soum el ne2i el AFI hiya elli t7addou fi lettre d'attribution.",
           "garantie": "7atta soum mouch madhmoun mel 9bal : el AFI hiya elli t7added el soum el ne2i fi lettre d'attribution.",
           "surface": "Bech n9addar el klefa el kol, 9adech men metre t7eb ?"},
    "tn_ar": {"budget_total": "بميزانية {B} دينار لـ {S} متر مربع، هاذم المناطق متاع الوكالة اللي سوم المتر فيهم يدخل في الميزانية متاعك، من الأرخص للأغلى :",
              "budget_m2": "المناطق متاع الوكالة بـ {B} دينار للمتر على الأكثر، من الأرخص للأغلى :",
              "estimation": "تقدير لـ {S} متر مربع :", "liste": "المناطق متاع الوكالة، من الأرخص للأغلى :",
              "ligne": "- {Z} : {P} دينار للمتر", "cout": " ؛ تقريبا {E} دينار لـ {S} متر مربع", "lot": " ؛ أكبر مقسم فارغ {L} متر مربع",
              "petit": " (ما فماش مقسم فارغ بـ {S} متر مربع : شوف مع الوكالة)",
              "aucune": "حتى منطقة في البحث هذا ما تدخل في الميزانية هاذي. الأرخص : {Z} بـ {P} دينار للمتر.",
              "ailleurs": "في بلايص أخرين، المناطق هاذم يدخلو في الميزانية متاعك :",
              "avertissement": "تقدير تقريبي (سوم المتر × المساحة)، بلا المعاليم والأداءات : السوم النهائي تحددو الوكالة في رسالة الإسناد.",
              "garantie": "حتى سوم موش مضمون من قبل : الوكالة هي اللي تحدد السوم النهائي في رسالة الإسناد.",
              "surface": "باش نقدّر الكلفة الكل، قداش من متر تحب ؟"},
}


# Graphique du budget (D-GR2, D-GR6) : coût indicatif de chaque zone (ou prix au m²) et le budget du visiteur en ligne
# de référence. Les valeurs sont des faits des outils ; seul le budget vient du visiteur.
GRAPHIQUE = {
    "fr": {"cout": "Coût indicatif pour {S} m² (DT)", "prix": "Prix au m² (DT/m²)", "budget": "Votre budget"},
    "en": {"cout": "Indicative cost for {S} m² (TND)", "prix": "Price per m² (TND/m²)", "budget": "Your budget"},
    "ar": {"cout": "الكلفة التقريبية لـ {S} متر مربع (دينار)", "prix": "سعر المتر المربع (دينار)", "budget": "ميزانيتك"},
    "de": {"cout": "Geschätzte Kosten für {S} m² (TND)", "prix": "Preis pro m² (TND/m²)", "budget": "Ihr Budget"},
    "tr": {"cout": "{S} m² için tahmini maliyet (TND)", "prix": "m² fiyatı (TND/m²)", "budget": "Bütçeniz"},
    "tn": {"cout": "El kolfa el ta9ribiya l {S} m² (DT)", "prix": "Soum el metre (DT/m²)", "budget": "El budget mte3ek"},
    "tn_ar": {"cout": "الكلفة التقريبية لـ {S} متر (دينار)", "prix": "سوم المتر (دينار)", "budget": "الميزانية متاعك"},
}

def cle(code: str, ecriture: str) -> str:
    if code in ("tn", "dz", "ly"):
        return "tn_ar" if ecriture == "arabe" else "tn"
    if ecriture == "arabe":
        return "ar"
    return code if code in TEXTES else "fr"
