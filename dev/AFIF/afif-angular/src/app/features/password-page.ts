import { Component, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { Auth } from '../core/auth.service';
import { I18n } from '../core/i18n.service';
import { Ui } from '../core/ui.service';
import { Icon, LangSwitch, ThemeSwitch } from '../shared/shared';

const STRENGTH = ['Très faible', 'Faible', 'Moyen', 'Bon', 'Excellent'];

/** Changement de mot de passe : obligatoire à la première connexion (mot de passe provisoire), possible ensuite. */
@Component({
  selector: 'app-password-page', imports: [FormsModule, RouterLink, Icon, LangSwitch, ThemeSwitch],
  template: `
<div class="pw-page">
  <div class="au-top"><span class="au-conf"><app-icon name="lock" /> {{ i.tx('Site confidentiel — accès réservé aux employés de l’AFI') }}</span><span class="au-tools"><app-lang /><app-theme /></span></div>
  <div class="au-card">
    <span class="au-badge"><app-icon name="key" /></span>
    <h2>{{ i.tx(auth.mustChange() ? 'Choisissez votre mot de passe' : 'Changer mon mot de passe') }}</h2>
    <p class="au-sub">{{ auth.user()?.prenom }} {{ auth.user()?.nom }} · <bdi>{{ auth.user()?.email }}</bdi></p>
    @if (auth.mustChange()) {<p class="au-help"><app-icon name="info" /> {{ i.tx('Première connexion : remplacez le mot de passe provisoire remis par l’administrateur avant d’accéder au site.') }}</p>}
    @if (auth.isTestAccount()) {
      <p class="au-help"><app-icon name="info" /> {{ i.tx('Les comptes de test ont un mot de passe fixe.') }}</p>
      <a class="lp-btn ghost wide" routerLink="/espace/accueil"><app-icon name="back" /> {{ i.tx('Retour') }}</a>
    } @else {
      <form (ngSubmit)="save()" autocomplete="off" novalidate>
        <label class="fld"><span>{{ i.tx(auth.mustChange() ? 'Mot de passe provisoire' : 'Mot de passe actuel') }}</span>
          <span class="inp"><app-icon name="key" /><input name="c" [(ngModel)]="cur" [type]="show() ? 'text' : 'password'" autocomplete="off" dir="ltr"></span></label>
        <label class="fld"><span>{{ i.tx('Nouveau mot de passe') }}</span>
          <span class="inp"><app-icon name="key" /><input name="n" [(ngModel)]="next" [type]="show() ? 'text' : 'password'" autocomplete="new-password" dir="ltr">
            <button type="button" class="eye" (click)="show.set(!show())" [attr.aria-label]="i.tx(show() ? 'Masquer' : 'Afficher')"><app-icon name="eye" /></button></span>
          <span class="pw"><i [style.width.%]="strength() * 25" class="s{{ strength() }}"></i></span>
          <small>{{ i.tx(label()) }} — {{ i.tx('10 caractères minimum, avec majuscule, minuscule, chiffre et symbole') }}</small></label>
        <label class="fld"><span>{{ i.tx('Confirmer le mot de passe') }}</span>
          <span class="inp"><app-icon name="key" /><input name="n2" [(ngModel)]="next2" [type]="show() ? 'text' : 'password'" autocomplete="new-password" dir="ltr"></span></label>
        @if (err()) {<p class="au-err" role="alert"><app-icon name="alert" /> {{ err() }}</p>}
        <button class="lp-btn p wide lg" type="submit" [disabled]="busy()"><app-icon name="check" /> {{ i.tx('Enregistrer le mot de passe') }}</button>
      </form>
      @if (auth.mustChange()) {<button class="lp-btn ghost wide au-out" type="button" (click)="auth.logout()"><app-icon name="logout" /> {{ i.tx('Se déconnecter') }}</button>}
      @else {<a class="lp-btn ghost wide au-out" routerLink="/espace/accueil"><app-icon name="back" /> {{ i.tx('Retour') }}</a>}
    }
  </div>
</div>`,
})
export class PasswordPage {
  auth = inject(Auth); i = inject(I18n); private router = inject(Router); private ui = inject(Ui);
  cur = ''; next = ''; next2 = '';
  show = signal(false); busy = signal(false); err = signal('');
  strength(): number {
    const p = this.next; let s = 0;
    if (p.length >= 10) s++; if (/[a-z]/.test(p) && /[A-Z]/.test(p)) s++; if (/\d/.test(p)) s++; if (/[^a-zA-Z0-9]/.test(p)) s++;
    return s;
  }
  label(): string { return STRENGTH[this.strength()]; }
  async save(): Promise<void> {
    this.err.set('');
    if (this.next !== this.next2) { this.err.set(this.i.tx('Les deux mots de passe ne correspondent pas.')); return; }
    this.busy.set(true);
    const e = await this.auth.changePassword(this.cur, this.next);
    this.busy.set(false);
    if (e) { this.err.set(this.i.tx(e)); return; }
    this.cur = this.next = this.next2 = '';
    this.router.navigateByUrl('/espace/accueil');
    setTimeout(() => this.ui.toast(this.i.tx('Mot de passe enregistré')), 300);
  }
}
