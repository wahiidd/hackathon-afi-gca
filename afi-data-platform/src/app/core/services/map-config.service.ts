import { Injectable, signal } from '@angular/core';

const MAP_KEY_STORAGE = 'tunisia-investment-map-key';

export interface MapStatus { message: string; state: '' | 'ready' | 'error' }

@Injectable({ providedIn: 'root' })
export class MapConfigService {
  readonly key = signal(this.storedKey());
  readonly status = signal<MapStatus>({ message: 'Carte en attente de configuration', state: '' });
  readonly dialogOpen = signal(false);

  storedKey(): string {
    try { return localStorage.getItem(MAP_KEY_STORAGE) ?? ''; } catch { return ''; }
  }

  setKey(key: string): void {
    try { localStorage.setItem(MAP_KEY_STORAGE, key); } catch { /* ignoré */ }
    this.key.set(key);
  }
}
