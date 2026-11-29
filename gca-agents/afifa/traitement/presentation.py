"""D-GR2 (grille du jury, « adaptation de la réponse ») : présenter les données en tableau, en graphique, en bref ou
en détail, à la demande du visiteur. Écrit par le code, sans LLM (décision Q83).

    lire("Résume-moi ça sous forme de tableau")      # → Demande(format="tableau")
    lire("Fais un camembert des lots libres")        # → Demande(format="graphique", graphique="camembert", mesure="lots")
    lire("terrain 3000 m² à Sfax")                   # → None : le reste d'Afifa répond

Les données viennent toujours des outils de la plateforme (règle 1) : les zones de la réponse précédente sont relues
avec `zone_details` (chiffres à jour), ou celles de la recherche du tour quand le message donne des critères. Le
gabarit porte les étiquettes {F…} et {Z…} ; le texte est rempli et vérifié comme toute réponse. Le graphique est une
description JSON (`graphique`), prête pour Chart.js : le front le dessine ; ses valeurs sont celles des faits cités.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Literal

from commun.llm.garde_arguments import _dans, normaliser
from commun.verificateur import TableFaits

ZONES_MAX = 5


def _mots(*mots: str) -> list[str]:
    return [normaliser(m).strip() for m in mots]


TABLEAU = _mots("tableau", "tableaux", "sous forme de tableau", "en tableau", "table", "tabular", "tabelle",
                "tablo", "tablosu", "tabloda", "jadwel", "jadoul", "jadwal", "jedwel", "جدول", "جدولا", "شكل جدول")
GRAPHIQUE = _mots("graphique", "graphiques", "graphe", "diagramme", "histogramme", "camembert", "courbe", "schema",
                  "schéma", "visualiser", "visualisation", "chart", "graph", "bar chart", "pie chart", "histogram",
                  "diagram", "diagramm", "grafik", "kreisdiagramm", "balkendiagramm", "grafigi", "grafiği", "grafigini", "grafiğini", "grafigin",
                  "رسم بياني", "مخطط بياني", "رسما بيانيا", "رسم بيانى")  # « رسم » seul : le titre foncier
CAMEMBERT = _mots("camembert", "circulaire", "pie", "pie chart", "kreisdiagramm", "kreis", "pasta", "دائري",
                  "دائرية", "دائريا")
COURBE = _mots("courbe", "line chart", "linie", "liniendiagramm", "cizgi", "çizgi", "منحنى")
# campagne de 300 tours (29/11) : « Compare la moins chère de Bizerte, Nabeul et Sousse » partait au LLM
COMPARER = _mots("compare", "comparer", "comparez", "comparatif", "comparative", "comparaison", "compare-les",
                 "comparison", "vergleiche", "vergleichen", "vergleich", "karsilastir", "karşılaştır", "karşılaştırma",
                 "karsilastirma", "قارن", "مقارنة", "قارنها", "9aren", "9arenli", "qaren", "قارنلي")
COURT = _mots("resume", "resumer", "resumez", "en bref", "plus court", "plus courte", "synthese", "en quelques mots",
              "summarize", "summarise", "summary", "shorter", "in short", "briefly", "zusammenfassung",
              "zusammenfassen", "kurz", "kurzer", "ozetle", "özetle", "ozet", "kisaca", "kısaca", "لخص", "لخصلي",
              "ملخص", "باختصار", "bel 9sir", "5tasar", "khtasar", "ikhtasar")
DETAIL = _mots("plus de details", "plus de detail", "en detail", "en details", "detaille", "detaillee",
               "plus detaille", "plus en detail", "more details", "more detail", "in detail", "detailed",
               "ausfuhrlich", "ausführlich", "mehr details", "detayli", "detaylı", "ayrintili", "ayrıntılı",
               "بالتفصيل", "تفاصيل أكثر", "تفاصيل اكثر", "tfasil", "bel tafsil", "b tafsil")
MESURES = {
    "prix": _mots("prix", "price", "prices", "cout", "tarif", "tarifs", "preis", "preise", "fiyat", "fiyatlar", "fiyatlarin", "fiyatları", "fiyatların", "as3ar",
                  "soum", "s3ar", "سعر", "الأسعار", "اسعار", "الاسعار", "السعر", "سوم"),
    "lots": _mots("lots", "lot", "lots libres", "plots", "free plots", "parcelles", "grundstucke", "grundstücke",
                  "arsa", "arsalar", "مقاسم", "المقاسم", "مقسم"),
    "surface": _mots("surface", "surfaces", "superficie", "superficies", "area", "size", "flache", "fläche",
                     "alan", "مساحة", "المساحة", "المساحات"),
}
# D-GR4 (références au contexte) : « Laquelle est la moins chère ? », « Et la plus grande ? » sur les zones de la
# réponse précédente : le code compare les faits relus (campagne du 28/11 : le modèle listait les trois zones sans
# répondre, et écrivait « surface totale 0 m² »)
SUPERLATIFS = [
    (("prix", "min"), _mots("moins chere", "moins cher", "la moins", "plus abordable", "meilleur prix", "cheapest",
                            "least expensive", "lowest price", "günstigste", "gunstigste", "billigste",
                            "am gunstigsten", "am günstigsten", "en ucuz", "ucuzu", "ar5es", "arkhes", "arkhas", "ar5as", "الأرخص",
                            "ارخص", "أرخص", "اقل سعر", "أقل سعر")),
    (("prix", "max"), _mots("plus chere", "plus cher", "most expensive", "teuerste", "en pahali", "en pahalı",
                            "الأغلى", "اغلى", "أغلى")),
    (("surface", "max"), _mots("plus grande", "plus grand", "largest", "biggest", "groesste", "größte", "grosste",
                               "en buyuk", "en büyük", "akbar", "أكبر", "اكبر")),
    (("lots", "max"), _mots("plus de lots", "most plots", "most free plots", "meisten", "en cok arsa", "en çok arsa",
                            "أكثر مقاسم", "اكثر مقاسم")),
]
# Champs de zone_details et de search_zones pour chaque mesure
CHAMPS = {"prix": "price_m2", "lots": "lots_available", "surface": "largest_available_m2"}


@dataclass
class Demande:
    format: Literal["tableau", "graphique", "court", "detail", "comparaison"]
    graphique: Literal["barres", "camembert", "courbe"] | None = None
    mesure: Literal["prix", "lots", "surface"] | None = None
    sens: Literal["min", "max"] | None = None


def _un_des(mots: list[str], texte: str) -> bool:
    return any(_dans(m, texte) for m in mots)



def _plusieurs_lieux_ou_reprise(message: str, texte: str) -> bool:
    """« Comparer » est un tableau comparatif s'il porte sur plusieurs lieux ou sur les zones déjà montrées
    (« compare-les ») ; « compare pour une usine plastique près de Carthage » reste le score de compatibilité."""
    from afifa.graphe.regles import gouvernorats
    return len(gouvernorats(message)) >= 2 or bool(re.search(
        r"\b(compare[rz]?-les|les comparer|compare them|compare these|vergleiche sie|قارنها|قارن بينها)\b", texte))

def lire(message: str) -> Demande | None:
    """Ce que le visiteur demande comme présentation, ou None. Le graphique passe avant le tableau (« un tableau et
    un graphique » donne les deux : le graphique est toujours accompagné du tableau de ses valeurs)."""
    texte = re.sub(r"\s+", " ", normaliser(message.replace("’", "'")))
    mesure = next((m for m, mots in MESURES.items() if _un_des(mots, texte)), None)
    if _un_des(GRAPHIQUE, texte) or _un_des(CAMEMBERT, texte):
        sorte = "camembert" if _un_des(CAMEMBERT, texte) else "courbe" if _un_des(COURBE, texte) else "barres"
        return Demande("graphique", sorte, mesure or ("lots" if sorte == "camembert" else "prix"))
    if _un_des(TABLEAU, texte):
        return Demande("tableau", mesure=mesure)
    sup = next((cle for cle, mots in SUPERLATIFS if _un_des(mots, texte)), None)
    if _un_des(COMPARER, texte) and _plusieurs_lieux_ou_reprise(message, texte):   # « Compare … Bizerte, Nabeul »
        return Demande("tableau", mesure=sup[0] if sup else mesure, sens=sup[1] if sup else None)
    if sup is not None:
        return Demande("comparaison", mesure=sup[0], sens=sup[1])
    if _un_des(COURT, texte):
        return Demande("court")
    if _un_des(DETAIL, texte):
        return Demande("detail")
    return None


# ---------------------------------------------------------------------- textes
# Traductions de l'équipe (de, tr à relire). Les dialectes en lettres latines lisent le français, en lettres arabes
# l'arabe : comme les fiches des services (B14).
TEXTES = {
    "fr": {"zone": "Zone", "prix": "Prix (DT/m²)", "lots": "Lots libres", "max": "Plus grand lot libre (m²)",
           "total": "Surface totale (m²)", "gouv": "Gouvernorat",
           "intro_tableau": "Voici le tableau des zones :",
           "intro_graphique": "Voici le graphique ({sorte}) : {mesure}, zone par zone. Les valeurs sont dans le tableau :",
           "intro_court": "En bref :", "intro_detail": "Le détail des zones :",
           "court": "{Z} : {prix}, {lots}", "prix_court": "{F} DT/m²", "lots_court": "{F} lots libres",
           "inconnu": "non connu",
           "detail": "{Z} ({gouv}) : prix {prix} ; {lots} lots libres sur {nb} ; plus grand lot libre {max} m² ; "
                     "surface totale {total} m², dont {dev} m² aménagés ; développement régional : {rd}.",
           "oui": "oui", "non": "non",
           "titres": {"prix": "Prix au m² (DT)", "lots": "Lots libres", "surface": "Plus grand lot libre (m²)"},
           "sortes": {"barres": "barres", "camembert": "camembert", "courbe": "courbe"},
           "absentes": "Sans valeur dans les données de l'AFI : {zones}.",
           "rien": "Je peux présenter en tableau ou en graphique les zones que je vous propose (prix, lots libres, "
                   "surfaces) et les démarches de l'AFI. Dites-moi d'abord ce que vous cherchez : la région, la "
                   "surface ou l'activité de votre projet.",
           "comparaison": {("prix", "min"): "La moins chère est {Z} : {F} DT/m².", ("prix", "max"): "La plus chère est {Z} : {F} DT/m².", ("surface", "max"): "Le plus grand lot libre est à {Z} : {F} m².", ("lots", "max"): "La zone qui a le plus de lots libres est {Z} : {F} lots libres."}, "egalite": {("prix", "min"): "Ces zones ont le même prix, le plus bas : {Z} ({F} DT/m²).", ("prix", "max"): "Ces zones ont le même prix, le plus haut : {Z} ({F} DT/m²).", ("surface", "max"): "Le plus grand lot libre a la même surface dans : {Z} ({F} m²).", ("lots", "max"): "Le plus de lots libres : {Z} ({F} lots libres)."}, "parmi": "(Parmi les zones de ma réponse précédente ; chiffres relus à l'instant.)", "sans": "Valeur non connue pour : {zones}.",
           "rubrique": "Rubrique", "element": "Détail"},
    "en": {"zone": "Zone", "prix": "Price (TND/m²)", "lots": "Free plots", "max": "Largest free plot (m²)",
           "total": "Total area (m²)", "gouv": "Governorate",
           "intro_tableau": "Here is the table of the zones:",
           "intro_graphique": "Here is the chart ({sorte}): {mesure}, zone by zone. The values are in the table:",
           "intro_court": "In short:", "intro_detail": "The zones in detail:",
           "court": "{Z}: {prix}, {lots}", "prix_court": "{F} TND/m²", "lots_court": "{F} free plots",
           "inconnu": "unknown",
           "detail": "{Z} ({gouv}): price {prix}; {lots} free plots out of {nb}; largest free plot {max} m²; "
                     "total area {total} m², of which {dev} m² developed; regional development: {rd}.",
           "oui": "yes", "non": "no",
           "titres": {"prix": "Price per m² (TND)", "lots": "Free plots", "surface": "Largest free plot (m²)"},
           "sortes": {"barres": "bars", "camembert": "pie", "courbe": "line"},
           "absentes": "No value in the AFI data for: {zones}.",
           "rien": "I can show the zones I suggest (prices, free plots, areas) and the AFI procedures as a table or "
                   "a chart. First tell me what you are looking for: the region, the area or your activity.",
           "comparaison": {("prix", "min"): "The cheapest is {Z}: {F} TND/m².", ("prix", "max"): "The most expensive is {Z}: {F} TND/m².", ("surface", "max"): "The largest free plot is in {Z}: {F} m².", ("lots", "max"): "The zone with the most free plots is {Z}: {F} free plots."}, "egalite": {("prix", "min"): "These zones have the same, lowest price: {Z} ({F} TND/m²).", ("prix", "max"): "These zones have the same, highest price: {Z} ({F} TND/m²).", ("surface", "max"): "The largest free plot has the same area in: {Z} ({F} m²).", ("lots", "max"): "Most free plots: {Z} ({F} free plots)."}, "parmi": "(Among the zones of my previous answer; figures just re-read.)", "sans": "Value unknown for: {zones}.",
           "rubrique": "Item", "element": "Detail"},
    "ar": {"zone": "المنطقة", "prix": "السعر (دينار/م²)", "lots": "المقاسم الشاغرة", "max": "أكبر مقسم شاغر (م²)",
           "total": "المساحة الجملية (م²)", "gouv": "الولاية",
           "intro_tableau": "هذا جدول المناطق :",
           "intro_graphique": "هذا الرسم البياني ({sorte}) : {mesure}، منطقة بمنطقة. القيم في الجدول :",
           "intro_court": "باختصار :", "intro_detail": "تفاصيل المناطق :",
           "court": "{Z} : {prix}، {lots}", "prix_court": "{F} دينار للمتر المربع", "lots_court": "{F} مقاسم شاغرة",
           "inconnu": "غير معروف",
           "detail": "{Z} ({gouv}) : السعر {prix} ؛ {lots} مقاسم شاغرة من {nb} ؛ أكبر مقسم شاغر {max} متر مربع ؛ "
                     "المساحة الجملية {total} متر مربع، منها {dev} متر مربع مهيأة ؛ التنمية الجهوية : {rd}.",
           "oui": "نعم", "non": "لا",
           "titres": {"prix": "سعر المتر المربع (دينار)", "lots": "المقاسم الشاغرة", "surface": "أكبر مقسم شاغر (م²)"},
           "sortes": {"barres": "أعمدة", "camembert": "دائري", "courbe": "منحنى"},
           "absentes": "لا توجد قيمة في معطيات الوكالة لـ : {zones}.",
           "rien": "يمكنني عرض المناطق التي أقترحها (الأسعار، المقاسم الشاغرة، المساحات) وإجراءات الوكالة في جدول أو "
                   "رسم بياني. قل لي أولا عمّا تبحث : الولاية أو المساحة أو نشاط مشروعك.",
           "comparaison": {("prix", "min"): "الأرخص هي {Z} : {F} دينار للمتر المربع.", ("prix", "max"): "الأغلى هي {Z} : {F} دينار للمتر المربع.", ("surface", "max"): "أكبر مقسم شاغر في {Z} : {F} متر مربع.", ("lots", "max"): "المنطقة التي فيها أكثر مقاسم شاغرة هي {Z} : {F} مقاسم شاغرة."}, "egalite": {("prix", "min"): "هذه المناطق لها نفس السعر الأدنى : {Z} ({F} دينار للمتر المربع).", ("prix", "max"): "هذه المناطق لها نفس السعر الأعلى : {Z} ({F} دينار للمتر المربع).", ("surface", "max"): "أكبر مقسم شاغر بنفس المساحة في : {Z} ({F} متر مربع).", ("lots", "max"): "أكثر مقاسم شاغرة : {Z} ({F} مقاسم شاغرة)."}, "parmi": "(من بين مناطق إجابتي السابقة ؛ الأرقام محينة الآن.)", "sans": "القيمة غير معروفة لـ : {zones}.",
           "rubrique": "البند", "element": "التفاصيل"},
    "de": {"zone": "Zone", "prix": "Preis (TND/m²)", "lots": "Freie Grundstücke", "max": "Größtes freies Grundstück (m²)",
           "total": "Gesamtfläche (m²)", "gouv": "Gouvernorat",
           "intro_tableau": "Hier ist die Tabelle der Zonen:",
           "intro_graphique": "Hier ist das Diagramm ({sorte}): {mesure}, Zone für Zone. Die Werte stehen in der Tabelle:",
           "intro_court": "Kurz gesagt:", "intro_detail": "Die Zonen im Detail:",
           "court": "{Z}: {prix}, {lots}", "prix_court": "{F} TND/m²", "lots_court": "{F} freie Grundstücke",
           "inconnu": "unbekannt",
           "detail": "{Z} ({gouv}): Preis {prix}; {lots} freie Grundstücke von {nb}; größtes freies Grundstück "
                     "{max} m²; Gesamtfläche {total} m², davon {dev} m² erschlossen; regionale Entwicklung: {rd}.",
           "oui": "ja", "non": "nein",
           "titres": {"prix": "Preis pro m² (TND)", "lots": "Freie Grundstücke", "surface": "Größtes freies Grundstück (m²)"},
           "sortes": {"barres": "Balken", "camembert": "Kreis", "courbe": "Linie"},
           "absentes": "Kein Wert in den Daten der AFI für: {zones}.",
           "rien": "Ich kann die vorgeschlagenen Zonen (Preise, freie Grundstücke, Flächen) und die Verfahren der AFI "
                   "als Tabelle oder Diagramm zeigen. Sagen Sie mir zuerst, was Sie suchen: Region, Fläche oder Tätigkeit.",
           "comparaison": {("prix", "min"): "Am günstigsten ist {Z}: {F} TND/m².", ("prix", "max"): "Am teuersten ist {Z}: {F} TND/m².", ("surface", "max"): "Das größte freie Grundstück liegt in {Z}: {F} m².", ("lots", "max"): "Die meisten freien Grundstücke hat {Z}: {F} freie Grundstücke."}, "egalite": {("prix", "min"): "Diese Zonen haben denselben, niedrigsten Preis: {Z} ({F} TND/m²).", ("prix", "max"): "Diese Zonen haben denselben, höchsten Preis: {Z} ({F} TND/m²).", ("surface", "max"): "Das größte freie Grundstück ist gleich groß in: {Z} ({F} m²).", ("lots", "max"): "Die meisten freien Grundstücke: {Z} ({F} freie Grundstücke)."}, "parmi": "(Unter den Zonen meiner vorigen Antwort; Zahlen gerade neu gelesen.)", "sans": "Wert unbekannt für: {zones}.",
           "rubrique": "Punkt", "element": "Einzelheiten"},
    "tr": {"zone": "Bölge", "prix": "Fiyat (TND/m²)", "lots": "Boş arsa", "max": "En büyük boş arsa (m²)",
           "total": "Toplam alan (m²)", "gouv": "Vilayet",
           "intro_tableau": "Bölgelerin tablosu:",
           "intro_graphique": "Grafik ({sorte}): {mesure}, bölge bölge. Değerler tabloda:",
           "intro_court": "Kısaca:", "intro_detail": "Bölgelerin ayrıntıları:",
           "court": "{Z}: {prix}, {lots}", "prix_court": "{F} TND/m²", "lots_court": "{F} boş arsa",
           "inconnu": "bilinmiyor",
           "detail": "{Z} ({gouv}): fiyat {prix}; {nb} arsadan {lots} boş arsa; en büyük boş arsa {max} m²; "
                     "toplam alan {total} m², bunun {dev} m² altyapılı; bölgesel kalkınma: {rd}.",
           "oui": "evet", "non": "hayır",
           "titres": {"prix": "m² fiyatı (TND)", "lots": "Boş arsa", "surface": "En büyük boş arsa (m²)"},
           "sortes": {"barres": "sütun", "camembert": "pasta", "courbe": "çizgi"},
           "absentes": "AFI verilerinde değeri olmayanlar: {zones}.",
           "rien": "Önerdiğim bölgeleri (fiyatlar, boş arsalar, alanlar) ve AFI prosedürlerini tablo veya grafik "
                   "olarak gösterebilirim. Önce ne aradığınızı söyleyin: bölge, alan veya faaliyetiniz.",
           "comparaison": {("prix", "min"): "En ucuzu {Z}: {F} TND/m².", ("prix", "max"): "En pahalısı {Z}: {F} TND/m².", ("surface", "max"): "En büyük boş arsa {Z} bölgesinde: {F} m².", ("lots", "max"): "En çok boş arsası olan bölge {Z}: {F} boş arsa."}, "egalite": {("prix", "min"): "Bu bölgelerin fiyatı aynı ve en düşük: {Z} ({F} TND/m²).", ("prix", "max"): "Bu bölgelerin fiyatı aynı ve en yüksek: {Z} ({F} TND/m²).", ("surface", "max"): "En büyük boş arsa aynı büyüklükte: {Z} ({F} m²).", ("lots", "max"): "En çok boş arsa: {Z} ({F} boş arsa)."}, "parmi": "(Önceki cevabımdaki bölgeler arasından; rakamlar az önce yeniden okundu.)", "sans": "Değeri bilinmeyen: {zones}.",
           "rubrique": "Konu", "element": "Ayrıntı"},
}
# Campagne multilingue du 28/11 : en tunisien, algérien et libyen (lettres latines), le tableau sortait en français.
# Darija de l'équipe, avec les mots du lexique tunisien (commun/langue/tunisien.yaml) ; à relire (Q57, Q63).
TEXTES["tn"] = {
    "zone": "Zone", "prix": "Soum (DT/m²)", "lots": "Lots fer8in", "max": "Akbar lot fer8 (m²)",
    "total": "Mesa7a kol (m²)", "gouv": "Wileya",
    "intro_tableau": "Hedha el tableau mta3 el zones :",
    "intro_graphique": "Hedha el graphique ({sorte}) : {mesure}, zone b zone. El ar9am fel tableau :",
    "intro_court": "Bel 9sir :", "intro_detail": "El tafasil mta3 el zones :",
    "court": "{Z} : {prix}, {lots}", "prix_court": "{F} DT/m²", "lots_court": "{F} lots fer8in",
    "inconnu": "mouch ma3rouf",
    "detail": "{Z} ({gouv}) : soum {prix} ; {lots} lots fer8in men {nb} ; akbar lot fer8 {max} m² ; "
              "mesa7a kol {total} m², menha {dev} m² mhayya ; tanmia jihawiya : {rd}.",
    "oui": "ey", "non": "le",
    "titres": {"prix": "Soum el metre (DT)", "lots": "Lots fer8in", "surface": "Akbar lot fer8 (m²)"},
    "sortes": {"barres": "barres", "camembert": "camembert", "courbe": "courbe"},
    "absentes": "Mafamech 9ima fel données mta3 l'AFI l : {zones}.",
    "rien": "Najjem nwarrik el zones (soum, lots fer8in, mesa7at) f tableau walla graphique. 9olli 9bal chnowa t7eb : "
            "el wileya, el mesa7a walla el activité mta3 el projet.",
    "rubrique": "Rubrique", "element": "Tafasil",
    "comparaison": {("prix", "min"): "El ar5es hiya {Z} : {F} DT/m².", ("prix", "max"): "El a8la hiya {Z} : {F} DT/m².",
                    ("surface", "max"): "Akbar lot fer8 fi {Z} : {F} m².",
                    ("lots", "max"): "El zone elli fiha akther lots fer8in hiya {Z} : {F} lots fer8in."},
    "egalite": {("prix", "min"): "El zones hedhom kif kif fel soum, el ar5es : {Z} ({F} DT/m²).",
                ("prix", "max"): "El zones hedhom kif kif fel soum, el a8la : {Z} ({F} DT/m²).",
                ("surface", "max"): "Akbar lot fer8 kif kif fi : {Z} ({F} m²).",
                ("lots", "max"): "Akther lots fer8in : {Z} ({F} lots fer8in)."},
    "parmi": "(Mel zones elli 9otlek 3lihom 9bal ; el ar9am t9raw tawa.)", "sans": "El 9ima mouch ma3roufa l : {zones}.",
}
CHARTJS = {"barres": "bar", "camembert": "pie", "courbe": "line"}


def langue_textes(code: str, ecriture: str) -> str:
    if code == "ar" or ecriture == "arabe":
        return "ar"
    if code in ("tn", "dz", "ly"):
        return "tn"
    return code if code in TEXTES else "fr"


def _etiquette(table: TableFaits, entite: str, cle: str) -> str | None:
    try:
        return "{" + table.trouver(entite, cle).id + "}"
    except Exception:                                                     # noqa: BLE001 - valeur absente
        return None


def _gouvernorat(enveloppes, code: str, langue: str) -> str:
    for e in enveloppes:
        z = (e.data or {}).get("zone") if e.tool == "zone_details" and isinstance(e.data, dict) else None
        if isinstance(z, dict) and str(z.get("code_zone")) == code:
            return str(z.get("governorate_ar" if langue == "ar" else "governorate_fr") or "")
    return ""


def _regional(enveloppes, code: str) -> bool | None:
    for e in enveloppes:
        if not isinstance(e.data, dict):
            continue
        zones = [e.data["zone"]] if e.tool == "zone_details" and isinstance(e.data.get("zone"), dict) else \
            (e.data.get("zones") or [] if e.tool == "search_zones" else [])
        for z in zones:
            if str(z.get("code_zone")) == code and z.get("regional_dev") is not None:
                return bool(z["regional_dev"])
    return None


@dataclass
class Rendu:
    gabarit: str                                  # texte avec étiquettes {F…} et {Z…}
    colonnes: list[str]
    lignes: list[list[str]]                       # cellules (étiquettes), remplies ensuite par le code
    graphique: dict | None = None                 # sans les valeurs : ajoutées après remplissage (faits)
    faits: set[str] | None = None


def rendu_zones(demande: Demande, codes: list[str], table: TableFaits, enveloppes, code: str,
                ecriture: str) -> Rendu | None:
    """Le gabarit des zones dans le format demandé ; None si aucune zone n'a de fait."""
    langue = langue_textes(code, ecriture)
    t = TEXTES[langue]
    codes = [c for c in codes if f"zone:{c}" in table.entites][:ZONES_MAX]
    if not codes:
        return None
    balise = {c: "{" + table.balise_de(f"zone:{c}") + "}" for c in codes}
    utilises: set[str] = set()

    def e(c: str, cle: str) -> str:
        etiq = _etiquette(table, f"zone:{c}", cle)
        if etiq:
            utilises.add(etiq.strip("{}"))
        return etiq or "—"

    if demande.format == "comparaison":
        champ = CHAMPS[demande.mesure]
        valeurs = []
        for c in codes:
            try:
                f = table.trouver(f"zone:{c}", champ)
            except Exception:                                             # noqa: BLE001 - valeur absente
                continue
            if isinstance(f.valeur, (int, float)) and f.valeur > 0:      # « 0 m² » : une donnée vide, pas une surface
                valeurs.append((c, f))
        if not valeurs:
            return None
        cible = (min if demande.sens == "min" else max)(f.valeur for _, f in valeurs)
        gagnants = [(c, f) for c, f in valeurs if f.valeur == cible]
        utilises |= {f.id for _, f in gagnants}
        cle = (demande.mesure, demande.sens)
        if len(gagnants) == 1:
            ligne = t["comparaison"][cle].format(Z=balise[gagnants[0][0]], F="{" + gagnants[0][1].id + "}")
        else:
            ligne = t["egalite"][cle].format(Z=", ".join(balise[c] for c, _ in gagnants),
                                             F="{" + gagnants[0][1].id + "}")
        lignes = [ligne, t["parmi"]]
        manquent = [c for c in codes if c not in {x for x, _ in valeurs}]
        if manquent:
            lignes.append(t["sans"].format(zones=", ".join(balise[c] for c in manquent)))
        return Rendu("\n".join(lignes), [], [], faits=utilises)
    if demande.format == "court":
        lignes = [t["intro_court"]]
        for c in codes:
            prix = _etiquette(table, f"zone:{c}", "price_m2")
            lots = _etiquette(table, f"zone:{c}", "lots_available")
            utilises |= {x.strip("{}") for x in (prix, lots) if x}
            lignes.append("- " + t["court"].format(
                Z=balise[c], prix=t["prix_court"].format(F=prix) if prix else t["inconnu"],
                lots=t["lots_court"].format(F=lots) if lots else t["inconnu"]))
        return Rendu("\n".join(lignes), [], [], faits=utilises)
    if demande.format == "detail":
        lignes = [t["intro_detail"]]
        for c in codes:
            prix = _etiquette(table, f"zone:{c}", "price_m2")
            rd = _regional(enveloppes, c)
            lignes.append("- " + t["detail"].format(
                Z=balise[c], gouv=_gouvernorat(enveloppes, c, langue) or "—",
                prix=t["prix_court"].format(F=prix) if prix else t["inconnu"], lots=e(c, "lots_available"),
                nb=e(c, "lot_count"), max=e(c, "largest_available_m2"), total=e(c, "area_total_m2"),
                dev=e(c, "area_developed_m2"), rd=t["inconnu"] if rd is None else t["oui" if rd else "non"]))
            if prix:
                utilises.add(prix.strip("{}"))
        return Rendu("\n\n".join(lignes), [], [], faits=utilises)

    # tableau, ou graphique accompagné du tableau de ses valeurs
    colonnes = [t["zone"], t["prix"], t["lots"], t["max"]]
    cles = ["price_m2", "lots_available", "largest_available_m2"]
    if demande.format == "tableau" and demande.mesure == "surface":
        colonnes.append(t["total"])
        cles.append("area_total_m2")
    lignes = [[balise[c], *(e(c, k) for k in cles)] for c in codes]
    entete = "| " + " | ".join(colonnes) + " |\n|" + "---|" * len(colonnes)
    corps = "\n".join("| " + " | ".join(l) + " |" for l in lignes)
    graphique = None
    if demande.format == "graphique":
        intro = t["intro_graphique"].format(sorte=t["sortes"][demande.graphique],
                                            mesure=t["titres"][demande.mesure][:1].lower() + t["titres"][demande.mesure][1:])
        champ = CHAMPS[demande.mesure]
        points = [(c, _etiquette(table, f"zone:{c}", champ)) for c in codes]
        graphique = {"type": demande.graphique, "chartjs_type": CHARTJS[demande.graphique], "mesure": demande.mesure,
                     "titre": t["titres"][demande.mesure], "codes_zone": [c for c, f in points if f],
                     "faits": [f.strip("{}") for _, f in points if f],
                     "sans_valeur": [c for c, f in points if not f]}
    else:
        intro = t["intro_tableau"]
    note = ""
    if graphique and graphique["sans_valeur"]:
        note = "\n\n" + t["absentes"].format(zones=", ".join(balise[c] for c in graphique["sans_valeur"]))
    return Rendu(f"{intro}\n\n{entete}\n{corps}{note}", colonnes, lignes, graphique=graphique, faits=utilises)


def completer_graphique(graphique: dict, table: TableFaits, langue_code: str, ecriture: str) -> dict:
    """Les valeurs et les noms du graphique, lus dans la table des faits (jamais dans le texte du modèle)."""
    t = TEXTES[langue_textes(langue_code, ecriture)]
    valeurs = [table.par_id(f).valeur for f in graphique["faits"]]
    noms = [table.entites[f"zone:{c}"].nom for c in graphique["codes_zone"]]
    sources = sorted({table.par_id(f).source_id for f in graphique["faits"]})
    dates = sorted({str(table.par_id(f).date)[:10] for f in graphique["faits"] if table.par_id(f).date})
    absentes = [table.entites[f"zone:{c}"].nom for c in graphique["sans_valeur"] if f"zone:{c}" in table.entites]
    return {**graphique, "labels": noms, "valeurs": valeurs,
            "unite": {"prix": "DT/m²", "lots": "lots", "surface": "m²"}[graphique["mesure"]],
            "source": ", ".join(sources), "date_donnees": dates[-1] if dates else None,
            "note": t["absentes"].format(zones=", ".join(absentes)) if absentes else None,
            "chartjs": {"type": graphique["chartjs_type"],
                        "data": {"labels": noms, "datasets": [{"label": graphique["titre"], "data": valeurs}]}}}


def rien_a_presenter(code: str, ecriture: str) -> str:
    return TEXTES[langue_textes(code, ecriture)]["rien"]
