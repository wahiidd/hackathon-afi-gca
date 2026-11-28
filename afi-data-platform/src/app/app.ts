import { Component, effect, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { SiteHeader } from './layout/site-header/site-header';
import { SiteFooter } from './layout/site-footer/site-footer';
import { Sidebar } from './features/sidebar/sidebar';
import { MapView } from './features/map-view/map-view';
import { FavoritesPanel } from './features/favorites-panel/favorites-panel';
import { AuctionsView } from './features/auctions-view/auctions-view';
import { DalilaChat } from './features/dalila-chat/dalila-chat';
import { AcquisitionWizard } from './features/acquisition/acquisition-wizard';
import { AfifaAdmin } from './features/afifa-admin/afifa-admin';
import { AfifaTourService } from './core/services/afifa-tour.service';
import { UiStateService } from './core/services/ui-state.service';
import { I18nService } from './core/services/i18n.service';
import { AccountDialog } from './features/account/account-dialog';
import { AcquisitionService } from './features/acquisition/services/acquisition.service';

@Component({
  selector: 'app-root',
  imports: [CommonModule, SiteHeader, SiteFooter, Sidebar, MapView, FavoritesPanel, AuctionsView, DalilaChat, AccountDialog, AcquisitionWizard, AfifaAdmin],
  template: `
    <app-site-header />
    <main class="workspace" [class.is-favorites]="ui.tab() === 'favorites'" [class.is-auctions]="ui.tab() === 'auctions'" [class.is-dalila]="ui.tab() === 'dalila'" [class.is-acquisition]="ui.tab() === 'acquisition' || ui.tab() === 'admin'">
      @if (ui.tab() === 'zones') {
        <app-sidebar />
        <app-map-view />
      } @else if (ui.tab() === 'favorites') {
        <app-favorites-panel />
      } @else if (ui.tab() === 'auctions') {
        <app-auctions-view />
      } @else if (ui.tab() === 'dalila') {
        <app-dalila-chat />
      } @else if (ui.tab() === 'admin') {
        @defer {
          <app-afifa-admin />
        } @loading (minimum 200ms) {
          <div class="ls-loading"><span class="map-spinner dark"></span></div>
        }
      } @else if (ui.tab() === 'acquisition') {
        @defer {
          <app-acquisition-wizard />
        } @loading (minimum 200ms) {
          <div class="ls-loading"><span class="map-spinner dark"></span></div>
        }
      }
    </main>
    @if (tour.current(); as t) {
      <div class="afifa-tour-bar glass" role="status">
        <img src="images/dalila-avatar.webp" alt="" class="avatar-tiny">
        <div><small>{{ i18n.tr('Visite guidée · étape {n}/{t}', { n: t.n, t: t.total }) }}</small><p>{{ t.note }}</p></div>
        @if (tour.playing() && t.n < t.total) { <button class="pill" type="button" (click)="tour.next()">{{ i18n.tr('Suivant') }}</button> }
        <button class="pill" type="button" (click)="ui.tab.set('dalila'); tour.stop()">💬 {{ i18n.tr('Retour au chat') }}</button>
        <button class="ls-close" type="button" [attr.aria-label]="i18n.tr('Fermer')" (click)="tour.stop()">✕</button>
      </div>
    }
    <app-site-footer />
    <app-account-dialog />
  `,
})
export class App {
  protected readonly ui = inject(UiStateService);
  private readonly acquisition = inject(AcquisitionService);
  protected readonly tour = inject(AfifaTourService);
  protected readonly i18n = inject(I18nService);

  constructor() {
    // Lien direct : #/acquisition (reprise du brouillon) ou #/acquisition/<référence> (suivi d'une demande).
    const m = location.hash.match(/^#\/acquisition(?:\/([\w-]+))?/);
    if (m) {
      const req = m[1] ? this.acquisition.requests().find((r) => r.reference === m[1]) : null;
      this.acquisition.open();
      if (req) this.acquisition.submitted.set(req);
    }
    effect(() => {
      const onPage = this.ui.tab() === 'acquisition';
      const ref = this.acquisition.submitted()?.reference;
      const want = onPage ? `#/acquisition${ref ? '/' + ref : ''}` : '';
      if (location.hash !== want && (onPage || location.hash.startsWith('#/acquisition'))) history.replaceState(null, '', want || location.pathname + location.search);
    });
  }
}
