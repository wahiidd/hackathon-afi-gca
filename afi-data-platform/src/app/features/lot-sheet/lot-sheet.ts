import { I18nService } from '../../core/services/i18n.service';
import { DatePipe, DecimalPipe } from '@angular/common';
import { Component, computed, effect, inject, input, output, signal } from '@angular/core';
import { DataPlatformService, LotDetails } from '../../core/services/data-platform.service';
import { AccountService } from '../../core/services/account.service';
import { AcquisitionService } from '../acquisition/services/acquisition.service';

/**
 * Fiche d'un lot, ouverte au clic sur un lot (plan 2D ou vue 3D).
 * Tous les chiffres viennent de l'outil `lot_details` de la plateforme de données, avec leur source.
 */
const ACTIVITIES: Record<string, string> = {
  oil_mill: 'huilerie', concrete_plant: 'centrale à béton', storage: 'entreposage', commerce: 'commerce',
  quarry: 'carrière', scrap_waste: 'ferraille et déchets', tannery: 'tannerie', vehicle_repair: 'réparation automobile',
  housing: 'logement',
};

@Component({
  selector: 'app-lot-sheet',
  imports: [DecimalPipe, DatePipe],
  template: `
    <aside class="lot-sheet glass" [attr.aria-label]="i18n.tr('Fiche du lot')">
      <header class="ls-head">
        <div>
          <span class="eyebrow">{{ d()?.lot?.zone_name_fr ?? i18n.tr('Lot') }}</span>
          <h3>{{ i18n.tr('Lot') }} {{ lotNum() }}</h3>
        </div>
        <button class="ls-close" type="button" [attr.aria-label]="i18n.tr('Fermer la fiche')" (click)="closed.emit()">✕</button>
      </header>

      @if (error()) {
        <p class="card-hint">{{ error() }}</p>
      } @else if (!d()) {
        <div class="ls-loading"><span class="map-spinner dark"></span>{{ i18n.tr('Chargement de la fiche…') }}</div>
      } @else {
        @let lot = d()!.lot;
        <div class="ls-chips">
          @if (d()!.auction) {
            <span class="chip chip-auction">{{ i18n.tr('Aux enchères') }}</span>
          } @else if (lot.available) {
            <span class="chip chip-free">{{ i18n.tr('Disponible') }}</span>
          } @else {
            <span class="chip chip-taken">{{ i18n.tr('Attribué') }}</span>
          }
          @if (lot.regional_dev) { <span class="chip chip-aid">{{ i18n.tr('Développement régional') }}</span> }
        </div>

        @if (photos().length) {
          <figure class="ls-photos">
            <img [src]="photos()[photoIdx()]" [alt]="i18n.tr('Photo du lot')" loading="lazy">
            @if (photos().length > 1) {
              <button type="button" class="ls-nav" (click)="photoIdx.set((photoIdx() + 1) % photos().length)">›</button>
            }
            <figcaption>{{ i18n.tr('Photo AFI du constat du {d}', { d: (photoDate() | date:'d MMM y') ?? '—' }) }}</figcaption>
          </figure>
        }

        <div class="ls-facts">
          <div class="stat"><b>{{ area() ? (area() | number:'1.0-0') : '—' }}</b><small>{{ i18n.tr('m²') }}</small></div>
          <div class="stat"><b>{{ lot.price_m2 ? (lot.price_m2 | number:'1.0-0') : '—' }}</b><small>{{ i18n.tr('TND/m² (zone)') }}</small></div>
          <div class="stat wide">
            <b>{{ lot.indicative_price_tnd ? '≈ ' + (lot.indicative_price_tnd | number:'1.0-0') : '—' }}</b>
            <small>{{ i18n.tr('TND · prix indicatif (prix de zone × surface)') }}</small>
          </div>
        </div>

        @if (d()!.auction; as a) {
          <section class="ls-block auction">
            <h4>{{ i18n.tr('Vente aux enchères') }}</h4>
            @if (a.reserve_price) {
              <p><span>{{ i18n.tr('Mise à prix') }}</span><b>{{ a.reserve_price | number:'1.0-0' }} {{ i18n.tr('TND') }}</b></p>
              <p><span>{{ i18n.tr('Prix d’ouverture') }}</span><b>{{ a.opening_price_m2 | number:'1.0-0' }} {{ i18n.tr('TND/m²') }}</b></p>
              <p><span>{{ i18n.tr('Garantie') }}</span><b>{{ a.deposit | number:'1.0-0' }} {{ i18n.tr('TND') }}</b></p>
              <p><span>{{ i18n.tr('Dépôt avant le') }}</span><b>{{ a.deposit_deadline | date:'d MMM y' }}</b></p>
              <p><span>{{ i18n.tr('Vente') }}</span><b>{{ a.start_date | date:'d MMM' }} → {{ a.end_date | date:'d MMM y' }}</b></p>
            } @else {
              <p class="card-hint">{{ i18n.tr('Annoncé par l’AFI, date et mise à prix pas encore publiées.') }}</p>
            }
          </section>
        }

        @if (lot.project_sector) {
          <p class="ls-line"><span>{{ i18n.tr('Secteur du lot') }}</span><b>{{ lot.project_sector }}</b></p>
        }

        <section class="ls-block">
          <h4>{{ i18n.tr('Règles de la zone') }}</h4>
          @if (!lot.has_zone_spec) {
            <p class="card-hint">{{ i18n.tr('Pas de cahier des charges disponible pour cette zone : interdictions et délais inconnus.') }}</p>
          } @else {
            @if (urban(); as u) {
              <p class="ls-line"><span>{{ i18n.tr('COS · hauteur') }}</span><b>{{ u.cos ?? '—' }} · {{ u.height ?? '—' }}</b></p>
            }
            @for (r of deadlines(); track $index) {
              <p class="ls-rule">⏱ {{ rule(r.summary) }} @if (!r.verified) { <em>{{ i18n.tr('à vérifier') }}</em> }</p>
            }
            @if (bans().length) {
              <details>
                <summary>{{ bans().length }} {{ i18n.tr('activité(s) interdite(s)') }}</summary>
                @for (r of bans(); track $index) { <p class="ls-rule">⛔ {{ rule(r.summary) }} @if (!r.verified) { <em>{{ i18n.tr('à vérifier') }}</em> }</p> }
              </details>
            }
          }
        </section>

        <div class="ls-actions">
          <button class="pill primary" type="button" (click)="show3d.emit()">{{ i18n.tr('🏗 Voir en 3D avec un bâtiment') }}</button>
          @if (d()!.lot.available || d()!.auction) {
            <button class="pill primary" type="button" [disabled]="account.hasRequested(code(), lotNum())" (click)="requestLot()">
              {{ i18n.tr(account.hasRequested(code(), lotNum()) ? 'Demande déposée (démonstration)' : '📝 Demander l’acquisition de ce lot') }}
            </button>
          }
          <button class="pill" type="button" (click)="walk.emit()">{{ i18n.tr('🎮 Visite à pied ici') }}</button>
        </div>

        <p class="fine">
          {{ i18n.tr('Sources : données de l’AFI (export du') }} {{ asOf() | date:'d MMM y' }}{{ i18n.tr('), cahier de la zone (OCR), enchères publiées sur carte.afi.nat.tn. Le propriétaire n’est jamais affiché.') }}
        </p>
      }
    </aside>
  `,
})
export class LotSheet {
  protected readonly i18n = inject(I18nService);
  readonly code = input.required<string>();
  readonly lotNum = input.required<string>();
  readonly closed = output<void>();
  readonly show3d = output<void>();
  readonly walk = output<void>();

  private readonly api = inject(DataPlatformService);
  protected readonly account = inject(AccountService);
  private readonly acquisition = inject(AcquisitionService);
  protected readonly photos = signal<string[]>([]);
  protected readonly photoDate = signal<string | null>(null);
  protected readonly photoIdx = signal(0);
  protected readonly d = signal<LotDetails | null>(null);
  protected readonly error = signal('');
  protected readonly asOf = signal<string | null>(null);

  protected readonly area = computed(() => {
    const l = this.d()?.lot;
    return l ? Number(l.area_lotted_m2 ?? l.shape_area_m2) || null : null;
  });
  protected readonly urban = computed(() => {
    const p = this.d()?.rules.find((r) => r.kind === 'zone_urbanism')?.params as Record<string, string> | undefined;
    return p ? { cos: p['cos'], height: p['height'] } : null;
  });
  protected readonly deadlines = computed(() => (this.d()?.rules ?? []).filter((r) => r.kind === 'zone_obligation').slice(0, 2));
  protected readonly bans = computed(() => (this.d()?.rules ?? []).filter((r) => r.kind === 'zone_ban'));

  /** Demande d'acquisition : ouvre le formulaire avec ce lot déjà renseigné. */
  protected requestLot(): void {
    void this.acquisition.startFromLot(this.code(), this.lotNum());
  }

  /** Les règles sont stockées en français dans la base : on traduit les formules connues et les codes d'activité. */
  protected rule(summary: string): string {
    const tr = (t: string, v?: Record<string, string | number>) => this.i18n.tr(t, v);
    let m = summary.match(/^Construction dans (\d+) mois$/);
    if (m) return tr('Construction dans {n} mois', { n: m[1] });
    m = summary.match(/^Clôture dans (\d+) mois$/);
    if (m) return tr('Clôture dans {n} mois', { n: m[1] });
    m = summary.match(/^Activité interdite : ([a-z_]+)\s*(.*)$/);
    if (m) {
      const sub = m[2].match(/^\(sous-zones (.+)\)$/);
      const rest = !m[2] ? '' : sub ? tr(' (sous-zones {z})', { z: sub[1] }) : tr(' ' + m[2]);
      return tr('Activité interdite : {a}{rest}', { a: tr(ACTIVITIES[m[1]] ?? m[1]), rest });
    }
    return summary;
  }

  constructor() {
    effect((onCleanup) => {
      const code = this.code();
      const lot = this.lotNum();
      this.d.set(null);
      this.error.set('');
      const sub = this.api.lotDetails(code, lot).subscribe({
        next: (res) => {
          this.d.set(res.data);
          this.asOf.set(res.sources.find((s) => s.source_id === 'afi_dump')?.data_as_of ?? null);
        },
        error: () => this.error.set(this.i18n.tr('Fiche indisponible pour ce lot (plateforme de données injoignable ?).')),
      });
      this.photos.set([]);
      this.photoIdx.set(0);
      const ph = this.api.lotPhotos(code, lot).subscribe({ next: (r) => { this.photos.set(r.data.photos); this.photoDate.set(r.data.constat_date); }, error: () => {} });
      onCleanup(() => { sub.unsubscribe(); ph.unsubscribe(); });
    });
  }
}
