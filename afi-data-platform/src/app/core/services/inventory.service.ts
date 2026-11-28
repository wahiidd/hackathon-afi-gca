import { DataPlatformService } from './data-platform.service';
import { catchError, map } from 'rxjs';
import { Injectable, inject, signal } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { forkJoin } from 'rxjs';
import { RawInventory, RawZoneMapData, ZoneRecord } from '../models/inventory.model';
import { normalize } from '../utils/text';

@Injectable({ providedIn: 'root' })
export class InventoryService {
  private readonly http = inject(HttpClient);

  readonly records = signal<ZoneRecord[]>([]);
  private readonly api = inject(DataPlatformService);
  readonly status = signal<'loading' | 'ready' | 'error'>('loading');
  readonly error = signal('');

  constructor() {
    forkJoin({
      inventory: this.http.get<RawInventory>('inventaire_afi_partiel.json'),
      mapData: this.api.mapMarkers().pipe(
        map((res) => {
          if (!res.data?.length) throw new Error('no live markers');
          return {
            source: 'https://carte.afi.nat.tn/zones-marqueurs',
            retrievedAt: res.sources[0]?.last_success ?? '',
            zones: res.data.map((z) => ({
              id: String(z.id),
              coordinates: [Number(z.ZONE_LONG), Number(z.ZONE_LAT)] as [number, number],
              financialZone: (z.ZONE_TYPE ?? 0) as never,
              totalLots: z.lots_total ?? 0,
              availableLots: z.lots_disponibles ?? 0,
              auctionLots: z.lots_encheres ?? 0,
            })),
          } as RawZoneMapData;
        }),
        catchError(() => this.http.get<RawZoneMapData>('zone-markers.json')),
      ),
    }).subscribe({
      next: ({ inventory, mapData }) => {
        try {
          this.records.set(this.createRecords(inventory, mapData));
          this.status.set('ready');
        } catch (e) {
          this.fail(e instanceof Error ? e.message : 'Inventaire invalide.');
        }
      },
      error: (e) => this.fail(`Chargement de l’inventaire impossible (HTTP ${e?.status ?? '?'}).`),
    });
  }

  private fail(message: string): void {
    this.error.set(message);
    this.status.set('error');
  }

  private createRecords(data: RawInventory, mapData: RawZoneMapData): ZoneRecord[] {
    if (!data?.carte_actuelle || !Array.isArray(data.carte_actuelle.gouvernorats)) {
      throw new Error('Le JSON ne contient pas la structure d’inventaire AFI attendue.');
    }
    if (!Array.isArray(mapData?.zones)) {
      throw new Error('Les positions cartographiques des zones sont invalides.');
    }
    const mapEntries = new Map<string, RawZoneMapData['zones'][number]>();
    for (const entry of mapData.zones) {
      if (!entry.id || mapEntries.has(entry.id)) {
        throw new Error('Les positions cartographiques contiennent un identifiant invalide ou dupliqué.');
      }
      const [longitude, latitude] = entry.coordinates ?? [];
      if (!Number.isFinite(longitude) || !Number.isFinite(latitude) || longitude < -180 || longitude > 180 || latitude < -90 || latitude > 90) {
        throw new Error(`Coordonnées invalides pour la zone ${entry.id}.`);
      }
      if (![0, 1, 2].includes(entry.financialZone) || ![entry.totalLots, entry.availableLots, entry.auctionLots].every(Number.isInteger)) {
        throw new Error(`Données cartographiques invalides pour la zone ${entry.id}.`);
      }
      mapEntries.set(entry.id, entry);
    }
    const historic = new Map(
      (data.ancienne_liste?.gouvernorats ?? []).map((g) => [
        normalize(g.nom),
        new Map((g.zones ?? []).map((z) => [normalize(z.nom), z])),
      ]),
    );
    const records = data.carte_actuelle.gouvernorats.flatMap((g) =>
      (g.zones ?? []).map((z): ZoneRecord => {
        const historicName = z.correspondance_liste_ancienne_par_nom;
        const historicZone = historicName ? historic.get(normalize(g.nom))?.get(normalize(historicName)) : undefined;
        const code = String(z.code ?? '');
        const zoneMapData = mapEntries.get(code);
        if (!zoneMapData) {
          throw new Error(`Position cartographique manquante pour la zone ${z.nom ?? code}.`);
        }
        return {
          code,
          name: String(z.nom ?? 'Zone sans nom'),
          governorate: String(g.nom ?? 'Gouvernorat non indiqué'),
          recordStatus: z.fiche_statut ?? 'État non indiqué',
          amenities: Array.isArray(z.commodites) ? z.commodites : [],
          proximities: Array.isArray(z.proximite) ? z.proximite : [],
          documents: Array.isArray(z.documents) ? z.documents : [],
          currentLots: Array.isArray(z.lots) ? z.lots : [],
          historicLots: Array.isArray(historicZone?.lots) ? historicZone!.lots! : [],
          mapData: zoneMapData,
        };
      }),
    );
    if (records.length === 0) throw new Error('Aucune zone n’a été trouvée dans l’inventaire.');
    return records;
  }
}
