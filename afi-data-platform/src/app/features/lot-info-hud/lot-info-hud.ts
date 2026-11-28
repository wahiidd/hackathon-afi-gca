import { Component, computed, effect, inject, input, output, signal } from '@angular/core';
import { DatePipe, DecimalPipe } from '@angular/common';
import { I18nService } from '../../core/services/i18n.service';
import { DataPlatformService, LotDetails } from '../../core/services/data-platform.service';

/**
 * Fiche détaillée d'un lot en vue 3D (touche I) : superficie, statut, prix de zone, prix indicatif, secteur,
 * urbanisme (COS, hauteur), délais et enchère. Données de l'outil lot_details, mises en cache.
 */
const cache = new Map<string, LotDetails | null>();

@Component({
  selector: 'app-lot-info-hud',
  imports: [DecimalPipe, DatePipe],
  template: `
    <aside class="lot-hud glass" role="region" [attr.aria-label]="i18n.tr('Détails du lot')">
      <header>
        <div><span class="eyebrow">{{ i18n.tr(hovered() ? 'Lot survolé' : 'Lot sélectionné') }}</span><h4>{{ i18n.tr('Lot {n}', { n: lot() }) }}</h4></div>
        <kbd title="I">I</kbd>
        <button type="button" class="ls-close" (click)="closed.emit()" [attr.aria-label]="i18n.tr('Fermer')">✕</button>
      </header>
      @if (d(); as x) {
        @let l = x.lot;
        <span class="chip" [class.chip-free]="l.available && !x.auction" [class.chip-auction]="!!x.auction" [class.chip-taken]="!l.available && !x.auction">
          {{ i18n.tr(x.auction ? 'Aux enchères' : l.available ? 'Disponible' : 'Attribué') }}</span>
        <dl>
          <dt>{{ i18n.tr('Superficie') }}</dt><dd>{{ area(x) ? (area(x) | number:'1.0-0') + ' m²' : '—' }}</dd>
          <dt>{{ i18n.tr('Prix de la zone') }}</dt><dd>{{ l.price_m2 ? (l.price_m2 | number:'1.0-0') + ' ' + i18n.tr('TND/m²') : i18n.tr('Non publié') }}</dd>
          <dt>{{ i18n.tr('Prix indicatif') }}</dt><dd>{{ l.indicative_price_tnd ? '≈ ' + (l.indicative_price_tnd | number:'1.0-0') + ' ' + i18n.tr('TND') : '—' }}</dd>
          <dt>{{ i18n.tr('Secteur') }}</dt><dd>{{ l.project_sector || '—' }}</dd>
          @if (urban(x); as u) { <dt>{{ i18n.tr('COS · hauteur') }}</dt><dd>{{ u }}</dd> }
          @for (r of deadlines(x); track $index) { <dt>{{ i18n.tr('Délai') }}</dt><dd>{{ r }}</dd> }
          @if (x.auction?.reserve_price) {
            <dt>{{ i18n.tr('Mise à prix') }}</dt><dd>{{ x.auction!.reserve_price | number:'1.0-0' }} {{ i18n.tr('TND') }}</dd>
            <dt>{{ i18n.tr('Dépôt avant le') }}</dt><dd>{{ x.auction!.deposit_deadline | date:'d MMM y' }}</dd>
          }
          <dt>{{ i18n.tr('Zone') }}</dt><dd>{{ l.zone_name_fr }}@if (l.regional_dev) { · {{ i18n.tr('dév. régional') }} }</dd>
        </dl>
        <p class="fine">{{ i18n.tr('Prix indicatif = prix de la zone × surface. Règles issues du cahier des charges (OCR), à vérifier.') }}</p>
      } @else if (d() === null) {
        <p class="card-hint">{{ i18n.tr('Détails indisponibles pour ce lot.') }}</p>
      } @else {
        <div class="ls-loading"><span class="map-spinner dark"></span>{{ i18n.tr('Chargement…') }}</div>
      }
    </aside>
  `,
})
export class LotInfoHud {
  readonly code = input.required<string>();
  readonly lot = input.required<string>();
  readonly hovered = input(false);
  readonly closed = output<void>();
  protected readonly i18n = inject(I18nService);
  private readonly api = inject(DataPlatformService);
  /** undefined = chargement ; null = indisponible. */
  protected readonly d = signal<LotDetails | null | undefined>(undefined);
  private readonly key = computed(() => `${this.code()}:${this.lot()}`);

  constructor() {
    effect((onCleanup) => {
      const key = this.key();
      if (cache.has(key)) { this.d.set(cache.get(key)!); return; }
      this.d.set(undefined);
      const sub = this.api.lotDetails(this.code(), this.lot()).subscribe({
        next: (r) => { cache.set(key, r.data); if (this.key() === key) this.d.set(r.data); },
        error: () => { cache.set(key, null); if (this.key() === key) this.d.set(null); },
      });
      onCleanup(() => sub.unsubscribe());
    });
  }

  protected area(x: LotDetails): number | null { return Number(x.lot.area_lotted_m2 ?? x.lot.shape_area_m2) || null; }
  protected urban(x: LotDetails): string | null {
    const p = x.rules.find((r) => r.kind === 'zone_urbanism')?.params as Record<string, string> | undefined;
    return p && (p['cos'] || p['height']) ? `${p['cos'] ?? '—'} · ${p['height'] ?? '—'}` : null;
  }
  protected deadlines(x: LotDetails): string[] {
    return x.rules.filter((r) => r.kind === 'zone_obligation').slice(0, 2)
      .map((r) => r.summary.replace(/^Construction dans (\d+) mois$/, (_, n) => this.i18n.tr('Construction dans {n} mois', { n }))
        .replace(/^Clôture dans (\d+) mois$/, (_, n) => this.i18n.tr('Clôture dans {n} mois', { n })));
  }
}
