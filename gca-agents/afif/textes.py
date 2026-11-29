"""Langue du message et textes qu'Afif écrit sans LLM (refus A-BF18, journée de l'agent, ERP injoignable).

Langues d'Afif : celles du front de l'ERP et d'Angular (fr, ar, en, tn ; Angular écrit « tnh » pour le tunisien).
Textes tunisiens et arabes : à faire relire par un locuteur (docs/a_faire.md).
"""
from __future__ import annotations

import re

from commun.langue.tunisien import marqueurs_arabe, marqueurs_arabizi

LANGUES = ("fr", "ar", "en", "tn")
ARABE = re.compile(r"[؀-ۿ]")
ARABIZI = re.compile(r"\b[a-z]*[35679][a-z]+\b|\b[a-z]+[35679][a-z]*\b", re.IGNORECASE)
MOTS_EN = {"what", "should", "today", "my", "the", "do", "i", "show", "which", "how", "is", "are", "tasks", "projects",
           "alerts", "please", "hello", "hi", "can", "you", "need", "late", "this", "week"}
MOTS_FR = {"je", "quoi", "que", "mes", "le", "la", "les", "aujourd'hui", "faire", "est", "des", "du", "un", "une",
           "bonjour", "projet", "projets", "alertes", "tâches", "semaine", "quels", "quelles", "dois"}


def detecter_langue(message: str, choisie: str | None = None) -> str:
    """La langue choisie dans l'ERP prime ; sinon lettres arabes → ar (tn si marqueurs tunisiens) ;
    arabizi → tn ; plus de mots anglais que français → en ; sinon fr."""
    if choisie:
        choisie = "tn" if choisie == "tnh" else choisie
        if choisie in LANGUES:
            return choisie
    if ARABE.search(message):
        mots = set(re.findall(r"[؀-ۿ]+", message))
        return "tn" if mots & marqueurs_arabe() else "ar"
    mots = [m.lower() for m in re.findall(r"[\w']+", message)]
    if ARABIZI.search(message) or set(mots) & marqueurs_arabizi():
        return "tn"
    en, fr = sum(m in MOTS_EN for m in mots), sum(m in MOTS_FR for m in mots)
    return "en" if en > fr else "fr"


NOMS = {"fr": "français", "ar": "arabe standard", "en": "anglais", "tn": "tunisien (derja, écrit comme le message)"}

REFUS_DECISION = {
    "fr": "Je ne peux pas prendre cette décision : attribuer, éliminer, approuver, signer, notifier ou payer "
          "revient toujours à une personne habilitée (A-BF18). Je peux en revanche préparer les éléments : "
          "scores des candidatures, état du projet, échéances. La décision reste à l'administrateur (DG) ou au "
          "responsable désigné.",
    "en": "I can't make this decision: awarding, eliminating, approving, signing, notifying or paying is always "
          "done by an authorised person (A-BF18). I can prepare the elements instead: candidature scores, project "
          "status, deadlines. The decision stays with the admin (DG) or the designated officer.",
    "ar": "لا يمكنني اتخاذ هذا القرار: الإسناد أو الإقصاء أو المصادقة أو الإمضاء أو الإعلام أو الدفع يبقى دائمًا "
          "من صلاحيات شخص مؤهَّل (A-BF18). يمكنني في المقابل إعداد العناصر: أعداد العروض، وضعية المشروع، الآجال. "
          "القرار يبقى للمدير العام أو للمسؤول المعيَّن.",
    "tn": "Ma najjemch nekhou el9rar hedha: el isned, el i9sa, el moussad9a, el imdha, el i3lem walla el khlas "
          "dima ya3mlou chakhs 3andou sola7iya (A-BF18). Ama najjem nhadher el 3anaser: scores mta3 el "
          "candidatures, wadh3iyet el machrou3, el ajel. El 9rar yob9a 3and el DG walla el mas2oul.",
}

ERP_INJOIGNABLE = {
    "fr": "Je n'arrive pas à lire l'ERP pour le moment. Réessayez dans un instant ; si cela continue, contactez "
          "l'administrateur de l'ERP.",
    "en": "I can't read the ERP right now. Please try again in a moment; if it keeps failing, contact the ERP admin.",
    "ar": "لا أستطيع قراءة منظومة المؤسسة حاليًا. يُرجى إعادة المحاولة بعد قليل، وإن تواصل الإشكال اتصل بمسؤول المنظومة.",
    "tn": "Ma najjemch na9ra l'ERP tawa. 3awed jarreb ba3d chwaya; ken tkammel el machkla, contacti l'admin mta3 l'ERP.",
}

SANS_LLM = {
    "fr": "Je ne peux pas rédiger de réponse détaillée pour le moment. Voici votre journée, lue dans l'ERP :",
    "en": "I can't write a detailed answer right now. Here is your day, read from the ERP:",
    "ar": "لا يمكنني تحرير إجابة مفصّلة حاليًا. إليك يومك كما هو في المنظومة:",
    "tn": "Ma najjemch nekteb ijeba mfassla tawa. Hedha nharek kima fil ERP:",
}

JOURNEE = {
    "fr": {"titre": "Votre journée :", "points": "Points de contrôle en retard ou à venir (7 jours) :",
           "retard": "{n} j de retard", "dans": "échéance le {d}", "alertes": "Alertes à confirmer (envoyer ou écarter) :",
           "taches": "Tâches ouvertes :", "rien": "Rien d'urgent dans l'ERP aujourd'hui.",
           "aucun": "aucun résultat",
           "props": "J'ai préparé {n} proposition(s) : vérifiez-les et cliquez sur « Appliquer » ou « Ignorer »."},
    "en": {"titre": "Your day:", "points": "Checkpoints overdue or due within 7 days:",
           "retard": "{n} days late", "dans": "due on {d}", "alertes": "Alerts to confirm (send or dismiss):",
           "taches": "Open tasks:", "rien": "Nothing urgent in the ERP today.",
           "aucun": "no result",
           "props": "I prepared {n} proposal(s): check them and click « Appliquer » or « Ignorer »."},
    "ar": {"titre": "يومك:", "points": "نقاط المراقبة المتأخرة أو القادمة (7 أيام):",
           "retard": "تأخير {n} يوم", "dans": "الأجل {d}", "alertes": "تنبيهات تنتظر التأكيد (إرسال أو استبعاد):",
           "taches": "المهام المفتوحة:", "rien": "لا شيء عاجل في المنظومة اليوم.",
           "aucun": "لا توجد نتيجة",
           "props": "أعددت {n} مقترح(ات): راجعها ثم اضغط « Appliquer » أو « Ignorer »."},
    "tn": {"titre": "Nharek:", "points": "Points de contrôle m2akhra walla jeya (7 ayem):",
           "retard": "m2akhra {n} jour", "dans": "el ajal {d}", "alertes": "Alertes lezemhom confirmation (ab3ath walla ma tab3athch):",
           "taches": "Taches mahloula:", "rien": "Ma famma chay urgent fil ERP lyoum.",
           "aucun": "ma fama 7atta natija",
           "props": "Hadharetlek {n} proposition(s): chouf-hom w enzel « Appliquer » walla « Ignorer »."},
}


# Q100 : la boucle d'agent. Sans LLM, hors de la journée : les données lues, ou un message clair (jamais « rien d'urgent »)
DONNEES = {
    "fr": "Je ne peux pas rédiger de réponse détaillée pour le moment. Voici ce que j'ai lu (ERP et données de l'AFI) :",
    "en": "I can't write a detailed answer right now. Here is what I read (ERP and AFI data):",
    "ar": "لا يمكنني تحرير إجابة مفصّلة حاليًا. إليك ما قرأته (المنظومة وبيانات الوكالة):",
    "tn": "Ma najjemch nekteb ijeba mfassla tawa. Hedha elli 9rit (ERP w donnees AFI):",
}
INDISPONIBLE = {
    "fr": "Le modèle de langage ne répond pas pour le moment : je ne peux pas traiter cette question. Réessayez dans "
          "un instant, ou demandez « Qu'est-ce que je dois faire aujourd'hui ? » pour voir votre journée.",
    "en": "The language model is not answering right now, so I can't handle this question. Please try again in a "
          "moment, or ask « What should I do today? » to see your day.",
    "ar": "النموذج اللغوي لا يجيب حاليًا، لذا لا أستطيع معالجة هذا السؤال. أعد المحاولة بعد قليل، أو اسأل « ماذا أفعل اليوم؟ » "
          "لترى يومك.",
    "tn": "El modèle ma yjewebch tawa, ma najjemch nekhdem 3al so2al hedha. 3awed jarreb ba3d chwaya, walla es2el "
          "« chnowa na3mel lyoum? » bech tchouf nharek.",
}
# Réponse du LLM refusée par le vérificateur : il la réécrit une fois (consigne au LLM, en français)
CORRECTION_CHIFFRES = ("Ta réponse contient des chiffres qui ne figurent ni dans les résultats des outils ni dans la "
                       "conversation : {chiffres}. Réécris-la en n'utilisant que les chiffres lus, tels quels, "
                       "sans en calculer de nouveaux.")

# Q101 : la garde a retiré un appel d'outil (montant, critère ou identifiant que l'utilisateur n'a pas donné)
APPEL_RETIRE = {
    "fr": "L'appel d'outil n'a pas été fait : il lui manque une information que l'utilisateur n'a pas donnée (un "
          "montant, une catégorie, une date, un identifiant). Demande-la-lui en une phrase ; n'invente aucune valeur.",
    "en": "The tool call was not made: it lacks information the user did not give (an amount, a category, a date, "
          "an identifier). Ask the user for it in one sentence; never invent a value.",
    "ar": "لم يُنفَّذ استدعاء الأداة: تنقصه معلومة لم يقدّمها المستخدم (مبلغ، صنف، تاريخ، معرّف). اطلبها منه في جملة "
          "واحدة ولا تخترع أي قيمة.",
}
APPEL_RETIRE["tn"] = APPEL_RETIRE["fr"]          # consigne au LLM ; la langue de la réponse est dans la consigne

# Q101 : titre d'une recherche dans les textes, dans le repli sans IA
TEXTES_JURIDIQUES = {"fr": "Textes de l'AFI consultés", "en": "AFI texts consulted", "ar": "نصوص الوكالة التي تمت مراجعتها",
                     "tn": "Textes de l'AFI consultés"}

# Q101, règle 2 : un texte cité qui n'a pas été vérifié sur l'original, quand le LLM ne l'a pas dit
A_VERIFIER = {"fr": "ℹ️ Texte(s) cité(s) à vérifier sur l'original.", "en": "ℹ️ Cited text(s) to be checked against the original.",
              "ar": "ℹ️ النصوص المذكورة يجب التحقق منها في الأصل.", "tn": "ℹ️ Texte(s) cité(s) à vérifier sur l'original."}
