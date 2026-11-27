import { Injectable, computed, effect, inject, signal, untracked } from '@angular/core';
import { FinancialZone, HistoricLot, SaleType, ZoneRecord } from '../models/inventory.model';
import { normalize, uniqueSorted } from '../utils/text';
import { InventoryService } from './inventory.service';

export const PRICE_MAX = 200;
export const AREA_MAX = 16000;

@Injectable({ providedIn: 'root' })
export class ZoneFilterService {
  private readonly inventory = inject(InventoryService);

  readonly governorate = signal('');
  readonly zone = signal('');
  readonly status = signal('');
  readonly amenities = signal<string[]>([]);
  readonly proximities = signal<string[]>([]);
  readonly financialZones = signal<FinancialZone[]>([0, 1, 2]);
  readonly saleType = signal<SaleType>('all');
  readonly priceMin = signal(0);
  readonly priceMax = signal(PRICE_MAX);
  readonly areaMin = signal(0);
  readonly areaMax = signal(AREA_MAX);

  /** Les résultats ne s'affichent qu'après un clic sur « Filtrer ». */
  readonly applied = signal(false);
  readonly selected = signal<ZoneRecord | null>(null);

  readonly governorates = computed(() => uniqueSorted(this.inventory.records().map((r) => r.governorate)));
  readonly zoneOptions = computed(() => {
    const g = this.governorate();
    return this.inventory
      .records()
      .filter((r) => !g || r.governorate === g)
      .sort((a, b) => a.name.localeCompare(b.name, 'fr'));
  });
  readonly statuses = computed(() => uniqueSorted(this.inventory.records().map((r) => r.recordStatus)));
  readonly amenityOptions = computed(() => uniqueSorted(this.inventory.records().flatMap((r) => r.amenities.map((a) => a.nom))));
  readonly proximityOptions = computed(() => uniqueSorted(this.inventory.records().flatMap((r) => r.proximities.map((p) => p.type))));

  readonly priceActive = computed(() => this.priceMin() > 0 || this.priceMax() < PRICE_MAX);
  readonly areaActive = computed(() => this.areaMin() > 0 || this.areaMax() < AREA_MAX);
  readonly priceLabel = computed(() => `${this.priceMin()} – ${this.priceMax()}`);
  readonly areaLabel = computed(() => {
    const fmt = (v: number) => (v >= 1000 ? `${Math.round(v / 100) / 10} K` : String(v));
    return `${fmt(this.areaMin())} – ${fmt(this.areaMax())}${this.areaMax() >= AREA_MAX ? '+' : ''}`;
  });

  readonly results = computed(() => {
    const governorate = this.governorate();
    const zone = this.zone();
    const status = this.status();
    const amenities = this.amenities().map(normalize);
    const proximities = this.proximities().map(normalize);
    const financialZones = this.financialZones();
    const saleType = this.saleType();
    const rangeActive = this.priceActive() || this.areaActive();
    return this.inventory.records().filter((r) => {
      if (governorate && r.governorate !== governorate) return false;
      if (zone && r.code !== zone) return false;
      if (status && r.recordStatus !== status) return false;
      if (amenities.some((amenity) => !r.amenities.some((a) => normalize(a.nom) === amenity))) return false;
      if (proximities.some((proximity) => !r.proximities.some((p) => normalize(p.type) === proximity))) return false;
      if (!financialZones.includes(r.mapData.financialZone)) return false;
      if (saleType === 'direct' && r.mapData.availableLots === 0) return false;
      if (saleType === 'auction' && r.mapData.auctionLots === 0) return false;
      if (rangeActive && !r.historicLots.some((lot) => this.lotMatchesRanges(lot))) return false;
      return true;
    });
  });

  private initialized = false;

  constructor() {
    // Lien direct ?zone=CODE
    effect(() => {
      const records = this.inventory.records();
      if (!records.length || this.initialized) return;
      this.initialized = true;
      const code = new URLSearchParams(window.location.search).get('zone');
      const requested = code ? records.find((r) => r.code === code) : undefined;
      if (requested) {
        untracked(() => {
          this.governorate.set(requested.governorate);
          this.zone.set(requested.code);
          this.apply();
        });
      }
    });
  }

  private lotMatchesRanges(lot: HistoricLot): boolean {
    const price = lot.prix_unitaire?.valeur;
    const area = lot.superficie?.valeur;
    if (this.priceActive()) {
      if (typeof price !== 'number' || price < this.priceMin() || price > this.priceMax()) return false;
    }
    if (this.areaActive()) {
      if (typeof area !== 'number' || area < this.areaMin()) return false;
      if (this.areaMax() < AREA_MAX && area > this.areaMax()) return false;
    }
    return true;
  }

  setGovernorate(value: string): void {
    this.governorate.set(value);
    if (this.zone() && !this.zoneOptions().some((z) => z.code === this.zone())) this.zone.set('');
  }

  toggleAmenity(value: string): void {
    this.amenities.update((selected) => selected.includes(value) ? selected.filter((item) => item !== value) : [...selected, value]);
  }

  toggleProximity(value: string): void {
    this.proximities.update((selected) => selected.includes(value) ? selected.filter((item) => item !== value) : [...selected, value]);
  }

  toggleFinancialZone(value: FinancialZone): void {
    this.financialZones.update((selected) => selected.includes(value) ? selected.filter((item) => item !== value) : [...selected, value]);
  }

  setPriceMin(v: number): void { this.priceMin.set(v); if (v > this.priceMax()) this.priceMax.set(v); }
  setPriceMax(v: number): void { this.priceMax.set(v); if (v < this.priceMin()) this.priceMin.set(v); }
  setAreaMin(v: number): void { this.areaMin.set(v); if (v > this.areaMax()) this.areaMax.set(v); }
  setAreaMax(v: number): void { this.areaMax.set(v); if (v < this.areaMin()) this.areaMin.set(v); }

  apply(): void {
    this.applied.set(true);
    const code = this.zone();
    this.selected.set(code ? (this.results().find((r) => r.code === code) ?? null) : null);
  }

  select(record: ZoneRecord): void {
    this.applied.set(true);
    this.selected.set(record);
  }

  clearSelection(): void {
    this.selected.set(null);
  }

  reset(): void {
    this.governorate.set('');
    this.zone.set('');
    this.status.set('');
    this.amenities.set([]);
    this.proximities.set([]);
    this.financialZones.set([0, 1, 2]);
    this.saleType.set('all');
    this.priceMin.set(0);
    this.priceMax.set(PRICE_MAX);
    this.areaMin.set(0);
    this.areaMax.set(AREA_MAX);
    this.selected.set(null);
    this.applied.set(false);
  }
}
