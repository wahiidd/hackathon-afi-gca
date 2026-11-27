import * as maplibregl from 'maplibre-gl';
import * as THREE from 'three';
import { SiteBuilder } from './hangar-kit';

/**
 * Couche 3D MapLibre qui pose un bâtiment glTF (Kenney « City Kit Industrial », CC0) sur un lot.
 * Le modèle est mis à l'échelle : emprise carrée de `sideM` mètres, hauteur de `heightM` mètres,
 * tourné selon le grand côté du lot.
 */
export const BUILDING_LAYER = 'afifa-building';

export interface BuildingPlacement { lngLat: [number, number]; sideM: number; heightM: number; bearingDeg: number }

export class BuildingLayer implements maplibregl.CustomLayerInterface {
  readonly id = BUILDING_LAYER;
  readonly type = 'custom' as const;
  readonly renderingMode = '3d' as const;

  private map?: maplibregl.Map;
  private renderer?: THREE.WebGLRenderer;
  private readonly scene = new THREE.Scene();
  private readonly camera = new THREE.Camera();
  private model?: THREE.Object3D;
  private modelSize = new THREE.Vector3(1, 1, 1);
  private placement?: BuildingPlacement;

  onAdd(map: maplibregl.Map, gl: WebGLRenderingContext | WebGL2RenderingContext): void {
    this.map = map;
    this.scene.add(new THREE.AmbientLight(0xffffff, 1.6));
    const sun = new THREE.DirectionalLight(0xffffff, 2.2);
    sun.position.set(60, 100, 40);
    this.scene.add(sun);
    {
      // Hangar industriel procédural (couleurs AFI), à la place du modèle de bureau générique.
      const site = new SiteBuilder(3);
      site.addHangar(0, 0, 0, 40, 24, 10, { hero: true, truck: true });
      this.model = site.build(false);
      this.modelSize = new THREE.Box3().setFromObject(this.model).getSize(new THREE.Vector3());
      // Le pied du modèle à y = 0 et centré sur x/z.
      const box = new THREE.Box3().setFromObject(this.model);
      const center = box.getCenter(new THREE.Vector3());
      this.model.position.set(-center.x, -box.min.y, -center.z);
      const holder = new THREE.Group();
      holder.add(this.model);
      holder.visible = false;
      this.scene.add(holder);
      this.model = holder;
      this.apply();
    }
    this.renderer = new THREE.WebGLRenderer({ canvas: map.getCanvas(), context: gl, antialias: true });
    this.renderer.autoClear = false;
  }

  /** Pose (ou déplace) le bâtiment. */
  place(p: BuildingPlacement): void {
    this.placement = p;
    this.apply();
  }

  /** Change seulement la hauteur (curseur du panneau). */
  setHeight(heightM: number): void {
    if (!this.placement) return;
    this.placement = { ...this.placement, heightM };
    this.apply();
  }

  hide(): void {
    this.placement = undefined;
    if (this.model) this.model.visible = false;
    this.map?.triggerRepaint();
  }

  render(_gl: WebGLRenderingContext | WebGL2RenderingContext, args: maplibregl.CustomRenderMethodInput): void {
    if (!this.renderer || !this.placement || !this.model?.visible) return;
    const origin = maplibregl.MercatorCoordinate.fromLngLat(this.placement.lngLat, 0);
    const scale = origin.meterInMercatorCoordinateUnits();
    const world = new THREE.Matrix4()
      .makeTranslation(origin.x, origin.y, origin.z)
      .scale(new THREE.Vector3(scale, -scale, scale))
      .multiply(new THREE.Matrix4().makeRotationX(Math.PI / 2));
    this.camera.projectionMatrix = new THREE.Matrix4()
      .fromArray(args.defaultProjectionData.mainMatrix as unknown as number[])
      .multiply(world);
    this.renderer.resetState();
    this.renderer.render(this.scene, this.camera);
  }

  private apply(): void {
    if (!this.model) return;
    const p = this.placement;
    if (!p) { this.model.visible = false; return; }
    const horizontal = p.sideM / Math.max(this.modelSize.x, this.modelSize.z, 0.001);
    this.model.scale.set(horizontal, p.heightM / Math.max(this.modelSize.y, 0.001), horizontal);
    this.model.rotation.y = -THREE.MathUtils.degToRad(p.bearingDeg);
    this.model.visible = true;
    this.map?.triggerRepaint();
  }
}
