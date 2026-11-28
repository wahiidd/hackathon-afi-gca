import { Component, inject } from '@angular/core';
import { RouterOutlet } from '@angular/router';
import { I18n } from './core/i18n.service';
import { Ui } from './core/ui.service';

/** Racine : chaque zone (accueil public, connexion, espace employé) gère sa propre mise en page. */
@Component({
  selector: 'app-root', imports: [RouterOutlet],
  template: `<router-outlet />
<div id="toast" role="status" aria-live="polite" [class.on]="ui.toastOn()">{{ ui.toastMsg() }}</div>`,
})
export class App {
  ui = inject(Ui);
  /** Créé au démarrage pour lire ?lang=… avant toute navigation. */
  private i18n = inject(I18n);
}
