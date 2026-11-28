import { signal } from '@angular/core';

/** Imagerie satellite Esri (sans clé) et libellés adaptés au satellite. */
export const SAT_TILES = 'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}';
export const SAT_LABELS = 'https://server.arcgisonline.com/ArcGIS/rest/services/Reference/World_Boundaries_and_Places/MapServer/tile/{z}/{y}/{x}';

/** Emprise de la Tunisie (avec une petite marge). */
const BBOX = { west: 7.3, south: 30.1, east: 11.8, north: 37.6 };
/** Niveaux chargés avant d'afficher la carte, puis niveaux chargés en arrière-plan. */
const CORE_ZOOMS = [5, 6, 7, 8];
const BACKGROUND_ZOOMS = [9, 10];
const LABELS_MIN_ZOOM = 6;
const PARALLEL = 8;

export const preloadProgress = signal({ done: 0, total: 0 });
let corePromise: Promise<void> | undefined;

function tileUrls(template: string, z: number): string[] {
  const n = 2 ** z;
  const x = (lon: number) => Math.floor(((lon + 180) / 360) * n);
  const y = (lat: number) => {
    const r = (lat * Math.PI) / 180;
    return Math.floor(((1 - Math.log(Math.tan(r) + 1 / Math.cos(r)) / Math.PI) / 2) * n);
  };
  const urls: string[] = [];
  for (let tx = x(BBOX.west); tx <= x(BBOX.east); tx++) {
    for (let ty = y(BBOX.north); ty <= y(BBOX.south); ty++) {
      urls.push(template.replace('{z}', String(z)).replace('{x}', String(tx)).replace('{y}', String(ty)));
    }
  }
  return urls;
}

function urlsFor(zooms: number[]): string[] {
  return zooms.flatMap((z) => [...tileUrls(SAT_TILES, z), ...(z >= LABELS_MIN_ZOOM ? tileUrls(SAT_LABELS, z) : [])]);
}

/** Met les tuiles dans le cache HTTP du navigateur ; la carte les relit ensuite sans attendre le réseau. */
async function warm(urls: string[]): Promise<void> {
  let i = 0;
  const worker = async () => {
    while (i < urls.length) {
      const url = urls[i++];
      try { await fetch(url, { mode: 'cors', credentials: 'same-origin' }).then((r) => r.blob()); } catch { /* hors ligne : la carte chargera à la demande */ }
      preloadProgress.update((p) => ({ ...p, done: p.done + 1 }));
    }
  };
  await Promise.all(Array.from({ length: PARALLEL }, worker));
}

/**
 * Précharge toute la Tunisie : niveaux 5 à 8 d'abord (la promesse se résout alors), puis 9 et 10 en arrière-plan.
 * Ne fait le travail qu'une fois par session.
 */
export function preloadTunisia(): Promise<void> {
  if (!corePromise) {
    const core = urlsFor(CORE_ZOOMS);
    const background = urlsFor(BACKGROUND_ZOOMS);
    preloadProgress.set({ done: 0, total: core.length });
    corePromise = warm(core).then(() => {
      preloadProgress.set({ done: core.length, total: core.length });
      void warm(background);
    });
  }
  return corePromise;
}
