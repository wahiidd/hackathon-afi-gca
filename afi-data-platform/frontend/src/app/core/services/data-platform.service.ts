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

  zoneLots(code: string): Observable<DataPlatformResponse<LotCollection>> {
    return this.http.get<DataPlatformResponse<LotCollection>>('/api/tools/zone_lots_geojson', {
      params: { code_zone: code },
    });
  }
}
