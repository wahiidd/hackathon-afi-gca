import { Injectable, signal } from '@angular/core';

export type SidebarTab = 'zones' | 'favorites' | 'auctions' | 'dalila';

@Injectable({ providedIn: 'root' })
export class UiStateService {
  readonly tab = signal<SidebarTab>('zones');
  /** Incrémenté pour demander le focus sur la recherche (bouton « Rechercher »). */
  readonly searchFocusRequest = signal(0);

  focusSearch(): void {
    this.tab.set('zones');
    this.searchFocusRequest.update((n) => n + 1);
  }
}
