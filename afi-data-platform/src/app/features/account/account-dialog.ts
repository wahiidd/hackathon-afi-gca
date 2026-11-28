import { DatePipe } from '@angular/common';
import { Component, inject, signal } from '@angular/core';
import { AccountService } from '../../core/services/account.service';
import { PortailError } from '../../core/services/portail.service';
import { I18nService } from '../../core/services/i18n.service';

/** Fenêtre de connexion / inscription / espace personnel ; les comptes sont enregistrés par le portail local (portail/app.py). */
@Component({
  selector: 'app-account-dialog',
  imports: [DatePipe],
  template: `
    @if (acc.open()) {
      <div class="ac-backdrop" (click)="acc.open.set(false)"></div>
      <section class="ac-dialog" role="dialog" aria-modal="true">
        <button class="ac-x" type="button" [attr.aria-label]="i18n.tr('Fermer')" (click)="acc.open.set(false)">✕</button>
        <p class="ac-demo">{{ i18n.tr('Vos données personnelles sont chiffrées et votre mot de passe n’est jamais stocké en clair. L’AFI ne voit que vos initiales.') }}</p>
        @switch (acc.mode()) {
          @case ('login') {
            <h2>{{ i18n.tr('Connexion') }}</h2>
            <form class="ac-form" (submit)="$event.preventDefault(); login(em.value, pw.value)">
              <label>{{ i18n.tr('Adresse e-mail') }}<input #em type="email" autocomplete="email" placeholder="nom@exemple.tn"></label>
              <label>{{ i18n.tr('Mot de passe') }}<input #pw type="password" autocomplete="current-password"></label>
              @if (err()) { <p class="ac-err">{{ i18n.tr(err()) }}</p> }
              <button class="pill primary" type="submit" [disabled]="acc.busy()">{{ i18n.tr('Se connecter') }}</button>
            </form>
            <p class="ac-switch">{{ i18n.tr('Pas encore de compte ?') }} <a (click)="err.set(''); acc.mode.set('register')">{{ i18n.tr('Créer un compte') }}</a></p>
          }
          @case ('register') {
            <h2>{{ i18n.tr('Créer un compte investisseur') }}</h2>
            <form class="ac-form" (submit)="$event.preventDefault(); register(fn.value, ln.value, re.value, ph.value, p1.value, p2.value)">
              <div class="ac-grid">
                <label>{{ i18n.tr('Prénom') }}<input #fn autocomplete="given-name"></label>
                <label>{{ i18n.tr('Nom') }}<input #ln autocomplete="family-name"></label>
                <label>{{ i18n.tr('Adresse e-mail') }}<input #re type="email" autocomplete="email"></label>
                <label>{{ i18n.tr('Téléphone') }}<input #ph type="tel" autocomplete="tel"></label>
                <label>{{ i18n.tr('Mot de passe') }}<input #p1 type="password" autocomplete="new-password"></label>
                <label>{{ i18n.tr('Confirmer le mot de passe') }}<input #p2 type="password" autocomplete="new-password"></label>
              </div>
              <p class="ac-sub">{{ i18n.tr('8 caractères au moins, dont une lettre et un chiffre.') }}</p>
              @if (err()) { <p class="ac-err">{{ i18n.tr(err()) }}</p> }
              <button class="pill primary" type="submit" [disabled]="acc.busy()">{{ i18n.tr('Créer le compte') }}</button>
            </form>
            <p class="ac-switch">{{ i18n.tr('Déjà inscrit ?') }} <a (click)="err.set(''); acc.mode.set('login')">{{ i18n.tr('Se connecter') }}</a></p>
          }
          @case ('space') {
            <h2>{{ i18n.tr('Mon espace') }}</h2>
            <nav class="ac-tabs">
              @for (t of tabs; track t) { <button type="button" [class.on]="tab() === t" (click)="tab.set(t)">{{ i18n.tr(t) }}</button> }
            </nav>
            @switch (tab()) {
              @case ('Mon identité') {
                @if (acc.user(); as u) {
                  <div class="ac-grid">
                    <label>{{ i18n.tr('Prénom') }}<input #f1 [value]="u.firstName"></label>
                    <label>{{ i18n.tr('Nom') }}<input #f2 [value]="u.lastName"></label>
                    <label>{{ i18n.tr('Adresse e-mail') }}<input #f3 [value]="u.email" disabled></label>
                    <label>{{ i18n.tr('Téléphone') }}<input #f4 [value]="u.phone"></label>
                    <label>{{ i18n.tr('N° CIN / passeport') }}<input #f5 [value]="u.cin"></label>
                  </div>
                  <button class="pill" type="button" (click)="acc.updateUser({ firstName: f1.value, lastName: f2.value, email: u.email, phone: f4.value, cin: f5.value })">{{ i18n.tr('Enregistrer') }}</button>
                }
              }
              @case ('Mes sociétés') {
                @for (c of acc.companies(); track $index) {
                  <div class="ac-item"><b>{{ c.name }}</b><span>RNE {{ c.rne }} · {{ c.sector }}</span><button type="button" (click)="acc.removeCompany($index)">✕</button></div>
                } @empty { <p class="ac-sub">{{ i18n.tr('Aucune société enregistrée.') }}</p> }
                <div class="ac-grid">
                  <label>{{ i18n.tr('Raison sociale') }}<input #cn></label>
                  <label>{{ i18n.tr('Identifiant RNE') }}<input #cr></label>
                  <label>{{ i18n.tr('Secteur d’activité') }}<input #cs></label>
                </div>
                <button class="pill" type="button" (click)="cn.value && acc.addCompany({ name: cn.value, rne: cr.value, sector: cs.value }); cn.value = cr.value = cs.value = ''">{{ i18n.tr('Ajouter la société') }}</button>
              }
              @case ('Mes demandes') {
                @for (r of acc.requests(); track r.id) {
                  <div class="ac-item"><b>{{ r.id }}</b><span>{{ i18n.tr('Lot {n}', { n: r.lot }) }} · {{ r.zoneName }} · {{ r.date | date:'d MMM y' }}</span><em>{{ i18n.tr(r.status) }}</em>@if (r.motif) { <small class="ac-motif">{{ r.motif }}</small> }</div>
                } @empty { <p class="ac-sub">{{ i18n.tr('Aucune demande. Ouvrez la fiche d’un lot disponible pour en déposer une.') }}</p> }
              }
              @case ('Alertes') {
                <label class="ac-check"><input type="checkbox" [checked]="acc.auctionAlerts()" (change)="acc.setAlerts($any($event.target).checked)"> {{ i18n.tr('M’alerter des nouvelles ventes aux enchères') }}</label>
              }
            }
            <button class="pill ac-out" type="button" (click)="acc.logout()">{{ i18n.tr('Se déconnecter') }}</button>
          }
        }
      </section>
    }
  `,
  styles: [`
    .ac-backdrop { position: fixed; inset: 0; z-index: 2000; background: rgba(13, 47, 71, 0.45); backdrop-filter: blur(3px); }
    .ac-dialog { position: fixed; z-index: 2001; left: 50%; top: 50%; transform: translate(-50%, -50%); width: min(520px, 92vw); max-height: 88vh; overflow-y: auto;
      background: #fff; border-radius: 18px; padding: 22px 24px; box-shadow: 0 20px 60px rgba(13,47,71,0.3); display: grid; gap: 10px; font-size: 13.5px; }
    .ac-x { position: absolute; top: 12px; right: 12px; border: 0; background: #f1f5f9; width: 30px; height: 30px; border-radius: 50%; cursor: pointer; }
    .ac-demo { margin: 0; padding: 8px 10px; border-radius: 8px; background: #e8f4fa; color: #0d4a6b; font-size: 12px; }
    .ac-form { display: grid; gap: 10px; }
    .ac-motif { grid-column: 1 / -1; color: #b45309; font-size: 12px; }
    h2 { margin: 4px 0 0; font-size: 20px; color: #0d2f47; }
    .ac-sub { margin: 0; color: #5b6b78; }
    label { display: grid; gap: 4px; font-weight: 600; color: #334155; font-size: 12.5px; }
    input { padding: 9px 11px; border: 1px solid #cfdde6; border-radius: 10px; font: inherit; font-weight: 400; }
    input:focus { outline: none; border-color: #0a6fa9; box-shadow: 0 0 0 3px rgba(10,111,169,0.15); }
    .ac-code { letter-spacing: 0.5em; font-size: 18px; text-align: center; }
    .ac-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
    .ac-err { margin: 0; color: #b91c1c; font-size: 12.5px; }
    .ac-switch { margin: 0; color: #5b6b78; } .ac-switch a { color: #0a6fa9; font-weight: 700; cursor: pointer; }
    .ac-tabs { display: flex; flex-wrap: wrap; gap: 4px; padding: 3px; background: #eef2f6; border-radius: 10px; }
    .ac-tabs button { border: 0; background: transparent; padding: 8px 10px; border-radius: 8px; font: 600 12.5px/1 inherit; cursor: pointer; color: #334155; }
    .ac-tabs button.on { background: #0a6fa9; color: #fff; }
    .ac-item { display: grid; grid-template-columns: auto 1fr auto; gap: 10px; align-items: center; padding: 9px 11px; border: 1px solid #e3ebf0; border-radius: 10px; }
    .ac-item span { color: #5b6b78; font-size: 12px; } .ac-item em { font-style: normal; color: #0a6fa9; font-weight: 700; font-size: 12px; }
    .ac-item button { border: 0; background: transparent; cursor: pointer; color: #94a3b8; }
    .ac-check { display: flex; align-items: center; gap: 8px; font-weight: 500; }
    .ac-out { justify-self: start; margin-top: 6px; }
    @media (max-width: 560px) { .ac-grid { grid-template-columns: 1fr; } }
  `],
})
export class AccountDialog {
  protected readonly acc = inject(AccountService);
  protected readonly i18n = inject(I18nService);
  protected readonly err = signal('');
  protected readonly tab = signal('Mon identité');
  protected readonly tabs = ['Mon identité', 'Mes sociétés', 'Mes demandes', 'Alertes'];

  protected async login(email: string, password: string): Promise<void> {
    if (!/^\S+@\S+\.\S+$/.test(email.trim()) || !password) { this.err.set('Saisissez votre adresse e-mail et votre mot de passe.'); return; }
    await this.attempt(() => this.acc.login(email.trim(), password));
  }

  protected async register(firstName: string, lastName: string, email: string, phone: string, p1: string, p2: string): Promise<void> {
    if (!firstName.trim() || !lastName.trim() || !/^\S+@\S+\.\S+$/.test(email.trim())) { this.err.set('Renseignez le prénom, le nom et une adresse e-mail valide.'); return; }
    if (p1 !== p2) { this.err.set('Les deux mots de passe ne correspondent pas.'); return; }
    await this.attempt(() => this.acc.register({ firstName: firstName.trim(), lastName: lastName.trim(), email: email.trim(), phone: phone.trim() }, p1));
  }

  private async attempt(fn: () => Promise<void>): Promise<void> {
    this.err.set('');
    try { await fn(); } catch (e) { this.err.set(e instanceof PortailError ? e.message : 'Erreur inattendue.'); }
  }
}
