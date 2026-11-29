import { Injectable, inject, signal } from '@angular/core';
import type * as maplibregl from 'maplibre-gl';

type MapLib = { Popup: typeof maplibregl.Popup; LngLatBounds: typeof maplibregl.LngLatBounds; Point: typeof maplibregl.Point };
import { firstValueFrom } from 'rxjs';
import transformScale from '@turf/transform-scale';
import type { Feature, FeatureCollection, MultiPolygon, Polygon } from 'geojson';
import { I18nService } from './i18n.service';
import { DataPlatformService, LotCollection, LotProperties, PlatformZoneDetails } from './data-platform.service';

/** Seul point d'entrée pour piloter la carte (bulle Afifa, panneau de zone…). */
const LOTS = 'afifa-lots';
const LOTS_3D = 'afifa-lots-3d';
const LOTS_EDGE = 'afifa-lots-edge';
const LOT_HL = 'afifa-lot-highlight';
const ZONE = 'afifa-zone';
const ZONE_LINE = 'afifa-zone-line';
const PROJECT = 'afifa-project';
const PROJECT_3D = 'afifa-project-3d';
const PROJECT_ROOF = 'afifa-project-roof';
const SERVICES = 'afifa-services';
const SERVICES_DOT = 'afifa-services-dot';
const SERVICES_LABEL = 'afifa-services-label';
const TERRAIN = 'afifa-terrain';
const SAT = 'immersive-satellite';
const SAT_LAYER = 'immersive-satellite-layer';
const DEM = 'immersive-terrain';
const OSM_3D = 'immersive-buildings-3d';
const SAT_TILES = 'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}';
const DEM_TILES = 'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png';
const DRONE_KEYS = new Set(['z', 'w', 's', 'q', 'a', 'd', 'e', 'r', 'f', 't', 'g', 'arrowup', 'arrowdown', 'arrowleft', 'arrowright']);
const EMPTY: FeatureCollection = { type: 'FeatureCollection', features: [] };
const NONE = ['==', ['get', 'lot_num'], '__none__'] as maplibregl.FilterSpecification;

type LotFeature = Feature<Polygon | MultiPolygon, LotProperties>;

export interface ProjectState { code: string; lot: string; height: number; maxHeight: number; cos: number }

@Injectable({ providedIn: 'root' })
export class MapActionsService {
  private readonly api = inject(DataPlatformService);
  private readonly i18n = inject(I18nService);
  private map?: maplibregl.Map;
  private notes: maplibregl.Popup[] = [];
  private hover?: maplibregl.Popup;
  private lotsZone?: string;
  private lots?: LotCollection;
  private volume?: Feature;
  private details = new Map<string, PlatformZoneDetails>();

  /** États lus par l'interface (chargement, légende 3D, panneau du projet, rotation, services). */
  readonly loading = signal(false);
  readonly lotsShown = signal(false);
  readonly project = signal<ProjectState | null>(null);
  readonly rotating = signal(false);
  readonly servicesShown = signal(false);
  readonly immersive = signal(false);
  /** Lot dont la fiche est ouverte (clic sur un lot, en 2D ou en 3D). */
  readonly selectedLot = signal<{ code: string; lot: string } | null>(null);
  /** Dernier lot survolé en 3D (pour la fiche détaillée, touche I). */
  readonly hoveredLot = signal<{ code: string; lot: string } | null>(null);
  readonly touring = signal(false);
  /** Incrémenté à chaque nouvelle carte attachée (la carte est recréée quand on revient sur l'onglet). */
  readonly attachCount = signal(0);
  /** Bibliothèque MapLibre, fournie par la carte (chargée à part, hors du paquet principal). */
  private ml!: MapLib;

  private keys = new Set<string>();
  private droneFrame = 0;
  private tourToken = 0;
  private readonly onKeyDown = (e: KeyboardEvent) => this.droneKey(e, true);
  private readonly onKeyUp = (e: KeyboardEvent) => this.droneKey(e, false);

  /** Appelé par MapView au chargement de la carte. */
  attach(map: maplibregl.Map, mapTilerKey: string, lib: MapLib): void {
    this.ml = lib;
    this.map = map;
    this.attachCount.update((n) => n + 1);
    this.lotsZone = undefined;
    this.lotsShown.set(false);
    this.project.set(null);
    this.immersive.set(false);
    map.addSource(LOTS, { type: 'geojson', data: EMPTY });
    map.addSource(ZONE, { type: 'geojson', data: EMPTY });
    map.addSource(PROJECT, { type: 'geojson', data: EMPTY });
    map.addSource(SERVICES, { type: 'geojson', data: EMPTY });
    map.addLayer({ id: ZONE_LINE, type: 'line', source: ZONE,
      paint: { 'line-color': '#04b4e3', 'line-width': 2.5, 'line-dasharray': [2, 1.5] } });
    // Limites des lots au sol : visibles dans les allées entre les volumes (la répartition reste lisible en 3D)
    map.addLayer({ id: LOTS_EDGE, type: 'line', source: LOTS, minzoom: 12,
      paint: { 'line-color': '#ffffff', 'line-width': ['interpolate', ['linear'], ['zoom'], 13, 0.6, 17, 1.6], 'line-opacity': 0.9 } });
    map.addLayer({ id: LOTS_3D, type: 'fill-extrusion', source: LOTS, minzoom: 12,
      paint: {
        'fill-extrusion-color': ['case', ['get', 'available'], '#0f9f6e', '#d64541'],
        'fill-extrusion-height': ['case', ['get', 'available'], 4, 3],
        'fill-extrusion-opacity': 0.85,
        'fill-extrusion-vertical-gradient': true,
      } });
    map.addLayer({ id: LOT_HL, type: 'fill-extrusion', source: LOTS, filter: NONE,
      paint: { 'fill-extrusion-color': '#04b4e3', 'fill-extrusion-height': 8, 'fill-extrusion-opacity': 0.95 } });
    map.addLayer({ id: PROJECT_3D, type: 'fill-extrusion', source: PROJECT,
      paint: { 'fill-extrusion-color': '#04b4e3', 'fill-extrusion-height': ['get', 'height'],
        'fill-extrusion-base': 0.5, 'fill-extrusion-opacity': 0.22 } });
    map.addLayer({ id: PROJECT_ROOF, type: 'fill-extrusion', source: PROJECT,
      paint: { 'fill-extrusion-color': '#9fe3f5', 'fill-extrusion-height': ['+', ['get', 'height'], 0.4],
        'fill-extrusion-base': ['get', 'height'], 'fill-extrusion-opacity': 0.35 } });
    map.addLayer({ id: SERVICES_DOT, type: 'circle', source: SERVICES,
      paint: { 'circle-color': '#0a6fa9', 'circle-radius': 6, 'circle-stroke-color': '#fff', 'circle-stroke-width': 2 } });
    map.addLayer({ id: SERVICES_LABEL, type: 'symbol', source: SERVICES,
      layout: { 'text-field': ['get', 'label'], 'text-font': ['Noto Sans Regular'], 'text-size': 11, 'text-offset': [0, 1.3], 'text-anchor': 'top' },
      paint: { 'text-color': '#0d2f47', 'text-halo-color': '#fff', 'text-halo-width': 1.5 } });

    map.on('click', LOTS_3D, (e) => {
      const lot = e.features?.[0]?.properties?.['lot_num'];
      if (this.lotsZone && typeof lot === 'string') {
        this.selectedLot.set({ code: this.lotsZone, lot });
        void this.show3DProject(this.lotsZone, lot);
      }
    });
    map.on('mousemove', LOTS_3D, (e) => {
      const p = e.features?.[0]?.properties;
      if (!p) return;
      map.getCanvas().style.cursor = 'pointer';
      const num = p['lot_num'] != null ? String(p['lot_num']) : null;
      if (this.lotsZone && num && (this.hoveredLot()?.lot !== num || this.hoveredLot()?.code !== this.lotsZone)) this.hoveredLot.set({ code: this.lotsZone, lot: num });
      const tr = (t: string, v?: Record<string, string | number>) => this.i18n.tr(t, v);
      const area = p['area_m2'] ? `${Math.round(Number(p['area_m2'])).toLocaleString(this.i18n.lang())} ${tr('m²')}` : tr('surface inconnue');
      const state = tr(p['available'] === true || p['available'] === 'true' ? 'Disponible' : 'Non disponible');
      const sector = p['project_sector'] ? ` · ${tr('secteur')} : ${p['project_sector']}` : '';
      this.hover ??= new this.ml.Popup({ closeButton: false, closeOnClick: false, className: 'afifa-note', offset: 8 });
      this.hover.setLngLat(e.lngLat).setText(`${tr('Lot {n}', { n: p['lot_num'] ?? '?' })} · ${area} · ${state}${sector}`).addTo(map);
    });
    map.on('mouseleave', LOTS_3D, () => { map.getCanvas().style.cursor = ''; this.hover?.remove(); });
    map.on('mousedown', () => this.rotating.set(false));
    map.on('touchstart', () => this.rotating.set(false));
    map.on('moveend', () => { if (this.rotating()) this.rotateStep(); });

    if (mapTilerKey) {
      map.addSource(TERRAIN, { type: 'raster-dem',
        url: `https://api.maptiler.com/tiles/terrain-rgb-v2/tiles.json?key=${encodeURIComponent(mapTilerKey)}` });
      map.setTerrain({ source: TERRAIN, exaggeration: 1.3 });
    }
  }

  /** Vol de caméra incliné vers la zone, puis affichage des lots en 3D. */
  async flyToZone(code: string): Promise<void> {
    const map = this.map;
    await this.busy(async () => {
      const zone = (await this.zone(code)).zone;
      if (!map || zone.lat == null || zone.lon == null || !zone.location_ok) return;
      const arrived = new Promise<void>((resolve) => map.once('moveend', () => resolve()));
      map.flyTo({ center: [zone.lon, zone.lat], zoom: 16, pitch: 60, bearing: -20, duration: 3000, essential: true });
      await Promise.all([arrived, this.loadLots(code)]);
      if (this.servicesShown()) await this.loadServices(code);
    });
  }

  /** Étape de la visite guidée d'Afifa : cadrage, contour de la zone, lots et note. */
  async playAfifaStep(code: string | null, camera: { position?: [number, number]; zoom?: number; inclinaison?: number; duree_ms?: number } | null, note: string | null): Promise<void> {
    const map = this.map;
    if (!map) return;
    this.clearNotes();
    let center: [number, number] | null = camera?.position ? [camera.position[1], camera.position[0]] : null; // Afifa envoie [lat, lon]
    if (code) {
      try {
        const z = (await this.zone(code)).zone;
        if (!center && z.lat != null && z.lon != null && z.location_ok) center = [z.lon, z.lat];
        await this.highlightZone(code);
      } catch { /* zone inconnue de la plateforme : on cadre seulement */ }
    }
    if (!center) return;
    const arrived = new Promise<void>((resolve) => map.once('moveend', () => resolve()));
    map.flyTo({ center, zoom: Math.max(camera?.zoom ?? 13, 13.5), pitch: camera?.inclinaison ?? 45, duration: camera?.duree_ms ?? 1800, essential: true });
    await Promise.all([arrived, code ? this.loadLots(code).catch(() => undefined) : Promise.resolve()]);
    if (note) this.addNote(center, note);
  }

  /** Contour (emprise) de la zone. */
  async highlightZone(code: string): Promise<void> {
    const extent = (await this.zone(code)).zone.extent;
    const data = extent ? { type: 'Feature', geometry: extent, properties: {} } : EMPTY;
    (this.map?.getSource(ZONE) as maplibregl.GeoJSONSource | undefined)?.setData(data as never);
  }

  /** Met un lot en évidence (orange, plus haut) et le cadre. */
  async highlightLot(code: string, lotNum: string): Promise<void> {
    const lot = await this.findLot(code, lotNum);
    if (!this.map || !lot) return;
    this.map.setFilter(LOT_HL, ['==', ['get', 'lot_num'], lotNum]);
    this.map.fitBounds(this.bounds(lot), { padding: 120, pitch: 60, duration: 1500, maxZoom: 18 });
  }

  /** Note d'Afifa posée sur la carte (suit la caméra). */
  addNote(lngLat: [number, number], text: string): void {
    if (!this.map) return;
    const popup = new this.ml.Popup({ closeButton: false, closeOnClick: false, className: 'afifa-note' })
      .setLngLat(lngLat).setText(text).addTo(this.map);
    this.notes.push(popup);
  }

  /** Volume indicatif du projet : emprise = COS × lot, hauteur max du cahier de la zone. */
  async show3DProject(code: string, lotNum: string): Promise<void> {
    await this.busy(async () => {
      const lot = await this.findLot(code, lotNum);
      if (!this.map || !lot) return;
      const urban = (await this.zone(code)).rules.find((r) => r.kind === 'zone_urbanism')?.params ?? {};
      const cos = Math.min(parseFloat(String(urban['cos'] ?? '0.5').replace(',', '.')) || 0.5, 1);
      const heights = String(urban['height'] ?? '').split('m')[0].match(/\d+(?:[.,]\d+)?/g) ?? [];
      const maxHeight = heights.length ? Math.max(...heights.map((h) => parseFloat(h.replace(',', '.')))) : 10;
      this.volume = { type: 'Feature', geometry: transformScale(lot, Math.sqrt(cos)).geometry, properties: {} };
      this.project.set({ code, lot: lotNum, height: maxHeight, maxHeight, cos });
      this.drawVolume(maxHeight);
      // Pas de modèle de bâtiment : le lot choisi ressort seulement par sa couleur et son volume.
      this.map.setFilter(LOT_HL, ['==', ['get', 'lot_num'], lotNum]);
      const b = this.bounds(lot);
      this.map.fitBounds(b, { padding: 140, pitch: 60, bearing: 30, duration: 1500, maxZoom: 18 });
      this.clearNotes();
      this.addNote(b.getCenter().toArray() as [number, number],
        this.i18n.tr('Lot {lot} · emprise {cos} % · hauteur max {h} m (règles OCR non vérifiées)',
          { lot: lotNum, cos: Math.round(cos * 100), h: maxHeight }));
    });
  }

  /** Curseur de hauteur du volume (limité à la hauteur max du cahier). */
  setProjectHeight(height: number): void {
    const p = this.project();
    if (!p) return;
    const h = Math.max(3, Math.min(height, p.maxHeight));
    this.project.set({ ...p, height: h });
  }

  /** Rotation lente autour du point regardé (s'arrête au moindre clic). */
  toggleRotation(): void {
    this.rotating.update((r) => !r);
    if (this.rotating()) this.rotateStep();
  }

  /** Affiche ou masque les services proches de la zone affichée (OpenStreetMap). */
  async toggleServices(): Promise<void> {
    this.servicesShown.update((s) => !s);
    if (!this.servicesShown()) {
      (this.map?.getSource(SERVICES) as maplibregl.GeoJSONSource | undefined)?.setData(EMPTY);
    } else if (this.lotsZone) {
      await this.loadServices(this.lotsZone);
    }
  }

  /** Enlève surlignages, notes et volume. */
  clear(): void {
    this.clearNotes();
    this.rotating.set(false);
    this.project.set(null);
    this.map?.setFilter(LOT_HL, NONE);
    (this.map?.getSource(PROJECT) as maplibregl.GeoJSONSource | undefined)?.setData(EMPTY);
    (this.map?.getSource(ZONE) as maplibregl.GeoJSONSource | undefined)?.setData(EMPTY);
  }

  /** Retour à la vue d'ensemble : tout effacer, y compris les lots 3D et les services. */
  reset(): void {
    this.selectedLot.set(null);
    this.exitImmersive();
    this.clear();
    this.lotsZone = undefined;
    this.lotsShown.set(false);
    (this.map?.getSource(LOTS) as maplibregl.GeoJSONSource | undefined)?.setData(EMPTY);
    (this.map?.getSource(SERVICES) as maplibregl.GeoJSONSource | undefined)?.setData(EMPTY);
  }

  /** Zone affichée en 3D (null en vue d'ensemble). */
  currentZone(): string | null { return this.lotsZone ?? null; }

  /**
   * Mode immersif « Google Earth » sans clé : satellite Esri, relief AWS (Terrarium), ciel,
   * bâtiments OpenStreetMap en 3D, caméra libre (drone au clavier) et visite guidée.
   */
  enterImmersive(): void {
    const map = this.map;
    if (!map || this.immersive()) return;
    if (!map.getSource(SAT)) {
      map.addSource(SAT, { type: 'raster', tiles: [SAT_TILES], tileSize: 256, maxzoom: 19,
        attribution: 'Imagerie © Esri, Maxar, Earthstar Geographics' });
    }
    if (!map.getLayer(SAT_LAYER)) {
      const before = map.getLayer('zone-clusters') ? 'zone-clusters' : ZONE_LINE;
      map.addLayer({ id: SAT_LAYER, type: 'raster', source: SAT, paint: { 'raster-fade-duration': 200 } }, before);
    }
    if (!map.getSource(TERRAIN)) {
      if (!map.getSource(DEM)) {
        map.addSource(DEM, { type: 'raster-dem', tiles: [DEM_TILES], encoding: 'terrarium', tileSize: 256, maxzoom: 15,
          attribution: 'Relief © Mapzen, AWS Terrain Tiles' });
      }
      map.setTerrain({ source: DEM, exaggeration: 1.2 });
    }
    this.addOsmBuildings(map);
    map.setSky({ 'sky-color': '#7fb4e0', 'horizon-color': '#dbe9f4', 'fog-color': '#eef3f7',
      'sky-horizon-blend': 0.6, 'horizon-fog-blend': 0.6, 'fog-ground-blend': 0.4 });
    map.setMaxPitch(85);
    map.keyboard.disable();
    window.addEventListener('keydown', this.onKeyDown);
    window.addEventListener('keyup', this.onKeyUp);
    this.immersive.set(true);
    map.easeTo({ pitch: 72, zoom: Math.max(map.getZoom(), 15.5), duration: 1200 });
  }

  exitImmersive(): void {
    const map = this.map;
    if (!map || !this.immersive()) return;
    this.stopTour();
    window.removeEventListener('keydown', this.onKeyDown);
    window.removeEventListener('keyup', this.onKeyUp);
    this.keys.clear();
    cancelAnimationFrame(this.droneFrame);
    this.droneFrame = 0;
    if (map.getLayer(SAT_LAYER)) map.removeLayer(SAT_LAYER);
    if (map.getLayer(OSM_3D)) map.removeLayer(OSM_3D);
    if (!map.getSource(TERRAIN)) map.setTerrain(null);
    map.keyboard.enable();
    this.immersive.set(false);
    map.easeTo({ pitch: Math.min(map.getPitch(), 60), duration: 800 });
    map.once('moveend', () => map.setMaxPitch(60));
  }

  /** Visite guidée : vue d'ensemble -> survol -> lots disponibles -> bâtiment -> tour. */
  async startTour(): Promise<void> {
    const map = this.map;
    const code = this.lotsZone;
    if (!map || !code) return;
    if (!this.immersive()) this.enterImmersive();
    const token = ++this.tourToken;
    this.touring.set(true);
    const live = () => token === this.tourToken;
    const settle = () => new Promise<void>((resolve) => map.once('moveend', () => setTimeout(resolve, 900)));
    try {
      const zone = (await this.zone(code)).zone;
      if (zone.lat == null || zone.lon == null) return;
      const center: [number, number] = [zone.lon, zone.lat];
      this.clearNotes();
      let done = settle();
      map.flyTo({ center, zoom: 14, pitch: 45, bearing: 0, duration: 3500, essential: true });
      await done;
      if (!live()) return;
      this.addNote(center, this.i18n.tr('{name} · {n} lot(s) disponible(s)', { name: zone.name_fr, n: zone.lots_available }));
      done = settle();
      map.flyTo({ center, zoom: 16.2, pitch: 75, bearing: 70, duration: 4500, essential: true });
      await done;
      if (!live()) return;
      const free = (this.lots?.features ?? []).filter((f) => f.properties.available) as LotFeature[];
      if (free.length) {
        const b = new this.ml.LngLatBounds();
        free.forEach((f) => b.extend(this.bounds(f)));
        this.clearNotes();
        done = settle();
        map.fitBounds(b, { padding: 80, pitch: 70, bearing: 140, duration: 4000, maxZoom: 17.5 });
        await done;
      }
      if (!live()) return;
      const biggest = free.slice().sort((a, b) => (Number(b.properties.area_m2) || 0) - (Number(a.properties.area_m2) || 0))[0];
      const target = this.project()?.lot ?? biggest?.properties.lot_num ?? null;
      if (target) await this.show3DProject(code, target);
      if (!live()) return;
      await new Promise((r) => setTimeout(r, 1500));
      if (live()) { this.rotating.set(true); this.rotateStep(); }
    } finally {
      if (live()) this.touring.set(false);
    }
  }

  stopTour(): void {
    this.tourToken++;
    this.touring.set(false);
    this.rotating.set(false);
    this.map?.stop();
  }

  private addOsmBuildings(map: maplibregl.Map): void {
    const hasExtrusion = map.getStyle().layers.some((l) => l.type === 'fill-extrusion' && 'source-layer' in l && l['source-layer'] === 'building');
    const source = ['openmaptiles', 'maptiler_planet'].find((s) => map.getSource(s));
    if (hasExtrusion || !source || map.getLayer(OSM_3D)) return;
    map.addLayer({ id: OSM_3D, type: 'fill-extrusion', source, 'source-layer': 'building', minzoom: 14,
      paint: { 'fill-extrusion-color': '#d9d3c7', 'fill-extrusion-opacity': 0.85,
        'fill-extrusion-height': ['coalesce', ['get', 'render_height'], 6],
        'fill-extrusion-base': ['coalesce', ['get', 'render_min_height'], 0] } }, ZONE_LINE);
  }

  /** Drone au clavier : ZQSD/flèches avancer et glisser, A/E tourner, R/F monter/descendre, T/G incliner. */
  private droneKey(e: KeyboardEvent, down: boolean): void {
    const target = e.target as HTMLElement | null;
    if (target && /^(INPUT|TEXTAREA|SELECT)$/.test(target.tagName)) return;
    const k = e.key.toLowerCase();
    if (!DRONE_KEYS.has(k)) return;
    e.preventDefault();
    if (down) {
      this.keys.add(k);
      if (this.touring() || this.rotating()) this.stopTour();
    } else {
      this.keys.delete(k);
    }
    if (this.keys.size && !this.droneFrame) this.droneFrame = requestAnimationFrame(() => this.droneTick());
  }

  private droneTick(): void {
    const map = this.map;
    if (!map || !this.keys.size) { this.droneFrame = 0; return; }
    const k = this.keys;
    const speed = 9;
    let dx = 0;
    let dy = 0;
    if (k.has('z') || k.has('w') || k.has('arrowup')) dy -= speed;
    if (k.has('s') || k.has('arrowdown')) dy += speed;
    if (k.has('q') || k.has('arrowleft')) dx -= speed;
    if (k.has('d') || k.has('arrowright')) dx += speed;
    let bearing = map.getBearing();
    let zoom = map.getZoom();
    let pitch = map.getPitch();
    if (k.has('a')) bearing -= 1.2;
    if (k.has('e')) bearing += 1.2;
    if (k.has('f')) zoom += 0.02;
    if (k.has('r')) zoom -= 0.02;
    if (k.has('t')) pitch = Math.min(85, pitch + 0.8);
    if (k.has('g')) pitch = Math.max(0, pitch - 0.8);
    const center = map.unproject(map.project(map.getCenter()).add(new this.ml.Point(dx, dy)));
    map.jumpTo({ center, bearing, zoom, pitch });
    this.droneFrame = requestAnimationFrame(() => this.droneTick());
  }

  private drawVolume(height: number): void {
    if (!this.volume) return;
    const f = { ...this.volume, properties: { height } };
    (this.map?.getSource(PROJECT) as maplibregl.GeoJSONSource | undefined)?.setData({ type: 'FeatureCollection', features: [f] });
  }

  private rotateStep(): void {
    if (!this.map || !this.rotating()) return;
    this.map.rotateTo(this.map.getBearing() + 45, { duration: 6000, easing: (t) => t });
  }

  private clearNotes(): void {
    this.notes.forEach((n) => n.remove());
    this.notes = [];
  }

  private async busy(work: () => Promise<void>): Promise<void> {
    this.loading.set(true);
    try { await work(); } finally { this.loading.set(false); }
  }

  private async zone(code: string): Promise<PlatformZoneDetails> {
    const cached = this.details.get(code);
    if (cached) return cached;
    const data = (await firstValueFrom(this.api.zoneDetails(code))).data;
    this.details.set(code, data);
    return data;
  }

  private async loadLots(code: string): Promise<void> {
    if (this.lotsZone === code) return;
    const fc = (await firstValueFrom(this.api.zoneLots(code))).data;
    // Certains lots arrivent en GeometryCollection (données AFI) : on ne garde que les polygones.
    this.lots = { ...fc, features: fc.features.filter((f) => f.geometry && (f.geometry.type === 'Polygon' || f.geometry.type === 'MultiPolygon')) };
    this.lotsZone = code;
    this.clear();
    // En 3D, des lots voisins de même hauteur et de même couleur se fondaient en un seul bloc : chaque volume est
    // rentré d'environ 1,5 m vers son centre, ce qui ouvre une allée entre deux lots. Les formes d'origine (this.lots)
    // servent toujours au cadrage et au projet.
    (this.map?.getSource(LOTS) as maplibregl.GeoJSONSource | undefined)?.setData(inset(this.lots) as never);
    this.lotsShown.set(this.lots.features.length > 0);
  }

  private async loadServices(code: string): Promise<void> {
    const services = (await this.zone(code)).nearest_services.filter((s) => s.lat != null && s.lon != null);
    const features = services.map((s) => ({
      type: 'Feature' as const,
      geometry: { type: 'Point' as const, coordinates: [s.lon as number, s.lat as number] },
      properties: { label: `${s.name ?? s.category}${s.distance_km != null ? ` · ${s.distance_km} km` : ''}` },
    }));
    (this.map?.getSource(SERVICES) as maplibregl.GeoJSONSource | undefined)?.setData({ type: 'FeatureCollection', features });
  }

  private async findLot(code: string, lotNum: string): Promise<LotFeature | undefined> {
    await this.loadLots(code);
    return this.lots?.features.find((f) => f.properties.lot_num === lotNum) as LotFeature | undefined;
  }

  private bounds(f: LotFeature): maplibregl.LngLatBounds {
    const rings = f.geometry.type === 'Polygon' ? f.geometry.coordinates : f.geometry.coordinates.flat();
    const b = new this.ml.LngLatBounds();
    rings.flat().forEach((p) => b.extend(p as [number, number]));
    return b;
  }
}

/** Rentre chaque lot d'environ `metres` vers son centre (jamais plus de 15 % de sa taille) : les volumes 3D voisins
 *  restent séparés par une allée. */
function inset<T extends { features: Array<{ geometry: { type: string; coordinates: unknown } }> }>(fc: T, metres = 1.5): T {
  const anneau = (ring: number[][]): number[][] => {
    const n = ring.length > 1 && ring[0][0] === ring[ring.length - 1][0] && ring[0][1] === ring[ring.length - 1][1] ? ring.length - 1 : ring.length;
    if (n < 3) return ring;
    let cx = 0, cy = 0;
    for (let i = 0; i < n; i++) { cx += ring[i][0]; cy += ring[i][1]; }
    cx /= n; cy /= n;
    const xs = ring.map((p) => p[0]), ys = ring.map((p) => p[1]);
    const largeur = (Math.max(...xs) - Math.min(...xs)) * 111320 * Math.cos((cy * Math.PI) / 180);
    const hauteur = (Math.max(...ys) - Math.min(...ys)) * 110540;
    const taille = Math.min(largeur, hauteur);
    if (!(taille > 0)) return ring;
    const f = Math.max(0.85, 1 - (2 * metres) / taille);
    return ring.map(([x, y]) => [cx + (x - cx) * f, cy + (y - cy) * f]);
  };
  return { ...fc, features: fc.features.map((f) => {
    const g = f.geometry;
    if (g.type === 'Polygon') return { ...f, geometry: { ...g, coordinates: (g.coordinates as number[][][]).map(anneau) } };
    if (g.type === 'MultiPolygon') return { ...f, geometry: { ...g, coordinates: (g.coordinates as number[][][][]).map((p) => p.map(anneau)) } };
    return f;
  }) };
}
