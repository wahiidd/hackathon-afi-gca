import { Component, input, output } from '@angular/core';
import { ZoneRecord } from '../../core/models/inventory.model';
import { FavoriteButton } from '../../shared/favorite-button/favorite-button';

@Component({
  selector: 'app-zone-list',
  imports: [FavoriteButton],
  template: `
    <div class="result-list" aria-live="polite">
      @for (record of records(); track record.code) {
        <div class="zone-result-wrap">
          <button type="button" class="zone-result-row" (click)="picked.emit(record)">
            <span>
              <strong>{{ record.name }}</strong>
              <small>{{ record.governorate }}</small>
            </span>
            <span class="zone-code">{{ record.code }}</span>
          </button>
          <app-favorite-button [record]="record" />
        </div>
      } @empty {
        <p class="empty-hint">{{ emptyMessage() }}</p>
      }
    </div>
  `,
})
export class ZoneList {
  readonly records = input.required<ZoneRecord[]>();
  readonly emptyMessage = input('Aucune zone ne correspond à ces filtres.');
  readonly picked = output<ZoneRecord>();
}
