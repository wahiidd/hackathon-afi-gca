import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';

/**
 * Kit industriel procédural (aucun fichier à télécharger) : hangars en bardage métallique, toitures à deux pans
 * avec lanterneaux, portes sectionnelles, quais de chargement, bureaux vitrés avec bandeau aux couleurs AFI,
 * cour en enrobé avec marquage, camions et candélabres.
 * Performance : toutes les pièces d'une zone sont fusionnées par matériau (≈ 10 maillages pour toute la zone),
 * les textures sont dessinées une seule fois, la couleur varie par bâtiment via les couleurs de sommets.
 */
type Key = 'wall' | 'roof' | 'door' | 'concrete' | 'office' | 'accent' | 'glass' | 'asphalt' | 'paint' | 'truck' | 'pole';

const WALLS = ['#e9edf0', '#dde3e8', '#cfd8df', '#e7e2d7', '#bcc8d2'];
const ROOFS = ['#8d99a6', '#73808c', '#a8b3bd', '#7d909f'];
const ACCENTS = ['#e94e1b', '#0a6fa9', '#008d36', '#17598b'];
const TRUCKS = ['#e94e1b', '#0a6fa9', '#f2f2f2', '#c62828', '#2e7d32'];

let MATS: Record<Key, THREE.Material> | undefined;

function canvasTex(w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, color = true): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = w;
  c.height = h;
  draw(c.getContext('2d')!);
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.anisotropy = 4;
  if (color) t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

function materials(): Record<Key, THREE.Material> {
  if (MATS) return MATS;
  // Bardage nervuré (une nervure tous les ~25 cm, ombrée).
  const ribs = canvasTex(64, 8, (g) => {
    for (let x = 0; x < 64; x++) {
      const k = 0.78 + 0.22 * Math.cos((x / 64) * Math.PI * 2 * 4);
      g.fillStyle = `rgb(${255 * k},${255 * k},${255 * k})`;
      g.fillRect(x, 0, 1, 8);
    }
  });
  const door = canvasTex(8, 64, (g) => {
    for (let y = 0; y < 64; y++) {
      const k = y % 8 < 1 ? 0.55 : 0.82;
      g.fillStyle = `rgb(${120 * k},${128 * k},${136 * k})`;
      g.fillRect(0, y, 8, 1);
    }
  });
  // Façade de bureau : bandes vitrées sombres légèrement bleutées, allèges claires.
  const office = canvasTex(64, 64, (g) => {
    g.fillStyle = '#eef1f3';
    g.fillRect(0, 0, 64, 64);
    g.fillStyle = '#2c4a63';
    for (let x = 4; x < 64; x += 16) g.fillRect(x, 10, 12, 30);
    g.fillStyle = 'rgba(160,210,240,0.35)';
    for (let x = 4; x < 64; x += 16) g.fillRect(x, 10, 5, 30);
  });
  const asphalt = canvasTex(128, 128, (g) => {
    g.fillStyle = '#4a4e52';
    g.fillRect(0, 0, 128, 128);
    for (let i = 0; i < 2200; i++) {
      const v = 60 + Math.random() * 40;
      g.fillStyle = `rgb(${v},${v},${v + 3})`;
      g.fillRect(Math.random() * 128, Math.random() * 128, 1, 1);
    }
  });
  const std = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.7, metalness: 0.1, ...o });
  MATS = {
    wall: std({ map: ribs, roughness: 0.55, metalness: 0.35 }),
    roof: std({ map: ribs, roughness: 0.5, metalness: 0.45 }),
    door: std({ map: door, metalness: 0.4 }),
    concrete: std({ roughness: 0.95 }),
    office: std({ map: office, roughness: 0.35, metalness: 0.2 }),
    accent: std({ roughness: 0.4 }),
    glass: std({ roughness: 0.15, metalness: 0.3, emissive: new THREE.Color('#9fd6f2'), emissiveIntensity: 0.25 }),
    asphalt: std({ map: asphalt, roughness: 0.95, metalness: 0 }),
    paint: std({ roughness: 0.8 }),
    truck: std({ roughness: 0.45, metalness: 0.3 }),
    pole: std({ roughness: 0.5, metalness: 0.6 }),
  };
  return MATS;
}

/** UV en mètres dans le repère du bâtiment (les textures se répètent sans s'étirer). */
function metricUV(geo: THREE.BufferGeometry, scale: number): void {
  const p = geo.getAttribute('position');
  const n = geo.getAttribute('normal');
  const uv = new Float32Array(p.count * 2);
  for (let i = 0; i < p.count; i++) {
    const nx = Math.abs(n.getX(i)), ny = Math.abs(n.getY(i)), nz = Math.abs(n.getZ(i));
    const [u, v] = ny > 0.6 ? [p.getX(i), p.getZ(i)] : nx > nz ? [p.getZ(i), p.getY(i)] : [p.getX(i), p.getY(i)];
    uv[i * 2] = u / scale;
    uv[i * 2 + 1] = v / scale;
  }
  geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
}

export interface HangarOptions { hero?: boolean; seed?: number; truck?: boolean }

export class SiteBuilder {
  private parts = new Map<Key, THREE.BufferGeometry[]>();
  private rnd: () => number;

  constructor(seed = 11) {
    let s = seed;
    this.rnd = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  }

  /** Ajoute une pièce (géométrie en repère local), placée par `world`, teintée par `color`. */
  private add(key: Key, geo: THREE.BufferGeometry, local: THREE.Matrix4, world: THREE.Matrix4, color: string, uvScale = 2): void {
    let g = geo.index ? geo.toNonIndexed() : geo.clone();
    g.applyMatrix4(local);
    metricUV(g, uvScale);
    g.applyMatrix4(world);
    const c = new THREE.Color(color);
    const col = new Float32Array(g.getAttribute('position').count * 3);
    for (let i = 0; i < col.length; i += 3) { col[i] = c.r; col[i + 1] = c.g; col[i + 2] = c.b; }
    g.setAttribute('color', new THREE.BufferAttribute(col, 3));
    for (const name of Object.keys(g.attributes)) if (!['position', 'normal', 'uv', 'color'].includes(name)) g.deleteAttribute(name);
    (this.parts.get(key) ?? this.parts.set(key, []).get(key)!).push(g);
    geo.dispose();
  }

  private box(key: Key, w: number, h: number, d: number, x: number, y: number, z: number, world: THREE.Matrix4, color: string, rx = 0, uv = 2): void {
    const m = new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, 0, 0)), new THREE.Vector3(1, 1, 1));
    this.add(key, new THREE.BoxGeometry(w, h, d), m, world, color, uv);
  }

  /**
   * Hangar complet centré en (cx, cz), orienté selon `angle` (radians, axe long),
   * longueur L, largeur W, hauteur à l'égout H.
   */
  addHangar(cx: number, cz: number, angle: number, L: number, W: number, H: number, o: HangarOptions = {}): void {
    const r = this.rnd;
    const world = new THREE.Matrix4().compose(new THREE.Vector3(cx, 0, cz), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, -angle, 0)), new THREE.Vector3(1, 1, 1));
    const wall = o.hero ? '#f4f6f8' : WALLS[Math.floor(r() * WALLS.length)];
    const roof = o.hero ? '#5f7f99' : ROOFS[Math.floor(r() * ROOFS.length)];
    const accent = o.hero ? '#e94e1b' : ACCENTS[Math.floor(r() * ACCENTS.length)];
    const rise = W * 0.12;
    // Soubassement béton + murs en bardage.
    this.box('concrete', L + 0.4, 1.2, W + 0.4, 0, 0.6, 0, world, '#b9b4aa');
    this.box('wall', L, H - 1.2, W, 0, 1.2 + (H - 1.2) / 2, 0, world, wall);
    // Pignons triangulaires.
    const tri = new THREE.Shape([new THREE.Vector2(-W / 2, 0), new THREE.Vector2(W / 2, 0), new THREE.Vector2(0, rise)]);
    for (const sx of [-1, 1]) {
      const g = new THREE.ShapeGeometry(tri);
      const m = new THREE.Matrix4().compose(new THREE.Vector3((sx * L) / 2, H, 0), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, (sx * Math.PI) / 2, 0)), new THREE.Vector3(1, 1, 1));
      this.add('wall', g, m, world, wall);
    }
    // Toiture à deux pans avec débord, nervures dans le sens de la pente.
    const slope = Math.atan2(rise, W / 2);
    const slab = Math.hypot(W / 2, rise) + 0.6;
    for (const sz of [-1, 1]) {
      this.box('roof', L + 1.2, 0.22, slab, 0, H + rise / 2 + 0.1, (sz * W) / 4, world, roof, sz * slope, 1.5);
      // Lanterneaux (bandes translucides) le long du faîtage.
      for (let x = -L / 2 + 4; x < L / 2 - 3; x += 9) this.box('glass', 3.2, 0.12, 1.6, x, H + rise * 0.62 + 0.25, (sz * W) / 7, world, '#bfe3f5', sz * slope);
    }
    // Extracteurs sur le faîtage.
    for (let x = -L / 2 + 6; x < L / 2 - 4; x += 12) {
      const m = new THREE.Matrix4().makeTranslation(x, H + rise + 0.6, 0);
      this.add('pole', new THREE.CylinderGeometry(0.45, 0.55, 1.2, 10), m, world, '#9aa4ad');
    }
    // Portes sectionnelles + quai de chargement sur la façade avant (+z).
    const doors = Math.max(1, Math.floor(L / 14));
    for (let i = 0; i < doors; i++) {
      const x = -L / 2 + (L / doors) * (i + 0.5);
      this.box('door', 4.4, 4.8, 0.25, x, 1.2 + 2.4, W / 2 + 0.12, world, '#ffffff', 0, 6);
      this.box('accent', 4.8, 0.3, 0.4, x, 1.2 + 4.95, W / 2 + 0.2, world, accent);
    }
    this.box('concrete', L * 0.85, 1.15, 3.2, 0, 0.58, W / 2 + 1.6, world, '#a9a49b');
    // Bâtiment de bureaux R+1 accolé au pignon, bandeau en couleur d'accent.
    const ow = Math.min(9, L * 0.22), od = W * 0.55;
    this.box('office', ow, 7, od, -L / 2 - ow / 2 + 0.01, 3.5, W / 2 - od / 2, world, '#ffffff', 0, 3.2);
    this.box('accent', ow + 0.3, 1, od + 0.3, -L / 2 - ow / 2, 7.5, W / 2 - od / 2, world, accent);
    this.box('glass', 2.2, 2.6, 0.2, -L / 2 - ow / 2, 1.3, W / 2 + 0.05, world, '#8ec9e8');
    // Camion à quai.
    if (o.truck) {
      const tx = -L / 2 + (L / doors) * 0.5;
      const tc = TRUCKS[Math.floor(r() * TRUCKS.length)];
      this.box('truck', 2.5, 3.8, 12.5, tx, 2.2, W / 2 + 3.2 + 6.25, world, '#f3f4f5');
      this.box('truck', 2.5, 3.0, 2.6, tx, 1.9, W / 2 + 3.2 + 12.5 + 1.4, world, tc);
      this.box('concrete', 2.3, 0.9, 13, tx, 0.45, W / 2 + 3.2 + 7, world, '#2b2b2b');
    }
  }

  /** Cour en enrobé sur le lot (anneau du lot réduit), avec places de stationnement marquées. */
  addYard(ring: THREE.Vector2[], c: THREE.Vector2, angle: number, front: number): void {
    const shape = new THREE.Shape(ring.map((p) => new THREE.Vector2(c.x + (p.x - c.x) * 0.94, -(c.y + (p.y - c.y) * 0.94))));
    const flat = new THREE.Matrix4().makeRotationX(-Math.PI / 2).premultiply(new THREE.Matrix4().makeTranslation(0, 0.09, 0));
    this.add('asphalt', new THREE.ShapeGeometry(shape), flat, new THREE.Matrix4(), '#ffffff', 6);
    // Marquage : 8 places devant les bureaux.
    const world = new THREE.Matrix4().compose(new THREE.Vector3(c.x, 0, c.y), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, -angle, 0)), new THREE.Vector3(1, 1, 1));
    for (let i = 0; i < 8; i++) this.box('paint', 0.12, 0.02, 5, -front + i * 2.6, 0.11, front * 0.55, world, '#f5f5f0');
  }

  /** Candélabre (mât + crosse + luminaire). */
  addLight(x: number, z: number, angle: number): void {
    const world = new THREE.Matrix4().compose(new THREE.Vector3(x, 0, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, -angle, 0)), new THREE.Vector3(1, 1, 1));
    this.add('pole', new THREE.CylinderGeometry(0.09, 0.14, 9, 8), new THREE.Matrix4().makeTranslation(0, 4.5, 0), world, '#7d8790');
    this.box('pole', 0.12, 0.12, 2.2, 0, 8.9, 1.1, world, '#7d8790');
    this.box('glass', 0.5, 0.15, 0.9, 0, 8.8, 2.1, world, '#fff6d8');
  }

  /** Fusionne toutes les pièces par matériau : quelques maillages pour toute la zone. */
  build(shadows = true): THREE.Group {
    const group = new THREE.Group();
    const mats = materials();
    for (const [key, geos] of this.parts) {
      if (!geos.length) continue;
      const merged = mergeGeometries(geos, false);
      geos.forEach((g) => g.dispose());
      if (!merged) continue;
      const mesh = new THREE.Mesh(merged, mats[key]);
      mesh.castShadow = shadows && key !== 'asphalt' && key !== 'paint';
      mesh.receiveShadow = true;
      group.add(mesh);
    }
    this.parts.clear();
    return group;
  }
}

/** Repère du lot : angle du grand côté, et rectangle orienté (longueur, largeur, centre) du lot. */
export function lotFrame(ring: THREE.Vector2[]): { angle: number; len: number; wid: number; center: THREE.Vector2 } {
  let best = 0;
  let angle = 0;
  for (let i = 0; i < ring.length - 1; i++) {
    const d = ring[i + 1].clone().sub(ring[i]);
    if (d.lengthSq() > best) { best = d.lengthSq(); angle = Math.atan2(d.y, d.x); }
  }
  const ca = Math.cos(-angle), sa = Math.sin(-angle);
  const loc = ring.map((p) => new THREE.Vector2(p.x * ca - p.y * sa, p.x * sa + p.y * ca));
  const xs = loc.map((p) => p.x), ys = loc.map((p) => p.y);
  const mx = (Math.min(...xs) + Math.max(...xs)) / 2, my = (Math.min(...ys) + Math.max(...ys)) / 2;
  const center = new THREE.Vector2(mx * Math.cos(angle) - my * Math.sin(angle), mx * Math.sin(angle) + my * Math.cos(angle));
  return { angle, len: Math.max(...xs) - Math.min(...xs), wid: Math.max(...ys) - Math.min(...ys), center };
}
