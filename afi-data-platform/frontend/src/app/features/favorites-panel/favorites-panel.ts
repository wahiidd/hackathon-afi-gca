import { Component, inject } from '@angular/core';
import { FavoritesService } from '../../core/services/favorites.service';
import { I18nService } from '../../core/services/i18n.service';
import { UiStateService } from '../../core/services/ui-state.service';
import { ZoneFilterService } from '../../core/services/zone-filter.service';
import { ZoneRecord } from '../../core/models/inventory.model';
import { ZoneList } from '../zone-list/zone-list';

@Component({
  selector: 'app-favorites-panel',
  imports: [ZoneList],
  template: `
    <section class="favorites-panel">
      <h2>{{ i18n.t('myFavorites') }}</h2>
      <app-zone-list [records]="favorites.records()" emptyMessage="Aucun favori pour le moment. Utilisez ☆ dans la liste des zones." (picked)="open($event)" />
    </section>
  `,
})
export class FavoritesPanel {
  protected readonly favorites = inject(FavoritesService);
  protected readonly i18n = inject(I18nService);
  private readonly ui = inject(UiStateService);
  private readonly filters = inject(ZoneFilterService);

  protected open(record: ZoneRecord): void {
    this.ui.tab.set('zones');
    this.filters.select(record);
  }
}
