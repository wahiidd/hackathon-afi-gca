import { I18nService } from '../../core/services/i18n.service';
import { Component, ElementRef, effect, inject, signal, viewChild } from '@angular/core';
import { MapConfigService } from '../../core/services/map-config.service';

@Component({
  selector: 'app-settings-dialog',
  templateUrl: './settings-dialog.html',
})
export class SettingsDialog {
  protected readonly i18n = inject(I18nService);
  protected readonly config = inject(MapConfigService);
  private readonly dialog = viewChild.required<ElementRef<HTMLDialogElement>>('dlg');
  protected readonly keyValue = signal('');
  protected readonly error = signal('');

  constructor() {
    effect(() => {
      const open = this.config.dialogOpen();
      const dialog = this.dialog().nativeElement;
      if (open && !dialog.open) {
        this.keyValue.set(this.config.storedKey());
        this.error.set('');
        dialog.showModal();
      } else if (!open && dialog.open) {
        dialog.close();
      }
    });
  }

  protected close(): void {
    this.config.dialogOpen.set(false);
  }

  protected input(event: Event): void {
    this.keyValue.set((event.target as HTMLInputElement).value);
  }

  protected save(event: Event): void {
    event.preventDefault();
    const key = this.keyValue().trim();
    if (!key) {
      this.error.set('Saisissez une clé MapTiler valide.');
      return;
    }
    this.config.setKey(key);
    this.close();
  }
}
