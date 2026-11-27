import { Injectable, computed, inject, signal } from '@angular/core';
import { InventoryService } from './inventory.service';

const FAV_KEY = 'afi-carte-favoris';

@Injectable({ providedIn: 'root' })
export class FavoritesService {
  private readonly inventory = inject(InventoryService);
  readonly codes = signal<string[]>(this.load());
  readonly count = computed(() => this.codes().length);
  readonly records = computed(() => this.inventory.records().filter((r) => this.codes().includes(r.code)));

  has(code: string): boolean {
    return this.codes().includes(code);
  }

  toggle(code: string): void {
    this.codes.update((list) => (list.includes(code) ? list.filter((c) => c !== code) : [...list, code]));
    try { localStorage.setItem(FAV_KEY, JSON.stringify(this.codes())); } catch { /* stockage indisponible */ }
  }

  private load(): string[] {
    try {
      const parsed = JSON.parse(localStorage.getItem(FAV_KEY) ?? '[]');
      return Array.isArray(parsed) ? parsed.map(String) : [];
    } catch {
      return [];
    }
  }
}
