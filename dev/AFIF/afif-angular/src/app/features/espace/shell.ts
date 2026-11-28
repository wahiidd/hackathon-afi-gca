import { Component, computed, inject, signal } from '@angular/core';
import { toSignal } from '@angular/core/rxjs-interop';
import { NavigationEnd, Router, RouterLink, RouterLinkActive, RouterOutlet } from '@angular/router';
import { filter, map } from 'rxjs';
import { Alerts } from '../../core/alerts.service';
import { Auth, DIRECTIONS, ROLES } from '../../core/auth.service';
import { I18n } from '../../core/i18n.service';
import { Icon, LangSwitch, ThemeSwitch } from '../../shared/shared';
import { Bot } from '../bot';

export interface NavItem { path: string; label: string; icon: string; desc: string; admin?: boolean }
/** Libellés en français = clés de traduction (I18n.tx). */
export const NAV: { group: string; items: NavItem[] }[] = [
  { group: 'Pilotage', items: [
    { path: 'accueil', label: 'Vue d’ensemble', icon: 'home', desc: 'Vos priorités, échéances et indicateurs du jour' },
    { path: 'pilotage', label: 'Tableau de bord direction', icon: 'board', desc: 'Portefeuille, finances, planification, risques' },
  ] },
  { group: 'Marchés', items: [
    { path: 'plan', label: 'Plan annuel & conformité', icon: 'upload', desc: 'Import du plan, contrôle des seuils art. 50 et des dates' },
    { path: 'suivi', label: 'Suivi des procédures', icon: 'layers', desc: 'Étapes J0 → J120 de chaque appel d’offres' },
    { path: 'alertes', label: 'Alertes & rappels', icon: 'bell', desc: 'Rappels, échéances, dépassements et escalades' },
  ] },
  { group: 'Outils de calcul', items: [
    { path: 'delais', label: 'Calcul des délais', icon: 'cal', desc: 'Échéances réglementaires art. 51 à 104' },
    { path: 'penalites', label: 'Pénalités de retard', icon: 'calc', desc: 'Taux × montant × jours, plafond 5 %' },
    { path: 'documents', label: 'Brouillons de documents', icon: 'file', desc: 'Projets à valider : courriers, PV, notes' },
  ] },
  { group: 'Aide', items: [
    { path: 'assistant', label: 'Assistant juridique', icon: 'chat', desc: 'Questions sur le décret, réponses sourcées' },
    { path: 'contacts', label: 'Contacts & interlocuteurs', icon: 'users', desc: 'Le bon service quand AFIF ne peut pas répondre' },
  ] },
  { group: 'Administration', items: [
    { path: 'comptes', label: 'Administration des comptes', icon: 'key', desc: 'Créer, désactiver ou réinitialiser les accès des employés', admin: true },
  ] },
];
const FLAT = NAV.flatMap(g => g.items);

@Component({
  selector: 'app-espace', imports: [RouterOutlet, RouterLink, RouterLinkActive, Icon, LangSwitch, ThemeSwitch, Bot],
  template: `
<div class="ws" [class.open]="menu()">
  <aside class="ws-side" [attr.aria-label]="i.tx('Espace employé')">
    <a class="ws-brand" routerLink="/espace/accueil"><img src="img/afi-logo.png" alt="AFI"><span><b>AFIF</b><small>{{ i.tx('Espace employé') }}</small></span></a>
    <nav class="ws-nav">
      @for (g of nav(); track g.group) {
        <p class="ws-g">{{ i.tx(g.group) }}</p>
        @for (it of g.items; track it.path) {
          <a [routerLink]="it.path" routerLinkActive="on" (click)="menu.set(false)" [title]="i.tx(it.desc)">
            <app-icon [name]="it.icon" /><span>{{ i.tx(it.label) }}</span>
            @if (it.path === 'alertes' && alerts.unseen().length) {<em class="ws-badge">{{ alerts.unseen().length }}</em>}
            @if (it.path === 'comptes' && auth.pendingRequests().length) {<em class="ws-badge">{{ auth.pendingRequests().length }}</em>}
          </a>
        }
      }
    </nav>
    <button class="ws-logout-side" type="button" (click)="auth.logout()"><app-icon name="logout" /><span>{{ i.tx('Se déconnecter') }}</span></button>
    <div class="ws-guard"><app-icon name="shield" /><span>{{ i.tx('AFIF prépare — vous décidez. Aucune signature, notification ni paiement automatique.') }}</span></div>
  </aside>
  <div class="ws-scrim" (click)="menu.set(false)"></div>

  <div class="ws-body">
    <header class="ws-top">
      <button class="iconbtn ws-burger" (click)="menu.set(!menu())" [attr.aria-label]="i.tx('Menu')"><app-icon name="menu" /></button>
      <div class="ws-crumb"><small>{{ i.tx('Espace employé') }}</small><b>{{ i.tx(current()?.label ?? 'Vue d’ensemble') }}</b></div>
      <div class="ws-tools">
        <span class="ro"><app-icon name="lock" /> {{ i.tx('TUNEPS lecture seule') }}</span>
        <button class="iconbtn" routerLink="alertes" [attr.aria-label]="i.tx('Alertes') + ' (' + alerts.unseen().length + ')'" [title]="i.tx('Alertes')"><app-icon name="bell" />@if (alerts.unseen().length) {<span class="badge">{{ alerts.unseen().length }}</span>}</button>
        <app-lang /><app-theme />
        <div class="ws-user">
          <button class="ws-me" (click)="userMenu.set(!userMenu())" [attr.aria-expanded]="userMenu()"><span class="ws-av">{{ auth.initials() }}</span><span class="ws-who"><b>{{ u()?.prenom }} {{ u()?.nom }}</b><small>{{ i.tx(dir()) }}</small></span><app-icon name="chevd" /></button>
          @if (userMenu()) {
            <div class="ws-menu" role="menu">
              <div class="ws-menu-h"><b>{{ u()?.prenom }} {{ u()?.nom }}</b><small dir="ltr">{{ u()?.email }}</small><small>{{ i.tx(role()) }} · {{ u()?.matricule }}</small></div>
              <a routerLink="/mot-de-passe" (click)="userMenu.set(false)"><app-icon name="key" /> {{ i.tx('Changer mon mot de passe') }}</a>
              @if (auth.isAdmin()) {<a routerLink="comptes" (click)="userMenu.set(false)"><app-icon name="users" /> {{ i.tx('Administration des comptes') }}</a>}
              <a routerLink="contacts" (click)="userMenu.set(false)"><app-icon name="users" /> {{ i.tx('Annuaire des services') }}</a>
              <button (click)="auth.logout()"><app-icon name="logout" /> {{ i.tx('Se déconnecter') }}</button>
            </div>
          }
        </div>
        <button class="ws-logout" type="button" (click)="auth.logout()" [title]="i.tx('Se déconnecter')" [attr.aria-label]="i.tx('Se déconnecter')"><app-icon name="logout" /><span>{{ i.tx('Se déconnecter') }}</span></button>
      </div>
    </header>
    <main class="ws-main" id="main"><router-outlet /></main>
  </div>
  @if (current()?.path !== 'assistant') {<app-bot />}
</div>`,
})
export class Espace {
  auth = inject(Auth); alerts = inject(Alerts); i = inject(I18n); private r = inject(Router);
  nav = computed(() => NAV.map(g => ({ ...g, items: g.items.filter(it => !it.admin || this.auth.isAdmin()) })).filter(g => g.items.length)); menu = signal(false); userMenu = signal(false);
  u = this.auth.user;
  dir = computed(() => { const u = this.u(); return u ? DIRECTIONS[u.direction] : ''; });
  role = computed(() => { const u = this.u(); return u ? ROLES[u.role] : ''; });
  private url = toSignal(this.r.events.pipe(filter(e => e instanceof NavigationEnd), map(() => this.r.url)), { initialValue: this.r.url });
  current = computed(() => { const seg = this.url().split(/[?#]/)[0].split('/')[2] ?? 'accueil'; return FLAT.find(i => i.path === seg); });
}
