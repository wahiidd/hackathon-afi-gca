import { Component, inject, input } from '@angular/core';
import { FavoritesService } from '../../core/services/favorites.service';
import { ZoneRecord } from '../../core/models/inventory.model';

@Component({
  selector: 'app-favorite-button',
  template: `
    <button type="button" class="fav-btn" [class.is-active]="active()" [attr.aria-pressed]="active()"
      [attr.aria-label]="(active() ? 'Retirer des favoris : ' : 'Ajouter aux favoris : ') + record().name"
      (click)="favorites.toggle(record().code)">{{ active() ? '★' : '☆' }}</button>
  `,
})
export class FavoriteButton {
  protected readonly favorites = inject(FavoritesService);
  readonly record = input.required<ZoneRecord>();
  protected active(): boolean {
    return this.favorites.has(this.record().code);
  }
}
