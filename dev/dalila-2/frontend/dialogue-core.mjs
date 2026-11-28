const TEXTES = {
  fr: {
    mapTitle: "Carte des zones industrielles",
    guidedTour: "Visite guidée",
    language: "Langue",
    map: "Carte des zones industrielles",
    talk: "Parler à Afifa",
    newMessage: "Nouveau message",
    dialogue: "Dialogue avec Afifa",
    role: "Conseillère de l’AFI",
    close: "Fermer",
    placeholder: "Décrivez votre projet…",
    send: "Envoyer",
    next: "Suivant",
    readAnswer: "Lire la réponse",
    microphone: "Démarrer la conversation vocale",
    stopRecording: "Terminer et envoyer",
    stopVoice: "Arrêter la conversation vocale",
    localVoice: "Voix locale; l’audio reste sur cette machine.",
    consentTitle: "Autoriser le micro ?",
    consentText: "Après votre accord, l’audio est envoyé uniquement à l’application locale pour transcription, puis supprimé. Aucun service externe n’est utilisé.",
    cancel: "Annuler",
    allow: "Autoriser",
    listening: "Je vous écoute… une pause enverra votre message.",
    vadUnavailable: "Détection de fin de parole indisponible; appuyez sur le micro pour envoyer.",
    voiceNoSpeech: "Je n’ai rien entendu. Je vous écoute de nouveau…",
    recordingOnly: "Enregistrement local actif; la transcription est indisponible. Arrêtez pour terminer.",
    recordedNoRecognition: "Enregistrement terminé. Whisper local est incomplet; le clip a été supprimé sans envoi.",
    processingVoice: "Je traite votre message vocal localement…",
    maxVoiceDuration: "Enregistrement limité à 30 secondes; envoi en cours.",
    voiceModelsMissing: "Les modèles vocaux locaux requis ne sont pas tous prêts. Vérifiez le script indiqué dans le README.",
    arabicVoiceNote: "La voix arabe est jordanienne, pas tunisienne.",
    recognitionUnavailable: "L’enregistrement audio n’est pas pris en charge dans ce navigateur.",
    recognitionError: "Le traitement vocal a échoué. Vous pouvez saisir votre question.",
    speechUnavailable: "La synthèse vocale locale a échoué. Vous pouvez lire la réponse.",
    voicePlaybackBlocked: "La lecture automatique est bloquée. Appuyez sur « Lire la réponse ».",
    chatError: "Je n’ai pas pu joindre le service de dialogue. Réessayez.",
    translatingHistory: "Je mets à jour les réponses dans la langue choisie…",
    zonesError: "Les zones n’ont pas pu être chargées. Vérifiez la base AFI locale.",
    lotUnavailable: "Ce lot n’est pas disponible ou ne possède pas de contour public.",
    welcome: "Bonjour ! Je suis Afifa, votre conseillère de l’AFI. Décrivez votre projet ou choisissez une suggestion.",
    suggestionLot: "J’ai besoin d’un lot industriel",
    suggestionAid: "Quelles zones ont le plus d’aides ?",
    typeInstead: "Je vais écrire moi-même",
    tourIntro: "Bonjour, je suis **Afifa**, votre conseillère à l’AFI. Je vous présente la carte.",
    tourZonesCount: "**{zones} zones** ont des lots libres, soit **{lots} lots** au total.",
    tourAidZones: "Les cercles orange et verts indiquent les zones de développement régional.",
    tourMostLots: "**{zone}** est la zone qui a le plus de lots libres : **{lots}**.",
    tourSubsidizedPrice: "À **{zone}**, le prix subventionné affiché est de **{price} DT/m²**.",
    tourPrompt: "À vous ! Décrivez votre projet et je vous montrerai les zones correspondantes.",
    zoneSummary: "**{zone}** ({governorate}) — {available} lot(s) disponible(s) sur {total}.\n{source}",
    lotSummary: "Lot n° {number} — {area} m².\n{source}",
    showOnMap: "Me montrer sur la carte",
    source: "Sources : ",
    availableLots: "lot(s) disponible(s) sur",
    lots: "lots",
    aid: "aide",
    dialogueReview: "Revue du dialogue",
    speakerAfifa: "Afifa",
    reviewOptions: "Options",
    playLine: "Écouter cette réplique",
    landingIntro: "Bonjour et bienvenue ! Je suis **Afifa, votre assistante IA de l'AFI**. Je suis là pour vous accompagner dans votre projet d'investissement industriel en Tunisie, de la recherche du terrain idéal jusqu'à la préparation de votre demande d'affectation.",
    landingContinue: "Continuer",
  },
  en: {
    mapTitle: "Industrial zones map",
    guidedTour: "Guided tour",
    language: "Language",
    map: "Industrial zones map",
    talk: "Talk to Afifa",
    newMessage: "New message",
    dialogue: "Chat with Afifa",
    role: "AFI investor advisor",
    close: "Close",
    placeholder: "Describe your project…",
    send: "Send",
    next: "Next",
    readAnswer: "Read the answer",
    microphone: "Start voice conversation",
    stopRecording: "Finish and send",
    stopVoice: "Stop voice conversation",
    localVoice: "Local voice; audio stays on this device.",
    consentTitle: "Allow microphone access?",
    consentText: "With your consent, audio is sent only to this local app for transcription and then deleted. No external service is used.",
    cancel: "Cancel",
    allow: "Allow",
    listening: "Listening… a pause will send your message.",
    vadUnavailable: "Speech-end detection is unavailable; press the microphone to send.",
    voiceNoSpeech: "I didn’t hear anything. Listening again…",
    recordingOnly: "Local recording is active; transcription is unavailable. Stop to finish.",
    recordedNoRecognition: "Recording finished. Local Whisper is incomplete; the clip was discarded without being sent.",
    processingVoice: "Processing your voice message locally…",
    maxVoiceDuration: "Recording is limited to 30 seconds; sending it now.",
    voiceModelsMissing: "The required local voice models are not all ready. Check the script in the README.",
    arabicVoiceNote: "The Arabic voice is Jordanian, not Tunisian.",
    recognitionUnavailable: "Audio recording is not supported in this browser.",
    recognitionError: "Voice processing failed. You can type your question.",
    speechUnavailable: "Local speech synthesis failed. You can read the answer.",
    voicePlaybackBlocked: "Automatic playback was blocked. Press “Read the answer”.",
    chatError: "Could not reach the dialogue service. Please try again.",
    translatingHistory: "Updating replies in the selected language…",
    zonesError: "Zones could not be loaded. Check the local AFI database.",
    lotUnavailable: "This lot is unavailable or has no public outline.",
    welcome: "Hello! I’m Afifa, your AFI advisor. Describe your project or choose a suggestion.",
    suggestionLot: "I need an industrial lot",
    suggestionAid: "Which zones offer the most incentives?",
    typeInstead: "I’ll type instead",
    tourIntro: "Hello, I’m **Afifa**, your AFI advisor. Let me introduce the map.",
    tourZonesCount: "**{zones} zones** have available lots, **{lots} lots** in total.",
    tourAidZones: "Orange and green circles mark regional development zones.",
    tourMostLots: "**{zone}** has the most available lots: **{lots}**.",
    tourSubsidizedPrice: "At **{zone}**, the displayed subsidized price is **{price} TND/m²**.",
    tourPrompt: "Your turn! Describe your project and I’ll show you matching zones.",
    zoneSummary: "**{zone}** ({governorate}) — {available} available lot(s) out of {total}.\n{source}",
    lotSummary: "Lot no. {number} — {area} m².\n{source}",
    showOnMap: "Show me on the map",
    source: "Sources: ",
    availableLots: "available lot(s) out of",
    lots: "lots",
    aid: "subsidy",
    dialogueReview: "Dialogue Review",
    speakerAfifa: "Afifa",
    reviewOptions: "Options",
    playLine: "Play this line",
    landingIntro: "Hello and welcome! I am **Afifa, your AFI AI assistant**. I am here to guide you through your industrial investment project in Tunisia, from exploring the map and finding the ideal lot to preparing your allocation request.",
    landingContinue: "Continue",
  },
  ar: {
    mapTitle: "خريطة المناطق الصناعية",
    guidedTour: "جولة إرشادية",
    language: "اللغة",
    map: "خريطة المناطق الصناعية",
    talk: "تحدث مع عفيفة",
    newMessage: "رسالة جديدة",
    dialogue: "الحوار مع عفيفة",
    role: "مستشارة الوكالة",
    close: "إغلاق",
    placeholder: "صف مشروعك…",
    send: "إرسال",
    next: "التالي",
    readAnswer: "قراءة الإجابة",
    microphone: "بدء المحادثة الصوتية",
    stopRecording: "إنهاء الإملاء وإرسال",
    stopVoice: "إيقاف المحادثة الصوتية",
    localVoice: "صوت محلي؛ يبقى الصوت على هذا الجهاز.",
    consentTitle: "السماح باستخدام الميكروفون؟",
    consentText: "بعد موافقتك، يُرسل الصوت إلى التطبيق المحلي فقط للتفريغ ثم يُحذف. لا تُستخدم أي خدمة خارجية.",
    cancel: "إلغاء",
    allow: "السماح",
    listening: "أنا أستمع… أرسل رسالتك عند التوقف عن الكلام.",
    vadUnavailable: "كشف نهاية الكلام غير متاح؛ اضغط على الميكروفون للإرسال.",
    voiceNoSpeech: "لم أسمع شيئاً. سأستمع مجدداً…",
    recordingOnly: "التسجيل المحلي نشط؛ التفريغ غير متاح. أوقف التسجيل للإنهاء.",
    recordedNoRecognition: "انتهى التسجيل. Whisper المحلي غير مكتمل؛ تم حذف المقطع دون إرساله.",
    processingVoice: "أعالج رسالتك الصوتية محلياً…",
    maxVoiceDuration: "مدة التسجيل 30 ثانية كحد أقصى؛ جارٍ الإرسال.",
    voiceModelsMissing: "نماذج الصوت المحلية المطلوبة ليست كلها جاهزة. تحقق من النص الموجود في README.",
    arabicVoiceNote: "الصوت العربي بلهجة أردنية وليس تونسية.",
    recognitionUnavailable: "تسجيل الصوت غير مدعوم في هذا المتصفح.",
    recognitionError: "تعذرت معالجة الصوت. يمكنك كتابة سؤالك.",
    speechUnavailable: "تعذر تحويل النص إلى كلام محلياً. يمكنك قراءة الإجابة.",
    voicePlaybackBlocked: "تم حظر التشغيل التلقائي. اضغط على «قراءة الإجابة».",
    chatError: "تعذر الاتصال بخدمة الحوار. حاول مرة أخرى.",
    translatingHistory: "جارٍ تحديث الإجابات باللغة المختارة…",
    zonesError: "تعذر تحميل المناطق. تحقق من قاعدة بيانات AFI المحلية.",
    lotUnavailable: "هذا المقسم غير متاح أو لا يملك مخططاً عاماً.",
    welcome: "مرحباً! أنا عفيفة، مستشارة الوكالة. صف مشروعك أو اختر اقتراحاً.",
    suggestionLot: "أحتاج إلى مقسم صناعي",
    suggestionAid: "ما المناطق التي تقدم أكبر دعم؟",
    typeInstead: "سأكتب سؤالي",
    tourIntro: "مرحباً، أنا **عفيفة** مستشارة الوكالة. سأعرّفك بالخريطة.",
    tourZonesCount: "تضم **{zones} مناطق** مقاسم متاحة، بإجمالي **{lots} مقسم**.",
    tourAidZones: "تشير الدوائر البرتقالية والخضراء إلى مناطق التنمية الجهوية.",
    tourMostLots: "**{zone}** هي المنطقة التي تضم أكبر عدد من المقاسم المتاحة: **{lots}**.",
    tourSubsidizedPrice: "في **{zone}**، السعر المدعوم المعروض هو **{price} دينار/م²**.",
    tourPrompt: "حان دورك! صف مشروعك وسأعرض لك المناطق المناسبة.",
    zoneSummary: "**{zone}** ({governorate}) — {available} مقسم متاح من أصل {total}.\n{source}",
    lotSummary: "المقسم رقم {number} — {area} م².\n{source}",
    showOnMap: "أرني على الخريطة",
    source: "المصادر: ",
    availableLots: "مقسم متاح من أصل",
    lots: "مقاسم",
    aid: "دعم",
    dialogueReview: "سجل الحوار",
    speakerAfifa: "عفيفة",
    reviewOptions: "خيارات",
    playLine: "الاستماع إلى هذا الرد",
    landingIntro: "مرحباً بك! أنا **عفيفة، مستشارتك الذكية في الوكالة**. أنا هنا لمرافقتك في مشروع استثمارك الصناعي في تونس، من استكشاف الخريطة والبحث عن المقسم المثالي حتى إعداد طلب التخصيص.",
    landingContinue: "متابعة",
  },
};

export function traduireUI(cle, langue = "fr") {
  return TEXTES[langue]?.[cle] || TEXTES.fr[cle] || cle;
}

export function formaterUI(cle, langue = "fr", valeurs = {}) {
  return Object.entries(valeurs).reduce(
    (texte, [nom, valeur]) => texte.replaceAll(`{${nom}}`, String(valeur)),
    traduireUI(cle, langue),
  );
}

export function audioEstSilencieux(echantillons, seuil = 0.015) {
  if (!echantillons.length) return true;
  const energie = echantillons.reduce((somme, valeur) => somme + valeur ** 2, 0) / echantillons.length;
  return Math.sqrt(energie) <= seuil;
}

export function directionPourLangue(langue) {
  return langue === "ar" ? "rtl" : "ltr";
}

export function analyserBalises(texte) {
  const source = String(texte);
  const resultat = [];
  const expression = /\[\[(ZONE|LOT|CHOIX):([^\]]+)\]\]/g;
  let position = 0;
  let correspondance;

  while ((correspondance = expression.exec(source))) {
    if (correspondance.index > position) {
      resultat.push({ type: "texte", texte: source.slice(position, correspondance.index) });
    }

    const [balise, type, contenu] = correspondance;
    if (type === "CHOIX") {
      const label = contenu.trim();
      if (label) resultat.push({ type: "choix", label });
      else resultat.push({ type: "texte", texte: balise });
    } else {
      const separateur = contenu.indexOf(":");
      if (separateur < 1) {
        resultat.push({ type: "texte", texte: balise });
      } else {
        resultat.push({
          type: type.toLowerCase(),
          id: contenu.slice(0, separateur).trim(),
          label: contenu.slice(separateur + 1).trim(),
        });
      }
    }
    position = expression.lastIndex;
  }

  if (position < source.length) {
    resultat.push({ type: "texte", texte: source.slice(position) });
  }
  return resultat;
}

export function construireJournalDialogue({ accueil = "", tours = [], langue = "fr" } = {}) {
  const entrees = [];
  const speakerAfifa = traduireUI("speakerAfifa", langue);
  const labelOptions = traduireUI("reviewOptions", langue);

  if (typeof accueil === "string" && accueil.trim()) {
    entrees.push({
      role: "agent",
      speaker: speakerAfifa,
      text: accueil.trim(),
      sources: [],
    });
  }

  for (const tour of Array.isArray(tours) ? tours : []) {
    if (typeof tour?.question === "string" && tour.question.trim()) {
      entrees.push({
        role: "options",
        speaker: labelOptions,
        text: tour.question.trim(),
        sources: [],
      });
    }
    const reponseTexte = tour?.reponse?.message;
    if (typeof reponseTexte === "string" && reponseTexte.trim()) {
      entrees.push({
        role: "agent",
        speaker: speakerAfifa,
        text: reponseTexte.trim(),
        sources: Array.isArray(tour.reponse.sources) ? tour.reponse.sources : [],
      });
    }
  }

  return entrees;
}
