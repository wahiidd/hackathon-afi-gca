import { HttpClient } from '@angular/common/http';
import { MAPTILER_STYLE as MAP_STYLE, OSM_STYLE, addTunisiaFocus } from '../../core/map/base-style';
import { Component, ElementRef, HostListener, OnDestroy, afterNextRender, computed, effect, inject, signal, untracked, viewChild } from '@angular/core';
import { LotInfoHud } from '../lot-info-hud/lot-info-hud';
import { preloadProgress, preloadTunisia } from '../../core/map/tile-preload';
import * as maplibregl from 'maplibre-gl';
import { ZoneRecord } from '../../core/models/inventory.model';
import { I18nService } from '../../core/services/i18n.service';
import { InventoryService } from '../../core/services/inventory.service';
import { MapConfigService } from '../../core/services/map-config.service';
import { UiStateService } from '../../core/services/ui-state.service';
import { ZoneFilterService } from '../../core/services/zone-filter.service';
import { DataPlatformService } from '../../core/services/data-platform.service';
import { MapActionsService } from '../../core/services/map-actions.service';
import { ZoneExplorer } from '../zone-explorer/zone-explorer';
import { LotSheet } from '../lot-sheet/lot-sheet';
import { ZoneIndicatorsPanel } from '../zone-indicators/zone-indicators';
import { LandingGuide } from '../landing-guide/landing-guide';
import { ZonePhoto, ZonePhotoService } from '../../core/services/zone-photo.service';
import { PoiKind, RouteResult, nearestRoute } from '../../core/map/route-finder';
import { DecimalPipe } from '@angular/common';
import { firstValueFrom } from 'rxjs';

const TUNISIA_CENTER_LIMITS = { west: 7.35, south: 30.15, east: 11.65, north: 37.6 };
const OVERVIEW_BOUNDS: maplibregl.LngLatBoundsLike = [[7.5, 30.2], [11.8, 37.5]];
const MAP_CENTER: [number, number] = [9.7, 34.5];
const OVERVIEW_MAX_ZOOM = 6.2;
const MIN_ZOOM = 4.5;
const RTL_TEXT_PLUGIN = 'https://unpkg.com/@mapbox/mapbox-gl-rtl-text@0.3.0/dist/mapbox-gl-rtl-text.js';
const MARKER_SOURCE = 'industrial-zones';
const CLUSTER_LAYER = 'zone-clusters';
const POINT_LAYER = 'zone-points';
const LOTS_SOURCE = 'ariana-lots-source';
const LOTS_FILL_LAYER = 'ariana-lots-fill';
const LOTS_LINE_LAYER = 'ariana-lots-line';
const LOTS_LABEL_LAYER = 'ariana-lots-label';
const LOTS_SELECTED_LAYER = 'ariana-lots-selected';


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
  imports: [ZoneExplorer, LotSheet, ZoneIndicatorsPanel, DecimalPipe, LandingGuide, LotInfoHud],
})
export class MapView implements OnDestroy {
  protected readonly i18n = inject(I18nService);
  protected readonly filters = inject(ZoneFilterService);
  private readonly inventory = inject(InventoryService);
  private readonly config = inject(MapConfigService);
  private readonly ui = inject(UiStateService);
  private readonly http = inject(HttpClient);
  private readonly api = inject(DataPlatformService);
  protected readonly actions = inject(MapActionsService);
  /** Visite à pied (vue FPS) ouverte en plein écran. */
  protected readonly explorer = signal<{ code: string; lot: string | null } | null>(null);
  private lotsCache = new Map<string, unknown>();

  private readonly mapEl = viewChild.required<ElementRef<HTMLElement>>('mapEl');
  private readonly viewReady = signal(false);
  private readonly mapReady = signal(false);
  /** Écran de chargement tant que les tuiles de la Tunisie ne sont pas en cache (10 s au plus). */
  protected readonly baseReady = signal(false);
  protected readonly preload = preloadProgress;
  private map?: maplibregl.Map;
  private generation = 0;

  protected readonly legendOpen = signal(false);
  protected readonly assistantOpen = signal(false);

  protected openAfifa(): void {
    this.ui.tab.set('afifa');
  }
  protected readonly activeMode = signal<'lotissement' | 'indicateurs' | '3d'>('lotissement');
  /** Fiche détaillée du lot en 3D, affichée ou masquée par la touche I. */
  protected readonly lotInfo = signal(false);
  protected readonly infoLot = computed(() => this.actions.hoveredLot() ?? this.actions.selectedLot());

  @HostListener('document:keydown', ['$event'])
  protected onKeyInfo(e: KeyboardEvent): void {
    const t = e.target as HTMLElement | null;
    if (e.key?.toLowerCase() !== 'i' || e.ctrlKey || e.metaKey || e.altKey || (t instanceof Element && t.closest('input, textarea, select, [contenteditable]'))) return;
    if (this.activeMode() !== '3d' && !this.actions.immersive()) return;
    this.lotInfo.update((v) => !v);
  }
  protected readonly selectedPoi = signal<string | null>(null);
  private readonly photos = inject(ZonePhotoService);
  protected readonly zonePhoto = signal<ZonePhoto | null>(null);
  protected readonly routeInfo = signal<RouteResult | 'loading' | 'none' | null>(null);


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
    afterNextRender(() => {
      this.viewReady.set(true);
    });

    effect(() => {
      const key = this.config.key();
      if (this.viewReady()) untracked(() => this.start(key));
    });

    effect(() => {
      const sel = this.actions.selectedLot();
      const map = this.map;
      if (map?.getLayer(LOTS_SELECTED_LAYER)) {
        map.setFilter(LOTS_SELECTED_LAYER, ['==', ['to-string', ['get', 'lotNum']], sel?.lot ?? '__none__']);
      }
    });

    effect(() => {
      const gov = this.filters.selected()?.governorate;
      this.zonePhoto.set(null);
      if (gov) void this.photos.get(gov).then((p) => { if (this.filters.selected()?.governorate === gov) this.zonePhoto.set(p); });
    });

    effect(() => {
      const zone = this.filters.selected()?.code;
      untracked(() => { if (this.selectedPoi()) { this.selectedPoi.set(null); void this.showRoute(); } });
      const sel = untracked(() => this.actions.selectedLot());
      if (sel && sel.code !== zone) untracked(() => this.actions.selectedLot.set(null));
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

  /** Lots de la zone depuis la plateforme de données (86 zones) ; repli sur le fichier d'Ariana. */
  private async lotsFor(code: string): Promise<unknown | null> {
    if (this.lotsCache.has(code)) return this.lotsCache.get(code)!;
    try {
      const fc = (await firstValueFrom(this.api.zoneLots(code))).data;
      const data = {
        type: 'FeatureCollection',
        features: fc.features.map((f) => ({ ...f, properties: { ...f.properties, lotNum: f.properties.lot_num ?? '' } })),
      };
      if (fc.features.length) { this.lotsCache.set(code, data); return data; }
    } catch { /* API indisponible : on tente le fichier local */ }
    try {
      const local = await firstValueFrom(this.http.get('ariana-lots.geojson'));
      return code.startsWith('9303') ? local : null;
    } catch { return null; }
  }

  protected zoomIn(): void { this.map?.zoomIn(); }
  protected zoomOut(): void { this.map?.zoomOut(); }
  protected resetView(): void {
    this.actions.reset();
    this.map?.fitBounds(OVERVIEW_BOUNDS, { padding: 48, maxZoom: OVERVIEW_MAX_ZOOM, duration: 700, pitch: 0, bearing: 0 });
  }

  protected clearGovernorate(): void {
    this.filters.setGovernorate('');
  }

  protected toggleFullscreen(): void {
    const el = this.mapEl()?.nativeElement.closest('.map-card-wrapper') as HTMLElement | null;
    if (!el) return;
    if (!document.fullscreenElement) {
      void el.requestFullscreen();
    } else {
      void document.exitFullscreen();
    }
  }

  protected toggleLayers(): void {
    if (!this.map) return;
    // Toggles between raster OSM and satellite/standard
  }

  protected setMode(mode: 'lotissement' | 'indicateurs' | '3d'): void {
    const was3d = this.activeMode() === '3d';
    this.activeMode.set(mode);
    const code = this.filters.selected()?.code;
    if (mode === '3d') {
      this.removeLots();
      if (code) void this.actions.flyToZone(code);
      return;
    }
    if (was3d) this.leave3d();
    this.renderLots(mode === 'lotissement');
  }

  /** Itinéraire routier de la zone vers le transport choisi (aéroport, port, gare, autoroute, GP). */
  private async showRoute(): Promise<void> {
    const map = this.map;
    const kind = this.selectedPoi() as PoiKind | null;
    const zone = this.filters.selected();
    const clear = () => {
      if (map?.getLayer('route-line')) map.removeLayer('route-line');
      if (map?.getLayer('route-end')) map.removeLayer('route-end');
      if (map?.getSource('route')) map.removeSource('route');
    };
    clear();
    if (!map || !kind || !zone) { this.routeInfo.set(null); return; }
    this.routeInfo.set('loading');
    const [lon, lat] = zone.mapData.coordinates;
    const r = await nearestRoute(kind, lat, lon);
    if (this.selectedPoi() !== kind || this.filters.selected()?.code !== zone.code) return;
    if (!r) { this.routeInfo.set('none'); return; }
    this.routeInfo.set(r);
    clear();
    map.addSource('route', { type: 'geojson', data: { type: 'FeatureCollection', features: [
      { type: 'Feature', geometry: r.geometry, properties: {} },
      { type: 'Feature', geometry: { type: 'Point', coordinates: r.to }, properties: {} }] } });
    map.addLayer({ id: 'route-line', type: 'line', source: 'route', filter: ['==', ['geometry-type'], 'LineString'],
      layout: { 'line-cap': 'round', 'line-join': 'round' }, paint: { 'line-color': '#0a6fa9', 'line-width': 5, 'line-opacity': 0.85 } });
    map.addLayer({ id: 'route-end', type: 'circle', source: 'route', filter: ['==', ['geometry-type'], 'Point'],
      paint: { 'circle-radius': 8, 'circle-color': '#e94e1b', 'circle-stroke-color': '#fff', 'circle-stroke-width': 3 } });
    const b = new maplibregl.LngLatBounds([lon, lat], [lon, lat]);
    r.geometry.coordinates.forEach((c) => b.extend(c as [number, number]));
    map.fitBounds(b, { padding: 90, duration: 900, pitch: 0 });
  }

  /** Survol satellite : passe en 3D puis active le mode immersif une fois arrivé sur la zone. */
  protected async satellite(): Promise<void> {
    const code = this.filters.selected()?.code;
    if (!code) return;
    if (this.activeMode() !== '3d') {
      this.activeMode.set('3d');
      this.removeLots();
      await this.actions.flyToZone(code);
    }
    this.actions.enterImmersive();
  }

  /** Depuis la fiche du lot : vue 3D avec le bâtiment posé sur ce lot. */
  protected async lotIn3d(code: string, lot: string): Promise<void> {
    if (this.activeMode() !== '3d') {
      this.activeMode.set('3d');
      this.removeLots();
      await this.actions.flyToZone(code);
    }
    this.actions.selectedLot.set({ code, lot });
    await this.actions.show3DProject(code, lot);
  }

  /** Depuis la fiche du lot : visite à pied face à ce lot. */
  protected walkLot(code: string, lot: string): void {
    this.explorer.set({ code, lot });
  }

  /** Visite à pied (FPS) de la zone sélectionnée, sur le lot du projet s'il y en a un. */
  protected openExplorer(): void {
    const code = this.filters.selected()?.code;
    if (code) this.explorer.set({ code, lot: this.actions.selectedLot()?.lot ?? this.actions.project()?.lot ?? null });
  }

  protected heightInput(event: Event): void {
    this.actions.setProjectHeight(Number((event.target as HTMLInputElement).value));
  }

  private leave3d(): void {
    this.actions.reset();
    this.map?.easeTo({ pitch: 0, bearing: 0, duration: 700 });
  }

  protected togglePoi(poi: string): void {
    this.selectedPoi.update((cur) => cur === poi ? null : poi);
    void this.showRoute();
  }

  private start(key: string): void {
    const generation = ++this.generation;
    this.mapReady.set(false);
    this.map?.remove();
    this.map = undefined;

    const style = key.trim() ? `${MAP_STYLE}?key=${encodeURIComponent(key)}` : OSM_STYLE;

    // Le plugin arabe ne bloque plus l'affichage : il est chargé en arrière-plan, seulement si du texte arabe s'affiche.
    rtlPluginPromise ??= maplibregl.setRTLTextPlugin(RTL_TEXT_PLUGIN, true).catch(() => {});
    Promise.resolve()
      .then(() => {
        if (generation !== this.generation) return;
        const map = new maplibregl.Map({
          container: this.mapEl().nativeElement,
          style: style,
          center: MAP_CENTER,
          zoom: 5.6,
          minZoom: MIN_ZOOM,
          maxZoom: 18,
          attributionControl: false,
          fadeDuration: 0,
          maxTileCacheSize: 2000,
          refreshExpiredTiles: false,
        });
        const reveal = () => { if (generation === this.generation) this.baseReady.set(true); };
        void Promise.race([
          Promise.all([preloadTunisia(), new Promise<void>((r) => map.once('idle', () => r()))]),
          new Promise((r) => setTimeout(r, 10000)),
        ]).then(reveal);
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
          addTunisiaFocus(map);
          this.addZoneLayers(map);
          this.attachZoneEvents(map);
          this.actions.attach(map, key.trim(), maplibregl);
          map.addControl(new maplibregl.ScaleControl({ maxWidth: 110, unit: 'metric' }), 'bottom-left');
          map.resize();
          this.mapReady.set(true);

          if (this.filters.selected()) {
            this.renderLots(this.activeMode() === 'lotissement');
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
      clusterRadius: 46,
      clusterProperties: { totalLots: ['+', ['get', 'totalLots']] },
    });

    // Clusters with distinct colors matching Image 1 (Orange, Dark Blue, Green)
    map.addLayer({
      id: CLUSTER_LAYER,
      type: 'circle',
      source: MARKER_SOURCE,
      filter: ['has', 'point_count'],
      paint: {
        'circle-color': [
          'step',
          ['get', 'totalLots'],
          '#04b4e3', // peu de lots : bleu AFI
          15,
          '#0b6f99', // moyen
          50,
          '#0d2f47', // beaucoup : bleu nuit
        ],
        'circle-radius': ['step', ['get', 'point_count'], 16, 5, 20, 15, 24, 30, 28],
        'circle-stroke-color': '#ffffff',
        'circle-stroke-width': 2.5,
      },
    });

    map.addLayer({
      id: 'zone-cluster-count',
      type: 'symbol',
      source: MARKER_SOURCE,
      filter: ['has', 'point_count'],
      layout: {
        'text-field': ['to-string', ['get', 'totalLots']],
        'text-size': 12,
        'text-font': ['Open Sans Bold', 'Arial Unicode MS Bold'],
      },
      paint: { 'text-color': '#ffffff' },
    });

    // Unclustered points
    map.addLayer({
      id: POINT_LAYER,
      type: 'circle',
      source: MARKER_SOURCE,
      maxzoom: 12, // en vue 3D (lots affichés), plus de rond avec le nombre de lots
      filter: ['!', ['has', 'point_count']],
      paint: {
        'circle-color': ['match', ['get', 'financialZone'], 1, '#e94e1b', 2, '#04b4e3', '#0d2f47'],
        'circle-radius': ['interpolate', ['linear'], ['zoom'], 5, 12, 10, 16, 14, 20],
        'circle-stroke-color': ['case', ['boolean', ['get', 'selected'], false], '#173448', '#ffffff'],
        'circle-stroke-width': ['case', ['boolean', ['get', 'selected'], false], 3.5, 2],
      },
    });

    map.addLayer({
      id: 'zone-point-count',
      type: 'symbol',
      source: MARKER_SOURCE,
      maxzoom: 12,
      filter: ['!', ['has', 'point_count']],
      layout: {
        'text-field': ['to-string', ['get', 'totalLots']],
        'text-size': 11,
        'text-font': ['Open Sans Bold', 'Arial Unicode MS Bold'],
      },
      paint: { 'text-color': '#ffffff' },
    });
  }

  private attachZoneEvents(map: maplibregl.Map): void {
    map.on('click', CLUSTER_LAYER, (event) => {
      const clusterId = event.features?.[0]?.properties['cluster_id'];
      if (typeof clusterId !== 'number') return;
      const source = map.getSource(MARKER_SOURCE) as maplibregl.GeoJSONSource | undefined;
      if (!source) return;
      void source.getClusterExpansionZoom(clusterId).then((zoom) => {
        map.easeTo({ center: event.lngLat, zoom, duration: 500 });
      });
    });

    map.on('click', POINT_LAYER, (event) => {
      const code = event.features?.[0]?.properties['code'];
      if (typeof code !== 'string') return;
      const record = this.inventory.records().find((item) => item.code === code);
      if (!record) return;
      this.ui.tab.set('zones');
      this.filters.select(record);
    });

    map.on('click', LOTS_FILL_LAYER, (event) => {
      const lot = event.features?.[0]?.properties?.['lotNum'];
      const code = this.filters.selected()?.code;
      if (code && lot !== undefined && lot !== null && lot !== '') this.actions.selectedLot.set({ code, lot: String(lot) });
    });
    map.on('mouseenter', LOTS_FILL_LAYER, () => { map.getCanvas().style.cursor = 'pointer'; });
    map.on('mouseleave', LOTS_FILL_LAYER, () => { map.getCanvas().style.cursor = ''; });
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
      if (this.activeMode() === '3d') {
        void this.actions.flyToZone(selected.code);
      } else {
        this.actions.reset();
        map.flyTo({ center: selected.mapData.coordinates, zoom: 14.5, pitch: 0, bearing: 0, duration: 800 });
        this.renderLots(this.activeMode() === 'lotissement');
      }
    } else {
      this.actions.reset();
      if (this.activeMode() === '3d') this.activeMode.set('lotissement');
      this.removeLots();
      if (applied || this.filters.governorate()) {
        this.focusResults(map, data.features);
      } else {
        map.fitBounds(OVERVIEW_BOUNDS, { padding: 48, maxZoom: OVERVIEW_MAX_ZOOM, duration: 700 });
      }
    }
  }

  private renderLots(visible: boolean): void {
    const map = this.map;
    const code = this.filters.selected()?.code;
    if (!map) return;
    if (!visible || !code) { this.removeLots(); return; }
    if (!map.isStyleLoaded()) { map.once('idle', () => this.renderLots(this.activeMode() === 'lotissement')); return; }
    void this.lotsFor(code).then((data) => {
      if (!data || this.filters.selected()?.code !== code || this.activeMode() !== 'lotissement') return;
      const source = map.getSource(LOTS_SOURCE) as maplibregl.GeoJSONSource | undefined;
      if (source) { source.setData(data as never); return; }
      map.addSource(LOTS_SOURCE, { type: 'geojson', data: data as never });
      // Plan de lotissement : vert = disponible, gris = attribué (plus de rouge sur la carte).
      map.addLayer({ id: LOTS_FILL_LAYER, type: 'fill', source: LOTS_SOURCE,
        paint: { 'fill-color': ['case', ['==', ['get', 'available'], true], '#0f9f6e', '#d64541'], 'fill-opacity': ['case', ['==', ['get', 'available'], true], 0.78, 0.62] } });
      map.addLayer({ id: LOTS_LINE_LAYER, type: 'line', source: LOTS_SOURCE,
        paint: { 'line-color': '#ffffff', 'line-width': 1.6 } });
      map.addLayer({ id: LOTS_SELECTED_LAYER, type: 'line', source: LOTS_SOURCE,
        filter: ['==', ['to-string', ['get', 'lotNum']], this.actions.selectedLot()?.lot ?? '__none__'],
        paint: { 'line-color': '#04b4e3', 'line-width': 4 } });
      map.addLayer({ id: LOTS_LABEL_LAYER, type: 'symbol', source: LOTS_SOURCE,
        layout: { 'text-field': ['get', 'lotNum'], 'text-size': 11, 'text-font': ['Open Sans Bold', 'Arial Unicode MS Bold'], 'text-allow-overlap': true },
        paint: { 'text-color': '#ffffff' } });
    });
  }

  private removeLots(): void {
    const map = this.map;
    if (!map || !map.getStyle()) return;
    if (map.getLayer(LOTS_LABEL_LAYER)) map.removeLayer(LOTS_LABEL_LAYER);
    if (map.getLayer(LOTS_SELECTED_LAYER)) map.removeLayer(LOTS_SELECTED_LAYER);
    if (map.getLayer(LOTS_LINE_LAYER)) map.removeLayer(LOTS_LINE_LAYER);
    if (map.getLayer(LOTS_FILL_LAYER)) map.removeLayer(LOTS_FILL_LAYER);
    if (map.getSource(LOTS_SOURCE)) map.removeSource(LOTS_SOURCE);
  }

  private focusResults(map: maplibregl.Map, features: ZoneFeatureCollection['features']): void {
    if (features.length === 0) return;
    if (features.length === 1) {
      map.flyTo({ center: features[0].geometry.coordinates, zoom: 10, duration: 700 });
      return;
    }
    const bounds = new maplibregl.LngLatBounds(features[0].geometry.coordinates, features[0].geometry.coordinates);
    for (const feature of features.slice(1)) bounds.extend(feature.geometry.coordinates);
    map.fitBounds(bounds, { padding: 60, maxZoom: 9, duration: 700 });
  }
}
