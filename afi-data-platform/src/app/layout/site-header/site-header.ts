import { AccountService } from '../../core/services/account.service';
import { Component, HostListener, inject, signal } from '@angular/core';
import { FavoritesService } from '../../core/services/favorites.service';
import { I18nService } from '../../core/services/i18n.service';
import { UiStateService } from '../../core/services/ui-state.service';
import { ZoneFilterService } from '../../core/services/zone-filter.service';
import { TutorialService } from '../../core/services/tutorial.service';

@Component({
  selector: 'app-site-header',
  templateUrl: './site-header.html',
})
export class SiteHeader {
  protected readonly i18n = inject(I18nService);
  protected readonly account = inject(AccountService);
  protected readonly favorites = inject(FavoritesService);
  protected readonly ui = inject(UiStateService);
  protected readonly filters = inject(ZoneFilterService);
  protected readonly tutorial = inject(TutorialService);

  protected readonly langOpen = signal(false);

  @HostListener('document:click')
  protected closeDropdown(): void {
    this.langOpen.set(false);
  }

  protected toggleLang(event: MouseEvent): void {
    event.stopPropagation();
    this.langOpen.update((v) => !v);
  }

  protected selectLang(lang: string, event: MouseEvent): void {
    event.stopPropagation();
    this.i18n.setLang(lang);
    this.langOpen.set(false);
  }

  protected showAuctions(): void {
    this.ui.tab.set('auctions');
  }

  protected showAcquisition(): void {
    this.ui.tab.set('acquisition');
  }

  protected showFavorites(): void {
    this.ui.tab.set('favorites');
  }

  protected goBack(): void {
    if (this.ui.tab() === 'favorites' || this.ui.tab() === 'auctions' || this.ui.tab() === 'afifa' || this.ui.tab() === 'acquisition' || this.ui.tab() === 'admin') {
      this.ui.tab.set('zones');
    } else if (this.filters.selected()) {
      this.filters.clearSelection();
    }
  }

  protected goHome(): void {
    this.ui.tab.set('zones');
    this.filters.clearSelection();
  }
}
