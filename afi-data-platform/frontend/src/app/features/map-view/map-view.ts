import { Component, ElementRef, OnDestroy, afterNextRender, computed, effect, inject, signal, untracked, viewChild } from '@angular/core';
import * as maplibregl from 'maplibre-gl';
import { ZoneRecord } from '../../core/models/inventory.model';
import { I18nService } from '../../core/services/i18n.service';
import { InventoryService } from '../../core/services/inventory.service';
import { MapActionsService } from '../../core/services/map-actions.service';
import { ZoneExplorer } from '../zone-explorer/zone-explorer';
import { MapConfigService } from '../../core/services/map-config.service';
import { UiStateService } from '../../core/services/ui-state.service';
import { ZoneFilterService } from '../../core/services/zone-filter.service';

const TUNISIA_CENTER_LIMITS = { west: 7.35, south: 30.15, east: 11.65, north: 37.6 };
const OVERVIEW_BOUNDS: maplibregl.LngLatBoundsLike = [[2, 28], [17, 38.5]];
const MAP_CENTER: [number, number] = [9.5, 33.25];
const OVERVIEW_MAX_ZOOM = 4.8;
const MIN_ZOOM = 3;
const MAP_STYLE = 'https://api.maptiler.com/maps/streets-v2/style.json';
/** Fond gratuit sans clé (OpenFreeMap), utilisé tant qu'aucune clé MapTiler n'est configurée. */
const FREE_STYLE = 'https://tiles.openfreemap.org/styles/positron';
const RTL_TEXT_PLUGIN = 'https://unpkg.com/@mapbox/mapbox-gl-rtl-text@0.3.0/dist/mapbox-gl-rtl-text.js';
const MARKER_SOURCE = 'industrial-zones';
const CLUSTER_LAYER = 'zone-clusters';
const POINT_LAYER = 'zone-points';

type ZoneFeatureCollection = {
  type: 'FeatureCollection';
  features: Array<{
    type: 'Feature';
    id: string;
    geometry: { type: 'Point'; coordinates: [number, number] };
    properties: Record<string, string | number | boolean>;
  }>;
};

let rtlPluginPromise: Promise<void> | undefined;

@Component({
  selector: 'app-map-view',
  templateUrl: './map-view.html',
  styles: [':host { display: contents; }'],
  imports: [ZoneExplorer],
})
export class MapView implements OnDestroy {
  protected readonly i18n = inject(I18nService);
  protected readonly filters = inject(ZoneFilterService);
  private readonly inventory = inject(InventoryService);
  private readonly config = inject(MapConfigService);
  private readonly ui = inject(UiStateService);
  protected readonly actions = inject(MapActionsService);

  private readonly mapEl = viewChild.required<ElementRef<HTMLElement>>('mapEl');
  private readonly viewReady = signal(false);
  private readonly mapReady = signal(false);
  private map?: maplibregl.Map;
  private generation = 0;

  private readonly markerData = computed<ZoneFeatureCollection>(() => {
    const records = this.filters.applied() ? this.filters.results() : this.inventory.records();
    const selectedCode = this.filters.selected()?.code;
    return {
      type: 'FeatureCollection',
      features: records.map((record) => ({
        type: 'Feature',
        id: record.code,
        geometry: { type: 'Point', coordinates: record.mapData.coordinates },
        properties: {
          code: record.code,
          name: record.name,
          financialZone: record.mapData.financialZone,
          totalLots: record.mapData.totalLots,
          selected: record.code === selectedCode,
        },
      })),
    };
  });

  constructor() {
    afterNextRender(() => this.viewReady.set(true));
    effect(() => {
      const key = this.config.key();
      if (this.viewReady()) untracked(() => this.start(key));
    });
    effect(() => {
      if (!this.mapReady()) return;
      const data = this.markerData();
      const selected = this.filters.selected();
      const applied = this.filters.applied();
      untracked(() => this.updateMarkers(data, selected, applied));
    });
  }

  ngOnDestroy(): void {
    this.map?.remove();
  }

  protected readonly explorer = signal<{ code: string; lot: string | null } | null>(null);
  protected openExplorer(): void {
    const code = this.actions.currentZone();
    if (code) this.explorer.set({ code, lot: this.actions.project()?.lot ?? null });
  }
  protected readonly legendOpen = typeof window === 'undefined' || window.innerWidth > 760;
  protected openSettings(): void { this.config.dialogOpen.set(true); }
  protected heightInput(event: Event): void { this.actions.setProjectHeight(Number((event.target as HTMLInputElement).value)); }
  protected zoomIn(): void { this.map?.zoomIn(); }
  protected zoomOut(): void { this.map?.zoomOut(); }
  protected resetView(): void {
    this.actions.reset();
    this.map?.fitBounds(OVERVIEW_BOUNDS, { padding: 48, maxZoom: OVERVIEW_MAX_ZOOM, duration: 700, pitch: 0, bearing: 0 });
  }

  private start(key: string): void {
    const generation = ++this.generation;
    this.mapReady.set(false);
    this.map?.remove();
    this.map = undefined;

    rtlPluginPromise ??= maplibregl.setRTLTextPlugin(RTL_TEXT_PLUGIN, true);
    rtlPluginPromise
      .catch(() => {
        if (generation === this.generation) this.config.status.set({ message: 'Support arabe indisponible · chargement de la carte', state: 'error' });
      })
      .then(() => {
        if (generation !== this.generation) return;
        const map = new maplibregl.Map({
          container: this.mapEl().nativeElement,
          style: key.trim() ? `${MAP_STYLE}?key=${encodeURIComponent(key)}` : FREE_STYLE,
          center: MAP_CENTER,
          zoom: OVERVIEW_MAX_ZOOM,
          minZoom: MIN_ZOOM,
          maxZoom: 18,
          attributionControl: {},
        });
        this.map = map;
        map.on('move', () => {
          const center = map.getCenter();
          const boundedCenter = {
            lng: Math.max(TUNISIA_CENTER_LIMITS.west, Math.min(TUNISIA_CENTER_LIMITS.east, center.lng)),
            lat: Math.max(TUNISIA_CENTER_LIMITS.south, Math.min(TUNISIA_CENTER_LIMITS.north, center.lat)),
          };
          if (boundedCenter.lng !== center.lng || boundedCenter.lat !== center.lat) map.setCenter(boundedCenter);
        });
        map.on('load', () => {
          if (generation !== this.generation) return;
          this.addZoneLayers(map);
          this.actions.attach(map, key.trim());
          this.attachZoneEvents(map);
          this.config.status.set({ message: 'Carte connectée · vue limitée à la Tunisie', state: 'ready' });
          map.resize();
          this.mapReady.set(true);
        });
        map.on('error', (event) => {
          if (/401|403|key|token|unauthorized/i.test(event.error?.message ?? '')) {
            this.config.status.set({ message: 'Clé MapTiler refusée', state: 'error' });
          }
        });
      });
  }

  private addZoneLayers(map: maplibregl.Map): void {
    map.addSource(MARKER_SOURCE, {
      type: 'geojson',
      data: this.markerData(),
      cluster: true,
      clusterMaxZoom: 8,
      clusterRadius: 42,
      clusterProperties: { totalLots: ['+', ['get', 'totalLots']] },
    });
    map.addLayer({
      id: CLUSTER_LAYER,
      type: 'circle',
      source: MARKER_SOURCE,
      filter: ['has', 'point_count'],
      paint: {
        'circle-color': '#0a6fa9',
        'circle-radius': ['step', ['get', 'point_count'], 17, 10, 21, 30, 25],
        'circle-stroke-color': 'rgba(10, 111, 169, 0.25)',
        'circle-stroke-width': 7,
      },
    });
    map.addLayer({
      id: 'zone-cluster-count',
      type: 'symbol',
      source: MARKER_SOURCE,
      filter: ['has', 'point_count'],
      layout: { 'text-field': ['to-string', ['get', 'totalLots']], 'text-font': ['Noto Sans Regular'], 'text-size': 12 },
      paint: { 'text-color': '#ffffff' },
    });
    map.addLayer({
      id: POINT_LAYER,
      type: 'circle',
      source: MARKER_SOURCE,
      filter: ['!', ['has', 'point_count']],
      paint: {
        'circle-color': ['match', ['get', 'financialZone'], 1, '#ce651b', 2, '#008d36', '#17598b'],
        'circle-radius': ['interpolate', ['linear'], ['zoom'], 5, 11, 10, 15, 14, 19],
        'circle-stroke-color': ['case', ['boolean', ['get', 'selected'], false], '#e94e1b', '#ffffff'],
        'circle-stroke-width': ['case', ['boolean', ['get', 'selected'], false], 4, 2],
      },
    });
    map.addLayer({
      id: 'zone-point-count',
      type: 'symbol',
      source: MARKER_SOURCE,
      filter: ['!', ['has', 'point_count']],
      layout: { 'text-field': ['to-string', ['get', 'totalLots']], 'text-font': ['Noto Sans Regular'], 'text-size': 10 },
      paint: { 'text-color': '#ffffff' },
    });
  }

  private attachZoneEvents(map: maplibregl.Map): void {
    map.on('click', CLUSTER_LAYER, (event) => {
      const clusterId = event.features?.[0]?.properties['cluster_id'];
      if (typeof clusterId !== 'number') return;
      const source = map.getSource(MARKER_SOURCE) as maplibregl.GeoJSONSource | undefined;
      if (!source) return;
      void source.getClusterExpansionZoom(clusterId)
        .then((zoom) => map.easeTo({ center: event.lngLat, zoom, duration: 500 }))
        .catch(() => this.config.status.set({ message: 'Impossible d’agrandir ce groupe de marqueurs.', state: 'error' }));
    });
    map.on('click', POINT_LAYER, (event) => {
      const code = event.features?.[0]?.properties['code'];
      if (typeof code !== 'string') return;
      const record = this.inventory.records().find((item) => item.code === code);
      if (!record) return;
      this.ui.tab.set('zones');
      this.filters.select(record);
    });
    map.on('mouseenter', POINT_LAYER, () => { map.getCanvas().style.cursor = 'pointer'; });
    map.on('mouseleave', POINT_LAYER, () => { map.getCanvas().style.cursor = ''; });
    map.on('mouseenter', CLUSTER_LAYER, () => { map.getCanvas().style.cursor = 'pointer'; });
    map.on('mouseleave', CLUSTER_LAYER, () => { map.getCanvas().style.cursor = ''; });
  }

  private updateMarkers(data: ZoneFeatureCollection, selected: ZoneRecord | null, applied: boolean): void {
    const map = this.map;
    const source = map?.getSource(MARKER_SOURCE) as maplibregl.GeoJSONSource | undefined;
    if (!map || !source) return;
    source.setData(data);
    if (selected) {
      void this.actions.flyToZone(selected.code).catch(() =>
        map.flyTo({ center: selected.mapData.coordinates, zoom: 12, duration: 850 }));
    } else if (applied) {
      this.focusResults(map, data.features);
    } else {
      this.actions.reset();
      map.fitBounds(OVERVIEW_BOUNDS, { padding: 48, maxZoom: OVERVIEW_MAX_ZOOM, duration: 700, pitch: 0, bearing: 0 });
    }
  }

  private focusResults(map: maplibregl.Map, features: ZoneFeatureCollection['features']): void {
    if (features.length === 0) return;
    if (features.length === 1) {
      map.flyTo({ center: features[0].geometry.coordinates, zoom: 9.5, duration: 700 });
      return;
    }
    const bounds = new maplibregl.LngLatBounds(features[0].geometry.coordinates, features[0].geometry.coordinates);
    for (const feature of features.slice(1)) bounds.extend(feature.geometry.coordinates);
    map.fitBounds(bounds, { padding: 56, maxZoom: 8.5, duration: 700 });
  }
}
