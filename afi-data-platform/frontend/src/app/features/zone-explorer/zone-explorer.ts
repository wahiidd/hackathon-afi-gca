import { Component, ElementRef, NgZone, OnDestroy, afterNextRender, inject, input, output, signal, viewChild } from '@angular/core';
import { DecimalPipe } from '@angular/common';
import { firstValueFrom } from 'rxjs';
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { PointerLockControls } from 'three/examples/jsm/controls/PointerLockControls.js';
import { Sky } from 'three/examples/jsm/objects/Sky.js';
import type { MultiPolygon, Polygon } from 'geojson';
import { DataPlatformService, LotProperties, PlatformZoneDetails } from '../../core/services/data-platform.service';

/**
 * Visite à pied d'une zone en 3D, façon jeu (vue à la première personne).
 * Sol = imagerie satellite Esri, lots de l'API, bâtiments Kenney (CC0) sur les lots occupés,
 * bâtiment du projet sur le lot choisi. Aucune clé, aucun compte.
 */
interface LotMesh { num: string; area: number; available: boolean; sector: string | null; ring: THREE.Vector2[] }

const SAT_URL = (z: number, x: number, y: number) =>
  `https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/${z}/${y}/${x}`;
const EYE = 1.7;
const WALK = 6;
const RUN = 16;
const FLY = 40;

@Component({
  selector: 'app-zone-explorer',
  template: `
    <div class="ze-root">
      <div #host class="ze-canvas"></div>

      <div class="ze-top">
        <div class="ze-badge glass glass-dark">
          <span class="live"></span>
          <div><strong>{{ title() }}</strong><small>{{ subtitle() }}</small></div>
        </div>
        <button class="pill ghost-dark ze-close" type="button" (click)="close()">✕ Quitter</button>
      </div>

      @if (locked()) { <div class="ze-cross" aria-hidden="true"></div> }

      @if (here(); as h) {
        <div class="ze-lot glass" [class.free]="h.available">
          <span class="tag">{{ h.available ? 'Disponible' : 'Occupé' }}</span>
          <strong>Lot {{ h.num }}</strong>
          <small>{{ h.area ? (h.area | number:'1.0-0') + ' m²' : 'surface inconnue' }}{{ h.sector ? ' · ' + h.sector : '' }}</small>
        </div>
      }

      <div class="ze-help glass glass-dark">
        <span><kbd>Z</kbd><kbd>Q</kbd><kbd>S</kbd><kbd>D</kbd> marcher</span>
        <span><kbd>Maj</kbd> courir</span>
        <span><kbd>Espace</kbd> sauter</span>
        <span><kbd>V</kbd> {{ flying() ? 'marcher' : 'voler' }}</span>
        <span><kbd>Échap</kbd> pause</span>
      </div>

      @if (!locked()) {
        <div class="ze-start">
          <div class="ze-start-card glass glass-dark">
            @if (status()) {
              <div class="ze-loading"><span class="map-spinner"></span>{{ status() }}</div>
            } @else {
              <h2>{{ title() }}</h2>
              <p>Promenez-vous dans la zone comme dans un jeu. Les lots verts sont disponibles ;
                 le bâtiment bleu est votre projet indicatif.</p>
              <button class="pill primary big" type="button" (click)="play()">▶ Cliquer pour explorer</button>
              <small>Souris : regarder · ZQSD : se déplacer · Maj : courir · Espace : sauter · V : voler</small>
            }
          </div>
        </div>
      }
    </div>
  `,
  styleUrl: './zone-explorer.css',
  imports: [DecimalPipe],
})
export class ZoneExplorer implements OnDestroy {
  readonly code = input.required<string>();
  readonly projectLot = input<string | null>(null);
  readonly closed = output<void>();

  protected readonly title = signal('Zone');
  protected readonly subtitle = signal('');
  protected readonly status = signal('Préparation de la zone…');
  protected readonly locked = signal(false);
  protected readonly flying = signal(false);
  protected readonly here = signal<LotMesh | null>(null);

  private readonly host = viewChild.required<ElementRef<HTMLElement>>('host');
  private readonly api = inject(DataPlatformService);
  private readonly zone = inject(NgZone);

  private renderer?: THREE.WebGLRenderer;
  private scene = new THREE.Scene();
  private camera = new THREE.PerspectiveCamera(70, 1, 0.1, 6000);
  private controls?: PointerLockControls;
  private clock = new THREE.Clock();
  private frame = 0;
  private keys = new Set<string>();
  private velocityY = 0;
  private grounded = true;
  private lots: LotMesh[] = [];
  private spawn?: { at: THREE.Vector2; size: number };
  private resizeObs?: ResizeObserver;
  private disposed = false;

  private readonly onKey = (e: KeyboardEvent, down: boolean) => {
    if (e.code === 'KeyV' && down) { this.flying.update((f) => !f); this.velocityY = 0; return; }
    if (down) this.keys.add(e.code); else this.keys.delete(e.code);
    if (['Space', 'ArrowUp', 'ArrowDown'].includes(e.code)) e.preventDefault();
  };
  private readonly keyDown = (e: KeyboardEvent) => this.onKey(e, true);
  private readonly keyUp = (e: KeyboardEvent) => this.onKey(e, false);

  constructor() {
    afterNextRender(() => { void this.build(); });
  }

  protected play(): void { this.controls?.lock(); }
  protected close(): void { this.controls?.unlock(); this.closed.emit(); }

  ngOnDestroy(): void {
    this.disposed = true;
    cancelAnimationFrame(this.frame);
    window.removeEventListener('keydown', this.keyDown);
    window.removeEventListener('keyup', this.keyUp);
    this.resizeObs?.disconnect();
    this.controls?.disconnect();
    this.scene.traverse((o) => {
      const m = o as THREE.Mesh;
      m.geometry?.dispose();
      const mats = Array.isArray(m.material) ? m.material : m.material ? [m.material] : [];
      mats.forEach((mat) => { (mat as THREE.MeshStandardMaterial).map?.dispose(); mat.dispose(); });
    });
    this.renderer?.dispose();
    this.renderer?.domElement.remove();
  }

  // ---------------------------------------------------------------- construction de la scène
  private async build(): Promise<void> {
    const el = this.host().nativeElement;
    const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 0.85;
    el.appendChild(renderer.domElement);
    this.renderer = renderer;
    this.resizeObs = new ResizeObserver(() => this.resize());
    this.resizeObs.observe(el);
    this.resize();

    this.controls = new PointerLockControls(this.camera, renderer.domElement);
    this.controls.addEventListener('lock', () => this.zone.run(() => this.locked.set(true)));
    this.controls.addEventListener('unlock', () => this.zone.run(() => this.locked.set(false)));
    window.addEventListener('keydown', this.keyDown);
    window.addEventListener('keyup', this.keyUp);

    try {
      const [details, lots] = await Promise.all([
        firstValueFrom(this.api.zoneDetails(this.code())),
        firstValueFrom(this.api.zoneLots(this.code())),
      ]);
      const zone = details.data.zone;
      if (zone.lat == null || zone.lon == null) throw new Error('coordonnées inconnues');
      this.title.set(zone.name_fr);
      this.subtitle.set(`${zone.governorate_fr} · ${zone.lots_available} lot(s) disponible(s)`);
      const origin = { lat: zone.lat, lon: zone.lon };
      const features = lots.data.features;
      // Repère local en mètres, centré sur les lots (ou la zone).
      const ll = features.flatMap((f) => outer(f.geometry));
      const center = ll.length
        ? { lon: avg(ll.map((p) => p[0])), lat: avg(ll.map((p) => p[1])) }
        : origin;
      const toLocal = (lon: number, lat: number) => new THREE.Vector2(
        (lon - center.lon) * 111320 * Math.cos((center.lat * Math.PI) / 180),
        -(lat - center.lat) * 110540,
      );
      this.lots = features.map((f) => ({
        num: f.properties.lot_num ?? '?',
        area: Number(f.properties.area_m2) || 0,
        available: !!f.properties.available,
        sector: f.properties.project_sector,
        ring: outer(f.geometry).map(([lon, lat]) => toLocal(lon, lat)),
      }));

      this.status.set('Chargement de l’image satellite…');
      const bboxLL = ll.length ? bbox(ll) : { minX: center.lon - 0.006, maxX: center.lon + 0.006, minY: center.lat - 0.005, maxY: center.lat + 0.005 };
      const pad = 0.0025;
      const area = { minX: bboxLL.minX - pad, maxX: bboxLL.maxX + pad, minY: bboxLL.minY - pad, maxY: bboxLL.maxY + pad };
      this.buildEnvironment(toLocal, area);
      await this.buildGround(toLocal, area);
      this.status.set('Construction des lots et des bâtiments…');
      await this.buildLots(details.data);
      this.placePlayer();
      this.status.set('');
      this.loop();
    } catch {
      this.status.set('Impossible de charger cette zone (API sur le port 8800 ?).');
    }
  }

  private buildEnvironment(toLocal: (lon: number, lat: number) => THREE.Vector2, area: Box): void {
    const sky = new Sky();
    sky.scale.setScalar(10000);
    const u = sky.material.uniforms;
    u['turbidity'].value = 6;
    u['rayleigh'].value = 1.4;
    u['mieCoefficient'].value = 0.004;
    u['mieDirectionalG'].value = 0.85;
    const sun = new THREE.Vector3().setFromSphericalCoords(1, THREE.MathUtils.degToRad(58), THREE.MathUtils.degToRad(215));
    u['sunPosition'].value.copy(sun);
    this.scene.add(sky);
    this.scene.fog = new THREE.Fog(0xcfe0ea, 600, 3200);

    this.scene.add(new THREE.HemisphereLight(0xdfefff, 0xb59a74, 1.3));
    const light = new THREE.DirectionalLight(0xfff1dc, 3.2);
    const a = toLocal(area.minX, area.minY);
    const b = toLocal(area.maxX, area.maxY);
    const half = Math.max(Math.abs(a.x - b.x), Math.abs(a.y - b.y)) / 2 + 50;
    light.position.copy(sun.clone().multiplyScalar(half * 2));
    light.castShadow = true;
    light.shadow.mapSize.set(4096, 4096);
    light.shadow.bias = -0.0004;
    Object.assign(light.shadow.camera, { left: -half, right: half, top: half, bottom: -half, near: 1, far: half * 5 });
    this.scene.add(light);
  }

  /** Sol : tuiles satellite Esri assemblées en une texture, sur un grand terrain sablonneux. */
  private async buildGround(toLocal: (lon: number, lat: number) => THREE.Vector2, area: Box): Promise<void> {
    const far = new THREE.Mesh(
      new THREE.CircleGeometry(5000, 64),
      new THREE.MeshStandardMaterial({ color: 0xbfa77f, roughness: 1 }),
    );
    far.rotation.x = -Math.PI / 2;
    far.position.y = -0.05;
    far.receiveShadow = true;
    this.scene.add(far);

    const a = toLocal(area.minX, area.maxY); // nord-ouest
    const b = toLocal(area.maxX, area.minY); // sud-est
    const w = b.x - a.x;
    const h = b.y - a.y;
    let map: THREE.Texture | null = null;
    try { map = await satelliteTexture(area, 18); } catch { map = null; }
    if (map) map.anisotropy = this.renderer?.capabilities.getMaxAnisotropy() ?? 1;
    const ground = new THREE.Mesh(
      new THREE.PlaneGeometry(w, h),
      new THREE.MeshStandardMaterial({ map, color: map ? 0xffffff : 0xc9b48c, roughness: 0.95 }),
    );
    ground.rotation.x = -Math.PI / 2;
    ground.position.set(a.x + w / 2, 0, a.y + h / 2);
    ground.receiveShadow = true;
    this.scene.add(ground);
  }

  private async buildLots(details: PlatformZoneDetails): Promise<void> {
    const model = await loadModel('models/building-a.glb');
    const urban = details.rules.find((r) => r.kind === 'zone_urbanism')?.params ?? {};
    const cos = Math.min(parseFloat(String(urban['cos'] ?? '0.5').replace(',', '.')) || 0.5, 1);
    const heights = String(urban['height'] ?? '').split('m')[0].match(/\d+(?:[.,]\d+)?/g) ?? [];
    const maxH = heights.length ? Math.max(...heights.map((x) => parseFloat(x.replace(',', '.')))) : 12;
    const free = this.lots.filter((l) => l.available);
    const target = this.projectLot() ?? free.slice().sort((x, y) => y.area - x.area)[0]?.num ?? null;

    const freeMat = new THREE.MeshStandardMaterial({ color: 0x18c25a, transparent: true, opacity: 0.32, roughness: 0.8, depthWrite: false });
    const takenMat = new THREE.MeshStandardMaterial({ color: 0x9aa3ab, transparent: true, opacity: 0.18, roughness: 0.9, depthWrite: false });
    const selMat = new THREE.MeshStandardMaterial({ color: 0xe94e1b, transparent: true, opacity: 0.4, depthWrite: false });
    const curbMat = new THREE.MeshStandardMaterial({ color: 0xeeeeea, roughness: 0.7 });
    let seed = 7;
    const rand = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);

    for (const lot of this.lots) {
      if (lot.ring.length < 3) continue;
      const shape = new THREE.Shape(lot.ring.map((p) => new THREE.Vector2(p.x, -p.y)));
      const fill = new THREE.Mesh(new THREE.ShapeGeometry(shape), lot.num === target ? selMat : lot.available ? freeMat : takenMat);
      fill.rotation.x = -Math.PI / 2;
      fill.position.y = 0.06;
      fill.receiveShadow = true;
      this.scene.add(fill);
      // Bordure : petit trottoir blanc autour du lot.
      this.scene.add(curb(lot.ring, curbMat));

      const c = centroid(lot.ring);
      const bearing = longestEdgeAngle(lot.ring);
      const side = Math.sqrt(Math.max(lot.area, 200) * cos) * 0.9;
      if (lot.num === target) {
        this.spawn = { at: c, size: side };
        this.scene.add(placeModel(model, c, side, maxH, bearing, 0x4fc3f7));
        this.scene.add(glowRing(c, side * 0.85));
      } else if (!lot.available) {
        const hgt = 7 + rand() * Math.min(maxH, 14);
        this.scene.add(placeModel(model, c, side * (0.75 + rand() * 0.2), hgt, bearing, null));
      } else {
        this.scene.add(labelSprite(`Lot ${lot.num}`, lot.area, c));
      }
    }
    this.scene.add(trees(this.lots, rand));
  }

  private placePlayer(): void {
    if (this.spawn) {
      // Départ : face au bâtiment du projet, à quelques dizaines de mètres.
      const d = Math.max(this.spawn.size * 1.6, 35);
      this.camera.position.set(this.spawn.at.x - d * 0.6, EYE, this.spawn.at.y + d);
      this.camera.lookAt(this.spawn.at.x, EYE + 5, this.spawn.at.y);
      return;
    }
    const all = this.lots.flatMap((l) => l.ring);
    const box = all.length ? bbox(all.map((p) => [p.x, p.y])) : { minX: -50, maxX: 50, minY: -50, maxY: 50 };
    // Départ : au sud de la zone, regard vers le nord (vers les lots).
    this.camera.position.set((box.minX + box.maxX) / 2, EYE, box.maxY + 40);
    this.camera.lookAt((box.minX + box.maxX) / 2, EYE + 4, (box.minY + box.maxY) / 2);
  }

  // ---------------------------------------------------------------- boucle de jeu
  private loop(): void {
    this.zone.runOutsideAngular(() => {
      const tick = () => {
        if (this.disposed) return;
        this.frame = requestAnimationFrame(tick);
        const dt = Math.min(this.clock.getDelta(), 0.05);
        if (this.controls?.isLocked) this.move(dt);
        this.renderer?.render(this.scene, this.camera);
      };
      tick();
    });
  }

  private move(dt: number): void {
    const k = this.keys;
    const fly = this.flying();
    const speed = fly ? FLY : k.has('ShiftLeft') || k.has('ShiftRight') ? RUN : WALK;
    const fwd = (k.has('KeyW') || k.has('ArrowUp') ? 1 : 0) - (k.has('KeyS') || k.has('ArrowDown') ? 1 : 0);
    const right = (k.has('KeyD') || k.has('ArrowRight') ? 1 : 0) - (k.has('KeyA') || k.has('ArrowLeft') ? 1 : 0);
    const c = this.controls!;
    if (fwd) c.moveForward(fwd * speed * dt);
    if (right) c.moveRight(right * speed * dt);
    const pos = this.camera.position;
    if (fly) {
      if (k.has('Space')) pos.y += speed * dt;
      if (k.has('KeyC') || k.has('ControlLeft')) pos.y = Math.max(EYE, pos.y - speed * dt);
    } else {
      if (k.has('Space') && this.grounded) { this.velocityY = 7.5; this.grounded = false; }
      this.velocityY -= 22 * dt;
      pos.y += this.velocityY * dt;
      if (pos.y <= EYE) { pos.y = EYE; this.velocityY = 0; this.grounded = true; }
    }
    // Sur quel lot est le joueur ?
    const p = new THREE.Vector2(pos.x, pos.z);
    const lot = this.lots.find((l) => inside(p, l.ring)) ?? null;
    if (lot !== this.here()) this.zone.run(() => this.here.set(lot));
  }

  private resize(): void {
    const el = this.host().nativeElement;
    const w = el.clientWidth || 1;
    const h = el.clientHeight || 1;
    this.camera.aspect = w / h;
    this.camera.updateProjectionMatrix();
    this.renderer?.setSize(w, h);
  }
}

// ====================================================================== outils géométriques
interface Box { minX: number; maxX: number; minY: number; maxY: number }

function outer(g: Polygon | MultiPolygon): number[][] {
  return (g.type === 'Polygon' ? g.coordinates[0] : g.coordinates[0]?.[0] ?? []) as number[][];
}
function avg(v: number[]): number { return v.reduce((a, b) => a + b, 0) / Math.max(v.length, 1); }
function bbox(pts: number[][]): Box {
  return {
    minX: Math.min(...pts.map((p) => p[0])), maxX: Math.max(...pts.map((p) => p[0])),
    minY: Math.min(...pts.map((p) => p[1])), maxY: Math.max(...pts.map((p) => p[1])),
  };
}
function centroid(r: THREE.Vector2[]): THREE.Vector2 {
  const pts = r.length > 1 && r[0].equals(r[r.length - 1]) ? r.slice(0, -1) : r;
  return new THREE.Vector2(avg(pts.map((p) => p.x)), avg(pts.map((p) => p.y)));
}
function longestEdgeAngle(r: THREE.Vector2[]): number {
  let best = 0;
  let angle = 0;
  for (let i = 0; i < r.length - 1; i++) {
    const d = r[i + 1].clone().sub(r[i]);
    if (d.lengthSq() > best) { best = d.lengthSq(); angle = Math.atan2(d.y, d.x); }
  }
  return angle;
}
function inside(p: THREE.Vector2, r: THREE.Vector2[]): boolean {
  let ok = false;
  for (let i = 0, j = r.length - 1; i < r.length; j = i++) {
    if ((r[i].y > p.y) !== (r[j].y > p.y) && p.x < ((r[j].x - r[i].x) * (p.y - r[i].y)) / (r[j].y - r[i].y) + r[i].x) ok = !ok;
  }
  return ok;
}

// ====================================================================== éléments de décor
function curb(ring: THREE.Vector2[], mat: THREE.Material): THREE.Group {
  const g = new THREE.Group();
  for (let i = 0; i < ring.length - 1; i++) {
    const a = ring[i];
    const b = ring[i + 1];
    const len = a.distanceTo(b);
    if (len < 0.5) continue;
    const m = new THREE.Mesh(new THREE.BoxGeometry(len, 0.18, 0.35), mat);
    m.position.set((a.x + b.x) / 2, 0.09, (a.y + b.y) / 2);
    m.rotation.y = -Math.atan2(b.y - a.y, b.x - a.x);
    m.receiveShadow = true;
    g.add(m);
  }
  return g;
}

function placeModel(model: THREE.Object3D | null, c: THREE.Vector2, side: number, height: number, angle: number, tint: number | null): THREE.Object3D {
  let obj: THREE.Object3D;
  if (model) {
    obj = model.clone(true);
    const size = new THREE.Box3().setFromObject(obj).getSize(new THREE.Vector3());
    const s = side / Math.max(size.x, size.z, 0.001);
    obj.scale.set(s, height / Math.max(size.y, 0.001), s);
    if (tint !== null) {
      obj.traverse((o) => {
        const m = o as THREE.Mesh;
        if (m.isMesh) {
          const mat = (m.material as THREE.MeshStandardMaterial).clone();
          mat.color.lerp(new THREE.Color(tint), 0.45);
          mat.emissive = new THREE.Color(tint);
          mat.emissiveIntensity = 0.12;
          m.material = mat;
        }
      });
    }
  } else {
    obj = new THREE.Mesh(new THREE.BoxGeometry(side, height, side), new THREE.MeshStandardMaterial({ color: tint ?? 0xd9d4cb }));
    obj.position.y = height / 2;
  }
  obj.traverse((o) => { if ((o as THREE.Mesh).isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  const holder = new THREE.Group();
  holder.add(obj);
  holder.position.set(c.x, 0, c.y);
  holder.rotation.y = -angle;
  return holder;
}

function glowRing(c: THREE.Vector2, r: number): THREE.Mesh {
  const ring = new THREE.Mesh(
    new THREE.RingGeometry(r, r + 1.2, 64),
    new THREE.MeshBasicMaterial({ color: 0x04b4e3, transparent: true, opacity: 0.85, side: THREE.DoubleSide }),
  );
  ring.rotation.x = -Math.PI / 2;
  ring.position.set(c.x, 0.12, c.y);
  return ring;
}

function labelSprite(text: string, area: number, c: THREE.Vector2): THREE.Sprite {
  const canvas = document.createElement('canvas');
  canvas.width = 512;
  canvas.height = 160;
  const ctx = canvas.getContext('2d')!;
  ctx.fillStyle = 'rgba(13,47,71,0.82)';
  roundRect(ctx, 8, 8, 496, 144, 36);
  ctx.fill();
  ctx.fillStyle = '#18c25a';
  ctx.fillRect(8, 8, 14, 144);
  ctx.fillStyle = '#fff';
  ctx.font = 'bold 58px Arial';
  ctx.fillText(text, 48, 76);
  ctx.font = '40px Arial';
  ctx.fillStyle = '#cfe8d8';
  ctx.fillText(area ? `${Math.round(area).toLocaleString('fr-FR')} m² · libre` : 'libre', 48, 128);
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  const sprite = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, depthTest: true, transparent: true }));
  sprite.scale.set(16, 5, 1);
  sprite.position.set(c.x, 7, c.y);
  return sprite;
}

function roundRect(ctx: CanvasRenderingContext2D, x: number, y: number, w: number, h: number, r: number): void {
  ctx.beginPath();
  ctx.moveTo(x + r, y);
  ctx.arcTo(x + w, y, x + w, y + h, r);
  ctx.arcTo(x + w, y + h, x, y + h, r);
  ctx.arcTo(x, y + h, x, y, r);
  ctx.arcTo(x, y, x + w, y, r);
  ctx.closePath();
}

/** Arbres basse définition (instanciés) autour des lots, jamais dedans. */
function trees(lots: LotMesh[], rand: () => number): THREE.Group {
  const g = new THREE.Group();
  const all = lots.flatMap((l) => l.ring);
  if (!all.length) return g;
  const box = bbox(all.map((p) => [p.x, p.y]));
  const count = 260;
  const trunkGeo = new THREE.CylinderGeometry(0.18, 0.28, 2.2, 6);
  const crownGeo = new THREE.IcosahedronGeometry(1.6, 0);
  const trunk = new THREE.InstancedMesh(trunkGeo, new THREE.MeshStandardMaterial({ color: 0x6b4f3a, roughness: 1 }), count);
  const crown = new THREE.InstancedMesh(crownGeo, new THREE.MeshStandardMaterial({ color: 0x4f7d3a, roughness: 0.9, flatShading: true }), count);
  trunk.castShadow = crown.castShadow = true;
  const m = new THREE.Matrix4();
  let n = 0;
  for (let tries = 0; tries < count * 8 && n < count; tries++) {
    const x = box.minX - 120 + rand() * (box.maxX - box.minX + 240);
    const z = box.minY - 120 + rand() * (box.maxY - box.minY + 240);
    const p = new THREE.Vector2(x, z);
    if (lots.some((l) => inside(p, l.ring))) continue;
    const s = 0.8 + rand() * 0.9;
    m.compose(new THREE.Vector3(x, 1.1 * s, z), new THREE.Quaternion(), new THREE.Vector3(s, s, s));
    trunk.setMatrixAt(n, m);
    m.compose(new THREE.Vector3(x, 2.9 * s, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, rand() * 6, 0)), new THREE.Vector3(s, s * 1.15, s));
    crown.setMatrixAt(n, m);
    n++;
  }
  trunk.count = crown.count = n;
  g.add(trunk, crown);
  return g;
}

function loadModel(url: string): Promise<THREE.Object3D | null> {
  return new Promise((resolve) => {
    new GLTFLoader().load(url, (gltf) => {
      const obj = gltf.scene;
      const box = new THREE.Box3().setFromObject(obj);
      const center = box.getCenter(new THREE.Vector3());
      obj.position.set(-center.x, -box.min.y, -center.z);
      const holder = new THREE.Group();
      holder.add(obj);
      resolve(holder);
    }, undefined, () => resolve(null));
  });
}

/** Assemble les tuiles satellite (Web Mercator) couvrant la zone en une seule texture. */
async function satelliteTexture(area: Box, z: number): Promise<THREE.Texture> {
  const px = (lon: number) => ((lon + 180) / 360) * 256 * 2 ** z;
  const py = (lat: number) => {
    const s = Math.sin((lat * Math.PI) / 180);
    return (0.5 - Math.log((1 + s) / (1 - s)) / (4 * Math.PI)) * 256 * 2 ** z;
  };
  const x0 = px(area.minX), x1 = px(area.maxX), y0 = py(area.maxY), y1 = py(area.minY);
  const tx0 = Math.floor(x0 / 256), tx1 = Math.floor(x1 / 256), ty0 = Math.floor(y0 / 256), ty1 = Math.floor(y1 / 256);
  if ((tx1 - tx0 + 1) * (ty1 - ty0 + 1) > 144) return satelliteTexture(area, z - 1);
  const canvas = document.createElement('canvas');
  canvas.width = Math.ceil(x1 - x0);
  canvas.height = Math.ceil(y1 - y0);
  const ctx = canvas.getContext('2d')!;
  const jobs: Promise<void>[] = [];
  for (let tx = tx0; tx <= tx1; tx++) {
    for (let ty = ty0; ty <= ty1; ty++) {
      jobs.push(new Promise<void>((resolve) => {
        const img = new Image();
        img.crossOrigin = 'anonymous';
        img.onload = () => { ctx.drawImage(img, tx * 256 - x0, ty * 256 - y0); resolve(); };
        img.onerror = () => resolve();
        img.src = SAT_URL(z, tx, ty);
      }));
    }
  }
  await Promise.all(jobs);
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}
