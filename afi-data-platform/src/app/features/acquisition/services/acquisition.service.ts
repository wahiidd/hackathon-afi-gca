import { Injectable, computed, effect, inject, signal } from '@angular/core';
import { catchError, firstValueFrom, of } from 'rxjs';
import type { Feature, MultiPolygon, Polygon } from 'geojson';
import { DataPlatformService, LotCollection, LotProperties, PlatformZoneDetails } from '../../../core/services/data-platform.service';
import { InventoryService } from '../../../core/services/inventory.service';
import { UiStateService } from '../../../core/services/ui-state.service';
import { AccountService } from '../../../core/services/account.service';
import { normalize } from '../../../core/utils/text';
import {
  AcquisitionDraft, AcquisitionRequest, Applicant, DocType, FinanceInfo, ProjectInfo, RequestDocument, SelectedLot, emptyDraft,
} from '../models/acquisition.model';
import { requiredDocs, stepErrors } from '../models/acquisition.validators';
import { AcquisitionApi } from './acquisition-api';

/** Lot tel qu'affiché dans la liste et sur la carte de sélection. */
export interface ZoneLot {
  lotNum: string;
  areaM2: number | null;
  available: boolean;
  atAuction: boolean;
  sector: string | null;
  lat: number | null;
  lon: number | null;
  priceM2: number | null;
  indicativePrice: number | null;
}

export interface ZoneData {
  details: PlatformZoneDetails['zone'] | null;
  lots: ZoneLot[];
  geojson: LotCollection | null;
}

export interface ZoneOption { code: string; name: string; governorate: string; available: number; total: number; lat: number; lon: number }

const DRAFT_KEY = 'afi-acquisition-draft-v1';

/**
 * Service métier UNIQUE de la demande d'acquisition.
 * Le formulaire en étapes et l'assistant conversationnel ne font que lire et modifier ce dossier.
 * Le brouillon est gardé dans sessionStorage (effacé à la fermeture de l'onglet) ; les pièces jointes restent en mémoire.
 */
@Injectable({ providedIn: 'root' })
export class AcquisitionService {
  private readonly api = inject(DataPlatformService);
  private readonly inventory = inject(InventoryService);
  private readonly ui = inject(UiStateService);
  private readonly account = inject(AccountService);
  private readonly backend = inject(AcquisitionApi);

  readonly draft = signal<AcquisitionDraft>(this.restore());
  /** Fichiers joints : en mémoire seulement, jamais écrits sur le disque du navigateur. */
  readonly files = new Map<DocType, File>();
  readonly submitting = signal(false);
  readonly submitError = signal('');
  readonly submitted = signal<AcquisitionRequest | null>(null);
  readonly requests = signal<AcquisitionRequest[]>(this.backend.list());
  /** Étapes où l'utilisateur a tenté d'avancer : on y affiche les erreurs. */
  readonly attempted = signal<Set<number>>(new Set());

  readonly step = computed(() => this.draft().step);
  readonly started = computed(() => {
    const d = this.draft();
    return !!(d.applicant.type || d.lot || d.project.name);
  });

  /** Gouvernorats (24) et zones de l'inventaire AFI. */
  readonly governorates = computed(() => [...new Set(this.inventory.records().map((r) => r.governorate))].sort((a, b) => a.localeCompare(b, 'fr')));
  readonly zones = computed<ZoneOption[]>(() => this.inventory.records().map((r) => ({
    code: r.code, name: r.name, governorate: r.governorate,
    available: r.mapData.availableLots, total: r.mapData.totalLots,
    lon: r.mapData.coordinates[0], lat: r.mapData.coordinates[1],
  })));

  private readonly zoneCache = new Map<string, Promise<ZoneData>>();

  constructor() {
    effect(() => {
      const d = this.draft();
      try { sessionStorage.setItem(DRAFT_KEY, JSON.stringify(d)); } catch { /* ignoré */ }
    });
    // Les pièces ne survivent pas à un rechargement : on retire leur trace pour ne rien laisser croire.
    if (this.draft().documents.length) this.draft.update((d) => ({ ...d, documents: [] }));
    // Statuts à jour : l'agent AFI a peut-être accepté ou refusé une demande depuis la dernière visite.
    void this.backend.refresh().then((l) => this.requests.set(l));
  }

  // ------------------------------------------------------------------ navigation
  open(step?: number): void {
    if (step !== undefined) this.goTo(step);
    this.submitted.set(null);
    this.ui.tab.set('acquisition');
  }

  goTo(step: number): void {
    this.draft.update((d) => ({ ...d, step: Math.max(0, Math.min(5, step)) }));
  }

  /** Avance si l'étape est valide ; sinon marque l'étape pour afficher les erreurs. */
  next(): boolean {
    const s = this.step();
    this.attempted.update((x) => new Set(x).add(s));
    if (stepErrors(this.draft(), s).length) return false;
    this.goTo(s + 1);
    return true;
  }

  errors(step: number): string[] { return stepErrors(this.draft(), step); }
  firstIncompleteStep(): number {
    for (let s = 0; s <= 4; s++) if (this.errors(s).length) return s;
    return 5;
  }

  reset(): void {
    this.files.clear();
    this.attempted.set(new Set());
    this.submitted.set(null);
    this.draft.set(emptyDraft());
  }

  // ------------------------------------------------------------------ mises à jour (formulaire et assistant)
  patchApplicant(p: Partial<Applicant>): void { this.draft.update((d) => ({ ...d, applicant: { ...d.applicant, ...p }, updatedAt: new Date().toISOString() })); }
  patchProject(p: Partial<ProjectInfo>): void { this.draft.update((d) => ({ ...d, project: { ...d.project, ...p }, updatedAt: new Date().toISOString() })); }
  patchFinance(p: Partial<FinanceInfo>): void { this.draft.update((d) => ({ ...d, finance: { ...d.finance, ...p }, updatedAt: new Date().toISOString() })); }
  setConsent(kind: 'consentAccuracy' | 'consentTerms', value: boolean): void { this.draft.update((d) => ({ ...d, [kind]: value })); }

  selectLot(lot: SelectedLot | null): void {
    this.draft.update((d) => ({
      ...d,
      lot,
      // La procédure découle du lot : enchère s'il est publié aux enchères, sinon vente directe.
      finance: { ...d.finance, acquisitionType: lot ? (lot.atAuction ? 'enchere' : 'directe') : '' },
      project: { ...d.project, requiredArea: d.project.requiredArea ?? lot?.areaM2 ?? null },
      updatedAt: new Date().toISOString(),
    }));
  }

  /** Depuis la fiche d'un lot (carte principale) : préremplit le terrain puis ouvre le formulaire. */
  async startFromLot(code: string, lotNum: string): Promise<void> {
    const lot = await this.lotFromApi(code, lotNum);
    if (lot) this.selectLot(lot);
    this.open(this.draft().applicant.type ? this.firstIncompleteStep() : 0);
  }

  async lotFromApi(code: string, lotNum: string): Promise<SelectedLot | null> {
    const res = await firstValueFrom(this.api.lotDetails(code, lotNum).pipe(catchError(() => of(null))));
    const l = res?.data?.lot;
    if (!l) return null;
    const zone = this.zones().find((z) => z.code === code);
    const auction = res!.data.auction;
    return {
      governorate: zone?.governorate ?? '',
      codeZone: code,
      zoneName: l.zone_name_fr ?? zone?.name ?? code,
      lotNum: l.lot_num,
      areaM2: Number(l.area_lotted_m2 ?? l.shape_area_m2) || null,
      priceM2: l.price_m2,
      indicativePrice: l.indicative_price_tnd,
      available: l.available,
      atAuction: !!auction && auction.status_display !== 'terminee' && auction.status_display !== 'annulee',
      regionalDev: l.regional_dev,
      lat: l.lat,
      lon: l.lon,
    };
  }

  toSelected(zone: ZoneOption, z: ZoneData, lot: ZoneLot): SelectedLot {
    return {
      governorate: zone.governorate, codeZone: zone.code, zoneName: z.details?.name_fr ?? zone.name, lotNum: lot.lotNum,
      areaM2: lot.areaM2, priceM2: lot.priceM2, indicativePrice: lot.indicativePrice, available: lot.available,
      atAuction: lot.atAuction, regionalDev: !!z.details?.regional_dev, lat: lot.lat, lon: lot.lon,
    };
  }

  // ------------------------------------------------------------------ données terrain (plateforme de données)
  zonesOf(governorate: string): ZoneOption[] {
    return this.zones().filter((z) => z.governorate === governorate).sort((a, b) => b.available - a.available || a.name.localeCompare(b.name, 'fr'));
  }

  findGovernorate(text: string): string | null {
    const t = normalize(text);
    return this.governorates().find((g) => t.includes(normalize(g))) ?? null;
  }

  findZone(governorate: string, text: string): ZoneOption | null {
    const t = normalize(text);
    const list = this.zonesOf(governorate);
    return list.find((z) => normalize(z.name) === t) ?? list.find((z) => t.includes(normalize(z.name)) || normalize(z.name).includes(t)) ?? null;
  }

  loadZone(code: string): Promise<ZoneData> {
    if (!this.zoneCache.has(code)) {
      const p = Promise.all([
        firstValueFrom(this.api.zoneDetails(code).pipe(catchError(() => of(null)))),
        firstValueFrom(this.api.zoneLots(code).pipe(catchError(() => of(null)))),
        firstValueFrom(this.api.auctions({ code_zone: code }).pipe(catchError(() => of(null)))),
      ]).then(([det, lots, auc]) => {
        if (!det && !lots) throw new Error('unreachable');
        const details = det?.data?.zone ?? null;
        const price = details?.price_m2 ?? null;
        const auctionLots = new Set((auc?.data ?? []).filter((a) => a.status_display === 'a_venir' || a.status_display === 'en_cours').map((a) => String(a.lot_num)));
        const seen = new Set<string>();
        const out: ZoneLot[] = [];
        for (const f of lots?.data?.features ?? []) {
          const num = String(f.properties.lot_num ?? '').trim();
          if (!num || seen.has(num)) continue;
          seen.add(num);
          const [lon, lat] = centroid(f);
          const area = f.properties.area_m2 ? Math.round(f.properties.area_m2) : null;
          out.push({
            lotNum: num, areaM2: area, available: f.properties.available, atAuction: auctionLots.has(num),
            sector: f.properties.project_sector, lat, lon, priceM2: price,
            indicativePrice: price && area ? Math.round(price * area) : null,
          });
        }
        out.sort((a, b) => a.lotNum.localeCompare(b.lotNum, 'fr', { numeric: true }));
        return { details, lots: out, geojson: lots?.data ?? null };
      });
      p.catch(() => this.zoneCache.delete(code));
      this.zoneCache.set(code, p);
    }
    return this.zoneCache.get(code)!;
  }

  // ------------------------------------------------------------------ pièces jointes
  attach(type: DocType, file: File): void {
    this.files.set(type, file);
    const doc: RequestDocument = { type, fileName: file.name, size: file.size, mime: file.type, uploadedAt: new Date().toISOString() };
    this.draft.update((d) => ({ ...d, documents: [...d.documents.filter((x) => x.type !== type), doc] }));
  }

  detach(type: DocType): void {
    this.files.delete(type);
    this.draft.update((d) => ({ ...d, documents: d.documents.filter((x) => x.type !== type) }));
  }

  missingDocs(): DocType[] {
    const d = this.draft();
    return requiredDocs(d).filter((t) => !d.documents.some((x) => x.type === t));
  }

  // ------------------------------------------------------------------ soumission
  async submit(): Promise<AcquisitionRequest | null> {
    if (this.submitting()) return null; // protection contre le double envoi
    for (let s = 0; s <= 5; s++) {
      if (this.errors(s).length) { this.attempted.update((x) => new Set(x).add(s)); this.goTo(s); return null; }
    }
    this.submitting.set(true);
    this.submitError.set('');
    try {
      const req = await this.backend.submit(this.draft());
      this.requests.set(this.backend.list());
      this.account.request(req.lot.codeZone, req.lot.lotNum, req.lot.zoneName, req.reference);
      this.files.clear();
      this.attempted.set(new Set());
      this.draft.set(emptyDraft());
      this.submitted.set(req);
      return req;
    } catch (e) {
      this.submitError.set(e instanceof Error ? e.message : 'Envoi impossible.');
      return null;
    } finally {
      this.submitting.set(false);
    }
  }

  private restore(): AcquisitionDraft {
    try {
      const s = JSON.parse(sessionStorage.getItem(DRAFT_KEY) ?? 'null');
      if (s?.applicant && s?.project) {
        const base = emptyDraft();
        return { ...base, ...s, applicant: { ...base.applicant, ...s.applicant }, project: { ...base.project, ...s.project }, finance: { ...base.finance, ...s.finance } };
      }
    } catch { /* ignoré */ }
    return emptyDraft();
  }
}

function centroid(f: Feature<Polygon | MultiPolygon, LotProperties>): [number | null, number | null] {
  const g = f.geometry as { type: string; coordinates?: number[][][] | number[][][][] } | null;
  if (!g?.coordinates || (g.type !== 'Polygon' && g.type !== 'MultiPolygon')) return [null, null];
  const ring = (g.type === 'Polygon' ? g.coordinates[0] : (g.coordinates as number[][][][])[0]?.[0]) as number[][] | undefined;
  if (!ring?.length) return [null, null];
  let x = 0, y = 0;
  for (const [lon, lat] of ring) { x += lon; y += lat; }
  return [Math.round((x / ring.length) * 1e6) / 1e6, Math.round((y / ring.length) * 1e6) / 1e6];
}
