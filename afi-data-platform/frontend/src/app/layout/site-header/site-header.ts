import { Component, inject } from '@angular/core';
import { I18nService } from '../../core/services/i18n.service';

@Component({
  selector: 'app-site-header',
  templateUrl: './site-header.html',
})
export class SiteHeader {
  protected readonly i18n = inject(I18nService);

  protected goBack(event: Event): void {
    event.preventDefault();
    history.back();
  }

  protected changeLang(event: Event): void {
    this.i18n.setLang((event.target as HTMLSelectElement).value);
  }
}
