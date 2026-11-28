import type { Map as MlMap, StyleSpecification } from 'maplibre-gl';
import { SAT_LABELS, SAT_TILES } from './tile-preload';

/**
 * Fond satellite (Esri World Imagery, sans clé) ; libellés Esri adaptés au satellite.
 * Les tuiles de la Tunisie sont préchargées (voir tile-preload.ts) : aucun fondu, aucune apparition progressive.
 */
export const OSM_STYLE: StyleSpecification = {
  version: 8,
  sources: {
    'osm-tiles': { type: 'raster', tiles: [SAT_TILES], tileSize: 256, maxzoom: 18,
      attribution: 'Imagerie © Esri, Maxar, Earthstar Geographics' },
    'osm-labels': { type: 'raster', tiles: [SAT_LABELS], tileSize: 256, maxzoom: 16 },
  },
  layers: [
    { id: 'osm-tiles-layer', type: 'raster', source: 'osm-tiles', paint: { 'raster-fade-duration': 0 } },
  ],
};

export const MAPTILER_STYLE = 'https://api.maptiler.com/maps/streets-v2/style.json';

/**
 * Tunisie seule : la Tunisie en satellite net ; hors du pays, un voile bleu nuit ne laisse deviner que le relief.
 * À appeler au chargement de la carte, AVANT les couches métier (zones, lots…).
 */
export function addTunisiaFocus(map: MlMap): void {
  if (map.getSource('tn-mask')) return;
  map.addSource('tn-mask', { type: 'geojson', data: 'tunisia-mask.geojson' });
  if (map.getSource('osm-labels')) map.addLayer({ id: 'osm-labels-layer', type: 'raster', source: 'osm-labels', minzoom: 6, paint: { 'raster-fade-duration': 0 } });
  map.addLayer({ id: 'tn-mask-fill', type: 'fill', source: 'tn-mask', filter: ['==', ['get', 'kind'], 'mask'],
    paint: { 'fill-color': '#0d2f47', 'fill-opacity': 0.62 } });
  map.addLayer({ id: 'tn-border', type: 'line', source: 'tn-mask', filter: ['==', ['get', 'kind'], 'border'],
    paint: { 'line-color': '#ffffff', 'line-width': ['interpolate', ['linear'], ['zoom'], 5, 1.2, 10, 2], 'line-opacity': 0.8 } });
}
