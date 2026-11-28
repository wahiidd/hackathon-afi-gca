import { Component, ElementRef, OnDestroy, afterNextRender, effect, inject, input, output, untracked, viewChild } from '@angular/core';
import * as maplibregl from 'maplibre-gl';
import { MapConfigService } from '../../../core/services/map-config.service';
import { MAPTILER_STYLE, OSM_STYLE } from '../../../core/map/base-style';
import type { LotCollection } from '../../../core/services/data-platform.service';
import type { ZoneLot } from '../services/acquisition.service';

/**
 * Petite carte de sélection : lots de la zone colorés selon leur statut réel (plateforme de données).
 * Un clic sur un lot l'envoie au parent, qui affiche sa fiche et le bouton « Sélectionner ce lot ».
 */
@Component({
  selector: 'app-lot-picker-map',
  template: `<div #el class="acq-map"></div>
    <div class="acq-map-legend">
      <span><i class="lg-free"></i>{{ labels()[0] }}</span><span><i class="lg-auction"></i>{{ labels()[1] }}</span>
      <span><i class="lg-taken"></i>{{ labels()[2] }}</span><span><i class="lg-sel"></i>{{ labels()[3] }}</span>
    </div>`,
})
export class LotPickerMap implements OnDestroy {
  readonly geojson = input<LotCollection | null>(null);
  readonly lots = input<ZoneLot[]>([]);
  readonly selected = input<string | null>(null);
  readonly center = input<[number, number] | null>(null);
  readonly labels = input<string[]>(['Disponible', 'Aux enchères', 'Non disponible', 'Sélectionné']);
  readonly pick = output<string>();

  private readonly el = viewChild.required<ElementRef<HTMLDivElement>>('el');
  private readonly cfg = inject(MapConfigService);
  private map?: maplibregl.Map;
  private loaded = false;

  constructor() {
    afterNextRender(() => {
      const key = this.cfg.key().trim();
      this.map = new maplibregl.Map({
        container: this.el().nativeElement,
        style: key ? `${MAPTILER_STYLE}?key=${encodeURIComponent(key)}` : OSM_STYLE,
        center: this.center() ?? [9.7, 34.5], zoom: this.center() ? 14 : 5.6, attributionControl: { compact: true },
      });
      this.map.addControl(new maplibregl.NavigationControl({ showCompass: false }), 'top-right');
      this.map.on('load', () => { this.loaded = true; this.render(true); });
      this.map.on('click', 'acq-lots-fill', (e) => {
        const n = e.features?.[0]?.properties?.['lotNum'];
        if (n != null) this.pick.emit(String(n));
      });
      this.map.on('mouseenter', 'acq-lots-fill', () => this.map!.getCanvas().style.cursor = 'pointer');
      this.map.on('mouseleave', 'acq-lots-fill', () => this.map!.getCanvas().style.cursor = '');
    });
    effect(() => { this.geojson(); this.lots(); untracked(() => this.render(true)); });
    effect(() => {
      const sel = this.selected();
      if (this.loaded && this.map?.getLayer('acq-lots-sel')) this.map.setFilter('acq-lots-sel', ['==', ['get', 'lotNum'], sel ?? '__none__']);
    });
  }

  private render(fit = false): void {
    const map = this.map;
    const fc = this.geojson();
    if (!map || !this.loaded) return;
    const status = new Map(this.lots().map((l) => [l.lotNum, l.atAuction ? 'auction' : l.available ? 'free' : 'taken']));
    const data = {
      type: 'FeatureCollection' as const,
      features: (fc?.features ?? [])
        .filter((f) => f.geometry && (f.geometry.type === 'Polygon' || f.geometry.type === 'MultiPolygon'))
        .map((f) => {
          const n = String(f.properties.lot_num ?? '');
          return { ...f, properties: { lotNum: n, status: status.get(n) ?? 'taken' } };
        }),
    };
    const src = map.getSource('acq-lots') as maplibregl.GeoJSONSource | undefined;
    if (src) src.setData(data as never);
    else {
      map.addSource('acq-lots', { type: 'geojson', data: data as never });
      map.addLayer({ id: 'acq-lots-fill', type: 'fill', source: 'acq-lots', paint: {
        'fill-color': ['match', ['get', 'status'], 'free', '#16a34a', 'auction', '#ea580c', '#94a3b8'],
        'fill-opacity': ['match', ['get', 'status'], 'taken', 0.35, 0.55] } });
      map.addLayer({ id: 'acq-lots-line', type: 'line', source: 'acq-lots', paint: { 'line-color': '#0f172a', 'line-width': 0.6, 'line-opacity': 0.6 } });
      map.addLayer({ id: 'acq-lots-sel', type: 'line', source: 'acq-lots', filter: ['==', ['get', 'lotNum'], this.selected() ?? '__none__'],
        paint: { 'line-color': '#0a6fa9', 'line-width': 4 } });
      map.addLayer({ id: 'acq-lots-label', type: 'symbol', source: 'acq-lots', minzoom: 15,
        layout: { 'text-field': ['get', 'lotNum'], 'text-size': 11 }, paint: { 'text-halo-color': '#fff', 'text-halo-width': 1.2 } });
    }
    if (fit && data.features.length) {
      const b = new maplibregl.LngLatBounds();
      for (const f of data.features) {
        const polys = f.geometry.type === 'Polygon' ? [f.geometry.coordinates] : f.geometry.coordinates;
        for (const p of polys) for (const [x, y] of p[0]) b.extend([x, y]);
      }
      map.fitBounds(b, { padding: 30, duration: 600, maxZoom: 17 });
    } else if (fit && this.center()) map.jumpTo({ center: this.center()!, zoom: 13 });
  }

  ngOnDestroy(): void { this.map?.remove(); }
}
