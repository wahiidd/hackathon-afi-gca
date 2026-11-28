import { Component, HostListener, computed, effect, inject, signal } from '@angular/core';
import { I18nService } from '../../core/services/i18n.service';
import { TutorialService } from '../../core/services/tutorial.service';

interface Rect { top: number; left: number; width: number; height: number }

/** Visite guidée des fonctionnalités : projecteur sur l'élément, bulle d’Afifa, clavier ← → Échap. */
@Component({
  selector: 'app-tutorial-overlay',
  template: `
    @if (tuto.step(); as s) {
      <div class="tuto-layer" role="dialog" aria-modal="true" [attr.aria-label]="i18n.tr('Tutoriel')">
        @if (rect(); as r) {
          <div class="tuto-spot" [style.top.px]="r.top - 8" [style.left.px]="r.left - 8" [style.width.px]="r.width + 16" [style.height.px]="r.height + 16"></div>
        } @else {
          <div class="tuto-dim"></div>
        }
        <div class="tuto-bubble" [style.top.px]="bubble().top" [style.left.px]="bubble().left">
          <header>
            <img src="images/afifa-chat.webp" alt="" width="40" height="40">
            <div><small>{{ i18n.tr('Étape {n} sur {t}', { n: tuto.index() + 1, t: tuto.steps.length }) }}</small><h3>{{ i18n.tr(s.title) }}</h3></div>
          </header>
          <p>{{ i18n.tr(s.text) }}</p>
          <div class="tuto-progress"><i [style.width.%]="((tuto.index() + 1) / tuto.steps.length) * 100"></i></div>
          <footer>
            <button type="button" class="tuto-skip" (click)="tuto.finish()">{{ i18n.tr('Passer') }}</button>
            <span class="tuto-spacer"></span>
            @if (tuto.index() > 0) { <button type="button" class="tuto-btn ghost" (click)="tuto.prev()">← {{ i18n.tr('Précédent') }}</button> }
            <button type="button" class="tuto-btn" (click)="tuto.next()" #nextBtn>
              {{ i18n.tr(tuto.index() === tuto.steps.length - 1 ? 'Terminer' : 'Suivant') }} @if (tuto.index() < tuto.steps.length - 1) { → }
            </button>
          </footer>
        </div>
      </div>
    }
  `,
})
export class TutorialOverlay {
  protected readonly i18n = inject(I18nService);
  protected readonly tuto = inject(TutorialService);
  protected readonly rect = signal<Rect | null>(null);
  private readonly vw = signal(window.innerWidth);
  private readonly vh = signal(window.innerHeight);

  /** Bulle sous la cible si la place le permet, sinon au-dessus, sinon à côté ; centrée sans cible. */
  protected readonly bubble = computed(() => {
    const W = 360, H = 230, m = 14, r = this.rect(), vw = this.vw(), vh = this.vh();
    if (!r) return { top: Math.max(m, vh / 2 - H / 2), left: Math.max(m, vw / 2 - W / 2) };
    const clampX = (x: number) => Math.min(Math.max(m, x), vw - W - m);
    if (r.height > vh * 0.55) { // grande cible (panneau, carte) : bulle à côté
      const right = r.left + r.width + 20;
      const left = right + W < vw ? right : r.left - W - 20 > 0 ? r.left - W - 20 : vw / 2 - W / 2;
      return { top: Math.min(Math.max(m, r.top + 40), vh - H - m), left: clampX(left) };
    }
    const below = r.top + r.height + 18;
    const top = below + H < vh ? below : Math.max(m, r.top - H - 18);
    return { top, left: clampX(r.left + r.width / 2 - W / 2) };
  });

  constructor() {
    effect(() => { this.tuto.ready(); this.tuto.index(); this.measure(); });
  }

  @HostListener('window:resize') protected onResize(): void { this.vw.set(window.innerWidth); this.vh.set(window.innerHeight); this.measure(); }

  @HostListener('document:keydown', ['$event']) protected onKey(e: KeyboardEvent): void {
    if (!this.tuto.active()) return;
    const rtl = document.documentElement.dir === 'rtl';
    if (e.key === 'Escape') this.tuto.finish();
    else if (e.key === (rtl ? 'ArrowLeft' : 'ArrowRight')) this.tuto.next();
    else if (e.key === (rtl ? 'ArrowRight' : 'ArrowLeft')) this.tuto.prev();
    else return;
    e.preventDefault();
  }

  private measure(): void {
    const sel = this.tuto.step()?.target;
    const el = sel ? document.querySelector<HTMLElement>(sel) : null;
    if (!el) { this.rect.set(null); return; }
    el.scrollIntoView({ block: 'nearest', inline: 'nearest' });
    const b = el.getBoundingClientRect();
    this.rect.set(b.width && b.height ? { top: b.top, left: b.left, width: b.width, height: b.height } : null);
  }
}
