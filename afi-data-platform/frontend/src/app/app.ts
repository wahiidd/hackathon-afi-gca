import { Component } from '@angular/core';
import { SiteHeader } from './layout/site-header/site-header';
import { SiteFooter } from './layout/site-footer/site-footer';
import { Sidebar } from './features/sidebar/sidebar';
import { MapView } from './features/map-view/map-view';
import { SettingsDialog } from './features/settings-dialog/settings-dialog';

@Component({
  selector: 'app-root',
  imports: [SiteHeader, SiteFooter, Sidebar, MapView, SettingsDialog],
  template: `
    <app-site-header />
    <main class="workspace">
      <app-sidebar />
      <app-map-view />
    </main>
    <app-site-footer />
    <app-settings-dialog />
  `,
})
export class App {}
