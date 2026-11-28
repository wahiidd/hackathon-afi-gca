import type { StyleSpecification } from 'maplibre-gl';

/** Fond de carte OpenStreetMap utilisé quand aucune clé MapTiler n'est configurée. */
export const OSM_STYLE: StyleSpecification = {
  version: 8,
  sources: {
    'osm-tiles': {
      type: 'raster',
      tiles: ['https://tile.openstreetmap.org/{z}/{x}/{y}.png'],
      tileSize: 256,
      attribution: '© OpenStreetMap contributors',
    },
  },
  layers: [{ id: 'osm-tiles-layer', type: 'raster', source: 'osm-tiles', minzoom: 0, maxzoom: 19 }],
};

export const MAPTILER_STYLE = 'https://api.maptiler.com/maps/streets-v2/style.json';
