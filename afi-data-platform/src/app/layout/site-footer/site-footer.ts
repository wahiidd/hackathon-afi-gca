import { Component, inject } from '@angular/core';
import { I18nService } from '../../core/services/i18n.service';
import { UiStateService } from '../../core/services/ui-state.service';

@Component({
  selector: 'app-site-footer',
  template: `
    <footer class="site-footer">
      <div class="footer-left">
        <span>{{ i18n.tr('© 2026 AFI – Agence Foncière Industrielle.') }} {{ i18n.t('rights') }}</span>
      </div>
      <div class="footer-right">
        <a href="#" class="footer-admin-link" (click)="$event.preventDefault(); ui.tab.set('admin')">{{ i18n.tr('Espace agent AFI') }}</a>
        <a href="https://www.afi.nat.tn/" target="_blank" rel="noopener noreferrer">{{ i18n.t('legalNotice') }}</a>
        <a href="https://www.afi.nat.tn/" target="_blank" rel="noopener noreferrer">{{ i18n.t('contact') }}</a>
      </div>
    </footer>
  `,
})
export class SiteFooter {
  protected readonly i18n = inject(I18nService);
  protected readonly ui = inject(UiStateService);
}
