const ZONES_DEMO = {
  "930207": { x: 43, y: 45 },
  "931804": { x: 29, y: 39 },
  "931402": { x: 49, y: 63 },
};

export function creerAdaptateurCarteAFI(api) {
  return {
    async flyToZone(zoneId) {
      if (typeof api?.openZoneFromChat !== "function") {
        throw new Error("La carte AFI ne fournit pas openZoneFromChat().");
      }
      return api.openZoneFromChat(zoneId);
    },
    async highlightLot(lotId) {
      if (typeof api?.openLotFromChat !== "function") {
        throw new Error("La carte AFI ne fournit pas openLotFromChat().");
      }
      return api.openLotFromChat(lotId);
    },
  };
}

export function creerServiceCarteHote(api) {
  if (api?.MapActionsService) return api.MapActionsService;
  const hooksCarteAFI = typeof api?.openZoneFromChat === "function"
    || typeof api?.openLotFromChat === "function";
  return hooksCarteAFI ? creerAdaptateurCarteAFI(api) : null;
}

export function creerAdaptateurCarte(racine = document) {
  const serviceHote = creerServiceCarteHote(window);
  const scene = racine.querySelector("#map-scene");
  const note = racine.querySelector("#guide-note");
  const noteTexte = racine.querySelector("#guide-note-text");
  let cible = null;
  let arreterSuiviCamera = null;

  function placerNote(point) {
    if (!point || !note) return;
    note.style.left = `${point.x}%`;
    note.style.top = `${point.y}%`;
  }

  async function executer(action) {
    if (serviceHote) {
      const methode = serviceHote[action.type];
      if (typeof methode !== "function") {
        throw new Error(`MapActionsService ne fournit pas ${action.type}().`);
      }
      if (typeof arreterSuiviCamera === "function") arreterSuiviCamera();
      const actualiserPoint = () => {
        if (typeof serviceHote.getScreenPoint === "function") {
          placerNote(serviceHote.getScreenPoint(action));
        }
      };
      if (typeof serviceHote.onCameraMove === "function") {
        arreterSuiviCamera = serviceHote.onCameraMove(actualiserPoint);
      }
      const identifiant = action.type === "flyToZone" ? action.zoneId : action.lotId;
      await methode.call(serviceHote, identifiant, action);
      actualiserPoint();
    } else {
      await executerDansDemo(action);
    }
  }

  async function executerDansDemo(action) {
    if (!scene) throw new Error("La zone de démonstration de la carte est introuvable.");
    let zoneId = action.zoneId;
    if (action.type === "highlightLot" && !zoneId && cible) zoneId = cible;
    const point = ZONES_DEMO[String(zoneId)];
    if (!point) throw new Error(`Zone ${zoneId || "inconnue"} absente de la carte de démonstration.`);

    if (action.type === "flyToZone") {
      scene.querySelectorAll(".map-pin").forEach((pin) => pin.classList.remove("is-active"));
      const pin = scene.querySelector(`[data-zone-id="${CSS.escape(String(zoneId))}"]`);
      if (!pin) throw new Error(`Repère de zone ${zoneId} absent de la carte.`);
      pin.classList.add("is-active");
      cible = String(zoneId);
      placerNote(point);
    } else if (action.type === "highlightLot") {
      const pin = scene.querySelector(`[data-zone-id="${CSS.escape(String(zoneId))}"]`);
      if (!pin) throw new Error(`Repère du lot ${action.lotId} absent de la carte.`);
      pin.classList.add("is-highlighted", "is-active");
      placerNote({ x: Math.min(point.x + 7, 85), y: Math.min(point.y + 5, 85) });
      cible = String(zoneId);
    }
    await new Promise((resolve) => setTimeout(resolve, 350));
  }

  function afficherNote(texte) {
    if (!note || !noteTexte) return;
    noteTexte.textContent = texte;
    note.hidden = false;
  }

  function masquerNote() {
    if (note) note.hidden = true;
    if (typeof arreterSuiviCamera === "function") arreterSuiviCamera();
    arreterSuiviCamera = null;
  }

  return {
    async executerSequence(actions, notes = []) {
      for (const [index, action] of actions.entries()) {
        afficherNote(notes[index] || action.note || action.label || "");
        await executer(action);
        if (index < actions.length - 1) {
          await new Promise((resolve) => setTimeout(resolve, 250));
        }
      }
    },
    executer,
    afficherNote,
    masquerNote,
  };
}
