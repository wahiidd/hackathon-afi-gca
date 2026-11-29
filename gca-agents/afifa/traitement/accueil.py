"""D-GR5 (grille du jury, « fluidité » et « respect du périmètre ») : la conversation courante, sans LLM (Q88).

1. `lire` reconnaît une salutation, « ça va ? », « qui es-tu ? », « que sais-tu faire ? », un merci ou un au revoir, dans
   les 8 langues, quand le message ne demande rien d'autre (« Bonjour, je cherche un terrain à Sfax » suit la recherche).
2. `repondre` écrit une réponse naturelle et professionnelle qui rappelle qui est Afifa (l'assistante des investisseurs de
   l'Agence Foncière Industrielle) et ce qu'elle sait faire, dans la langue et l'écriture du visiteur.
3. `suggestions` propose trois questions suivantes selon le contexte du tour (recherche, tableau, fiche…), rendues en
   boutons [[CHOIX:…]] : chacune est une phrase qu'Afifa sait traiter (tests et campagne).
Campagne du 28/11 : « Salut, ça va ? » était lu comme du turc ; « Hallo, wie geht's? » recevait du français ; aucune
réponse ne rappelait le contexte de l'AFI.
"""
from __future__ import annotations

import re

from commun.llm.garde_arguments import _dans, normaliser


def _mots(*mots: str) -> list[str]:
    return [normaliser(m).strip() for m in mots]


SALUT = _mots("wesh", "wech", "bonjour", "bonsoir", "salut", "coucou", "hello", "hi", "hey", "good morning", "good evening", "hallo",
              "guten tag", "guten morgen", "servus", "merhaba", "selam", "selamlar", "günaydın", "gunaydin", "aslema",
              "3aslema", "asslema", "salem", "salam", "salam alikom", "slm", "ahla", "ahlan", "marhba", "sbe7 el khir",
              # tunisien courant (essai de Wahid, 29/11 : « Ahla bik », « Ahla bik lebes alik ? » mal compris)
              "ahla bik", "ahla bikom", "ahla w sahla", "ahla wa sahla", "ahlan wa sahlan", "marhba bik", "mar7ba",
              "mar7be", "marhbe", "sba7 el khir", "sabah el khir", "msa el khir", "3aslemetek", "aslemtek",
              "مرحبا", "السلام عليكم", "سلام", "أهلا", "اهلا", "عسلامة", "صباح الخير", "مساء الخير")
CA_VA = _mots("ca va", "ça va", "comment ca va", "comment vas-tu", "comment allez-vous", "vous allez bien",
              "tu vas bien", "how are you", "how are you doing", "how's it going", "wie geht's", "wie gehts",
              "wie geht es dir", "wie geht es ihnen", "nasılsın", "nasilsin", "nasılsınız", "iyi misin", "labes",
              "labess", "la bes", "chna7walek", "chnahwalek", "chnowa a7walek", "kifek", "kif7alek", "wach rak",
              "rak labas", "kif halek", "lebes", "lebess", "lebes alik", "labes alik", "labes 3lik", "lebes 3lik",
              "labes aalik", "chniya a7walek", "chnia a7walek", "chniya ahwalek", "chnahwelek", "chna7welek",
              "a7walek", "ahwalek", "a7welek", "kifech enti", "chbik", "شلونك", "كيف حالك", "كيف الحال", "لاباس", "شنحوالك", "شنوة أحوالك", "كيفك")
QUI = _mots("qui es-tu", "qui es tu", "t'es qui", "tu es qui", "vous etes qui", "qui etes-vous", "c'est qui afifa",
            "who are you", "what are you", "wer bist du", "wer sind sie", "kimsin", "sen kimsin", "siz kimsiniz",
            "chkoun enti", "chkounek", "enti chkoun", "chkoun inti", "shni enti", "shnu enti", "enti shkun", "من أنت", "من انت", "شكون انتي", "شكون إنتي")
CAPACITES = _mots("tu peux faire quoi", "que peux-tu faire", "que peux tu faire", "tu sais faire quoi",
                  "que sais-tu faire", "a quoi tu sers", "à quoi sers-tu", "tu sers a quoi", "comment tu peux m'aider",
                  "comment peux-tu m'aider", "what can you do", "how can you help", "what do you do", "was kannst du",
                  "wie kannst du helfen", "neler yapabilirsin", "ne yapabilirsin", "bana nasil yardim", "chnowa tnajjem ta3mel",
                  "chnowa ta3mel", "kifech tnajjem t3awenni", "ماذا يمكنك", "ماذا تستطيعين", "شنوة تنجم تعمل",
                  "كيف يمكنك مساعدتي")
MERCI = _mots("shukran", "choukrane", "saha", "sahit", "merci", "merci beaucoup", "thanks", "thank you", "danke", "vielen dank", "teşekkürler", "tesekkurler",
              "teşekkür ederim", "sağol", "sagol", "choukran", "chokran", "y3aychek", "ya3tik essa7a", "barcha merci",
              "ya3tik saha", "yaatik saha", "ya3tik sa7a", "merci barcha", "y3aychek barcha", "aychek",
              "شكرا", "شكرا جزيلا", "يعيشك", "بارك الله فيك")
AU_REVOIR = _mots("au revoir", "bonne journee", "bonne soirée", "bonne soiree", "a bientot", "à bientôt", "bye",
                  "goodbye", "see you", "tschuss", "tschüss", "auf wiedersehen", "hoşça kal", "hosca kal",
                  "gorusuruz", "görüşürüz", "bslama", "beslama", "bislema", "besslema", "bisslema", "bi slema", "مع السلامة", "بالسلامة", "إلى اللقاء")
# Mots de remplissage autorisés autour d'une formule (« salut Afifa », « ok merci beaucoup »)
REMPLISSAGE = set(_mots("afifa", "dalila", "ok", "okay", "d'accord", "bien", "tres", "très", "beaucoup", "et", "toi",
                        "vous", "you", "and", "the", "a", "madame", "monsieur", "svp", "please", "barcha", "behi",
                        "ya", "w", "enti", "inti", "إنتي", "انت", "و", "أنتِ", "sen", "du", "dir", "ihnen", "es",
                        "my", "friend", "là", "la", "alors", "bon", "oui", "yes", "ey", "ah", "oh", "re",
                        "bik", "alik", "3lik", "aalik", "sahbi", "khouya", "o5ti", "ukhti", "rabbi", "lik"))
CATEGORIES = (("qui", QUI), ("capacites", CAPACITES), ("ca_va", CA_VA), ("au_revoir", AU_REVOIR), ("merci", MERCI),
              ("salut", SALUT))


def lire(message: str) -> set[str] | None:
    """Les formules de conversation du message (« salut », « ca_va »…), ou None s'il demande autre chose."""
    texte = re.sub(r"\s+", " ", normaliser(message.replace("’", "'"))).strip(" ?!.,؟،")
    if not texte or len(texte) > 120:
        return None
    trouvees, reste = set(), texte
    for nom, mots in CATEGORIES:
        for m in sorted(mots, key=len, reverse=True):
            if _dans(m, reste):
                trouvees.add(nom)
                reste = re.sub(rf"(?<![^\W_]){re.escape(m)}(?![^\W_])", " ", reste)
    if not trouvees:
        return None
    restants = [w for w in re.findall(r"[^\W_]+(?:'[^\W_]+)?", reste) if w not in REMPLISSAGE]
    return trouvees if len(restants) <= 1 else None


# ---------------------------------------------------------------------- réponses
# fr, en, ar : équipe ; de, tr : traduction de l'équipe ; tn (arabizi et lettres arabes) : lexique tunisien, à relire
PRESENTATION = {
    "fr": "Je suis Afifa, l'assistante des investisseurs de l'Agence Foncière Industrielle (AFI). Je vous aide à trouver "
          "un terrain dans les zones industrielles de l'AFI : prix au m², lots libres, surfaces, aides à l'investissement "
          "et démarches pour acheter un lot.",
    "en": "I am Afifa, the investors' assistant of the Industrial Land Agency (AFI). I help you find land in AFI "
          "industrial zones: price per m², free plots, areas, investment incentives and the steps to buy a plot.",
    "ar": "أنا عفيفة، مساعدة المستثمرين في الوكالة العقارية الصناعية. أساعدك على إيجاد أرض في المناطق الصناعية التابعة "
          "للوكالة : سعر المتر المربع، المقاسم الشاغرة، المساحات، حوافز الاستثمار وإجراءات اقتناء مقسم.",
    "de": "Ich bin Afifa, die Assistentin für Investoren der Agentur für Industrieflächen (AFI). Ich helfe Ihnen, ein "
          "Grundstück in den Industriezonen der AFI zu finden: Preis pro m², freie Grundstücke, Flächen, "
          "Investitionsförderungen und die Schritte zum Kauf eines Grundstücks.",
    "tr": "Ben Afifa, Sanayi Arazi Ajansı'nın (AFI) yatırımcı asistanıyım. AFI sanayi bölgelerinde arsa bulmanıza "
          "yardımcı olurum: m² fiyatı, boş arsalar, alanlar, yatırım teşvikleri ve arsa satın alma adımları.",
    "tn": "Ena Afifa, n3awen el mosta4mrin mta3 l'Agence Foncière Industrielle (AFI). N3awnek tal9a terrain fil zones "
          "industrielles mta3 l'AFI : soum el metre, lots fer8in, mesa7at, aides w el ijra2at bech techri lot.",
    "tn_ar": "أنا عفيفة، نعاون المستثمرين متاع الوكالة العقارية الصناعية. نعاونك تلقى أرض في المناطق الصناعية متاع "
             "الوكالة : سوم المتر، المقاسم الفارغين، المساحات، الحوافز والإجراءات باش تشري مقسم.",
}
FORMULES = {
    "fr": {"salut": "Bonjour !", "ca_va": "Je vais très bien, merci !", "merci": "Avec plaisir !",
           "au_revoir": "Au revoir, et bonne continuation dans votre projet !", "question": "Quel est votre projet : "
           "l'activité, la région et la surface dont vous avez besoin ?", "encore": "Si vous avez une autre question sur "
           "les zones de l'AFI, je suis là."},
    "en": {"salut": "Hello!", "ca_va": "I'm very well, thank you!", "merci": "You're welcome!",
           "au_revoir": "Goodbye, and good luck with your project!", "question": "What is your project: the activity, "
           "the region and the area you need?", "encore": "If you have another question about AFI zones, I'm here."},
    "ar": {"salut": "مرحبا !", "ca_va": "أنا بخير، شكرا !", "merci": "على الرحب والسعة !",
           "au_revoir": "مع السلامة، وبالتوفيق في مشروعك !", "question": "ما هو مشروعك : النشاط، الولاية والمساحة التي "
           "تحتاجها ؟", "encore": "إذا كان لديك سؤال آخر عن مناطق الوكالة، فأنا هنا."},
    "de": {"salut": "Guten Tag!", "ca_va": "Mir geht es sehr gut, danke!", "merci": "Gern geschehen!",
           "au_revoir": "Auf Wiedersehen und viel Erfolg mit Ihrem Projekt!", "question": "Was ist Ihr Projekt: die "
           "Tätigkeit, die Region und die benötigte Fläche?", "encore": "Wenn Sie eine weitere Frage zu den Zonen der "
           "AFI haben, bin ich da."},
    "tr": {"salut": "Merhaba!", "ca_va": "Çok iyiyim, teşekkür ederim!", "merci": "Rica ederim!",
           "au_revoir": "Hoşça kalın, projenizde başarılar!", "question": "Projeniz nedir: faaliyet, bölge ve ihtiyaç "
           "duyduğunuz alan?", "encore": "AFI bölgeleri hakkında başka bir sorunuz olursa buradayım."},
    "tn": {"salut": "Aslema !", "ca_va": "Labes, el 7amdoulillah !", "merci": "Bla jmil !",
           "au_revoir": "Bslama, w rabbi ywaf9ek fel projet mte3ek !", "question": "Chnowa el projet mte3ek : el "
           "activité, el wileya w 9adech men metre t7eb ?", "encore": "Ken 3andek so2el ekher 3al zones mta3 l'AFI, ena houni."},
    "tn_ar": {"salut": "عسلامة !", "ca_va": "لاباس، الحمد لله !", "merci": "بلا جميل !",
              "au_revoir": "بالسلامة، وربي يوفقك في المشروع متاعك !", "question": "شنوة المشروع متاعك : النشاط، الولاية "
              "وقداش من متر تحب ؟", "encore": "كان عندك سؤال آخر على المناطق متاع الوكالة، أنا هوني."},
}


def cle(code: str, ecriture: str) -> str:
    if code in ("tn", "dz", "ly"):
        return "tn_ar" if ecriture == "arabe" else "tn"
    if ecriture == "arabe":
        return "ar"
    return code if code in FORMULES else "fr"


def repondre(formules: set[str], code: str, ecriture: str) -> str:
    """Une réponse courte, naturelle et professionnelle, qui rappelle le rôle d'Afifa (sauf pour un simple merci)."""
    k = cle(code, ecriture)
    f = FORMULES[k]
    if formules <= {"merci", "au_revoir"}:
        return " ".join(f[x] for x in ("merci", "au_revoir") if x in formules) + (
            "" if "au_revoir" in formules else " " + f["encore"])
    debut = " ".join(f[x] for x in ("salut", "ca_va") if x in formules)
    return (debut + " " if debut else "") + PRESENTATION[k] + " " + f["question"]


# ---------------------------------------------------------------------- suggestions pour la question suivante
SUGGESTIONS = {
    "debut": {"fr": ["Je cherche un terrain industriel à Sousse", "Quelles aides à l'investissement ?",
                     "Comment acheter un lot à l'AFI ?"],
              "en": ["I'm looking for industrial land in Sousse", "What investment incentives are there?",
                     "How do I buy a plot from AFI?"],
              "ar": ["أبحث عن أرض صناعية في سوسة", "ما هي حوافز الاستثمار؟", "كيف أقتني مقسما من الوكالة؟"],
              "de": ["Ich suche ein Industriegrundstück in Sousse", "Welche Investitionsförderungen gibt es?",
                     "Wie kaufe ich ein Grundstück bei der AFI?"],
              "tr": ["Sousse'ta sanayi arsası arıyorum", "Hangi yatırım teşvikleri var?", "AFI'den nasıl arsa satın alırım?"],
              "tn": ["n7eb terrain industriel f Sousse", "chnowa el aides ?", "kifech nechri lot mel AFI ?"],
              "tn_ar": ["نحب أرض صناعية في سوسة", "شنوة الحوافز؟", "كيفاش نشري مقسم من الوكالة؟"]},
    "zones": {"fr": ["Laquelle est la moins chère ?", "Mets-les dans un tableau", "Plus de détails"],
              "en": ["Which one is the cheapest?", "Put them in a table", "More details"],
              "ar": ["أيها الأرخص؟", "ضعها في جدول", "تفاصيل أكثر"],
              "de": ["Welche ist am günstigsten?", "Zeig sie mir in einer Tabelle", "Mehr Details"],
              "tr": ["En ucuzu hangisi?", "Bunları tablo halinde göster", "Daha ayrıntılı"],
              "tn": ["ama wa7da ar5es?", "a3melhom fi tableau", "a3tini tfasil"],
              "tn_ar": ["أما واحدة أرخص؟", "اعملهم في جدول", "تفاصيل أكثر"]},
    "une_zone": {"fr": ["Plus de détails", "Combien coûterait 3000 m² ?", "Comment acheter un lot à l'AFI ?"],
                 "en": ["More details", "How much would 3000 m² cost?", "How do I buy a plot from AFI?"],
                 "ar": ["تفاصيل أكثر", "كم سيكلف 3000 متر مربع؟", "كيف أقتني مقسما من الوكالة؟"],
                 "de": ["Mehr Details", "Wie viel würden 3000 m² kosten?", "Wie kaufe ich ein Grundstück bei der AFI?"],
                 "tr": ["Daha ayrıntılı", "3000 m² ne kadar tutar?", "AFI'den nasıl arsa satın alırım?"],
                 "tn": ["a3tini tfasil", "9adech yeklef 3000 metre?", "kifech nechri lot mel AFI ?"],
                 "tn_ar": ["تفاصيل أكثر", "قداش يكلف 3000 متر؟", "كيفاش نشري مقسم من الوكالة؟"]},
    "tableau": {"fr": ["Fais un histogramme des prix", "Laquelle est la moins chère ?", "Comment acheter un lot à l'AFI ?"],
                "en": ["Show me a bar chart of the prices", "Which one is the cheapest?", "How do I buy a plot from AFI?"],
                "ar": ["اعرض رسما بيانيا للأسعار", "أيها الأرخص؟", "كيف أقتني مقسما من الوكالة؟"],
                "de": ["Zeig mir ein Balkendiagramm der Preise", "Welche ist am günstigsten?", "Wie kaufe ich ein Grundstück bei der AFI?"],
                "tr": ["Fiyatların grafiğini göster", "En ucuzu hangisi?", "AFI'den nasıl arsa satın alırım?"],
                "tn": ["a3mel graphique mta3 el as3ar", "ama wa7da ar5es?", "kifech nechri lot mel AFI ?"],
                "tn_ar": ["اعمل رسم بياني للأسعار", "أما واحدة أرخص؟", "كيفاش نشري مقسم من الوكالة؟"]},
    "graphique": {"fr": ["Et un camembert des lots libres", "Mets-les dans un tableau", "Laquelle est la moins chère ?"],
                  "en": ["And a pie chart of the free plots", "Put them in a table", "Which one is the cheapest?"],
                  "ar": ["رسم بياني دائري للمقاسم الشاغرة", "ضعها في جدول", "أيها الأرخص؟"],
                  "de": ["Und ein Kreisdiagramm der freien Grundstücke", "Zeig sie mir in einer Tabelle", "Welche ist am günstigsten?"],
                  "tr": ["Boş arsaların pasta grafiği", "Bunları tablo halinde göster", "En ucuzu hangisi?"],
                  "tn": ["a3mel camembert mta3 el lots", "a3melhom fi tableau", "ama wa7da ar5es?"],
                  "tn_ar": ["اعمل رسم بياني دائري للمقاسم", "اعملهم في جدول", "أما واحدة أرخص؟"]},
    # après un budget (le graphique est déjà joint) : le détail en tableau, la part des lots libres, puis l'achat
    "budget": {"fr": ["Mets-les dans un tableau", "Et un camembert des lots libres", "Comment acheter un lot à l'AFI ?"],
               "en": ["Put them in a table", "And a pie chart of the free plots", "How do I buy a plot from AFI?"],
               "ar": ["ضعها في جدول", "رسم بياني دائري للمقاسم الشاغرة", "كيف أقتني مقسما من الوكالة؟"],
               "de": ["Zeig sie mir in einer Tabelle", "Und ein Kreisdiagramm der freien Grundstücke", "Wie kaufe ich ein Grundstück bei der AFI?"],
               "tr": ["Bunları tablo halinde göster", "Boş arsaların pasta grafiği", "AFI'den nasıl arsa satın alırım?"],
               "tn": ["a3melhom fi tableau", "a3mel camembert mta3 el lots", "kifech nechri lot mel AFI ?"],
               "tn_ar": ["اعملهم في جدول", "اعمل رسم بياني دائري للمقاسم", "كيفاش نشري مقسم من الوكالة؟"]},
    "fiche": {"fr": ["Résume les étapes en tableau", "Je cherche un terrain industriel à Sousse", "Quelles aides à l'investissement ?"],
              "en": ["Summarize the steps in a table", "I'm looking for industrial land in Sousse", "What investment incentives are there?"],
              "ar": ["لخص الخطوات في جدول", "أبحث عن أرض صناعية في سوسة", "ما هي حوافز الاستثمار؟"],
              "de": ["Fasse die Schritte in einer Tabelle zusammen", "Ich suche ein Industriegrundstück in Sousse", "Welche Investitionsförderungen gibt es?"],
              "tr": ["Adımları tablo halinde özetle", "Sousse'ta sanayi arsası arıyorum", "Hangi yatırım teşvikleri var?"],
              "tn": ["a3mel el ijra2at fi tableau", "n7eb terrain industriel f Sousse", "chnowa el aides ?"],
              "tn_ar": ["اعمل الإجراءات في جدول", "نحب أرض صناعية في سوسة", "شنوة الحوافز؟"]},
}


def suggestions(contexte: str, code: str, ecriture: str) -> list[str]:
    s = SUGGESTIONS.get(contexte)
    return list(s[cle(code, ecriture)]) if s else []
