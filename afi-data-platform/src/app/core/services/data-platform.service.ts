import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';
import type { FeatureCollection, MultiPolygon, Polygon } from 'geojson';

export interface DataPlatformResponse<T> {
  data: T;
  sources: Array<{
    source_id: string;
    last_success: string | null;
    data_as_of: string | null;
    state: string;
  }>;
  notes: string[];
}

export interface PlatformZoneDetails {
  zone: {
    code_zone: string;
    name_fr: string;
    governorate_fr: string;
    lat: number | null;
    lon: number | null;
    extent?: unknown;
    area_total_m2: number | null;
    area_developed_m2: number | null;
    regional_dev: boolean;
    price_m2: number | null;
    lot_count: number;
    lots_available: number;
    largest_available_m2: number | null;
    has_zone_spec: boolean;
    location_ok: boolean;
  };
  available_lots: Array<{
    lot_num: string | null;
    area_lotted_m2: number | null;
    project_sector: string | null;
  }>;
  amenities: Array<{ label_fr: string; value_text: string | null }>;
  nearest_services: Array<{ category: string; name: string | null; distance_km: number | null; lat: number | null; lon: number | null }>;
  rules: Array<{ kind: string; summary: string; verified: boolean; params?: Record<string, unknown> | null }>;
}

export interface LotProperties {
  lot_num: string | null;
  area_m2: number | null;
  available: boolean;
  project_sector: string | null;
}

export interface SearchZone {
  code_zone: string;
  name_fr: string;
  lots_available: number;
  largest_available_m2: number | null;
  ban_rule: string | null;
  ban_conditional: boolean | null;
}


export interface AuctionRow {
  lot_id: number;
  auction_id: number | null;
  code_zone: string;
  lot_num: string;
  zone_name_fr: string | null;
  governorate_fr: string | null;
  area_m2: number | null;
  opening_price_m2: number | null;
  reserve_price: number | null;
  deposit: number | null;
  start_date: string | null;
  end_date: string | null;
  deposit_deadline: string | null;
  status_display: 'a_venir' | 'en_cours' | 'terminee' | 'annulee' | string | null;
  lat?: number | null;
  lon?: number | null;
}

export interface LotDetails {
  lot: {
    lot_id: number;
    code_zone: string;
    lot_num: string;
    zone_name_fr: string;
    area_lotted_m2: number | null;
    shape_area_m2: number | null;
    available: boolean;
    project_sector: string | null;
    price_m2: number | null;
    regional_dev: boolean;
    has_zone_spec: boolean;
    indicative_price_tnd: number | null;
    lat: number | null;
    lon: number | null;
  };
  rules: Array<{ kind: string; summary: string; verified: boolean; params?: Record<string, unknown> | null }>;
  auction: AuctionRow | null;
}

export interface ZoneIndicators {
  zone: {
    etat_vente: Array<{ cle: string; count: number }>;
    etat_terrain: Array<{ label: string; count: number }>;
    total_lots: number;
    lots_viabilises: { count: number; total: number; pct: number } | null;
    occupation: Array<{ label: string; count: number; pct: number }>;
    disponibilite: { disponibles: number; reserves: number; pct: number } | null;
    repartition_superficie: Array<{ label: string; count: number; pct: number }>;
    transactions_par_annee: Array<{ annee: number; montant: number }>;
    indicateurs_cles: Record<string, number>;
    derniere_maj: string | null;
  } | null;
  zone_as_of: string | null;
  governorate: string | null;
  governorate_indicators: Array<{ code: string; label: string; period: string; value: number; unit: string | null; derived: boolean }>;
}

export interface OfficialMarker {
  id: number;
  ZONE_LAT: string;
  ZONE_LONG: string;
  ZONE_TYPE: number | null;
  lots_total: number;
  lots_disponibles: number;
  lots_encheres: number;
}

export type LotCollection = FeatureCollection<Polygon | MultiPolygon, LotProperties>;

@Injectable({ providedIn: 'root' })
export class DataPlatformService {
  private readonly http = inject(HttpClient);

  zoneDetails(code: string): Observable<DataPlatformResponse<PlatformZoneDetails>> {
    return this.http.get<DataPlatformResponse<PlatformZoneDetails>>('/api/tools/zone_details', {
      params: { code_zone: code },
    });
  }

  searchZones(params: Record<string, string | number | boolean>): Observable<DataPlatformResponse<{ zones: SearchZone[] }>> {
    return this.http.get<DataPlatformResponse<{ zones: SearchZone[] }>>('/api/tools/search_zones', { params });
  }

  auctions(params: Record<string, string | number> = {}): Observable<DataPlatformResponse<AuctionRow[]>> {
    return this.http.get<DataPlatformResponse<AuctionRow[]>>('/api/tools/auctions', { params });
  }

  lotDetails(code: string, lotNum: string): Observable<DataPlatformResponse<LotDetails>> {
    return this.http.get<DataPlatformResponse<LotDetails>>('/api/tools/lot_details', { params: { code_zone: code, lot_num: lotNum } });
  }

  zoneIndicators(code: string): Observable<DataPlatformResponse<ZoneIndicators>> {
    return this.http.get<DataPlatformResponse<ZoneIndicators>>('/api/tools/zone_indicators', { params: { code_zone: code } });
  }

  lotPhotos(code: string, lotNum: string): Observable<DataPlatformResponse<{ photos: string[]; constat_date: string | null }>> {
    return this.http.get<DataPlatformResponse<{ photos: string[]; constat_date: string | null }>>('/api/tools/lot_photos', { params: { code_zone: code, lot_num: lotNum } });
  }

  mapMarkers(): Observable<DataPlatformResponse<OfficialMarker[] | null>> {
    return this.http.get<DataPlatformResponse<OfficialMarker[] | null>>('/api/tools/map_markers');
  }

  zoneLots(code: string): Observable<DataPlatformResponse<LotCollection>> {
    return this.http.get<DataPlatformResponse<LotCollection>>('/api/tools/zone_lots_geojson', {
      params: { code_zone: code },
    });
  }
}
