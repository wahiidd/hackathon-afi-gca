import { DecimalPipe } from '@angular/common';
import { Component, computed, effect, inject, input, signal } from '@angular/core';
import { DataPlatformService, ZoneIndicators } from '../../core/services/data-platform.service';
import { I18nService } from '../../core/services/i18n.service';
import { ZonePhoto, ZonePhotoService } from '../../core/services/zone-photo.service';

/** Onglet « Indicateurs » : chiffres de la zone publiés par l'AFI, et indicateurs INS du gouvernorat. */
@Component({
  selector: 'app-zone-indicators',
  imports: [DecimalPipe],
  template: `
    <section class="zi">
      <header class="zi-head">
        @if (photo(); as p) {
          <a class="zi-photo" [href]="p.page" target="_blank" rel="noopener" [title]="i18n.tr('Photo : {credit} — {title}', { credit: p.credit, title: p.title })">
            <img [src]="p.url" [alt]="p.title" loading="lazy"><small>© {{ p.credit }}</small>
          </a>
        }
        <div class="zi-tabs">
          <button type="button" [class.on]="tab() === 'zone'" (click)="tab.set('zone')">{{ i18n.tr('Indicateur Zone') }}</button>
          <button type="button" [class.on]="tab() === 'gov'" (click)="tab.set('gov')">{{ i18n.tr('Indicateur Gouvernorat') }}</button>
        </div>
      </header>

      @if (!data()) {
        <p class="zi-empty">{{ i18n.tr(error() || 'Chargement des indicateurs…') }}</p>
      } @else if (tab() === 'zone') {
        @if (data()!.zone; as z) {
          <h3 class="zi-title">{{ i18n.tr('Indicateurs zone') }} — {{ zoneName() }}</h3>
          <div class="zi-kpis">
            @for (k of kpis(); track k.label) {
              <div class="zi-kpi"><b>{{ k.value | number:'1.0-0' }}</b><small>{{ i18n.tr(k.label) }}</small></div>
            }
          </div>
          <div class="zi-grid">
            <article class="zi-card">
              <h4>{{ i18n.tr('État de vente des lots') }} <small>{{ z.total_lots }} {{ i18n.tr('lots') }}</small></h4>
              <div class="zi-bars">
                @for (b of sales(); track b.label) {
                  <div class="zi-col"><span class="v">{{ b.count }}</span><i [style.height.%]="b.h" [style.background]="b.color"></i><span class="l">{{ i18n.tr(b.label) }}</span></div>
                }
              </div>
            </article>
            <article class="zi-card">
              <h4>{{ i18n.tr('État des terrains') }}</h4>
              <div class="zi-bars">
                @for (b of land(); track b.label) {
                  <div class="zi-col"><span class="v">{{ b.count }}</span><i [style.height.%]="b.h" [style.background]="b.color"></i><span class="l">{{ i18n.tr(b.label) }}</span></div>
                }
              </div>
            </article>
            <article class="zi-card">
              <h4>{{ i18n.tr('Occupation') }}</h4>
              @for (o of z.occupation; track o.label) {
                <div class="zi-row"><span>{{ i18n.tr(o.label) }}</span><div class="zi-track"><i [style.width.%]="o.pct"></i></div><b>{{ o.pct }} %</b></div>
              }
              @if (z.disponibilite; as d) {
                <p class="zi-note">{{ i18n.tr('Disponibilité') }} : <b>{{ d.pct | number:'1.0-1' }} %</b> ({{ d.disponibles }} {{ i18n.tr('disponibles') }}, {{ d.reserves }} {{ i18n.tr('réservés') }})</p>
              }
            </article>
            <article class="zi-card">
              <h4>{{ i18n.tr('Répartition par superficie') }}</h4>
              @for (o of z.repartition_superficie; track o.label) {
                <div class="zi-row"><span>{{ o.label }}</span><div class="zi-track"><i class="alt" [style.width.%]="o.pct"></i></div><b>{{ o.count }}</b></div>
              }
            </article>
            <article class="zi-card wide">
              <h4>{{ i18n.tr('Transactions par année') }} <small>TND</small></h4>
              @if (z.transactions_par_annee.length) {
                <div class="zi-bars">
                  @for (t of tx(); track t.annee) {
                    <div class="zi-col"><span class="v">{{ t.montant | number:'1.0-0' }}</span><i [style.height.%]="t.h" style="background:#0a6fa9"></i><span class="l">{{ t.annee }}</span></div>
                  }
                </div>
              } @else { <p class="zi-empty">{{ i18n.tr('Aucune transaction publiée.') }}</p> }
            </article>
          </div>
          <p class="zi-source">{{ i18n.tr('Source : carte officielle de l’AFI, mise à jour le {d}.', { d: z.derniere_maj ?? '—' }) }}</p>
        } @else {
          <p class="zi-empty">{{ i18n.tr('L’AFI ne publie pas d’indicateurs pour cette zone.') }}</p>
        }
      } @else {
        <h3 class="zi-title">{{ i18n.tr('Indicateurs gouvernorat') }} — {{ data()!.governorate }}</h3>
        @if (data()!.governorate_indicators.length) {
          <div class="zi-kpis">
            @for (g of data()!.governorate_indicators; track g.code) {
              <div class="zi-kpi">
                <b>{{ g.value | number:(g.code === 'unemployment_rate' ? '1.1-1' : '1.0-0') }}{{ g.code === 'unemployment_rate' ? ' %' : '' }}</b>
                <small>{{ i18n.tr(GOV[g.code] ?? g.label) }} ({{ g.period }}){{ g.code === 'active_population' || g.code === 'employed_population' ? ' · ' + i18n.tr('milliers') : '' }}</small>
              </div>
            }
          </div>
          <p class="zi-source">{{ i18n.tr('Source : INS (portail de données). Le taux de chômage est calculé par nous à partir de la population active et occupée.') }}</p>
        } @else { <p class="zi-empty">{{ i18n.tr('Indicateurs INS non chargés pour ce gouvernorat.') }}</p> }
      }
    </section>
  `,
  styles: [`
    :host { position: absolute; inset: 112px 14px 14px 14px; z-index: 11; display: block; }
    .zi { height: 100%; overflow-y: auto; background: #f7fafc; border-radius: 16px; border: 1px solid #dbe5ec; padding: 0 0 14px; }
    .zi-head { position: sticky; top: 0; z-index: 1; display: flex; align-items: center; gap: 12px; padding: 12px 14px; background: linear-gradient(90deg, #0d4f63, #0a6fa9); border-radius: 16px 16px 0 0; }
    .zi-photo { position: relative; width: 120px; height: 58px; border-radius: 10px; overflow: hidden; flex: none; }
    .zi-photo img { width: 100%; height: 100%; object-fit: cover; }
    .zi-photo small { position: absolute; left: 4px; bottom: 2px; color: #fff; font-size: 9px; text-shadow: 0 1px 2px #000; }
    .zi-tabs { margin-left: auto; display: inline-flex; background: rgba(255,255,255,0.15); border-radius: 10px; padding: 3px; }
    .zi-tabs button { border: 0; background: transparent; color: #fff; font: 700 13px/1 inherit; padding: 9px 14px; border-radius: 8px; cursor: pointer; }
    .zi-tabs button.on { background: #fff; color: #0d4f63; }
    .zi-title { margin: 14px 16px 10px; font-size: 14px; letter-spacing: 0.04em; text-transform: uppercase; color: #0d4f63; }
    .zi-kpis { display: grid; grid-template-columns: repeat(auto-fit, minmax(130px, 1fr)); gap: 8px; margin: 0 14px 12px; }
    .zi-kpi { background: #fff; border: 1px solid #e3ebf0; border-radius: 12px; padding: 10px 12px; display: grid; gap: 2px; }
    .zi-kpi b { font-size: 18px; color: #0d2f47; }
    .zi-kpi small { color: #5b6b78; font-size: 11.5px; }
    .zi-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 10px; margin: 0 14px; }
    .zi-card { background: #fff; border: 1px solid #e3ebf0; border-left: 4px solid #0a6fa9; border-radius: 12px; padding: 12px 14px; }
    .zi-card.wide { grid-column: 1 / -1; }
    .zi-card h4 { margin: 0 0 10px; font-size: 13.5px; color: #0d2f47; display: flex; gap: 8px; align-items: baseline; }
    .zi-card h4 small { color: #6b7c88; font-weight: 500; }
    .zi-bars { display: flex; align-items: flex-end; gap: 12px; height: 170px; padding-top: 18px; }
    .zi-col { flex: 1; display: flex; flex-direction: column; align-items: center; justify-content: flex-end; height: 100%; gap: 4px; min-width: 0; }
    .zi-col i { width: 70%; max-width: 56px; min-height: 4px; border-radius: 6px 6px 2px 2px; }
    .zi-col .v { font-weight: 700; font-size: 12.5px; color: #0d2f47; }
    .zi-col .l { font-size: 11px; color: #4d6575; text-align: center; line-height: 1.2; }
    .zi-row { display: grid; grid-template-columns: 1fr 2fr auto; align-items: center; gap: 8px; margin: 6px 0; font-size: 12px; color: #2c4556; }
    .zi-track { height: 8px; background: #eef2f6; border-radius: 99px; overflow: hidden; }
    .zi-track i { display: block; height: 100%; background: #008d36; border-radius: 99px; }
    .zi-track i.alt { background: #ce651b; }
    .zi-note { margin: 8px 0 0; font-size: 12px; color: #4d6575; }
    .zi-source { margin: 12px 16px 0; font-size: 11.5px; color: #6b7c88; }
    .zi-empty { margin: 24px 16px; color: #5b6b78; }
    @media (max-width: 760px) { :host { inset: 150px 8px 8px 8px; } .zi-photo { display: none; } }
  `],
})
export class ZoneIndicatorsPanel {
  readonly code = input.required<string>();
  readonly zoneName = input<string>('');
  readonly governorate = input<string>('');
  protected readonly i18n = inject(I18nService);
  private readonly api = inject(DataPlatformService);
  private readonly photos = inject(ZonePhotoService);

  protected readonly tab = signal<'zone' | 'gov'>('zone');
  protected readonly data = signal<ZoneIndicators | null>(null);
  protected readonly error = signal('');
  protected readonly photo = signal<ZonePhoto | null>(null);
  protected readonly GOV: Record<string, string> = {
    population: 'Population', active_population: 'Population active', employed_population: 'Population occupée',
    unemployment_rate: 'Taux de chômage',
  };

  private static readonly SALES: Record<string, [string, string]> = {
    disponible: ['Disponible', '#16a34a'], vendu: ['Vendu', '#dc2626'], encheres: ['Mis aux enchères', '#7c3aed'],
    non_disponible: ['Non disponible', '#94a3b8'],
  };
  private static readonly LAND = ['#0a6fa9', '#f59e0b', '#16a34a', '#dc2626', '#8b5cf6', '#0891b2'];

  protected readonly kpis = computed(() => {
    const k = this.data()?.zone?.indicateurs_cles ?? {};
    return [
      { label: 'Surface totale (m²)', value: k['surface_totale'] }, { label: 'Nombre total de lots', value: k['nombre_total_lots'] },
      { label: 'Lots viabilisés', value: k['lots_viabilises'] }, { label: 'Entreprises', value: k['nombre_entreprises'] },
      { label: 'Investissement total (TND)', value: k['investissement_total'] }, { label: 'Emplois directs', value: k['emplois_directs'] },
    ].filter((x) => x.value != null);
  });
  protected readonly sales = computed(() => this.bars((this.data()?.zone?.etat_vente ?? []).map((s) => ({
    label: ZoneIndicatorsPanel.SALES[s.cle]?.[0] ?? s.cle, count: s.count, color: ZoneIndicatorsPanel.SALES[s.cle]?.[1] ?? '#64748b' }))));
  protected readonly land = computed(() => this.bars((this.data()?.zone?.etat_terrain ?? []).map((s, i) => ({
    label: s.label, count: s.count, color: ZoneIndicatorsPanel.LAND[i % ZoneIndicatorsPanel.LAND.length] }))));
  protected readonly tx = computed(() => {
    const t = this.data()?.zone?.transactions_par_annee ?? [];
    const max = Math.max(1, ...t.map((x) => x.montant));
    return t.map((x) => ({ ...x, h: (x.montant / max) * 85 }));
  });

  constructor() {
    effect((onCleanup) => {
      const code = this.code();
      this.data.set(null);
      this.error.set('');
      const sub = this.api.zoneIndicators(code).subscribe({
        next: (r) => this.data.set(r.data),
        error: () => this.error.set('Indicateurs indisponibles (plateforme de données injoignable ?).'),
      });
      onCleanup(() => sub.unsubscribe());
    });
    effect(() => { void this.photos.get(this.governorate()).then((p) => this.photo.set(p)); });
  }

  private bars(items: Array<{ label: string; count: number; color: string }>) {
    const max = Math.max(1, ...items.map((i) => i.count));
    return items.map((i) => ({ ...i, h: (i.count / max) * 85 }));
  }
}
