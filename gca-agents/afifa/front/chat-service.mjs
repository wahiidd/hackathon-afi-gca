const REPONSES = {
  fr: {
    intro: "Je peux vous aider à explorer les zones industrielles. Voici un exemple de dialogue connecté à la carte : ",
    zone: "Mghira 1",
    lot: "Lot de démonstration",
    noteZone: "Je vous montre la zone Mghira 1.",
    noteLot: "Je mets en évidence le lot de démonstration.",
    choices: ["Comparer avec une autre zone", "Quels documents préparer ?"],
  },
  en: {
    intro: "I can help you explore industrial zones. Here is a sample dialogue connected to the map: ",
    zone: "Mghira 1",
    lot: "Demo plot",
    noteZone: "Showing the Mghira 1 zone.",
    noteLot: "Highlighting the demo plot.",
    choices: ["Compare another zone", "Which documents should I prepare?"],
  },
  ar: {
    intro: "يمكنني مساعدتك في استكشاف المناطق الصناعية. إليك مثالاً على حوار مرتبط بالخريطة: ",
    zone: "مغيرة 1",
    lot: "مقاسم تجريبي",
    noteZone: "أعرض منطقة مغيرة 1.",
    noteLot: "أحدد المقسم التجريبي.",
    choices: ["قارن مع منطقة أخرى", "ما الوثائق التي أحتاجها؟"],
  },
};

const TYPES_ACTIONS = new Set(["flyToZone", "highlightLot"]);

export function validerReponseChat(reponse) {
  if (!reponse || typeof reponse.message !== "string") {
    throw new TypeError("La réponse /chat doit contenir message.");
  }
  if (!Array.isArray(reponse.mapActions)) {
    throw new TypeError("La réponse /chat doit contenir mapActions.");
  }
  if (!Array.isArray(reponse.choices)) {
    throw new TypeError("La réponse /chat doit contenir choices.");
  }
  for (const action of reponse.mapActions) {
    if (!action || !TYPES_ACTIONS.has(action.type)) {
      throw new TypeError("action carte invalide.");
    }
    if (action.type === "flyToZone" && !String(action.zoneId || "").trim()) {
      throw new TypeError("flyToZone exige zoneId.");
    }
    if (action.type === "highlightLot" && !String(action.lotId || "").trim()) {
      throw new TypeError("highlightLot exige lotId.");
    }
  }
  if (reponse.choices.some((choice) => !choice || typeof choice.label !== "string")) {
    throw new TypeError("Chaque choix doit contenir label.");
  }
  return reponse;
}

export function verifierEndpointLocal(endpoint, origin = globalThis.location?.origin) {
  const url = new URL(endpoint, origin);
  const hote = url.hostname.replace(/^\[|\]$/g, "").toLowerCase();
  if (!["localhost", "127.0.0.1", "::1"].includes(hote)) {
    throw new TypeError("Le service /chat doit rester sur cette machine.");
  }
  if (!["http:", "https:"].includes(url.protocol)) {
    throw new TypeError("Le service /chat doit utiliser HTTP ou HTTPS local.");
  }
  return url.href;
}

export function creerReponseDemo(_message, langue = "fr") {
  const texte = REPONSES[langue] || REPONSES.fr;
  const choices = texte.choices.map((label) => ({ label, message: label }));
  return validerReponseChat({
    message: `${texte.intro}[[ZONE:930207:${texte.zone}]] · [[LOT:demo-12:${texte.lot}]] [[CHOIX:${choices[0].label}]] [[CHOIX:${choices[1].label}]]`,
    mapActions: [
      { type: "flyToZone", zoneId: "930207", label: texte.zone, note: texte.noteZone },
      { type: "highlightLot", lotId: "demo-12", zoneId: "930207", label: texte.lot, note: texte.noteLot },
    ],
    choices,
    language: langue,
  });
}

export function creerServiceChat(endpoint = null) {
  return {
    async envoyer(message, history = [], langue = "fr") {
      if (!endpoint) return creerReponseDemo(message, langue);
      const localEndpoint = verifierEndpointLocal(endpoint);
      const response = await fetch(localEndpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message, history, lang: langue }),
      });
      if (!response.ok) throw new Error(`/chat a répondu HTTP ${response.status}.`);
      return validerReponseChat(await response.json());
    },
  };
}
