import { Injectable, inject, signal } from '@angular/core';
import { AfifaEtape } from './afifa.service';
import { InventoryService } from './inventory.service';
import { MapActionsService } from './map-actions.service';
import { UiStateService } from './ui-state.service';
import { ZoneFilterService } from './zone-filter.service';

/**
 * Lecture des « étapes » renvoyées par Afifa : bascule sur la carte puis, étape par étape,
 * cadrage, contour de la zone, lots et note. Une zone de l'inventaire est aussi ouverte dans le panneau.
 */
@Injectable({ providedIn: 'root' })
export class AfifaTourService {
  private readonly ui = inject(UiStateService);
  private readonly actions = inject(MapActionsService);
  private readonly filters = inject(ZoneFilterService);
  private readonly inventory = inject(InventoryService);

  readonly playing = signal(false);
  readonly current = signal<{ n: number; total: number; note: string | null; choix: string[] } | null>(null);
  private token = 0;
  private resumeClick: (() => void) | null = null;

  /** Ouvre une zone (lien [[ZONE:…]] d'une réponse). */
  async openZone(code: string): Promise<void> {
    await this.play([{ n: 1, cible: { type: 'zone', code_zone: code }, avancer: 'auto' }]);
  }

  async play(etapes: AfifaEtape[]): Promise<void> {
    const steps = etapes.filter((e) => e.cible?.code_zone || e.camera?.position);
    if (!steps.length) return;
    const token = ++this.token;
    this.playing.set(true);
    await this.ensureMap();
    for (const [i, e] of steps.entries()) {
      if (token !== this.token) return;
      const code = e.cible?.code_zone ?? null;
      const record = code ? this.inventory.records().find((r) => r.code === code) : undefined;
      if (record) this.filters.select(record);
      this.current.set({ n: i + 1, total: steps.length, note: e.note ?? null, choix: e.choix ?? [] });
      await this.actions.playAfifaStep(code, e.camera ?? null, e.note ?? null);
      if (i < steps.length - 1) {
        // « clic » attend le bouton Suivant ; sinon on avance seul après 4 s (le bouton permet d'aller plus vite).
        await new Promise<void>((r) => { this.resumeClick = r; if (e.avancer !== 'clic') setTimeout(r, 4000); });
        this.resumeClick = null;
      }
    }
    if (token === this.token) this.playing.set(false);
  }

  next(): void { this.resumeClick?.(); this.resumeClick = null; }

  stop(): void {
    this.token++;
    this.resumeClick?.();
    this.playing.set(false);
    this.current.set(null);
  }

  /** La carte est recréée quand on revient sur l'onglet : on attend qu'elle soit chargée. */
  private async ensureMap(): Promise<void> {
    if ((this.ui.tab() === 'zones' || this.ui.tab() === 'afifa') && this.actions.attachCount() > 0) { this.ui.tab.set('zones'); return; }
    const before = this.actions.attachCount();
    this.ui.tab.set('zones');
    for (let t = 0; t < 100 && this.actions.attachCount() === before; t++) await new Promise((r) => setTimeout(r, 100));
    await new Promise((r) => setTimeout(r, 300));
  }
}
