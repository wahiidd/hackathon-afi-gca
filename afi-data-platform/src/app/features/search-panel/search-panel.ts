import { Component, HostListener, computed, effect, ElementRef, inject, signal, untracked, viewChild } from '@angular/core';
import { I18nService } from '../../core/services/i18n.service';
import { InventoryService } from '../../core/services/inventory.service';
import { UiStateService } from '../../core/services/ui-state.service';
import { AREA_MAX, PRICE_MAX, ZoneFilterService } from '../../core/services/zone-filter.service';
import { normalize } from '../../core/utils/text';

@Component({
  selector: 'app-search-panel',
  templateUrl: './search-panel.html',
})
export class SearchPanel {
  protected readonly f = inject(ZoneFilterService);
  protected readonly i18n = inject(I18nService);
  private readonly inventory = inject(InventoryService);
  private readonly ui = inject(UiStateService);

  protected readonly PRICE_MAX = PRICE_MAX;
  protected readonly AREA_MAX = AREA_MAX;
  protected readonly financialOptions = [
    { value: 0 as const, label: 'Sans avantages financiers' },
    { value: 1 as const, label: 'Zone 1 (Subvention 65%)' },
    { value: 2 as const, label: 'Zone 2 (Subvention 85%)' },
  ];
  protected readonly ready = computed(() => this.inventory.status() === 'ready');
  protected readonly advancedOpen = signal(false);

  // Custom searchable dropdown states
  protected readonly govOpen = signal(false);
  protected readonly govSearch = signal('');
  protected readonly zoneOpen = signal(false);
  protected readonly zoneSearch = signal('');

  private readonly govInputRef = viewChild<ElementRef<HTMLInputElement>>('govInput');
  private readonly zoneInputRef = viewChild<ElementRef<HTMLInputElement>>('zoneInput');

  protected readonly filteredGovernorates = computed(() => {
    const q = normalize(this.govSearch());
    const all = this.f.governorates();
    if (!q) return all;
    return all.filter((g) => normalize(g).includes(q));
  });

  protected readonly filteredZones = computed(() => {
    const q = normalize(this.zoneSearch());
    const all = this.f.zoneOptions();
    if (!q) return all;
    return all.filter((z) => normalize(z.name).includes(q));
  });

  protected readonly selectedZoneName = computed(() => {
    const code = this.f.zone();
    if (!code) return '';
    const found = this.f.zoneOptions().find((z) => z.code === code);
    return found ? found.name : '';
  });

  protected readonly summary = computed(() => {
    if (this.inventory.status() === 'loading') return this.i18n.t('loading');
    if (this.inventory.status() === 'error') return 'Les zones n’ont pas pu être chargées.';
    const n = this.f.results().length;
    return `${n} ${this.i18n.t(n === 1 ? 'zoneFound' : 'zonesFound')}`;
  });

  constructor() {
    effect(() => {
      if (this.ui.searchFocusRequest() === 0) return;
      untracked(() => {
        this.govOpen.set(true);
        setTimeout(() => this.govInputRef()?.nativeElement.focus(), 50);
      });
    });
  }

  @HostListener('document:click')
  protected closeAllDropdowns(): void {
    this.govOpen.set(false);
    this.zoneOpen.set(false);
  }

  protected toggleGov(event: MouseEvent): void {
    event.stopPropagation();
    const next = !this.govOpen();
    this.zoneOpen.set(false);
    this.govOpen.set(next);
    if (next) {
      this.govSearch.set('');
      setTimeout(() => this.govInputRef()?.nativeElement.focus(), 50);
    }
  }

  protected selectGov(g: string, event: MouseEvent): void {
    event.stopPropagation();
    this.f.setGovernorate(g);
    this.govOpen.set(false);
  }

  protected toggleZone(event: MouseEvent): void {
    event.stopPropagation();
    const next = !this.zoneOpen();
    this.govOpen.set(false);
    this.zoneOpen.set(next);
    if (next) {
      this.zoneSearch.set('');
      setTimeout(() => this.zoneInputRef()?.nativeElement.focus(), 50);
    }
  }

  protected selectZone(code: string, event: MouseEvent): void {
    event.stopPropagation();
    this.f.zone.set(code);
    this.zoneOpen.set(false);
    if (code) {
      const record = this.inventory.records().find((r) => r.code === code);
      if (record) {
        this.f.select(record);
      }
    }
  }

  protected num(event: Event): number {
    return Number((event.target as HTMLInputElement).value);
  }

  protected reset(): void {
    this.f.reset();
    this.advancedOpen.set(false);
    this.govOpen.set(false);
    this.zoneOpen.set(false);
  }
}
