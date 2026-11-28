import { Injectable } from '@angular/core';

/**
 * Photo d'illustration d'une zone : image libre de Wikimedia Commons, via le résumé Wikipédia du gouvernorat
 * (même principe que la carte officielle de l'AFI). Mise en cache dans le navigateur 30 jours.
 * Le crédit et le lien vers la page source sont toujours renvoyés pour être affichés.
 */
export interface ZonePhoto { url: string; title: string; page: string; credit: string }

const CACHE_KEY = 'afi-zone-photos-v2';
const TTL = 30 * 24 * 3600 * 1000;
/** Noms de la base (sans accents) -> titres Wikipédia. */
const NAMES: Record<string, string> = {
  beja: 'Béja', gabes: 'Gabès', kebili: 'Kébili', kef: 'Le Kef', mednine: 'Médenine', medenine: 'Médenine',
  'la manouba': 'La Manouba', manouba: 'La Manouba', 'ben arous': 'Ben Arous', 'sidi bouzid': 'Sidi Bouzid',
};

@Injectable({ providedIn: 'root' })
export class ZonePhotoService {
  private mem = new Map<string, Promise<ZonePhoto | null>>();

  get(governorate: string | null | undefined): Promise<ZonePhoto | null> {
    const g = (governorate ?? '').trim();
    if (!g) return Promise.resolve(null);
    const key = g.toLowerCase();
    if (!this.mem.has(key)) this.mem.set(key, this.load(key, NAMES[key] ?? g));
    return this.mem.get(key)!;
  }

  private async load(key: string, name: string): Promise<ZonePhoto | null> {
    const cache = this.readCache();
    const hit = cache[key];
    if (hit && Date.now() - hit.at < TTL) return hit.photo;
    let photo: ZonePhoto | null = null;
    // La page de la ville a une vraie photo ; celle du gouvernorat montre souvent une carte de localisation.
    for (const title of [name, `Gouvernorat de ${name}`, `Gouvernorat du ${name}`]) {
      try {
        const res = await fetch(`https://fr.wikipedia.org/api/rest_v1/page/summary/${encodeURIComponent(title.replace(/ /g, '_'))}`);
        if (!res.ok) continue;
        const j = await res.json();
        const url = j?.thumbnail?.source ?? j?.originalimage?.source;
        if (url && !/\.svg|locator|location_map|carte|map[_-]/i.test(url)) {
          photo = { url, title: j.title, page: j?.content_urls?.desktop?.page ?? '', credit: 'Wikipédia / Wikimedia Commons' };
          break;
        }
      } catch { /* hors-ligne : pas de photo */ }
    }
    cache[key] = { at: Date.now(), photo };
    try { localStorage.setItem(CACHE_KEY, JSON.stringify(cache)); } catch { /* stockage plein */ }
    return photo;
  }

  private readCache(): Record<string, { at: number; photo: ZonePhoto | null }> {
    try { return JSON.parse(localStorage.getItem(CACHE_KEY) ?? '{}'); } catch { return {}; }
  }
}
