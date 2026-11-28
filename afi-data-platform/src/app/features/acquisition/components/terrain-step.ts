import { Component, OnInit, computed, inject, signal } from '@angular/core';
import { DecimalPipe } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { I18nService } from '../../../core/services/i18n.service';
import { AcquisitionService, ZoneData, ZoneLot, ZoneOption } from '../services/acquisition.service';
import { LotPickerMap } from './lot-picker-map';

/**
 * Étape 2 : gouvernorat → zone → lot, par la liste filtrable ou directement sur la carte.
 * Aucune donnée inventée : zones de l'inventaire AFI, lots, surfaces et statuts de la plateforme de données.
 */
@Component({
  selector: 'app-acq-terrain',
  imports: [DecimalPipe, FormsModule, LotPickerMap],
  template: `
    @if (acq.draft().lot; as lot) {
      <section class="acq-recap">
        <header><h3>{{ i18n.tr('Terrain sélectionné') }}</h3>
          <button class="pill" type="button" (click)="change()">{{ i18n.tr('Modifier le choix') }}</button></header>
        <dl class="acq-dl">
          <dt>{{ i18n.tr('Gouvernorat') }}</dt><dd>{{ lot.governorate || '—' }}</dd>
          <dt>{{ i18n.tr('Zone industrielle') }}</dt><dd>{{ lot.zoneName }}</dd>
          <dt>{{ i18n.tr('Référence du lot') }}</dt><dd>{{ i18n.tr('Lot {n}', { n: lot.lotNum }) }}</dd>
          <dt>{{ i18n.tr('Superficie') }}</dt><dd>{{ lot.areaM2 ? (lot.areaM2 | number:'1.0-0') + ' m²' : '—' }}</dd>
          <dt>{{ i18n.tr('Prix au m² (zone)') }}</dt><dd>{{ lot.priceM2 ? (lot.priceM2 | number:'1.0-0') + ' ' + i18n.tr('TND') : i18n.tr('Non publié') }}</dd>
          <dt>{{ i18n.tr('Prix total estimé') }}</dt><dd>{{ lot.indicativePrice ? '≈ ' + (lot.indicativePrice | number:'1.0-0') + ' ' + i18n.tr('TND') : i18n.tr('Non publié') }}</dd>
          <dt>{{ i18n.tr('Statut') }}</dt><dd>{{ i18n.tr(lot.atAuction ? 'Aux enchères' : lot.available ? 'Disponible' : 'Non disponible') }}</dd>
          <dt>{{ i18n.tr('Coordonnées') }}</dt><dd>{{ lot.lat != null ? (lot.lat | number:'1.5-5') + ', ' + (lot.lon | number:'1.5-5') : '—' }}</dd>
        </dl>
        @if (lot.regionalDev) {
          <p class="acq-note">ℹ️ {{ i18n.tr('Zone de développement régional : des avantages peuvent s’appliquer. Taux et conditions à confirmer par l’AFI, aucun avantage n’est appliqué ici.') }}</p>
        }
        <p class="fine">{{ i18n.tr('Le prix total est indicatif (prix de la zone × surface) ; seul l’AFI fixe le prix de vente.') }}</p>
      </section>
    } @else {
      <div class="acq-geo">
        <label class="acq-field">
          <span>{{ i18n.tr('Gouvernorat') }} <em>*</em></span>
          <select [ngModel]="gov()" (ngModelChange)="setGov($event)">
            <option value="">{{ i18n.tr('— Choisir parmi les 24 gouvernorats —') }}</option>
            @for (g of acq.governorates(); track g) { <option [value]="g">{{ g }}</option> }
          </select>
        </label>

        @if (gov()) {
          <h4 class="acq-sub">{{ i18n.tr('Zones industrielles de {g}', { g: gov() }) }}</h4>
          <div class="acq-zones">
            @for (z of acq.zonesOf(gov()); track z.code) {
              <button type="button" class="acq-zone-card" [class.on]="zone()?.code === z.code" (click)="pickZone(z)">
                <b>{{ z.name }}</b>
                <small>{{ z.governorate }} · {{ z.lat | number:'1.3-3' }}, {{ z.lon | number:'1.3-3' }}</small>
                <span class="acq-zone-count" [class.zero]="!z.available">{{ i18n.tr('{n} lot(s) disponible(s) sur {t}', { n: z.available, t: z.total }) }}</span>
              </button>
            } @empty { <p class="acq-empty">{{ i18n.tr('Aucune zone AFI publiée dans ce gouvernorat.') }}</p> }
          </div>
        }

        @if (zone(); as z) {
          @if (loading()) {
            <div class="ls-loading"><span class="map-spinner dark"></span>{{ i18n.tr('Chargement des lots…') }}</div>
          } @else if (loadError()) {
            <p class="acq-err-box">{{ i18n.tr('Lots indisponibles (plateforme de données injoignable ?).') }}</p>
          } @else if (data(); as d) {
            <div class="acq-zone-head">
              <h4>{{ d.details?.name_fr ?? z.name }}</h4>
              <span>{{ i18n.tr('Superficie totale') }} : <b>{{ d.details?.area_total_m2 ? (d.details!.area_total_m2! | number:'1.0-0') + ' m²' : '—' }}</b></span>
              <span>{{ i18n.tr('Prix de la zone') }} : <b>{{ d.details?.price_m2 ? (d.details!.price_m2 | number:'1.0-0') + ' ' + i18n.tr('TND/m²') : i18n.tr('Non publié') }}</b></span>
              <span>{{ i18n.tr('Lots disponibles') }} : <b>{{ d.details?.lots_available ?? z.available }}</b></span>
            </div>

            <div class="acq-lot-layout">
              <div class="acq-map-wrap">
                <app-lot-picker-map [geojson]="d.geojson" [lots]="d.lots" [selected]="focus()?.lotNum ?? null" [center]="[z.lon, z.lat]"
                  [labels]="[i18n.tr('Disponible'), i18n.tr('Aux enchères'), i18n.tr('Non disponible'), i18n.tr('Sélectionné')]"
                  (pick)="focusLot($event)" />
                @if (focus(); as l) {
                  <div class="acq-lot-pop">
                    <header><b>{{ i18n.tr('Lot {n}', { n: l.lotNum }) }}</b><button type="button" class="ls-close" (click)="focus.set(null)">✕</button></header>
                    <p>{{ l.areaM2 ? (l.areaM2 | number:'1.0-0') + ' m²' : '—' }} · {{ l.indicativePrice ? '≈ ' + (l.indicativePrice | number:'1.0-0') + ' ' + i18n.tr('TND') : i18n.tr('prix non publié') }}</p>
                    <p><span class="chip" [class.chip-free]="l.available && !l.atAuction" [class.chip-auction]="l.atAuction" [class.chip-taken]="!l.available && !l.atAuction">
                      {{ i18n.tr(l.atAuction ? 'Aux enchères' : l.available ? 'Disponible' : 'Non disponible') }}</span>
                      @if (l.sector) { <small>{{ l.sector }}</small> }</p>
                    @if (l.available || l.atAuction) {
                      <button class="pill primary" type="button" (click)="choose(z, d, l)">{{ i18n.tr('Sélectionner ce lot') }}</button>
                    } @else {
                      <small class="acq-hint">{{ i18n.tr('Ce lot n’est pas disponible à l’acquisition.') }}</small>
                    }
                  </div>
                }
              </div>

              <div class="acq-lot-list">
                <div class="acq-filters">
                  <input type="search" [placeholder]="i18n.tr('Référence du lot')" [ngModel]="q()" (ngModelChange)="q.set($event)">
                  <input type="number" min="0" [placeholder]="i18n.tr('Surface min (m²)')" [ngModel]="minA()" (ngModelChange)="minA.set($event)">
                  <input type="number" min="0" [placeholder]="i18n.tr('Surface max (m²)')" [ngModel]="maxA()" (ngModelChange)="maxA.set($event)">
                  <input type="number" min="0" [placeholder]="i18n.tr('Prix min (TND)')" [ngModel]="minP()" (ngModelChange)="minP.set($event)">
                  <input type="number" min="0" [placeholder]="i18n.tr('Prix max (TND)')" [ngModel]="maxP()" (ngModelChange)="maxP.set($event)">
                  <select [ngModel]="avail()" (ngModelChange)="avail.set($event)">
                    <option value="open">{{ i18n.tr('Disponibles et enchères') }}</option>
                    <option value="all">{{ i18n.tr('Tous les lots') }}</option>
                  </select>
                </div>
                <p class="acq-count">{{ i18n.tr('{n} lot(s)', { n: filtered().length }) }}</p>
                <ul>
                  @for (l of filtered(); track l.lotNum) {
                    <li [class.on]="focus()?.lotNum === l.lotNum" [class.off]="!l.available && !l.atAuction" (click)="focusLot(l.lotNum)">
                      <b>{{ l.lotNum }}</b>
                      <span>{{ l.areaM2 ? (l.areaM2 | number:'1.0-0') + ' m²' : '—' }}</span>
                      <span>{{ l.indicativePrice ? '≈ ' + (l.indicativePrice | number:'1.0-0') : '—' }}</span>
                      <i [class]="l.atAuction ? 'dot auction' : l.available ? 'dot free' : 'dot taken'"></i>
                    </li>
                  } @empty { <li class="acq-empty">{{ i18n.tr('Aucun lot ne correspond à ces critères.') }}</li> }
                </ul>
              </div>
            </div>
            <p class="fine">{{ i18n.tr('Lots, surfaces et statuts : plateforme de données (export AFI et carte officielle). Prix = prix de la zone × surface, indicatif.') }}</p>
          }
        }
      </div>
    }
  `,
})
export class TerrainStep implements OnInit {
  protected readonly i18n = inject(I18nService);
  protected readonly acq = inject(AcquisitionService);

  protected readonly gov = signal('');
  protected readonly zone = signal<ZoneOption | null>(null);
  protected readonly data = signal<ZoneData | null>(null);
  protected readonly loading = signal(false);
  protected readonly loadError = signal(false);
  protected readonly focus = signal<ZoneLot | null>(null);

  protected readonly q = signal('');
  protected readonly minA = signal<number | null>(null);
  protected readonly maxA = signal<number | null>(null);
  protected readonly minP = signal<number | null>(null);
  protected readonly maxP = signal<number | null>(null);
  protected readonly avail = signal<'open' | 'all'>('open');

  protected readonly filtered = computed(() => {
    const q = this.q().trim().toLowerCase();
    const [a1, a2, p1, p2] = [this.minA(), this.maxA(), this.minP(), this.maxP()];
    return (this.data()?.lots ?? []).filter((l) =>
      (this.avail() === 'all' || l.available || l.atAuction)
      && (!q || l.lotNum.toLowerCase().includes(q))
      && (a1 == null || (l.areaM2 ?? 0) >= a1) && (a2 == null || (l.areaM2 ?? Infinity) <= a2)
      && (p1 == null || (l.indicativePrice ?? 0) >= p1) && (p2 == null || (l.indicativePrice ?? Infinity) <= p2));
  });

  ngOnInit(): void {
    // Reprise : gouvernorat de résidence ou dernier choix comme point de départ.
    const g = this.acq.draft().lot?.governorate || '';
    if (g) this.gov.set(g);
  }

  protected setGov(g: string): void {
    this.gov.set(g);
    this.zone.set(null);
    this.data.set(null);
    this.focus.set(null);
  }

  protected async pickZone(z: ZoneOption): Promise<void> {
    this.zone.set(z);
    this.focus.set(null);
    this.data.set(null);
    this.loadError.set(false);
    this.loading.set(true);
    try { this.data.set(await this.acq.loadZone(z.code)); } catch { this.loadError.set(true); } finally { this.loading.set(false); }
  }

  protected focusLot(num: string): void {
    this.focus.set(this.data()?.lots.find((l) => l.lotNum === num) ?? null);
  }

  protected choose(z: ZoneOption, d: ZoneData, l: ZoneLot): void {
    this.acq.selectLot(this.acq.toSelected(z, d, l));
  }

  protected change(): void {
    const lot = this.acq.draft().lot;
    this.acq.selectLot(null);
    if (lot) {
      this.gov.set(lot.governorate);
      const z = this.acq.zones().find((x) => x.code === lot.codeZone);
      if (z) void this.pickZone(z).then(() => this.focusLot(lot.lotNum));
    }
  }
}
