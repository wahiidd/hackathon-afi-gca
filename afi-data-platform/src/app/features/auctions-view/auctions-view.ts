import { I18nService } from '../../core/services/i18n.service';
import { MapActionsService } from '../../core/services/map-actions.service';
import { Component, HostListener, computed, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { AuctionsService, AuctionLot, DisplayCols, SortOption, ViewMode } from '../../core/services/auctions.service';
import { UiStateService } from '../../core/services/ui-state.service';
import { ZoneFilterService } from '../../core/services/zone-filter.service';
import { normalize } from '../../core/utils/text';

@Component({
  selector: 'app-auctions-view',
  imports: [CommonModule],
  templateUrl: './auctions-view.html',
})
export class AuctionsView {
  protected readonly i18n = inject(I18nService);
  private readonly mapActions = inject(MapActionsService);
  protected readonly auctions = inject(AuctionsService);
  protected readonly ui = inject(UiStateService);
  protected readonly filters = inject(ZoneFilterService);

  // Dropdown states
  protected readonly govOpen = signal(false);
  protected readonly govSearch = signal('');

  protected readonly zoneOpen = signal(false);
  protected readonly zoneSearch = signal('');

  protected readonly colsOpen = signal(false);
  protected readonly sortOpen = signal(false);

  // Assistant popup
  protected readonly assistantOpen = signal(false);

  @HostListener('document:click')
  protected closeAllDropdowns(): void {
    this.govOpen.set(false);
    this.zoneOpen.set(false);
    this.colsOpen.set(false);
    this.sortOpen.set(false);
  }

  protected toggleGov(event: MouseEvent): void {
    event.stopPropagation();
    this.zoneOpen.set(false);
    this.colsOpen.set(false);
    this.sortOpen.set(false);
    this.govOpen.update((v) => !v);
  }

  protected selectGov(gov: string, event: MouseEvent): void {
    event.stopPropagation();
    this.auctions.selectedGov.set(gov);
    this.auctions.selectedZone.set('');
    this.govOpen.set(false);
    this.govSearch.set('');
  }

  protected readonly filteredGovList = computed(() => {
    const q = normalize(this.govSearch());
    const list = this.auctions.governorates();
    if (!q) return list;
    return list.filter((g) => normalize(g).includes(q));
  });

  protected toggleZone(event: MouseEvent): void {
    event.stopPropagation();
    this.govOpen.set(false);
    this.colsOpen.set(false);
    this.sortOpen.set(false);
    this.zoneOpen.update((v) => !v);
  }

  protected selectZone(zoneName: string, event: MouseEvent): void {
    event.stopPropagation();
    this.auctions.selectedZone.set(zoneName);
    this.zoneOpen.set(false);
    this.zoneSearch.set('');
  }

  protected readonly filteredZoneList = computed(() => {
    const q = normalize(this.zoneSearch());
    const list = this.auctions.availableZones();
    if (!q) return list;
    return list.filter((z) => normalize(z).includes(q));
  });

  protected toggleCols(event: MouseEvent): void {
    event.stopPropagation();
    this.govOpen.set(false);
    this.zoneOpen.set(false);
    this.sortOpen.set(false);
    this.colsOpen.update((v) => !v);
  }

  protected setDisplayCols(cols: DisplayCols, event: MouseEvent): void {
    event.stopPropagation();
    this.auctions.displayCols.set(cols);
    this.colsOpen.set(false);
  }

  protected toggleSort(event: MouseEvent): void {
    event.stopPropagation();
    this.govOpen.set(false);
    this.zoneOpen.set(false);
    this.colsOpen.set(false);
    this.sortOpen.update((v) => !v);
  }

  protected setSortBy(opt: SortOption, event: MouseEvent): void {
    event.stopPropagation();
    this.auctions.sortBy.set(opt);
    this.sortOpen.set(false);
  }

  protected sortLabel(opt: SortOption): string {
    switch (opt) {
      case 'recent':
        return 'Plus récents';
      case 'deadline':
        return 'Date limite';
      case 'area_asc':
        return 'Superficie croissante';
      case 'area_desc':
        return 'Superficie décroissante';
      case 'price_asc':
        return 'Mise à prix croissante';
    }
  }

  protected toggleFavorite(lot: AuctionLot, event: MouseEvent): void {
    event.stopPropagation();
    this.auctions.toggleFavorite(lot.id);
  }

  protected goToMap(): void {
    this.ui.tab.set('zones');
  }

  protected openDalila(): void {
    this.ui.tab.set('dalila');
  }

  protected locateLotOnMap(lot: AuctionLot, event: MouseEvent): void {
    event.stopPropagation();
    if (lot.zoneCode) {
      this.filters.zone.set(lot.zoneCode);
      this.filters.apply();
      this.mapActions.selectedLot.set({ code: lot.zoneCode, lot: lot.lotNum });
    }
    this.ui.tab.set('zones');
  }

  protected formatArea(area: number): string {
    if (!area) return `0 ${this.i18n.tr('m²')}`;
    return `${area.toLocaleString(this.i18n.lang())} ${this.i18n.tr('m²')}`;
  }
}
