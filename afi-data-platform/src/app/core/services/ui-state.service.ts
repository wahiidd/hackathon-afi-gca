import { Injectable, signal } from '@angular/core';

export type SidebarTab = 'zones' | 'favorites' | 'auctions' | 'dalila' | 'acquisition' | 'admin';

@Injectable({ providedIn: 'root' })
export class UiStateService {
  readonly tab = signal<SidebarTab>('zones');
  /** Incrémenté pour demander le focus sur la recherche (bouton « Rechercher »). */
  readonly searchFocusRequest = signal(0);
  /** Incrémenté pour demander à Dalila de reprendre la demande d'acquisition en cours. */
  readonly assistantRequest = signal(0);

  focusSearch(): void {
    this.tab.set('zones');
    this.searchFocusRequest.update((n) => n + 1);
  }
}
