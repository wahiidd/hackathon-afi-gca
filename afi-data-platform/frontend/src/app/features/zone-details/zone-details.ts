import { HttpErrorResponse } from '@angular/common/http';
import { Component, DestroyRef, computed, inject, input, signal } from '@angular/core';
import { takeUntilDestroyed, toObservable } from '@angular/core/rxjs-interop';
import { EMPTY, catchError, switchMap, tap } from 'rxjs';
import { ZoneRecord } from '../../core/models/inventory.model';
import { DataPlatformResponse, DataPlatformService, PlatformZoneDetails } from '../../core/services/data-platform.service';
import { ZoneFilterService } from '../../core/services/zone-filter.service';
import { formatValue, normalize } from '../../core/utils/text';

interface Tile { label: string; value: string; unit: string; sub?: string; icon: string }
interface LotView { title: string; area?: string; price?: string; details?: string }

@Component({
  selector: 'app-zone-details',
  templateUrl: './zone-details.html',
})
export class ZoneDetails {
  readonly record = input.required<ZoneRecord>();
  protected readonly filters = inject(ZoneFilterService);

  protected readonly lotValue = signal('');
  protected readonly lotView = signal<LotView | null>(null);
  protected readonly platformStatus = signal<'loading' | 'ready' | 'error'>('loading');
  protected readonly platformError = signal('');
  protected readonly platformDetails = signal<DataPlatformResponse<PlatformZoneDetails> | null>(null);

  private readonly dataPlatform = inject(DataPlatformService);
  private readonly destroyRef = inject(DestroyRef);

  protected readonly amenityTiles = computed<Tile[]>(() =>
    this.record().amenities.map((amenity) => {
      const name = String(amenity.nom ?? 'Commodité').trim();
      const n = normalize(name);
      const icon = n.includes('electric') ? 'ϟ' : n.includes('eau') ? '♜' : n.includes('gaz') ? '♨'
        : n.includes('telephonique') ? '◉' : n.includes('maintenance') ? '⚒' : '▣';
      let value: unknown = amenity.valeur;
      let unit = amenity.unite ?? '';
      if (value === null || value === undefined || value === '') {
        if (normalize(unit) === 'actif' || normalize(unit) === 'zone assainie') {
          value = unit;
          unit = '';
        } else {
          value = 'Non relevé';
        }
      }
      return { label: name, value: String(value), unit, icon };
    }),
  );

  protected readonly proximityTiles = computed<Tile[]>(() =>
    this.record().proximities.map((item) => {
      const type = String(item.type ?? 'Accès').trim();
      const n = normalize(type);
      const icon = n.includes('autoroute') ? '⌁' : n === 'gp' ? '▤' : n.includes('aeroport') ? '✈' : n.includes('gare') ? '▣' : '♟';
      return { label: type, value: formatValue(item.texte_distance ?? item.distance, item.unite), unit: item.lieu ?? '', icon };
    }),
  );

  constructor() {
    toObservable(this.record)
      .pipe(
        switchMap((record) => {
          this.platformStatus.set('loading');
          this.platformError.set('');
          this.platformDetails.set(null);
          return this.dataPlatform.zoneDetails(record.code).pipe(
            tap((details) => {
              this.platformDetails.set(details);
              this.platformStatus.set('ready');
            }),
            catchError((error: unknown) => {
              this.platformStatus.set('error');
              this.platformError.set(
                error instanceof HttpErrorResponse && error.status === 0
                  ? 'API AFI inaccessible. Vérifiez que le service data-platform fonctionne sur le port 8800.'
                  : error instanceof HttpErrorResponse
                    ? `Impossible de charger les données AFI (HTTP ${error.status}).`
                    : 'Impossible de charger les données AFI.',
              );
              return EMPTY;
            }),
          );
        }),
        takeUntilDestroyed(this.destroyRef),
      )
      .subscribe();
  }

  protected setLot(event: Event): void {
    this.lotValue.set((event.target as HTMLSelectElement).value);
    this.lotView.set(null);
  }

  protected resetLot(): void {
    this.lotValue.set('');
    this.lotView.set(null);
  }

  protected applyLot(): void {
    const value = this.lotValue();
    if (!value) { this.lotView.set(null); return; }
    const [source, indexText] = value.split(':');
    const record = this.record();
    if (source === 'historic') {
      const lot = record.historicLots[Number(indexText)];
      if (!lot) return;
      this.lotView.set({
        title: `Lot ${lot.numero || '—'} · donnée historique à confirmer`,
        area: formatValue(lot.superficie?.valeur, lot.superficie?.unite),
        price: formatValue(lot.prix_unitaire?.valeur, lot.prix_unitaire?.unite),
      });
    } else {
      const lot = record.currentLots[Number(indexText)];
      if (!lot) return;
      this.lotView.set({
        title: `Lot ${lot.numero || '—'} · fiche actuelle`,
        details: lot.details_fiche || 'Détails du lot non relevés dans la fiche actuelle.',
      });
    }
  }
}
