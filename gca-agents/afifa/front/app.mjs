import { creerServiceChat } from "./chat-service.mjs";
import { creerAdaptateurCarte } from "./map-actions-service.mjs";

const TEXTES = {
  fr: {
    mapTitle: "Carte des zones industrielles", demoMapLabel: "Carte de démonstration", languageLabel: "Langue", mapLabel: "Carte",
    dialogueLabel: "Dialogue avec Afifa", newMessage: "Nouveau message",
    mghiraPin: "Mghira 1", kefPin: "Extension du Kef", kairouanPin: "Kairouan 2",
    mediterranean: "Méditerranée", responding: "Afifa répond…",
    demoMap: "Aperçu de démonstration · les actions carte sont prêtes à être reliées à la carte AFI",
    askAfifa: "Parler à Afifa", agentRole: "Conseillère de l’AFI", close: "Fermer",
    messagePlaceholder: "Décrivez votre projet…", send: "Envoyer", next: "Suivant",
    localVoice: "Micro local après votre accord.", microphone: "Activer le micro",
    readAnswer: "Lire la réponse", consentTitle: "Autoriser le micro ?",
    consentText: "Votre navigateur peut écouter votre question. L’audio n’est pas enregistré par cette démonstration.",
    cancel: "Annuler", allow: "Autoriser",     listening: "Je vous écoute…", voiceUnavailable: "La reconnaissance vocale locale n’est pas disponible dans ce navigateur.",
    voiceError: "La reconnaissance vocale a échoué. Vous pouvez saisir votre question.",
    speechUnavailable: "Aucune voix locale n’est disponible dans ce navigateur.",
    serviceError: "Je n’ai pas pu joindre le service de dialogue. Réessayez ou saisissez votre question.",
    mapError: "Je n’ai pas pu effectuer cette action sur la carte : ",
    welcome: "Bonjour ! Je suis Afifa. Décrivez votre projet ou choisissez une suggestion pour commencer.",
    greetingChoice: "Trouver une zone industrielle",
  },
  en: {
    mapTitle: "Industrial zones map", demoMapLabel: "Demo map", languageLabel: "Language", mapLabel: "Map",
    dialogueLabel: "Chat with Afifa", newMessage: "New message",
    mghiraPin: "Mghira 1", kefPin: "El Kef extension", kairouanPin: "Kairouan 2",
    mediterranean: "Mediterranean", responding: "Afifa is replying…",
    demoMap: "Demo preview · map actions are ready to connect to the AFI map",
    askAfifa: "Talk to Afifa", agentRole: "AFI investor advisor", close: "Close",
    messagePlaceholder: "Describe your project…", send: "Send", next: "Next",
    localVoice: "Local microphone, with your consent.", microphone: "Enable microphone",
    readAnswer: "Read the answer", consentTitle: "Allow microphone access?",
    consentText: "Your browser can listen to your question. This demo does not record audio.",
    cancel: "Cancel", allow: "Allow",     listening: "Listening…", voiceUnavailable: "Local speech recognition is not available in this browser.",
    voiceError: "Speech recognition failed. You can type your question.",
    speechUnavailable: "No local speech voice is available in this browser.",
    serviceError: "Could not reach the dialogue service. Please try again or type your question.",
    mapError: "Could not perform this map action: ",
    welcome: "Hello! I’m Afifa. Describe your project or choose a suggestion to get started.",
    greetingChoice: "Find an industrial zone",
  },
  ar: {
    mapTitle: "خريطة المناطق الصناعية", demoMapLabel: "خريطة تجريبية", languageLabel: "اللغة", mapLabel: "الخريطة",
    dialogueLabel: "الحوار مع عفيفة", newMessage: "رسالة جديدة",
    mghiraPin: "مغيرة 1", kefPin: "امتداد الكاف", kairouanPin: "القيروان 2",
    mediterranean: "البحر الأبيض المتوسط", responding: "عفيفة ترد…",
    demoMap: "معاينة تجريبية · يمكن ربط إجراءات الخريطة بخريطة الوكالة",
    askAfifa: "تحدث مع عفيفة", agentRole: "مستشارة الوكالة", close: "إغلاق",
    messagePlaceholder: "صف مشروعك…", send: "إرسال", next: "التالي",
    localVoice: "يُستخدم الميكروفون محلياً بعد موافقتك.", microphone: "تشغيل الميكروفون",
    readAnswer: "قراءة الإجابة", consentTitle: "السماح باستخدام الميكروفون؟",
    consentText: "يمكن للمتصفح الاستماع إلى سؤالك. لا يسجل هذا العرض الصوت.",
    cancel: "إلغاء", allow: "السماح",     listening: "أنا أستمع…", voiceUnavailable: "التعرف المحلي على الكلام غير متاح في هذا المتصفح.",
    voiceError: "تعذر التعرف على الكلام. يمكنك كتابة سؤالك.",
    speechUnavailable: "لا يتوفر صوت محلي في هذا المتصفح.",
    serviceError: "تعذر الاتصال بخدمة الحوار. حاول مرة أخرى أو اكتب سؤالك.",
    mapError: "تعذر تنفيذ إجراء الخريطة: ",
    welcome: "مرحباً! أنا عفيفة. صف مشروعك أو اختر اقتراحاً للبدء.",
    greetingChoice: "ابحث عن منطقة صناعية",
  },
};

const element = (id) => document.getElementById(id);
const fab = element("afifa-fab");
const panel = element("chat-panel");
const conversation = element("conversation");
const choiceList = element("choice-list");
const nextButton = element("next-button");
const input = element("chat-input");
const status = element("chat-status");
const consent = element("voice-consent");
const speechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
const chatService = creerServiceChat(window.AFIFA_CHAT_ENDPOINT || null);
const mapActions = creerAdaptateurCarte();
const history = [];
let langue = "fr";
let currentResponse = null;
let typingTimer = null;
let typingComplete = true;
let voiceConsentGranted = false;
let activeRecognition = null;
let latestAssistantText = "";

function traduire(key) {
  return TEXTES[langue][key] || TEXTES.fr[key] || key;
}

function actualiserLangue() {
  const rtl = langue === "ar";
  document.documentElement.lang = langue;
  document.documentElement.dir = rtl ? "rtl" : "ltr";
  document.title = `Afifa · ${traduire("mapTitle")}`;
  document.querySelectorAll("[data-i18n]").forEach((node) => {
    const key = node.dataset.i18n;
    if (TEXTES[langue][key]) node.textContent = traduire(key);
  });
  document.querySelectorAll("[data-i18n-placeholder]").forEach((node) => {
    node.placeholder = traduire(node.dataset.i18nPlaceholder);
  });
  document.querySelectorAll("[data-i18n-title]").forEach((node) => {
    node.title = traduire(node.dataset.i18nTitle);
    node.setAttribute("aria-label", traduire(node.dataset.i18nTitle));
  });
  document.querySelectorAll("[data-i18n-aria]").forEach((node) => {
    node.setAttribute("aria-label", traduire(node.dataset.i18nAria));
  });
  document.querySelectorAll("[data-lang]").forEach((button) => {
    button.setAttribute("aria-pressed", String(button.dataset.lang === langue));
  });
}

function afficherStatus(message) {
  status.textContent = message;
  status.hidden = !message;
}

function ouvrirDialogue() {
  panel.hidden = false;
  fab.hidden = true;
  fab.setAttribute("aria-expanded", "true");
  element("notification-dot").hidden = true;
  if (!conversation.childElementCount) {
    ajouterMessageAgent(TEXTES[langue].welcome, false);
    ajouterChoix([{ label: traduire("greetingChoice"), message: traduire("greetingChoice") }]);
  }
  input.focus();
}

function fermerDialogue() {
  panel.hidden = true;
  fab.hidden = false;
  fab.setAttribute("aria-expanded", "false");
}

function creerBulle(role) {
  const bubble = document.createElement("article");
  bubble.className = `message ${role}`;
  const line = document.createElement("div");
  line.className = "message-line";
  bubble.append(line);
  conversation.append(bubble);
  conversation.scrollTop = conversation.scrollHeight;
  return { bubble, line };
}

function ajouterMessageVisiteur(text) {
  const { line } = creerBulle("visitor");
  line.textContent = text;
}

function ajouterTexteAnalyse(parent, text, response) {
  const regex = /\[\[(ZONE|LOT|CHOIX):([^\]]+)\]\]/g;
  let cursor = 0;
  let match;
  const choixInline = [];
  while ((match = regex.exec(text))) {
    parent.append(document.createTextNode(text.slice(cursor, match.index)));
    const [tag, type, content] = match;
    if (type === "CHOIX") {
      const label = content.trim();
      const choix = response.choices.find((item) => item.label === label) || { label, message: label };
      choixInline.push(choix);
    } else {
      const colon = content.indexOf(":");
      if (colon < 1) {
        parent.append(document.createTextNode(tag));
      } else {
        const id = content.slice(0, colon);
        const label = content.slice(colon + 1);
        const button = document.createElement("button");
        button.type = "button";
        button.className = "message-link";
        button.textContent = label;
        button.addEventListener("click", () => {
          const action = type === "ZONE"
            ? { type: "flyToZone", zoneId: id, label }
            : { type: "highlightLot", lotId: id, label, zoneId: response.mapActions.find((item) => item.type === "flyToZone")?.zoneId };
          lancerActionsCarte([action], [label]);
        });
        parent.append(button);
      }
    }
    cursor = regex.lastIndex;
  }
  parent.append(document.createTextNode(text.slice(cursor)));
  return choixInline;
}

function terminerFrappe() {
  if (!typingComplete) {
    window.clearInterval(typingTimer);
    typingTimer = null;
    typingComplete = true;
    const line = conversation.lastElementChild?.querySelector(".message-line");
    if (line && currentResponse) {
      line.replaceChildren();
      ajouterTexteAnalyse(line, currentResponse.message, currentResponse);
    }
    element("typing-line").hidden = true;
    nextButton.disabled = false;
  }
}

function ajouterMessageAgent(text, animate = true, response = null) {
  const { line } = creerBulle("agent");
  latestAssistantText = text.replace(/\[\[(?:ZONE|LOT|CHOIX):[^\]]+\]\]/g, "");
  if (!animate || window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    ajouterTexteAnalyse(line, text, response || { choices: [], mapActions: [] });
    typingComplete = true;
    nextButton.disabled = false;
    return;
  }

  typingComplete = false;
  nextButton.disabled = true;
  element("typing-line").textContent = "…";
  element("typing-line").hidden = false;
  const chars = Array.from(text);
  let index = 0;
  const cursor = document.createElement("span");
  cursor.className = "typed-cursor";
  line.append(cursor);
  typingTimer = window.setInterval(() => {
    if (index >= chars.length) {
      terminerFrappe();
      return;
    }
    cursor.before(document.createTextNode(chars[index]));
    index += 1;
    conversation.scrollTop = conversation.scrollHeight;
  }, 24);
  currentResponse = response;
}

function ajouterChoix(choices) {
  choiceList.replaceChildren();
  for (const choice of choices) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "choice-button";
    button.textContent = choice.label;
    button.addEventListener("click", () => envoyer(choice.message || choice.label));
    choiceList.append(button);
  }
}

function attendre(ms) {
  return new Promise((resolve) => window.setTimeout(resolve, ms));
}

async function lancerActionsCarte(actions, notes = []) {
  if (!actions.length) return;
  terminerFrappe();
  panel.classList.add("is-guide");
  document.body.classList.add("is-guide");
  afficherStatus("");
  try {
    await mapActions.executerSequence(actions, notes);
    await attendre(700);
  } catch (error) {
    afficherStatus(`${traduire("mapError")}${error.message}`);
  } finally {
    mapActions.masquerNote();
    document.body.classList.remove("is-guide");
    panel.classList.remove("is-guide");
    ouvrirDialogue();
  }
}

async function envoyer(message) {
  const texte = String(message).trim();
  if (!texte) return;
  if (texte.length > 500) {
    afficherStatus(traduire("serviceError"));
    return;
  }
  ouvrirDialogue();
  afficherStatus("");
  choiceList.replaceChildren();
  nextButton.disabled = true;
  ajouterMessageVisiteur(texte);
  history.push({ role: "user", content: texte });
  const pending = document.createElement("div");
  pending.className = "typing-line";
  pending.textContent = "…";
  pending.setAttribute("aria-label", traduire("responding"));
  conversation.append(pending);
  conversation.scrollTop = conversation.scrollHeight;
  try {
    const response = await chatService.envoyer(texte, history.slice(-20), langue);
    pending.remove();
    currentResponse = response;
    history.push({ role: "assistant", content: response.message });
    const inlineChoices = response.message.match(/\[\[CHOIX:[^\]]+\]\]/g) || [];
    const choices = response.choices.length ? response.choices : inlineChoices.map((tag) => ({ label: tag.slice(8, -2) }));
    ajouterMessageAgent(response.message, true, response);
    ajouterChoix(choices);
  } catch (error) {
    pending.remove();
    afficherStatus(`${traduire("serviceError")} (${error.message})`);
    nextButton.disabled = false;
  }
}

function commencerReconnaissance() {
  if (!speechRecognition) {
    afficherStatus(traduire("voiceUnavailable"));
    return;
  }
  if (activeRecognition) {
    activeRecognition.stop();
    return;
  }
  const recognition = new speechRecognition();
  if (!("processLocally" in recognition)) {
    afficherStatus(traduire("voiceUnavailable"));
    return;
  }
  recognition.processLocally = true;
  recognition.lang = langue === "ar" ? "ar-SA" : langue === "en" ? "en-US" : "fr-FR";
  recognition.interimResults = true;
  recognition.continuous = false;
  activeRecognition = recognition;
  element("microphone").setAttribute("aria-pressed", "true");
  afficherStatus(traduire("listening"));
  recognition.onresult = (event) => {
    const result = Array.from(event.results).map((item) => item[0].transcript).join("");
    input.value = result;
  };
  recognition.onerror = () => afficherStatus(traduire("voiceError"));
  recognition.onend = () => {
    activeRecognition = null;
    element("microphone").setAttribute("aria-pressed", "false");
    if (status.textContent === traduire("listening")) afficherStatus("");
  };
  try {
    recognition.start();
  } catch (error) {
    activeRecognition = null;
    element("microphone").setAttribute("aria-pressed", "false");
    afficherStatus(`${traduire("voiceError")} (${error.message})`);
  }
}

function lireDerniereReponse() {
  if (!window.speechSynthesis || typeof SpeechSynthesisUtterance === "undefined") {
    afficherStatus(traduire("speechUnavailable"));
    return;
  }
  if (window.speechSynthesis.speaking || window.speechSynthesis.pending) {
    window.speechSynthesis.cancel();
    element("speak").setAttribute("aria-pressed", "false");
    return;
  }
  const prefixeLangue = langue === "ar" ? "ar" : langue;
  const voixLocale = window.speechSynthesis.getVoices().find(
    (voice) => voice.localService && voice.lang.toLowerCase().startsWith(prefixeLangue),
  );
  if (!voixLocale) {
    afficherStatus(traduire("speechUnavailable"));
    return;
  }
  window.speechSynthesis.cancel();
  const utterance = new SpeechSynthesisUtterance(latestAssistantText);
  utterance.lang = langue === "ar" ? "ar-SA" : langue === "en" ? "en-US" : "fr-FR";
  utterance.voice = voixLocale;
  utterance.onend = () => element("speak").setAttribute("aria-pressed", "false");
  utterance.onerror = () => {
    element("speak").setAttribute("aria-pressed", "false");
    afficherStatus(traduire("speechUnavailable"));
  };
  element("speak").setAttribute("aria-pressed", "true");
  window.speechSynthesis.speak(utterance);
}

fab.addEventListener("click", ouvrirDialogue);
element("close-chat").addEventListener("click", fermerDialogue);
element("chat-form").addEventListener("submit", (event) => {
  event.preventDefault();
  const message = input.value;
  input.value = "";
  envoyer(message);
});
nextButton.addEventListener("click", async () => {
  terminerFrappe();
  if (!typingComplete || nextButton.disabled) return;
  const actions = currentResponse?.mapActions || [];
  if (actions.length) {
    await lancerActionsCarte(actions, actions.map((action) => action.note || action.label || ""));
  } else {
    input.focus();
  }
});
element("microphone").addEventListener("click", () => {
  if (voiceConsentGranted) return commencerReconnaissance();
  consent.showModal();
});
element("consent-accept").addEventListener("click", () => {
  voiceConsentGranted = true;
  window.setTimeout(commencerReconnaissance, 0);
});
element("speak").addEventListener("click", lireDerniereReponse);
document.querySelectorAll("[data-lang]").forEach((button) => {
  button.addEventListener("click", () => {
    langue = button.dataset.lang;
    actualiserLangue();
  });
});
document.querySelectorAll(".map-pin").forEach((pin) => {
  pin.addEventListener("click", () => lancerActionsCarte([
    { type: "flyToZone", zoneId: pin.dataset.zoneId, label: pin.getAttribute("aria-label") },
  ], [pin.getAttribute("aria-label")]));
});

actualiserLangue();
