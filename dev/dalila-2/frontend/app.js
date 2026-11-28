import {
  audioEstSilencieux,
  analyserBalises,
  construireJournalDialogue,
  directionPourLangue,
  formaterUI,
  traduireUI,
} from "./dialogue-core.mjs";

const VUE_TUNISIE = { centre: [34.4, 9.5], zoom: 7 };
const L = window.L;
const Guide = window.Guide;
const carte = L.map("carte", { zoomControl: true }).setView(VUE_TUNISIE.centre, VUE_TUNISIE.zoom);
L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
  maxZoom: 19,
  attribution: "© OpenStreetMap",
}).addTo(carte);

let ZONES = [];
let langue = "fr";
let reponseActuelle = null;
let frappe = null;
let consentementMicro = false;
let derniereReponse = "";
let messageAccueil = null;
let conversationVocaleActive = false;
let enregistreurVocal = null;
let fluxMicro = null;
let morceauxAudio = [];
let minuteurVocal = null;
let traitementVocal = false;
let lectureVocale = null;
let urlLectureVocale = null;
let terminerLectureVocale = null;
let contexteAudioVocal = null;
let analyseurVocal = null;
let sourceAudioVocale = null;
let minuterieDetectionVocale = null;
let detectionVocaleActive = false;
let paroleDetectee = false;
let reconnaissanceVocaleDisponible = false;

const $ = (id) => document.getElementById(id);
const chat = $("chat");
const fab = $("fab");
const messages = $("messages");
const saisie = $("saisie");
const statut = $("chat-status");
const suggestionsEl = $("suggestions");
const boutonSuivant = $("next-button");
const boutonMicro = $("microphone");
const boutonArretVocal = $("stop-voice");
const revueDialogue = $("dialogue-review");
const listeRevue = $("review-list");
const boutonRevue = $("dialogue-review-btn");
const boutonFermerRevue = $("review-close");
const landingGuide = $("landing-guide");
const landingText = $("landing-text");
const landingContinue = $("landing-continue");
let boutonLectureRevueActif = null;
const historique = [];
const toursConversation = [];
let generationRetraduction = 0;
let traductionHistoriqueEnCours = false;

function t(cle) {
  return traduireUI(cle, langue);
}

function echapper(texte) {
  return String(texte).replace(/[&<>"]/g, (caractere) => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
  })[caractere]);
}

function formaterTexte(texte) {
  return echapper(texte)
    .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
    .replace(/\n/g, "<br>");
}

function afficherStatut(message) {
  statut.textContent = message;
  statut.hidden = !message;
}

function afficherLangue(nouvelleLangue) {
  const langueChangee = nouvelleLangue !== langue;
  const visiteActive = langueChangee && Guide.actif();
  langue = nouvelleLangue;
  document.documentElement.lang = langue;
  document.documentElement.dir = directionPourLangue(langue);
  document.title = `Afifa · ${t("mapTitle")}`;

  document.querySelectorAll("[data-i18n]").forEach((noeud) => {
    noeud.textContent = t(noeud.dataset.i18n);
  });
  document.querySelectorAll("[data-i18n-placeholder]").forEach((noeud) => {
    noeud.placeholder = t(noeud.dataset.i18nPlaceholder);
  });
  document.querySelectorAll("[data-i18n-aria]").forEach((noeud) => {
    noeud.setAttribute("aria-label", t(noeud.dataset.i18nAria));
  });
  document.querySelectorAll("[data-i18n-title]").forEach((noeud) => {
    noeud.title = t(noeud.dataset.i18nTitle);
  });
  const noteVoix = document.querySelector(".privacy-note");
  if (noteVoix) {
    noteVoix.textContent = `${t("localVoice")}${langue === "ar" ? ` ${t("arabicVoiceNote")}` : ""}`;
  }
  document.querySelectorAll("[data-lang]").forEach((bouton) => {
    bouton.setAttribute("aria-pressed", String(bouton.dataset.lang === langue));
  });
  Guide.setLangue(langue);
  if (visiteActive) {
    Guide.fermer(true);
    ouvrirChat();
  }
  if (conversationVocaleActive) arreterConversationVocale();
  if (messageAccueil) {
    const bienvenue = t("welcome");
    afficherSegments(messageAccueil.querySelector(".msg-texte"), analyserBalises(bienvenue));
    if (historique.length === 0) derniereReponse = bienvenue;
  }
  if (historique.length === 0) {
    afficherSuggestions([t("suggestionLot"), t("suggestionAid")]);
  } else if (langueChangee) {
    void retraduireConversation().then(() => {
      if (!revueDialogue.hidden) renderRevueDialogue();
    });
  }
  if (!revueDialogue.hidden && historique.length === 0) renderRevueDialogue();
  if (landingGuide && !landingGuide.hidden) {
    landingText.innerHTML = formaterTexte(t("landingIntro"));
  }
}

function nomZone(zone) {
  return langue === "ar" && zone.nom_ar ? zone.nom_ar : zone.nom_fr;
}

function nomGouvernorat(zone) {
  return langue === "ar" && zone.gouvernorat_ar ? zone.gouvernorat_ar : zone.gouvernorat;
}

function formaterNombre(valeur) {
  return new Intl.NumberFormat(langue, { maximumFractionDigits: 0 }).format(valeur);
}

function ajouterMarqueurs(zones) {
  for (const zone of zones) {
    const disponibles = Number(zone.lots_dispo) || 0;
    const taille = 16 + Math.min(22, Math.sqrt(disponibles) * 2.4);
    const nom = nomZone(zone);
    const contenu = `<div class="zone-pt" style="width:${taille}px;height:${taille}px;background:${couleurZone(zone)};opacity:${disponibles ? 1 : 0.45}">${disponibles || ""}</div>`;
    const prix = zone.prix
      ? `<br>${formaterNombre(zone.prix_subventionne)} DT/m²${zone.taux_subvention ? ` (${t("aid")} ${formaterNombre(zone.taux_subvention)} %)` : ""}`
      : "";
    L.marker([zone.lat, zone.lng], {
      icon: L.divIcon({ className: "", iconSize: [taille, taille], html: contenu }),
    })
      .bindPopup(
        `<b>${echapper(nom)}</b><br>${echapper(nomGouvernorat(zone))}<br>`
        + `${formaterNombre(disponibles)} ${t("availableLots")} ${formaterNombre(zone.lots_total)} ${t("lots")}`
        + prix
        + `<br><small>${echapper(zone.source || "")}</small>`,
      )
      .addTo(carte);
  }
}

function couleurZone(zone) {
  return zone.taux_subvention === 85 ? "#f59e0b" : zone.taux_subvention === 65 ? "#16a34a" : "#075985";
}

async function chargerZones() {
  try {
    const response = await fetch("api/zones");
    if (!response.ok) throw new Error(`/api/zones a répondu HTTP ${response.status}.`);
    const zones = await response.json();
    if (!Array.isArray(zones)) throw new TypeError("/api/zones doit renvoyer une liste.");
    ZONES = zones;
    ajouterMarqueurs(ZONES);
  } catch (error) {
    ZONES = [];
    afficherStatut(`${t("zonesError")} (${error.message})`);
  }
}

function ouvrirChat() {
  fermerAccueil();
  chat.hidden = false;
  document.body.classList.add("chat-ouvert");
  fab.setAttribute("aria-expanded", "true");
  $("notification-dot").hidden = true;
  window.setTimeout(() => saisie.focus(), 150);
}

function fermerChat() {
  chat.hidden = true;
  document.body.classList.remove("chat-ouvert");
  fab.setAttribute("aria-expanded", "false");
}

function ajouterMessageVisiteur(texte) {
  const message = document.createElement("article");
  message.className = "msg moi";
  message.textContent = texte;
  messages.append(message);
  messages.scrollTop = messages.scrollHeight;
  return message;
}

function afficherSegments(conteneur, segments) {
  conteneur.replaceChildren();
  for (const segment of segments) {
    if (segment.type === "texte") {
      const span = document.createElement("span");
      span.innerHTML = formaterTexte(segment.texte);
      conteneur.append(span);
    } else if (segment.type === "zone" || segment.type === "lot") {
      const bouton = document.createElement("button");
      bouton.type = "button";
      bouton.className = "zone-lien";
      bouton.textContent = segment.label;
      bouton.addEventListener("click", () => {
        if (segment.type === "zone") montrerZone(segment.id);
        else void montrerLot(segment.id);
      });
      conteneur.append(bouton);
    }
  }
}

function finirFrappe() {
  if (!frappe) return;
  window.clearInterval(frappe.minuteur);
  afficherSegments(frappe.conteneur, frappe.segments);
  frappe = null;
  boutonSuivant.disabled = !reponseActuelle;
}

function texteLisible(segments) {
  return segments
    .filter((segment) => segment.type !== "choix")
    .map((segment) => segment.type === "texte" ? segment.texte : segment.label)
    .join("");
}

function ajouterMessageAgent(texte, reponse = null, animer = true) {
  if (frappe) finirFrappe();
  const message = document.createElement("article");
  message.className = "msg bot";
  const contenu = document.createElement("div");
  contenu.className = "msg-texte";
  message.append(contenu);
  messages.append(message);
  messages.scrollTop = messages.scrollHeight;

  const segments = analyserBalises(texte);
  derniereReponse = texteLisible(segments).replace(/\*\*/g, "");
  reponseActuelle = reponse;
  const reduireAnimation = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (!animer || reduireAnimation) {
    afficherSegments(contenu, segments);
    boutonSuivant.disabled = !reponseActuelle;
  } else {
    const caracteres = Array.from(texteLisible(segments));
    const curseur = document.createElement("span");
    curseur.className = "curseur-ecrit";
    contenu.append(curseur);
    boutonSuivant.disabled = true;
    frappe = { conteneur: contenu, segments, curseur, index: 0, caracteres, minuteur: null };
    frappe.minuteur = window.setInterval(() => {
      if (frappe.index >= frappe.caracteres.length) {
        finirFrappe();
        return;
      }
      curseur.before(document.createTextNode(frappe.caracteres[frappe.index]));
      frappe.index += 1;
      messages.scrollTop = messages.scrollHeight;
    }, 22);
  }

  if (Array.isArray(reponse?.sources) && reponse.sources.length) {
    const sources = document.createElement("div");
    sources.className = "sources";
    sources.textContent = `${t("source")}${reponse.sources.join(" · ")}`;
    message.append(sources);
  }
  return message;
}

function actualiserMessageAgent(message, reponse) {
  const contenu = message.querySelector(".msg-texte");
  if (!contenu) return;
  if (frappe?.conteneur === contenu) finirFrappe();
  afficherSegments(contenu, analyserBalises(reponse.message));

  const sourcesExistantes = message.querySelector(".sources");
  if (Array.isArray(reponse.sources) && reponse.sources.length) {
    const sources = sourcesExistantes || document.createElement("div");
    sources.className = "sources";
    sources.textContent = `${t("source")}${reponse.sources.join(" · ")}`;
    if (!sourcesExistantes) message.append(sources);
  } else {
    sourcesExistantes?.remove();
  }
}

function afficherSuggestions(liste = [], choixIntegres = []) {
  suggestionsEl.replaceChildren();
  const uniques = [...new Set([...liste, ...choixIntegres].filter((texte) => typeof texte === "string" && texte.trim()))];
  for (const texte of uniques) {
    const bouton = document.createElement("button");
    bouton.type = "button";
    bouton.textContent = texte;
    bouton.addEventListener("click", () => void envoyer(texte));
    suggestionsEl.append(bouton);
  }
}

async function demanderReponseChat(message, historiqueChat, langueReponse) {
  const response = await fetch("api/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message, historique: historiqueChat, langue: langueReponse }),
  });
  if (!response.ok) throw new Error(`/api/chat a répondu HTTP ${response.status}.`);
  const resultat = await response.json();
  if (!resultat || typeof resultat.message !== "string") {
    throw new TypeError("/api/chat doit renvoyer un champ message.");
  }
  return resultat;
}

async function retraduireConversation() {
  const generation = ++generationRetraduction;
  const langueCible = langue;
  const tours = toursConversation.filter((tour) => tour.messageAgent);
  if (!tours.length) return true;

  traductionHistoriqueEnCours = true;
  afficherStatut(t("translatingHistory"));
  boutonSuivant.disabled = true;

  try {
    const historiqueActualise = [];
    const reponsesActualisees = [];
    for (const tour of toursConversation) {
      historiqueActualise.push({ role: "user", content: tour.question });
      if (!tour.messageAgent) continue;

      const resultat = await demanderReponseChat(
        tour.question,
        historiqueActualise.slice(0, -1).slice(-20),
        langueCible,
      );
      if (generation !== generationRetraduction) return false;
      reponsesActualisees.push({ tour, resultat });
      historiqueActualise.push({ role: "assistant", content: resultat.message });
    }
    if (generation !== generationRetraduction) return false;

    for (const { tour, resultat } of reponsesActualisees) {
      tour.reponse = resultat;
      actualiserMessageAgent(tour.messageAgent, resultat);
    }
    historique.splice(0, historique.length, ...historiqueActualise);

    const derniere = reponsesActualisees[reponsesActualisees.length - 1];
    if (derniere) {
      reponseActuelle = derniere.resultat;
      derniereReponse = texteLisible(analyserBalises(derniere.resultat.message)).replace(/\*\*/g, "");
      const choixIntegres = analyserBalises(derniere.resultat.message)
        .filter((segment) => segment.type === "choix")
        .map((segment) => segment.label);
      afficherSuggestions(derniere.resultat.suggestions, choixIntegres);
    }
    boutonSuivant.disabled = !reponseActuelle;
    afficherStatut("");
    messages.scrollTop = messages.scrollHeight;
    return true;
  } catch (error) {
    if (generation === generationRetraduction) {
      console.error("La mise à jour des réponses dans la langue choisie a échoué.", error);
      afficherStatut(`${t("chatError")} (${error.message})`);
    }
    return false;
  } finally {
    if (generation === generationRetraduction) traductionHistoriqueEnCours = false;
  }
}

async function envoyer(texte, { vocal = false } = {}) {
  const message = String(texte).trim();
  if (!message) return false;
  if (traductionHistoriqueEnCours) return false;
  if (message.length > 500) {
    afficherStatut(t("chatError"));
    return false;
  }
  if (vocal) boutonMicro.disabled = true;
  if (Guide.actif()) Guide.fermer(true);
  if (frappe) finirFrappe();
  ouvrirChat();
  afficherStatut("");
  afficherSuggestions();
  reponseActuelle = null;
  boutonSuivant.disabled = true;
  const langueAuDepart = langue;
  const tour = {
    question: message,
    messageAgent: null,
    reponse: null,
  };
  toursConversation.push(tour);
  ajouterMessageVisiteur(message);
  historique.push({ role: "user", content: message });

  const attente = document.createElement("div");
  attente.className = "msg bot ecrit";
  attente.textContent = "…";
  messages.append(attente);
  messages.scrollTop = messages.scrollHeight;

  try {
    const resultat = await demanderReponseChat(message, historique.slice(-20), langueAuDepart);
    attente.remove();
    historique.push({ role: "assistant", content: resultat.message });
    tour.reponse = resultat;
    tour.messageAgent = ajouterMessageAgent(resultat.message, resultat);
    const reponseActualisee = langue === langueAuDepart || await retraduireConversation();
    const resultatActuel = tour.reponse || resultat;
    const choixIntegres = analyserBalises(resultatActuel.message)
      .filter((segment) => segment.type === "choix")
      .map((segment) => segment.label);
    if (reponseActualisee) afficherSuggestions(resultatActuel.suggestions, choixIntegres);
    if (chat.hidden) $("notification-dot").hidden = false;
    if (vocal && conversationVocaleActive) {
      if (!reponseActualisee) {
        boutonMicro.disabled = false;
        arreterConversationVocale();
        return true;
      }
      const lu = await lireTexteVocal(derniereReponse);
      boutonMicro.disabled = false;
      if (lu && conversationVocaleActive) void demarrerCaptureVocale();
      else if (conversationVocaleActive) arreterConversationVocale();
    }
    return true;
  } catch (error) {
    attente.remove();
    boutonMicro.disabled = false;
    afficherStatut(`${t("chatError")} (${error.message})`);
    boutonSuivant.disabled = true;
    return false;
  }
}

function lancerVisite(etapes) {
  if (!Array.isArray(etapes) || !etapes.length) return;
  fermerRevueDialogue();
  fermerChat();
  window.setTimeout(() => Guide.jouer(etapes, {
    carte,
    zones: ZONES,
    surFin: () => ouvrirChat(),
    surChoix: (choix) => choix.envoyer ? void envoyer(choix.envoyer) : ouvrirChat(),
  }), 350);
}

function montrerZone(id) {
  const zone = ZONES.find((element) => String(element.id) === String(id));
  if (!zone) {
    afficherStatut(t("zonesError"));
    return;
  }
  const nom = nomZone(zone);
  lancerVisite([{
    cible: { zone: zone.id },
    zoom: 13,
    texte: formaterUI("zoneSummary", langue, {
      zone: nom,
      governorate: nomGouvernorat(zone),
      available: formaterNombre(zone.lots_dispo),
      total: formaterNombre(zone.lots_total),
      source: zone.source || "",
    }),
  }]);
}

async function montrerLot(id) {
  try {
    const response = await fetch(`api/lots/${encodeURIComponent(id)}`);
    if (response.status === 404) throw new Error(t("lotUnavailable"));
    if (!response.ok) throw new Error(`/api/lots a répondu HTTP ${response.status}.`);
    const lot = await response.json();
    const contour = Array.isArray(lot.contour) ? lot.contour : [];
    if (!contour.length) afficherStatut(t("lotUnavailable"));
    const etape = {
      cible: contour.length ? { polygone: contour } : { zone: lot.zone_id },
      zoom: 15,
      texte: formaterUI("lotSummary", langue, {
        number: lot.numero,
        area: formaterNombre(lot.surface),
        source: lot.source || "",
      }),
      objets: contour.length ? [{ type: "polygone", points: contour, couleur: "#22c55e" }] : [],
    };
    lancerVisite([etape]);
  } catch (error) {
    afficherStatut(error.message || t("lotUnavailable"));
  }
}

function visiteAccueil() {
  const disponibles = ZONES.filter((zone) => zone.lots_dispo);
  if (!disponibles.length) return;
  const aidees = ZONES.filter((zone) => zone.taux_subvention);
  const total = disponibles.reduce((somme, zone) => somme + zone.lots_dispo, 0);
  const plus = [...disponibles].sort((a, b) => b.lots_dispo - a.lots_dispo)[0];
  const moinsCher = [...disponibles].filter((zone) => zone.prix_subventionne)
    .sort((a, b) => a.prix_subventionne - b.prix_subventionne)[0];
  lancerVisite([
    { cible: null, vueGenerale: VUE_TUNISIE, texte: t("tourIntro") },
    {
      cible: { zones: disponibles.map((zone) => zone.id) },
      texte: formaterUI("tourZonesCount", langue, {
        zones: disponibles.length,
        lots: formaterNombre(total),
      }),
    },
    { cible: { zones: aidees.map((zone) => zone.id) }, texte: t("tourAidZones") },
    {
      cible: { zone: plus.id },
      zoom: 12,
      texte: formaterUI("tourMostLots", langue, {
        zone: nomZone(plus),
        lots: formaterNombre(plus.lots_dispo),
      }),
    },
    ...(moinsCher ? [{
      cible: { zone: moinsCher.id },
      zoom: 12,
      texte: formaterUI("tourSubsidizedPrice", langue, {
        zone: nomZone(moinsCher),
        price: formaterNombre(moinsCher.prix_subventionne),
      }),
    }] : []),
    {
      cible: null,
      vueGenerale: VUE_TUNISIE,
      texte: t("tourPrompt"),
      choix: [
        { label: t("suggestionLot"), envoyer: t("suggestionLot") },
        { label: t("suggestionAid"), envoyer: t("suggestionAid") },
        { label: t("typeInstead") },
      ],
    },
  ]);
}

function sessionStorageSafe(cle) {
  try {
    const valeur = sessionStorage.getItem(cle);
    sessionStorage.setItem(cle, "1");
    return valeur;
  } catch {
    return null;
  }
}

function mettreAJourBoutonMicro(enregistrement = false) {
  const libelle = enregistrement ? t("stopRecording") : t("microphone");
  boutonMicro.setAttribute("aria-pressed", String(enregistrement));
  boutonMicro.setAttribute("aria-label", libelle);
  boutonMicro.title = libelle;
}

function arreterLectureVocale() {
  if (lectureVocale) {
    lectureVocale.pause();
    lectureVocale.src = "";
    lectureVocale = null;
  }
  if (terminerLectureVocale) {
    terminerLectureVocale(false);
    terminerLectureVocale = null;
  }
  if (urlLectureVocale) {
    URL.revokeObjectURL(urlLectureVocale);
    urlLectureVocale = null;
  }
  if (boutonLectureRevueActif) {
    boutonLectureRevueActif.setAttribute("aria-pressed", "false");
    boutonLectureRevueActif = null;
  }
  $("speak").setAttribute("aria-pressed", "false");
}

function arreterConversationVocale() {
  conversationVocaleActive = false;
  reconnaissanceVocaleDisponible = false;
  if (minuteurVocal) window.clearTimeout(minuteurVocal);
  minuteurVocal = null;
  arreterDetectionVocale();
  if (enregistreurVocal && enregistreurVocal.state === "recording") {
    enregistreurVocal.stop();
  }
  enregistreurVocal = null;
  libererFluxMicro();
  arreterLectureVocale();
  traitementVocal = false;
  boutonMicro.disabled = false;
  boutonArretVocal.hidden = true;
  mettreAJourBoutonMicro();
  if (statut.textContent === t("listening") || statut.textContent === t("processingVoice")) {
    afficherStatut("");
  }
}

function libererFluxMicro() {
  if (fluxMicro) {
    fluxMicro.getTracks().forEach((piste) => piste.stop());
    fluxMicro = null;
  }
}

function arreterEchantillonnageVocal() {
  if (minuterieDetectionVocale) window.clearInterval(minuterieDetectionVocale);
  minuterieDetectionVocale = null;
  if (sourceAudioVocale) sourceAudioVocale.disconnect();
  sourceAudioVocale = null;
}

function arreterDetectionVocale() {
  arreterEchantillonnageVocal();
  detectionVocaleActive = false;
  paroleDetectee = false;
  if (contexteAudioVocal) {
    const contexte = contexteAudioVocal;
    contexteAudioVocal = null;
    analyseurVocal = null;
    void contexte.close();
  }
}

async function preparerDetectionVocale() {
  const AudioContextLocal = window.AudioContext || window.webkitAudioContext;
  if (!AudioContextLocal) return false;
  try {
    contexteAudioVocal = new AudioContextLocal();
    if (contexteAudioVocal.state === "suspended") await contexteAudioVocal.resume();
    analyseurVocal = contexteAudioVocal.createAnalyser();
    analyseurVocal.fftSize = 2048;
    return true;
  } catch {
    arreterDetectionVocale();
    return false;
  }
}

function demarrerDetectionVocale(flux, enregistreur) {
  if (!contexteAudioVocal || !analyseurVocal) return false;
  try {
    sourceAudioVocale = contexteAudioVocal.createMediaStreamSource(flux);
    sourceAudioVocale.connect(analyseurVocal);
    paroleDetectee = false;
    detectionVocaleActive = true;
    const debut = performance.now();
    let dernierSignal = 0;
    minuterieDetectionVocale = window.setInterval(() => {
      if (enregistreur.state !== "recording") return;
      const echantillons = new Float32Array(analyseurVocal.fftSize);
      analyseurVocal.getFloatTimeDomainData(echantillons);
      const maintenant = performance.now();
      if (!audioEstSilencieux(echantillons)) {
        paroleDetectee = true;
        dernierSignal = maintenant;
        return;
      }
      if ((paroleDetectee && maintenant - dernierSignal >= 1200)
        || (!paroleDetectee && maintenant - debut >= 8000)) {
        enregistreur.stop();
      }
    }, 150);
    return true;
  } catch {
    arreterEchantillonnageVocal();
    detectionVocaleActive = false;
    return false;
  }
}

async function reconnaissanceLocaleDisponible() {
  let response;
  try {
    response = await fetch(`api/voice/status?langue=${encodeURIComponent(langue)}`);
  } catch {
    throw new Error(t("recognitionError"));
  }
  if (!response.ok) throw new Error(t("recognitionError"));
  let disponibilite;
  try {
    disponibilite = await response.json();
  } catch {
    throw new Error(t("recognitionError"));
  }
  if (typeof disponibilite?.recognition !== "boolean") {
    throw new Error(t("recognitionError"));
  }
  return disponibilite.recognition;
}

async function demarrerCaptureVocale() {
  if (!conversationVocaleActive || traitementVocal) return;
  if (!navigator.mediaDevices?.getUserMedia || typeof window.MediaRecorder !== "function") {
    afficherStatut(t("recognitionUnavailable"));
    arreterConversationVocale();
    return;
  }

  try {
    fluxMicro = await navigator.mediaDevices.getUserMedia({
      audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true },
    });
    if (!conversationVocaleActive) {
      libererFluxMicro();
      return;
    }

    const formats = ["audio/webm;codecs=opus", "audio/ogg;codecs=opus", "audio/mp4"];
    const mimeType = formats.find((format) => MediaRecorder.isTypeSupported(format));
    enregistreurVocal = mimeType
      ? new MediaRecorder(fluxMicro, { mimeType })
      : new MediaRecorder(fluxMicro);
    const enregistreur = enregistreurVocal;
    morceauxAudio = [];
    enregistreur.ondataavailable = (event) => {
      if (event.data.size) morceauxAudio.push(event.data);
    };
    enregistreur.onerror = () => {
      afficherStatut(t("recognitionError"));
      arreterConversationVocale();
    };
    enregistreur.onstop = () => {
      const silenceSansParole = detectionVocaleActive && !paroleDetectee;
      arreterEchantillonnageVocal();
      detectionVocaleActive = false;
      if (minuteurVocal) window.clearTimeout(minuteurVocal);
      minuteurVocal = null;
      libererFluxMicro();
      enregistreurVocal = null;
      mettreAJourBoutonMicro();
      if (!conversationVocaleActive) return;
      if (silenceSansParole) {
        afficherStatut(t("voiceNoSpeech"));
        window.setTimeout(() => void demarrerCaptureVocale(), 700);
        return;
      }
      if (!reconnaissanceVocaleDisponible) {
        morceauxAudio = [];
        afficherStatut(t("recordedNoRecognition"));
        arreterConversationVocale();
        return;
      }
      const audio = new Blob(morceauxAudio, { type: enregistreur.mimeType || "audio/webm" });
      morceauxAudio = [];
      void traiterEnregistrement(audio);
    };
    enregistreur.start();
    const detectionDisponible = demarrerDetectionVocale(fluxMicro, enregistreur);
    mettreAJourBoutonMicro(true);
    boutonMicro.disabled = false;
    afficherStatut(t(!reconnaissanceVocaleDisponible
      ? "recordingOnly"
      : detectionDisponible ? "listening" : "vadUnavailable"));
    minuteurVocal = window.setTimeout(() => {
      if (enregistreur.state === "recording") {
        afficherStatut(t("maxVoiceDuration"));
        enregistreur.stop();
      }
    }, 30000);
  } catch (error) {
    console.error("Erreur lors du démarrage de l’enregistrement vocal.", error);
    libererFluxMicro();
    afficherStatut(t("recognitionError"));
    arreterConversationVocale();
  }
}

async function traiterEnregistrement(audio) {
  if (!audio.size) {
    afficherStatut(t("recognitionError"));
    if (conversationVocaleActive) window.setTimeout(() => void demarrerCaptureVocale(), 700);
    return;
  }

  traitementVocal = true;
  boutonMicro.disabled = true;
  afficherStatut(t("processingVoice"));
  let messageErreur = t("recognitionError");
  let modeleManquant = false;
  try {
    const response = await fetch(`api/voice/transcribe?langue=${encodeURIComponent(langue)}`, {
      method: "POST",
      headers: { "Content-Type": audio.type || "audio/webm" },
      body: audio,
    });
    if (response.status === 422) {
      messageErreur = t("voiceNoSpeech");
      throw new Error("No speech detected.");
    }
    if (response.status === 503) {
      messageErreur = t("voiceModelsMissing");
      modeleManquant = true;
      throw new Error("Local voice model unavailable.");
    }
    if (!response.ok) throw new Error(`Transcription failed with HTTP ${response.status}.`);
    const resultat = await response.json();
    if (typeof resultat.text !== "string" || !resultat.text.trim()) {
      throw new Error("The transcription response contained no text.");
    }

    traitementVocal = false;
    boutonMicro.disabled = false;
    saisie.value = "";
    const envoye = await envoyer(resultat.text.trim(), { vocal: true });
    if (!envoye && conversationVocaleActive) void demarrerCaptureVocale();
  } catch (error) {
    console.error("Erreur lors de la transcription vocale locale.", error);
    afficherStatut(messageErreur);
    if (modeleManquant) arreterConversationVocale();
    else if (conversationVocaleActive) window.setTimeout(() => void demarrerCaptureVocale(), 700);
  } finally {
    traitementVocal = false;
    boutonMicro.disabled = false;
  }
}

async function demarrerConversationVocale() {
  if (!navigator.mediaDevices?.getUserMedia || typeof window.MediaRecorder !== "function") {
    afficherStatut(t("recognitionUnavailable"));
    return;
  }
  try {
    const detectionDisponible = await preparerDetectionVocale();
    reconnaissanceVocaleDisponible = await reconnaissanceLocaleDisponible();
    conversationVocaleActive = true;
    boutonArretVocal.hidden = false;
    if (!reconnaissanceVocaleDisponible) afficherStatut(t("recordingOnly"));
    else if (!detectionDisponible) afficherStatut(t("vadUnavailable"));
    await demarrerCaptureVocale();
  } catch (error) {
    afficherStatut(error.message || t("recognitionError"));
    arreterConversationVocale();
  }
}

async function lireTexteVocal(texte) {
  const phrase = String(texte || "").trim();
  if (!phrase) return false;
  arreterLectureVocale();
  try {
    const response = await fetch("api/voice/speech", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text: phrase, langue }),
    });
    if (!response.ok) {
      throw new Error(`Speech synthesis failed with HTTP ${response.status}.`);
    }
    const url = URL.createObjectURL(await response.blob());
    urlLectureVocale = url;
    lectureVocale = new Audio(url);
    $("speak").setAttribute("aria-pressed", "true");
    const audio = lectureVocale;
    const lectureReussie = await new Promise((resolve) => {
      let terminee = false;
      const terminer = (reussie) => {
        if (terminee) return;
        terminee = true;
        resolve(reussie);
      };
      terminerLectureVocale = terminer;
      audio.onended = () => terminer(true);
      audio.onerror = () => terminer(false);
      audio.play().catch(() => terminer(false));
    });
    if (!lectureReussie) afficherStatut(t("voicePlaybackBlocked"));
    return lectureReussie;
  } catch (error) {
    console.error("Erreur lors de la synthèse vocale locale.", error);
    afficherStatut(t("speechUnavailable"));
    return false;
  } finally {
    arreterLectureVocale();
  }
}

function lireDerniereReponse() {
  if (lectureVocale) {
    arreterLectureVocale();
    if (conversationVocaleActive) void demarrerCaptureVocale();
    return;
  }
  void lireTexteVocal(derniereReponse);
}

function renderRevueDialogue() {
  const entrees = construireJournalDialogue({
    accueil: t("welcome"),
    tours: toursConversation,
    langue,
  });
  listeRevue.replaceChildren();
  boutonLectureRevueActif = null;

  for (const entree of entrees) {
    const ligne = document.createElement("article");
    ligne.className = `review-entry ${entree.role === "options" ? "is-options" : "is-agent"}`;

    const colonneOrateur = document.createElement("div");
    colonneOrateur.className = "review-speaker";

    if (entree.role === "options") {
      const badge = document.createElement("span");
      badge.className = "review-options-badge";
      badge.textContent = entree.speaker;
      colonneOrateur.append(badge);
    } else {
      const nom = document.createElement("span");
      nom.className = "review-speaker-name";
      nom.textContent = entree.speaker;

      const playBtn = document.createElement("button");
      playBtn.type = "button";
      playBtn.className = "review-play-btn";
      playBtn.textContent = "▶";
      playBtn.setAttribute("aria-label", t("playLine"));
      playBtn.title = t("playLine");
      playBtn.setAttribute("aria-pressed", "false");

      const segments = analyserBalises(entree.text);
      const textePourVoix = texteLisible(segments).replace(/\*\*/g, "");
      playBtn.addEventListener("click", () => {
        const memeBouton = boutonLectureRevueActif === playBtn;
        arreterLectureVocale();
        if (memeBouton) return;
        boutonLectureRevueActif = playBtn;
        playBtn.setAttribute("aria-pressed", "true");
        void lireTexteVocal(textePourVoix);
      });

      colonneOrateur.append(nom, playBtn);
    }

    const colonneTexte = document.createElement("div");
    colonneTexte.className = "review-body";

    const corps = document.createElement("div");
    corps.className = "review-text";
    if (entree.role === "options") {
      corps.textContent = entree.text;
    } else {
      afficherSegments(corps, analyserBalises(entree.text));
    }
    colonneTexte.append(corps);

    if (entree.sources.length) {
      const sources = document.createElement("div");
      sources.className = "review-sources";
      sources.textContent = `${t("source")}${entree.sources.join(" · ")}`;
      colonneTexte.append(sources);
    }

    ligne.append(colonneOrateur, colonneTexte);
    listeRevue.append(ligne);
  }

  listeRevue.scrollTop = listeRevue.scrollHeight;
}

function ouvrirRevueDialogue() {
  renderRevueDialogue();
  revueDialogue.hidden = false;
  boutonFermerRevue.focus();
}

function fermerRevueDialogue() {
  if (revueDialogue.hidden) return;
  revueDialogue.hidden = true;
  if (boutonLectureRevueActif) arreterLectureVocale();
  boutonRevue.focus();
}

function ouvrirAccueil() {
  if (!landingGuide) return;
  landingText.innerHTML = formaterTexte(t("landingIntro"));
  landingGuide.hidden = false;
  document.body.classList.add("en-accueil");
}

function fermerAccueil() {
  if (!landingGuide || landingGuide.hidden) return;
  landingGuide.hidden = true;
  document.body.classList.remove("en-accueil");
}

fab.addEventListener("click", ouvrirChat);
landingContinue?.addEventListener("click", () => {
  fermerAccueil();
  if (ZONES.length) visiteAccueil();
  else ouvrirChat();
});
$("chatFermer").addEventListener("click", fermerChat);
boutonRevue.addEventListener("click", ouvrirRevueDialogue);
boutonFermerRevue.addEventListener("click", fermerRevueDialogue);
revueDialogue.addEventListener("click", (event) => {
  if (event.target === revueDialogue) fermerRevueDialogue();
});
document.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && !revueDialogue.hidden) fermerRevueDialogue();
});
$("formulaire").addEventListener("submit", (event) => {
  event.preventDefault();
  const texte = saisie.value;
  saisie.value = "";
  void envoyer(texte).then((envoye) => {
    if (!envoye) saisie.value = texte;
  });
});
$("btnVisite").addEventListener("click", () => {
  if (ZONES.length) visiteAccueil();
  else afficherStatut(t("zonesError"));
});
boutonSuivant.addEventListener("click", () => {
  if (frappe) {
    finirFrappe();
    return;
  }
  if (!reponseActuelle) return;
  if (Array.isArray(reponseActuelle.etapes) && reponseActuelle.etapes.length) {
    const etapes = reponseActuelle.etapes;
    reponseActuelle = null;
    boutonSuivant.disabled = true;
    lancerVisite(etapes);
  } else {
    saisie.focus();
  }
});
boutonMicro.addEventListener("click", () => {
  if (enregistreurVocal?.state === "recording") {
    enregistreurVocal.stop();
    return;
  }
  if (conversationVocaleActive || traitementVocal) return;
  if (consentementMicro) {
    void demarrerConversationVocale();
    return;
  }
  $("voice-consent").showModal();
});
$("consent-accept").addEventListener("click", () => {
  consentementMicro = true;
  void demarrerConversationVocale();
});
$("stop-voice").addEventListener("click", arreterConversationVocale);
$("speak").addEventListener("click", lireDerniereReponse);
document.querySelectorAll("[data-lang]").forEach((bouton) => {
  bouton.addEventListener("click", () => afficherLangue(bouton.dataset.lang));
});

afficherLangue(langue);
messageAccueil = ajouterMessageAgent(t("welcome"), null, false);
afficherSuggestions([t("suggestionLot"), t("suggestionAid")]);
if (!sessionStorageSafe("afifa-vue")) ouvrirAccueil();
void chargerZones();
