/**
 * Accès depuis une zone : point le plus proche d'un type donné (OpenStreetMap, via Overpass) puis itinéraire
 * routier (OSRM, comme la carte officielle de l'AFI). Tout se fait dans le navigateur, sans clé.
 */
export type PoiKind = 'aeroport' | 'port' | 'gare' | 'autoroute' | 'gp';

export interface RouteResult {
  name: string;
  to: [number, number];
  distanceKm: number;
  minutes: number;
  geometry: GeoJSON.LineString;
}

const QUERIES: Record<PoiKind, (lat: number, lon: number) => string> = {
  aeroport: (a, o) => `nwr["aeroway"="aerodrome"]["iata"](around:250000,${a},${o});`,
  port: (a, o) => `nwr["landuse"="port"](around:200000,${a},${o});nwr["industrial"="port"](around:200000,${a},${o});nwr["harbour"="yes"](around:200000,${a},${o});`,
  gare: (a, o) => `node["railway"="station"](around:80000,${a},${o});`,
  autoroute: (a, o) => `node["highway"="motorway_junction"](around:80000,${a},${o});`,
  gp: (a, o) => `way["highway"="trunk"](around:30000,${a},${o});way["highway"="primary"]["ref"~"^(GP|RN|P)"](around:30000,${a},${o});`,
};

const cache = new Map<string, Promise<RouteResult | null>>();

export function nearestRoute(kind: PoiKind, lat: number, lon: number): Promise<RouteResult | null> {
  const key = `${kind}:${lat.toFixed(4)}:${lon.toFixed(4)}`;
  if (!cache.has(key)) {
    const p = find(kind, lat, lon).catch(() => null);
    cache.set(key, p);
    void p.then((r) => { if (!r) cache.delete(key); }); // un échec (serveur saturé) n'est pas gardé
  }
  return cache.get(key)!;
}

async function find(kind: PoiKind, lat: number, lon: number): Promise<RouteResult | null> {
  const q = `[out:json][timeout:25];(${QUERIES[kind](lat, lon)});out center 40;`;
  // Serveurs Overpass publics souvent saturés : on essaie le principal puis un miroir.
  let res: Response | null = null;
  for (const url of ['https://overpass-api.de/api/interpreter', 'https://overpass.kumi.systems/api/interpreter', 'https://overpass-api.de/api/interpreter']) {
    try {
      res = await fetch(url, { method: 'POST', body: 'data=' + encodeURIComponent(q), headers: { 'Content-Type': 'application/x-www-form-urlencoded' } });
      if (res.ok) break;
    } catch { res = null; }
  }
  if (!res?.ok) return null;
  const els: Array<{ lat?: number; lon?: number; center?: { lat: number; lon: number }; tags?: Record<string, string> }> = (await res.json()).elements ?? [];
  let best: { lat: number; lon: number; name: string; d: number } | null = null;
  for (const e of els) {
    const p = e.center ?? (e.lat != null && e.lon != null ? { lat: e.lat, lon: e.lon } : null);
    if (!p) continue;
    const d = haversine(lat, lon, p.lat, p.lon);
    if (!best || d < best.d) best = { ...p, d, name: e.tags?.['name:fr'] ?? e.tags?.['name'] ?? e.tags?.['ref'] ?? '' };
  }
  if (!best) return null;
  const r = await fetch(`https://router.project-osrm.org/route/v1/driving/${lon},${lat};${best.lon},${best.lat}?overview=full&geometries=geojson`);
  if (!r.ok) return null;
  const route = (await r.json()).routes?.[0];
  if (!route) return null;
  return { name: best.name, to: [best.lon, best.lat], distanceKm: route.distance / 1000, minutes: route.duration / 60, geometry: route.geometry };
}

function haversine(a1: number, o1: number, a2: number, o2: number): number {
  const r = Math.PI / 180;
  const x = Math.sin(((a2 - a1) * r) / 2) ** 2 + Math.cos(a1 * r) * Math.cos(a2 * r) * Math.sin(((o2 - o1) * r) / 2) ** 2;
  return 12742 * Math.asin(Math.sqrt(x));
}
