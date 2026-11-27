import { Component, computed, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { FavoritesService } from '../../core/services/favorites.service';
import { I18nService } from '../../core/services/i18n.service';
import { InventoryService } from '../../core/services/inventory.service';
import { UiStateService } from '../../core/services/ui-state.service';
import { ZoneFilterService } from '../../core/services/zone-filter.service';

@Component({
  selector: 'app-favorites-panel',
  imports: [CommonModule, FormsModule],
  template: `
    <div class="favorites-page-layout">
      <!-- Left sidebar filters (Capture 8) -->
      <aside class="favorites-sidebar-card">
        <div class="fav-header">
          <svg class="heart-icon-red" viewBox="0 0 24 24" fill="#dc2626" stroke="#dc2626" stroke-width="1.5">
            <path d="M20.8 4.6a5.5 5.5 0 0 0-7.8 0L12 5.7l-1.1-1.1a5.5 5.5 0 0 0-7.8 7.8l1.1 1.1L12 21l7.8-7.5 1.1-1.1a5.5 5.5 0 0 0-.1-7.8z"/>
          </svg>
          <h2 class="fav-title">{{ i18n.tr('Mes favoris') }}</h2>
        </div>

        <div class="fav-search-box">
          <svg class="search-input-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <circle cx="11" cy="11" r="7"/><path d="m21 21-4.3-4.3"/>
          </svg>
          <input
            type="text"
            [attr.placeholder]="i18n.tr('Rechercher par zone, n° de lot...')"
            [(ngModel)]="searchQuery"
          />
        </div>

        <div class="fav-select-box">
          <svg class="factory-input-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
            <path d="M2 20h20M6 20V10l6-4v14M12 10l6-4v14M18 10l2-1.33V20"/>
          </svg>
          <select [(ngModel)]="selectedZone">
            <option value="">{{ i18n.tr('Zone industrielle') }}</option>
            @for (z of zoneOptions(); track z.code) {
              <option [value]="z.code">{{ z.name }}</option>
            }
          </select>
          <svg class="chevron-input-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><path d="m6 9 6 6 6-6"/></svg>
        </div>

        <!-- Situation section with toggles -->
        <div class="fav-situation-section">
          <div class="situation-heading">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="8" y1="6" x2="21" y2="6"/><line x1="8" y1="12" x2="21" y2="12"/><line x1="8" y1="18" x2="21" y2="18"/><line x1="3" y1="6" x2="3.01" y2="6"/><line x1="3" y1="12" x2="3.01" y2="12"/><line x1="3" y1="18" x2="3.01" y2="18"/></svg>
            <span>{{ i18n.tr('Situation') }}</span>
          </div>

          <div class="situation-items">
            <label class="situation-toggle-row">
              <span class="situation-label">
                <span class="status-dot dot-available"></span>
                {{ i18n.tr('Disponible') }}
              </span>
              <input type="checkbox" class="switch-input" [(ngModel)]="statusAvailable" />
              <span class="switch-slider"></span>
            </label>

            <label class="situation-toggle-row">
              <span class="situation-label">
                <span class="status-dot dot-auction"></span>
                {{ i18n.tr('Aux enchères') }}
              </span>
              <input type="checkbox" class="switch-input" [(ngModel)]="statusAuction" />
              <span class="switch-slider"></span>
            </label>

            <label class="situation-toggle-row">
              <span class="situation-label">
                <span class="status-dot dot-requested"></span>
                {{ i18n.tr('Demande déposée') }}
              </span>
              <input type="checkbox" class="switch-input" [(ngModel)]="statusRequested" />
              <span class="switch-slider"></span>
            </label>

            <label class="situation-toggle-row">
              <span class="situation-label">
                <span class="status-dot dot-unavailable"></span>
                {{ i18n.tr('Non disponible') }}
              </span>
              <input type="checkbox" class="switch-input" [(ngModel)]="statusUnavailable" />
              <span class="switch-slider"></span>
            </label>
          </div>
        </div>

        <button class="btn-fav-filter" type="button" (click)="applyFilter()">
          <svg viewBox="0 0 24 24" fill="currentColor">
            <path d="M3 4a1 1 0 0 1 1-1h16a1 1 0 0 1 1 1v2.586a1 1 0 0 1-.293.707l-6.414 6.414v6.586a1 1 0 0 1-.553.894l-4 2A1 1 0 0 1 9 22v-8.293L2.586 7.293A1 1 0 0 1 2.293 6.586V4z"/>
          </svg>
          <span>{{ i18n.tr('Filtrer') }}</span>
        </button>

        <button class="btn-fav-reset" type="button" (click)="resetFilters()">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/>
            <path d="M3 3v5h5"/>
          </svg>
          <span>{{ i18n.tr('Réinitialiser') }}</span>
        </button>

        <!-- Voir sur la carte card at bottom -->
        <div class="see-on-map-card" (click)="exploreMap()">
          <div class="map-card-icon" aria-hidden="true">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <polygon points="1 6 1 22 8 18 16 22 23 18 23 2 16 6 8 2 1 6"/>
              <line x1="8" y1="2" x2="8" y2="18"/>
              <line x1="16" y1="6" x2="16" y2="22"/>
            </svg>
          </div>
          <div class="map-card-text">
            <strong>{{ i18n.tr('Voir sur la carte') }}</strong>
            <small>{{ i18n.tr('Tous les lots sur la carte interactive') }}</small>
          </div>
          <svg class="map-card-arrow" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="m9 18 6-6-6-6"/></svg>
        </div>
      </aside>

      <!-- Right main favorites area (Capture 8) -->
      <section class="favorites-main-area">
        <div class="fav-top-bar">
          <h3 class="fav-count-heading">{{ favorites.codes().length }} {{ i18n.tr('favori(s)') }}</h3>

          <div class="fav-controls-row">
            <div class="fav-ctrl-group">
              <span class="ctrl-label">{{ i18n.tr('Affichage :') }}</span>
              <div class="custom-select-wrap">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/><rect x="14" y="14" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/></svg>
                <select [(ngModel)]="perLine">
                  <option value="4">{{ i18n.tr('4 par ligne') }}</option>
                  <option value="3">{{ i18n.tr('3 par ligne') }}</option>
                  <option value="2">{{ i18n.tr('2 par ligne') }}</option>
                </select>
                <svg class="chevron-sm" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="m6 9 6 6 6-6"/></svg>
              </div>
            </div>

            <div class="fav-ctrl-group">
              <span class="ctrl-label">{{ i18n.tr('Trier par :') }}</span>
              <div class="custom-select-wrap">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="m7 15 5 5 5-5M7 9l5-5 5 5"/></svg>
                <select [(ngModel)]="sortBy">
                  <option value="recent">{{ i18n.tr('Plus récents') }}</option>
                  <option value="name">{{ i18n.tr('Nom') }}</option>
                  <option value="area">{{ i18n.tr('Superficie') }}</option>
                </select>
                <svg class="chevron-sm" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="m6 9 6 6 6-6"/></svg>
              </div>
            </div>

            <div class="view-mode-buttons">
              <button class="view-mode-btn" [class.is-active]="viewMode === 'list'" (click)="viewMode = 'list'" type="button">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="8" y1="6" x2="21" y2="6"/><line x1="8" y1="12" x2="21" y2="12"/><line x1="8" y1="18" x2="21" y2="18"/><line x1="3" y1="6" x2="3.01" y2="6"/><line x1="3" y1="12" x2="3.01" y2="12"/><line x1="3" y1="18" x2="3.01" y2="18"/></svg>
              </button>
              <button class="view-mode-btn" [class.is-active]="viewMode === 'grid'" (click)="viewMode = 'grid'" type="button">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/><rect x="14" y="14" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/></svg>
              </button>
            </div>
          </div>
        </div>

        <!-- Empty state or list -->
        @if (favorites.codes().length === 0) {
          <div class="favorites-empty-card">
            <p class="empty-message">{{ i18n.tr('Vous n\\'avez encore ajouté aucun lot à vos favoris.') }}</p>
            <button class="btn-explore-map" type="button" (click)="exploreMap()">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <polygon points="1 6 1 22 8 18 16 22 23 18 23 2 16 6 8 2 1 6"/>
                <line x1="8" y1="2" x2="8" y2="18"/>
                <line x1="16" y1="6" x2="16" y2="22"/>
              </svg>
              <span>{{ i18n.tr('Explorer la carte') }}</span>
            </button>
          </div>
        } @else {
          <div class="favorites-items-grid" [style.gridTemplateColumns]="'repeat(' + perLine + ', 1fr)'">
            @for (rec of favorites.records(); track rec.code) {
              <div class="fav-card-item">
                <div class="fav-card-top">
                  <span class="fav-card-gov">{{ rec.governorate }}</span>
                  <button class="btn-remove-fav" (click)="favorites.toggle(rec.code)" [attr.title]="i18n.tr('Retirer')">✕</button>
                </div>
                <h4 class="fav-card-name">{{ rec.name }}</h4>
                <p class="fav-card-lots">{{ rec.mapData.totalLots }} {{ i18n.tr('lots ·') }} {{ rec.mapData.availableLots }} {{ i18n.tr('disponibles') }}</p>
                <button class="btn-view-zone" (click)="openZone(rec)">{{ i18n.tr('Voir la zone') }}</button>
              </div>
            }
          </div>
        }
      </section>

      <!-- Assistant Avatar bottom right -->
      <div class="fav-assistant-bubble" [attr.title]="i18n.tr('Assistante AFI')">
        <img src="images/dalila-avatar.webp" [attr.alt]="i18n.tr('Assistante AFI')" class="assistant-img">
      </div>
    </div>
  `,
})
export class FavoritesPanel {
  protected readonly favorites = inject(FavoritesService);
  protected readonly i18n = inject(I18nService);
  private readonly ui = inject(UiStateService);
  private readonly filters = inject(ZoneFilterService);
  private readonly inventory = inject(InventoryService);

  protected searchQuery = '';
  protected selectedZone = '';
  protected statusAvailable = true;
  protected statusAuction = true;
  protected statusRequested = true;
  protected statusUnavailable = true;
  protected perLine = '4';
  protected sortBy = 'recent';
  protected viewMode: 'list' | 'grid' = 'grid';

  protected readonly zoneOptions = computed(() => {
    return this.inventory.records().slice().sort((a, b) => a.name.localeCompare(b.name, 'fr'));
  });

  protected exploreMap(): void {
    this.ui.tab.set('zones');
  }

  protected applyFilter(): void {
    // filter logic
  }

  protected resetFilters(): void {
    this.searchQuery = '';
    this.selectedZone = '';
    this.statusAvailable = true;
    this.statusAuction = true;
    this.statusRequested = true;
    this.statusUnavailable = true;
  }

  protected openZone(rec: any): void {
    this.ui.tab.set('zones');
    this.filters.select(rec);
  }
}
