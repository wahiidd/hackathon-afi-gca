import { I18nService } from '../../core/services/i18n.service';
import { Component, DestroyRef, HostListener, computed, inject, input, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { takeUntilDestroyed, toObservable } from '@angular/core/rxjs-interop';
import { EMPTY, catchError, switchMap, tap } from 'rxjs';
import { ZoneRecord } from '../../core/models/inventory.model';
import { ZoneFilterService } from '../../core/services/zone-filter.service';
import { DataPlatformResponse, DataPlatformService, PlatformZoneDetails } from '../../core/services/data-platform.service';
import { normalize } from '../../core/utils/text';

export interface AmenityCard {
  label: string;
  value: string;
  unit: string;
  type: 'electric' | 'water' | 'gas' | 'phone' | 'maintenance' | 'otc';
  colorClass: string;
}

export interface ProximityCard {
  label: string;
  value: string;
  sub: string;
  type: 'highway' | 'gp' | 'plane' | 'train' | 'ship';
  colorClass: string;
}

interface LotView {
  title: string;
  area?: string;
  price?: string;
  details?: string;
}

@Component({
  selector: 'app-zone-details',
  imports: [CommonModule],
  templateUrl: './zone-details.html',
})
export class ZoneDetails {
  protected readonly i18n = inject(I18nService);
  readonly record = input.required<ZoneRecord>();
  protected readonly filters = inject(ZoneFilterService);

  protected readonly lotValue = signal('');
  protected readonly lotView = signal<LotView | null>(null);
  protected readonly lotsOpen = signal(false);

  protected readonly platformStatus = signal<'loading' | 'ready' | 'error'>('loading');
  protected readonly platformDetails = signal<DataPlatformResponse<PlatformZoneDetails> | null>(null);

  private readonly dataPlatform = inject(DataPlatformService);
  private readonly destroyRef = inject(DestroyRef);

  constructor() {
    toObservable(this.record)
      .pipe(
        switchMap((record) => {
          this.platformStatus.set('loading');
          this.platformDetails.set(null);
          return this.dataPlatform.zoneDetails(record.code).pipe(
            tap((details) => {
              this.platformDetails.set(details);
              this.platformStatus.set('ready');
            }),
            catchError(() => {
              this.platformStatus.set('error');
              return EMPTY;
            }),
          );
        }),
        takeUntilDestroyed(this.destroyRef),
      )
      .subscribe();
  }

  @HostListener('document:click')
  protected closeDropdowns(): void {
    this.lotsOpen.set(false);
  }

  protected toggleLots(event: MouseEvent): void {
    event.stopPropagation();
    this.lotsOpen.update((v) => !v);
  }

  protected selectLot(val: string, event: MouseEvent): void {
    event.stopPropagation();
    this.lotValue.set(val);
    this.lotsOpen.set(false);
    if (!val) {
      this.lotView.set(null);
      return;
    }
    const isHistoric = val.startsWith('h');
    const idx = isHistoric ? parseInt(val.slice(1), 10) : parseInt(val, 10);
    const lot = isHistoric
      ? (this.record().historicLots[idx] as any)
      : (this.record().currentLots[idx] as any);
    if (lot) {
      this.lotView.set({
        title: `Lot ${lot.numero || idx + 1}`,
        area: lot.superficie?.valeur ? `${lot.superficie.valeur} m²` : undefined,
        price: lot.prix_unitaire?.valeur ? `${lot.prix_unitaire.valeur} TND/m²` : undefined,
        details: lot.details_fiche ? String(lot.details_fiche) : undefined,
      });
    }
  }

  protected readonly amenityCards = computed<AmenityCard[]>(() => {
    return this.record().amenities.map((amenity) => {
      const name = String(amenity.nom ?? '').trim();
      const n = normalize(name);
      let type: AmenityCard['type'] = 'otc';
      let colorClass = 'val-dark';

      if (n.includes('electric')) {
        type = 'electric';
        colorClass = 'val-green';
      } else if (n.includes('eau')) {
        type = 'water';
        colorClass = 'val-blue';
      } else if (n.includes('gaz')) {
        type = 'gas';
        colorClass = 'val-orange';
      } else if (n.includes('telephon')) {
        type = 'phone';
        colorClass = 'val-purple';
      } else if (n.includes('maintenance')) {
        type = 'maintenance';
        colorClass = 'val-teal';
      } else if (n.includes('otc') || n.includes('assaini')) {
        type = 'otc';
        colorClass = 'val-dark';
      }

      let value = amenity.valeur;
      let unit = amenity.unite ?? '';
      if (value === null || value === undefined || value === '') {
        if (normalize(unit) === 'actif' || normalize(unit) === 'zone assainie') {
          value = unit;
          unit = '';
        } else {
          value = '—';
        }
      }

      return {
        label: name.endsWith(':') ? name : `${name} :`,
        value: String(value),
        unit,
        type,
        colorClass,
      };
    });
  });

  protected readonly proximityCards = computed<ProximityCard[]>(() => {
    return this.record().proximities.map((item) => {
      const typeStr = String(item.type ?? '').trim();
      const n = normalize(typeStr);
      let type: ProximityCard['type'] = 'highway';
      let colorClass = 'val-green';

      if (n.includes('autoroute')) {
        type = 'highway';
        colorClass = 'val-green';
      } else if (n === 'gp' || n.includes('gp')) {
        type = 'gp';
        colorClass = 'val-blue';
      } else if (n.includes('aeroport') || n.includes('avion')) {
        type = 'plane';
        colorClass = 'val-orange';
      } else if (n.includes('gare') || n.includes('ferroviaire')) {
        type = 'train';
        colorClass = 'val-purple';
      } else if (n.includes('port') || n.includes('maritime')) {
        type = 'ship';
        colorClass = 'val-teal';
      }

      const dist = item.texte_distance ?? (item.distance != null ? String(item.distance).replace('.', ',') : '—');
      const sub = item.lieu ? `km · ${item.lieu}` : 'km';

      return {
        label: typeStr.endsWith(':') ? typeStr : `${typeStr} :`,
        value: dist,
        sub,
        type,
        colorClass,
      };
    });
  });

  protected resetLot(): void {
    this.lotValue.set('');
    this.lotView.set(null);
  }

  protected applyLot(): void {
    // If a lot is chosen, lotView is updated
  }
}
