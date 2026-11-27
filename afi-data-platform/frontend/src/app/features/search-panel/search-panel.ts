import { Component, computed, effect, ElementRef, inject, signal, untracked, viewChild } from '@angular/core';
import { I18nService } from '../../core/services/i18n.service';
import { InventoryService } from '../../core/services/inventory.service';
import { UiStateService } from '../../core/services/ui-state.service';
import { AREA_MAX, PRICE_MAX, ZoneFilterService } from '../../core/services/zone-filter.service';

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
  protected readonly moreOpen = signal(false);
  private readonly governorateSelect = viewChild<ElementRef<HTMLSelectElement>>('governorateSelect');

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
        const el = this.governorateSelect()?.nativeElement;
        el?.scrollIntoView({ block: 'center', behavior: 'smooth' });
        el?.focus();
      });
    });
  }

  protected value(event: Event): string {
    return (event.target as HTMLSelectElement | HTMLInputElement).value;
  }

  protected num(event: Event): number {
    return Number(this.value(event));
  }

  protected reset(): void {
    this.f.reset();
    this.advancedOpen.set(false);
  }
}
