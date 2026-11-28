import { DatePipe } from '@angular/common';
import { Component, inject, signal } from '@angular/core';
import { AccountService, DemoUser } from '../../core/services/account.service';
import { I18nService } from '../../core/services/i18n.service';

/** Fenêtre de connexion / inscription / espace personnel (interface seule, aucune donnée envoyée). */
@Component({
  selector: 'app-account-dialog',
  imports: [DatePipe],
  template: `
    @if (acc.open()) {
      <div class="ac-backdrop" (click)="acc.open.set(false)"></div>
      <section class="ac-dialog" role="dialog" aria-modal="true">
        <button class="ac-x" type="button" [attr.aria-label]="i18n.tr('Fermer')" (click)="acc.open.set(false)">✕</button>
        <p class="ac-demo">{{ i18n.tr('Démonstration : aucune donnée n’est envoyée, tout reste dans ce navigateur.') }}</p>

        @switch (acc.mode()) {
          @case ('login') {
            <h2>{{ i18n.tr('Connexion') }}</h2>
            <p class="ac-sub">{{ i18n.tr('Recevez un code de connexion par e-mail.') }}</p>
            <label>{{ i18n.tr('Adresse e-mail') }}<input #em type="email" autocomplete="email" placeholder="nom@exemple.tn"></label>
            @if (err()) { <p class="ac-err">{{ i18n.tr(err()) }}</p> }
            <button class="pill primary" type="button" (click)="login(em.value)">{{ i18n.tr('Recevoir le code') }}</button>
            <p class="ac-switch">{{ i18n.tr('Pas encore de compte ?') }} <a (click)="acc.mode.set('register')">{{ i18n.tr('Créer un compte') }}</a></p>
          }
          @case ('register') {
            <h2>{{ i18n.tr('Créer un compte investisseur') }}</h2>
            <div class="ac-grid">
              <label>{{ i18n.tr('Prénom') }}<input #fn autocomplete="given-name"></label>
              <label>{{ i18n.tr('Nom') }}<input #ln autocomplete="family-name"></label>
              <label>{{ i18n.tr('Adresse e-mail') }}<input #re type="email" autocomplete="email"></label>
              <label>{{ i18n.tr('Téléphone') }}<input #ph type="tel" autocomplete="tel"></label>
            </div>
            @if (err()) { <p class="ac-err">{{ i18n.tr(err()) }}</p> }
            <button class="pill primary" type="button" (click)="register(fn.value, ln.value, re.value, ph.value)">{{ i18n.tr('Créer le compte') }}</button>
            <p class="ac-switch">{{ i18n.tr('Déjà inscrit ?') }} <a (click)="acc.mode.set('login')">{{ i18n.tr('Se connecter') }}</a></p>
          }
          @case ('code') {
            <h2>{{ i18n.tr('Code de vérification') }}</h2>
            <p class="ac-sub">{{ i18n.tr('Un code à 6 chiffres a été envoyé à {email} (simulé : saisissez n’importe quels 6 chiffres).', { email: acc.pendingEmail() }) }}</p>
            <label>{{ i18n.tr('Code') }}<input #cd inputmode="numeric" maxlength="6" placeholder="••••••" class="ac-code"></label>
            @if (err()) { <p class="ac-err">{{ i18n.tr(err()) }}</p> }
            <button class="pill primary" type="button" (click)="verify(cd.value)">{{ i18n.tr('Valider') }}</button>
            <p class="ac-switch"><a (click)="acc.mode.set('login')">{{ i18n.tr('Changer d’adresse') }}</a></p>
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
                  <div class="ac-item"><b>{{ r.id }}</b><span>{{ i18n.tr('Lot {n}', { n: r.lot }) }} · {{ r.zoneName }} · {{ r.date | date:'d MMM y' }}</span><em>{{ i18n.tr(r.status) }}</em></div>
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
    .ac-demo { margin: 0; padding: 7px 10px; border-radius: 10px; background: #fef3c7; color: #92400e; font-size: 12px; }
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

  protected login(email: string): void {
    if (!/^\S+@\S+\.\S+$/.test(email.trim())) { this.err.set('Adresse e-mail invalide.'); return; }
    this.err.set('');
    this.acc.startLogin(email);
  }

  protected register(firstName: string, lastName: string, email: string, phone: string): void {
    if (!firstName.trim() || !lastName.trim() || !/^\S+@\S+\.\S+$/.test(email.trim())) { this.err.set('Renseignez le prénom, le nom et une adresse e-mail valide.'); return; }
    this.err.set('');
    const u: DemoUser = { firstName: firstName.trim(), lastName: lastName.trim(), email: email.trim(), phone: phone.trim(), cin: '' };
    this.acc.startRegister(u);
  }

  protected verify(code: string): void {
    this.err.set(this.acc.verify(code) ? '' : 'Le code doit contenir 6 chiffres.');
  }
}
