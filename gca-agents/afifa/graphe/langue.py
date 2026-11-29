"""Nœud 2 (langue), version simple de B04 : l'écriture et une langue probable. B10 le remplacera (D-BF1, D-BF3).

Règles : la langue choisie dans la bulle prime ; sinon lettres arabes → ar ; arabizi (chiffre dans un mot, comme
« n7eb », « 9rib ») ou marqueurs tunisiens → tn ; mots algériens ou libyens → dz, ly ; lettres ou mots
turcs → tr ; lettres et mots allemands → de ;
mots anglais plus nombreux que les mots français → en ; sinon fr.
"""
from __future__ import annotations

import re

from afifa.communication.contrat import LangueDetectee
from commun.langue.tunisien import marqueurs_arabe, marqueurs_arabizi

NOMS_LANGUES = {"fr": "français", "en": "anglais", "ar": "arabe standard", "tn": "tunisien", "dz": "algérien",
                "ly": "libyen", "de": "allemand", "tr": "turc"}
ARABIZI = re.compile(r"\b[a-z]*[2356789][a-z]+\b|\b[a-z]+[2356789][a-z]*\b", re.IGNORECASE)
# Grille du jury (28/11) : « 2x + 5 = 15 » était lu comme de l'arabizi tunisien ; une unité (m2, km2) ou un mot d'une
# seule lettre autour d'un chiffre n'est pas de l'arabizi (« n7eb », « 9rib », « 3andi » en ont au moins deux)
UNITES = {"m2", "km2", "m3", "cm2", "mm2"}


def arabizi(message: str) -> bool:
    return any(sum(c.isalpha() for c in m.group(0)) >= 2 and m.group(0).lower() not in UNITES
               for m in ARABIZI.finditer(message))
MARQUEURS = {
    "tn": {"n7eb", "nheb", "famma", "barcha", "chnowa", "9adech", "3andi", "fama", "mel", "9rib", "behi", "chkoun",
           # salutations et mots courants (essai du 29/11 : « Ahla bik lebes alik ? » lu en allemand)
           "ahla", "bik", "lebes", "labes", "lebess", "alik", "3lik", "bislema", "beslema", "aslema", "chniya",
           "chnia", "a7walek", "ahwalek", "chnahwelek", "ya3tik", "yaatik", "sa7a", "saha", "y3aychek", "marhba",
           "mar7ba", "sahbi", "khouya", "nchallah", "inchallah", "brabbi", "yezzi", "mte3i", "mta3", "ena", "nheb",
           "n7ebb", "tawa", "kifech", "wa9tech", "3leh", "chbik", "barra", "ya5i", "yekhi"},
    "de": {"ich", "und", "ein", "eine", "grundstück", "suche", "nicht", "wie", "viel", "kostet", "der", "die", "das",
           "ist", "es", "gibt", "mit", "für", "von", "im", "sind", "preis", "zone", "zonen", "kann", "welche",
           "zeig", "sie", "mir", "einer", "tabelle", "nein", "lieber", "diagramm", "preise", "verlangt",
           "hallo", "geht", "geht's", "gehts", "guten", "tag", "morgen", "danke", "wer", "bist", "kannst"},
    # Campagne du 28/11 : « En ucuzu hangisi? » (sans lettre turque) était lu comme du français
    "tr": {"hangisi", "ucuzu", "istiyorum", "arıyorum", "nedir", "nasıl", "yakın", "var", "mı", "mi", "için", "bir",
           # campagne de 300 tours (29/11) : « Yapay zeka nedir? » lu en français
           "yapay", "zeka", "zekâ", "kimdir", "kim", "nerede", "neler", "yarın", "hava", "durumu", "nasılsın", "lütfen",
           "kadar", "tutar", "tutarı", "maliyet", "maliyeti", "bütçe", "bütçem", "oluştur", "göster", "tablo",
           "ve", "kaç", "fiyatı", "fiyat", "arsa", "sanayi", "bölgesi", "bölge", "alınır", "kurmak", "boş", "büyük",
           "alan", "ile", "da", "de", "en",
           # campagne multilingue du 28/11 : relances courtes
           "hayır", "olsun", "bunları", "göster", "tablo", "halinde", "grafiğini", "fiyatların", "belge", "istiyor",
           "merhaba", "sen", "kimsin", "nasılsın", "nasilsin", "teşekkürler", "neler", "yapabilirsin"},
    # Algérien et libyen en lettres latines (campagne du 28/11 : lus comme du français). Mots propres à chaque
    # dialecte, absents du tunisien courant ; à compléter avec les relectures #17 (dz) et #18 (ly)
    "dz": {"wesh", "wech", "kayen", "kayn", "chhal", "bezzaf", "dorka", "wach", "kifach", "ndir", "rahi",
           # campagne de 300 tours (29/11) : « rani nhawes 3la terrain » lu comme du tunisien
           "rani", "nhawes", "nhawess", "bghit", "bezaf", "rkhissa", "rkhis", "ta3", "rakom"},
    "ly": {"shni", "nabi", "nabbi", "hala", "shen", "gaddesh", "gadesh", "yebi", "tebi", "masraf", "arkhas", "halek",
           "gouli", "goulli", "guli", "bahi", "shnu", "kifesh", "tawwa", "hassa",
           "shukran"},
    "en": {"the", "i", "need", "want", "land", "plot", "near", "looking", "for", "how", "much", "is", "what", "hi",
           "goodbye", "bye", "cheers", "who", "where", "show", "make", "draw", "create", "chart", "table", "free",
           "hello", "thanks", "thank", "you", "please", "price", "available", "plots", "largest", "are", "here",
           "welcome", "which", "there", "any", "can", "help", "my", "mortgage", "certificate", "registration",
           "document", "bank", "loan", "industrial", "build", "factory", "get", "do", "does",
           "them", "table", "rather", "show", "chart", "bar", "put", "cheapest", "one", "no", "prices", "asking"},
    "fr": {"je", "un", "une", "le", "la", "de", "terrain", "cherche", "près", "pour", "bonjour", "quel", "est",
           # mots français courants, absents de l'allemand, de l'anglais et du turc (essai du 29/11 : « Donne moi
           # les meilleurs lots du kef » gardait l'allemand de la conversation)
           "moi", "donne", "donnez", "les", "des", "meilleurs", "meilleur", "quels", "quelles", "quelle", "combien",
           "avec", "dans", "merci", "salut", "veux", "voudrais", "peux", "pouvez", "mon", "mes", "votre", "vous",
           "et", "entre", "moins", "chère", "cher", "tableau", "graphique", "génère", "genere", "crée", "cree",
           "fais", "faites", "montre", "montrez", "zones", "où", "quoi", "comment", "aussi", "plutôt"},
}


def detecter(message: str, choisie: str = "auto", historique: list | None = None) -> LangueDetectee:
    """La langue et l'écriture du message. `historique` : une relance sans marqueur (« وفي بنزرت؟ ») garde le
    tunisien de la conversation (B10-tn)."""
    lue = _detecter(message, choisie)
    if re.sub(r"[^\w]+", " ", message.lower()).strip() in SALUTATIONS:   # « bonjour » après de l'allemand : français
        return lue
    if choisie != "auto" or not historique or lue.code not in ("ar", "fr", "tn"):
        return lue
    precedents = [m.get("content", "") if isinstance(m, dict) else getattr(m, "content", "")
                  for m in historique if (m.get("role") if isinstance(m, dict) else getattr(m, "role", "")) == "user"]
    conversation = _langue_de_la_conversation(precedents) if precedents else None
    mots_fr = set(re.findall(r"[^\W\d_]+", message.lower())) & MARQUEURS["fr"]
    if conversation in ("en", "de", "tr") and lue.code == "fr" and len(mots_fr) < 2:
        # Campagne multilingue du 28/11 : « Nein, lieber in Gabès », « No, rather in Gabes » étaient lus en français
        return LangueDetectee(code=conversation, ecriture="latine", rtl=False, confiance=0.6)
    if conversation in ("dz", "ly") and lue.code in ("tn", "fr") and lue.ecriture != "arabe":
        # Campagne du 28/11 : « kam se3r el metr? » dans une conversation libyenne était lu comme du tunisien
        mots = set(re.findall(r"[^\W\d_]+", message.lower()))
        if lue.code == "tn" or (len(mots) <= 6 and len(mots & MARQUEURS["fr"]) < 2):
            return LangueDetectee(code=conversation, ecriture="arabizi", rtl=False, confiance=0.6)
    if lue.code == "tn" or conversation != "tn":
        return lue
    if lue.code == "ar":
        return LangueDetectee(code="tn", ecriture="arabe", rtl=True, confiance=0.6)
    mots = set(re.findall(r"[^\W\d_]+", message.lower()))
    if len(mots) <= 6 and len(mots & MARQUEURS["fr"]) < 2:                # « f Sfax », « 5000 metre » : relance courte
        return LangueDetectee(code="tn", ecriture="arabizi", rtl=False, confiance=0.6)
    return lue


def _langue_de_la_conversation(precedents: list[str]) -> str | None:
    """La langue du dernier message du visiteur qui en donne une clairement : on remonte au-delà des relances
    sans marqueur (« f Sfax » puis « 5000 metre », conversations du 28/11)."""
    for texte in reversed(precedents):
        lue = _detecter(texte, "auto")
        mots = set(re.findall(r"[^\W\d_]+", texte.lower()))
        if lue.code == "ar" and len(mots) <= 6:
            # campagne de 300 tours (29/11) : « أما واحدة أرخص؟ » (relance courte, lue en arabe standard) faisait
            # oublier le tunisien de la conversation : une relance arabe courte ne dit pas la langue, on remonte
            continue
        if lue.code == "tn" or (lue.code == "fr" and len(mots & MARQUEURS["fr"]) >= 2) or lue.code not in ("fr",):
            return lue.code
    return None


# Une salutation seule dit sa langue (« hallo » : allemand ; essai du 29/11 : « hallo » recevait de l'anglais)
SALUTATIONS = {"hallo": "de", "servus": "de", "moin": "de", "hello": "en", "hi": "en", "hey": "en", "merhaba": "tr",
               "goodbye": "en", "bye": "en", "thanks": "en", "tschüss": "de", "danke": "de", "teşekkürler": "tr",
               "selam": "tr", "selamlar": "tr", "bonjour": "fr", "salut": "fr", "bonsoir": "fr", "coucou": "fr"}


def _detecter(message: str, choisie: str = "auto") -> LangueDetectee:
    arabes = sum(1 for c in message if "؀" <= c <= "ۿ")
    lettres = sum(1 for c in message if c.isalpha()) or 1
    if choisie != "auto":
        ecriture = "arabe" if arabes / lettres >= 0.5 else ("arabizi" if choisie in ("tn", "dz", "ly")
                                                            and arabizi(message) else "latine")
        return LangueDetectee(code=choisie, ecriture=ecriture, rtl=ecriture == "arabe", confiance=1.0)
    # les mots entiers aussi : « ta3 », « n7eb », « 9adech » étaient coupés en « ta » + « 3 » (campagne de 300 tours)
    mots = set(re.findall(r"[^\W\d_]+|\w+", message.lower())) | set(re.findall(r"\w+", message.lower()))
    if (seul := re.sub(r"[^\w]+", " ", message.lower()).strip()) in SALUTATIONS:
        return LangueDetectee(code=SALUTATIONS[seul], ecriture="latine", rtl=False, confiance=0.7)
    if arabes / lettres >= 0.5:
        if mots & marqueurs_arabe():                                     # B10-tn : tunisien en lettres arabes
            return LangueDetectee(code="tn", ecriture="arabe", rtl=True, confiance=0.7)
        return LangueDetectee(code="ar", ecriture="arabe", rtl=True, confiance=0.7)
    for code in ("ly", "dz"):                                           # avant le tunisien : « nabi ndir masna3 »
        if mots & MARQUEURS[code]:
            return LangueDetectee(code=code, ecriture="arabizi", rtl=False, confiance=0.6)
    if arabizi(message) or mots & (MARQUEURS["tn"] | marqueurs_arabizi()):
        return LangueDetectee(code="tn", ecriture="arabizi", rtl=False, confiance=0.7)
    # « Salut, ça va ? » était lu comme du turc (campagne du 28/11) : le « ç » seul ne suffit plus
    turc = (re.search(r"[ğışİ]", message) or (re.search(r"ç", message) and not re.search(r"\bça\b|[éèàùâêîôû]",
                                                                                          message.lower()))) or len(
        mots & (MARQUEURS["tr"] - {"de", "en", "da", "mi"})) >= 2
    if turc:                                                             # avant l'allemand : « bölgesi » a un ö
        return LangueDetectee(code="tr", ecriture="latine", rtl=False, confiance=0.6)
    if re.search(r"[äöüß]", message.lower()) or len(mots & MARQUEURS["de"]) >= 2:
        return LangueDetectee(code="de", ecriture="latine", rtl=False, confiance=0.6)
    en, fr = len(mots & MARQUEURS["en"]), len(mots & MARQUEURS["fr"])
    if en > fr:
        return LangueDetectee(code="en", ecriture="latine", rtl=False, confiance=0.6)
    return LangueDetectee(code="fr", ecriture="latine", rtl=False, confiance=0.5)


# B10-tn : contrôles de l'écriture d'une réponse (étude du 27/11 : « لотов », « لوحات » pour « lots »)
CYRILLIQUE = re.compile(r"[Ѐ-ӿ]")
FAUX_MOTS = ("لوحات", "لوحة")                # « tableaux » : un contresens ; « لوت » (lot) reste permis


def ecriture_parasite(texte: str) -> str | None:
    """Le motif de refus si la réponse mêle un autre alphabet ou un faux mot arabe pour « lot » ; None sinon."""
    if CYRILLIQUE.search(texte):
        return "lettres d'un autre alphabet (cyrillique) dans la réponse : écris seulement dans l'écriture du visiteur"
    if any(m in texte for m in FAUX_MOTS):
        return "« لوحات » veut dire « tableaux », pas « lots » : écris « مقاسم »"
    return None


# Mots français fréquents dans une réponse d'Afifa (campagne du 28/11 : « a des lots libres de 2 unités, dont la plus
# grande mesure… Cependant… » n'avait qu'un seul marqueur de la détection) ; aucun n'est un mot allemand ou turc courant
FRANCAIS_DES_REPONSES = MARQUEURS["fr"] | {"des", "les", "du", "avec", "dans", "sont", "et", "mais", "votre", "vous",
                                          "cela", "libres", "plus", "grand", "grande", "cependant", "veuillez", "qui",
                                          "que", "pas", "ne", "dont", "voici", "prix", "aucun", "aucune", "zones"}


def langue_de_reponse_fausse(code: str, texte: str) -> bool:
    """Vrai si une question en anglais, en allemand ou en turc reçoit une réponse en français (conversations du
    28/11 : « Hi » → français ; campagne du 28/11 : 5 réponses turques sur 6 en français)."""
    if code not in ("en", "de", "tr"):
        return False
    mots = set(re.findall(r"[^\W\d_]+", re.sub(r"\{[A-Z]\d+\}", " ", texte).lower()))
    propres = MARQUEURS[code] - FRANCAIS_DES_REPONSES
    return len(mots & (FRANCAIS_DES_REPONSES - MARQUEURS[code])) >= 3 and len(mots & propres) <= 1
