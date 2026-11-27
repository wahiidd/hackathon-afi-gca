import { I18nService } from '../../core/services/i18n.service';
import { Component, inject } from '@angular/core';
import { UiStateService } from '../../core/services/ui-state.service';
import { ZoneFilterService } from '../../core/services/zone-filter.service';
import { SearchPanel } from '../search-panel/search-panel';
import { ZoneDetails } from '../zone-details/zone-details';
import { FavoritesPanel } from '../favorites-panel/favorites-panel';

@Component({
  selector: 'app-sidebar',
  imports: [SearchPanel, ZoneDetails, FavoritesPanel],
  templateUrl: './sidebar.html',
})
export class Sidebar {
  protected readonly i18n = inject(I18nService);
  protected readonly ui = inject(UiStateService);
  protected readonly filters = inject(ZoneFilterService);
}
