import { Component, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { SiteHeader } from './layout/site-header/site-header';
import { SiteFooter } from './layout/site-footer/site-footer';
import { Sidebar } from './features/sidebar/sidebar';
import { MapView } from './features/map-view/map-view';
import { FavoritesPanel } from './features/favorites-panel/favorites-panel';
import { AuctionsView } from './features/auctions-view/auctions-view';
import { DalilaChat } from './features/dalila-chat/dalila-chat';
import { UiStateService } from './core/services/ui-state.service';
import { AccountDialog } from './features/account/account-dialog';

@Component({
  selector: 'app-root',
  imports: [CommonModule, SiteHeader, SiteFooter, Sidebar, MapView, FavoritesPanel, AuctionsView, DalilaChat, AccountDialog],
  template: `
    <app-site-header />
    <main class="workspace" [class.is-favorites]="ui.tab() === 'favorites'" [class.is-auctions]="ui.tab() === 'auctions'" [class.is-dalila]="ui.tab() === 'dalila'">
      @if (ui.tab() === 'zones') {
        <app-sidebar />
        <app-map-view />
      } @else if (ui.tab() === 'favorites') {
        <app-favorites-panel />
      } @else if (ui.tab() === 'auctions') {
        <app-auctions-view />
      } @else if (ui.tab() === 'dalila') {
        <app-dalila-chat />
      }
    </main>
    <app-site-footer />
    <app-account-dialog />
  `,
})
export class App {
  protected readonly ui = inject(UiStateService);
}
