import { Component, inject } from '@angular/core';
import { FavoritesService } from '../../core/services/favorites.service';
import { I18nService } from '../../core/services/i18n.service';
import { InventoryService } from '../../core/services/inventory.service';
import { MapConfigService } from '../../core/services/map-config.service';
import { UiStateService } from '../../core/services/ui-state.service';
import { ZoneFilterService } from '../../core/services/zone-filter.service';
import { SearchPanel } from '../search-panel/search-panel';
import { ZoneList } from '../zone-list/zone-list';
import { ZoneDetails } from '../zone-details/zone-details';
import { FavoritesPanel } from '../favorites-panel/favorites-panel';

@Component({
  selector: 'app-sidebar',
  imports: [SearchPanel, ZoneList, ZoneDetails, FavoritesPanel],
  templateUrl: './sidebar.html',
  styles: [':host { display: contents; }'],
})
export class Sidebar {
  protected readonly ui = inject(UiStateService);
  protected readonly filters = inject(ZoneFilterService);
  protected readonly inventory = inject(InventoryService);
  protected readonly favorites = inject(FavoritesService);
  protected readonly i18n = inject(I18nService);
  protected readonly map = inject(MapConfigService);
}
