import { Component, ElementRef, afterNextRender, inject, input, signal, viewChild } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Router } from '@angular/router';
import { Auth, DIRECTIONS, Direction, EMAIL_DOMAIN, ROLES, Role } from '../core/auth.service';
import { I18n } from '../core/i18n.service';
import { Ui } from '../core/ui.service';
import { Icon, LangSwitch, ThemeSwitch } from '../shared/shared';

const STRENGTH = ['Très faible', 'Faible', 'Moyen', 'Bon', 'Excellent'];

/**
 * Page d'entrée du site confidentiel, avec un sélecteur « Se connecter / Créer un compte ».
 * « Créer un compte » envoie une DEMANDE : le compte n'est utilisable qu'après validation par l'administrateur des comptes.
 */
@Component({
  selector: 'app-auth-page', imports: [FormsModule, Icon, ThemeSwitch, LangSwitch],
  template: `
<div class="au">
  <section class="au-side">
    <span class="lp-brand light"><img src="img/afi-logo.png" alt="AFI"><span><b>AFIF</b><small>{{ i.tx('Espace interne · Marchés publics') }}</small></span></span>
    <div class="au-pitch">
      <h1>{{ i.tx(tab() === 'login' ? 'Bon retour parmi nous' : 'Rejoignez l’espace AFIF') }}</h1>
      <p>{{ i.tx('Votre agent interne pour la passation, le suivi d’exécution et le pilotage des marchés publics de l’AFI.') }}</p>
      <ul>
        <li><app-icon name="bell" /> {{ i.tx('Vos alertes et échéances du jour') }}</li>
        <li><app-icon name="calc" /> {{ i.tx('Délais et pénalités calculés par règles fixes') }}</li>
        <li><app-icon name="scale" /> {{ i.tx('Réponses juridiques citant l’article du décret') }}</li>
        <li><app-icon name="shield" /> {{ i.tx('Aucune décision sans validation humaine') }}</li>
      </ul>
    </div>
    <div class="au-legal"><p><app-icon name="lock" /> {{ i.tx('Accès réservé au personnel de l’Agence Foncière Industrielle.') }}</p><p><app-icon name="eye" /> {{ i.tx('Les connexions et les actions sont journalisées.') }}</p></div>
  </section>

  <section class="au-main">
    <div class="au-top"><span class="au-conf"><app-icon name="lock" /> {{ i.tx('Site confidentiel — accès réservé aux employés de l’AFI') }}</span><span class="au-tools"><app-lang /><app-theme /></span></div>
    <div class="au-card">
      <!-- Sélecteur : connexion ou demande de compte -->
      <div class="au-switch" role="tablist" [class.right]="tab() === 'register'">
        <span class="au-thumb"></span>
        <button role="tab" type="button" [attr.aria-selected]="tab() === 'login'" (click)="go('login')"><app-icon name="login" /> {{ i.tx('Se connecter') }}</button>
        <button role="tab" type="button" [attr.aria-selected]="tab() === 'register'" (click)="go('register')"><app-icon name="user" /> {{ i.tx('Créer un compte') }}</button>
      </div>

      @if (tab() === 'login') {
        <!-- Confidentialité : aucun pré-remplissage ni mémorisation par le navigateur. -->
        <form (ngSubmit)="doLogin()" novalidate autocomplete="off">
          <h2>{{ i.tx('Se connecter') }}</h2>
          <p class="au-sub">{{ i.tx('Utilisez votre adresse professionnelle ou votre matricule.') }}</p>
          @if (sent(); as m) {<div class="au-ok" role="status"><app-icon name="check" /><div>{{ i.tx('Demande envoyée. Vous pourrez vous connecter dès qu’un administrateur aura validé votre compte.') }}
            <span class="au-mat">{{ i.tx('Votre matricule') }} : <b dir="ltr">{{ m }}</b></span><small>{{ i.tx('Notez-le : il servira d’identifiant, comme votre adresse e-mail.') }}</small></div></div>}
          <label class="fld"><span>{{ i.tx('Adresse e-mail ou matricule') }}</span>
            <span class="inp"><app-icon name="user" /><input #idf [name]="fid" [(ngModel)]="lid" required autocomplete="off" autocapitalize="off" spellcheck="false" data-lpignore="true" data-1p-ignore [readOnly]="!armed().id" (pointerdown)="arm('id', idf)" (focus)="arm('id', idf)" dir="ltr" placeholder="prenom.nom@{{ domain }}"></span></label>
          <label class="fld"><span>{{ i.tx('Mot de passe') }}</span>
            <span class="inp"><app-icon name="key" /><input #pwf [name]="fpw" [(ngModel)]="lpw" required [type]="show() ? 'text' : 'password'" autocomplete="new-password" data-lpignore="true" data-1p-ignore [readOnly]="!armed().pw" (pointerdown)="arm('pw', pwf)" (focus)="arm('pw', pwf)" dir="ltr">
              <button type="button" class="eye" (click)="show.set(!show())" [attr.aria-label]="i.tx(show() ? 'Masquer' : 'Afficher')"><app-icon name="eye" /></button></span></label>
          @if (err()) {<p class="au-err" role="alert"><app-icon name="alert" /> {{ err() }}</p>}
          <button class="lp-btn p wide lg" type="submit" [disabled]="busy()">@if (busy()) {<span class="spin"></span>} <app-icon name="login" /> {{ i.tx('Se connecter') }}</button>
          <p class="au-help"><app-icon name="info" /> {{ i.tx('Mot de passe oublié ? Contactez la Direction informatique (poste 500).') }}</p>
        </form>
      } @else {
        <form (ngSubmit)="doRegister()" novalidate autocomplete="off">
          <h2>{{ i.tx('Demande de compte employé') }}</h2>
          <p class="au-sub">{{ i.tx('Étape {n} sur 2 — {s}', { n: step(), s: i.tx(step() === 1 ? 'identité' : 'affectation et sécurité') }) }}</p>
          <div class="au-steps"><i [class.on]="step() >= 1"></i><i [class.on]="step() >= 2"></i></div>
          @if (step() === 1) {
            <div class="row2">
              <label class="fld"><span>{{ i.tx('Prénom') }}</span><span class="inp"><input name="rp" [(ngModel)]="f.prenom" autocomplete="off"></span></label>
              <label class="fld"><span>{{ i.tx('Nom') }}</span><span class="inp"><input name="rn" [(ngModel)]="f.nom" autocomplete="off"></span></label>
            </div>
            <label class="fld"><span>{{ i.tx('Adresse e-mail professionnelle') }}</span><span class="inp"><app-icon name="mail" /><input name="re" type="email" [(ngModel)]="f.email" autocomplete="off" dir="ltr" placeholder="prenom.nom@{{ domain }}"></span>
              <small [class.bad]="f.email && !emailOk()">{{ i.tx('Domaine obligatoire : @{d}', { d: domain }) }}</small></label>
            @if (err()) {<p class="au-err" role="alert"><app-icon name="alert" /> {{ err() }}</p>}
            <button class="lp-btn p wide lg" type="button" (click)="next()">{{ i.tx('Continuer') }} <app-icon name="chev" /></button>
          } @else {
            <div class="row2">
              <label class="fld"><span>{{ i.tx('Direction / service') }}</span><span class="inp"><select name="rd" [(ngModel)]="f.direction">@for (d of dirs; track d[0]) {<option [value]="d[0]">{{ i.tx(d[1]) }}</option>}</select></span></label>
              <label class="fld"><span>{{ i.tx('Fonction') }}</span><span class="inp"><select name="rr" [(ngModel)]="f.role">@for (r of roles; track r[0]) {<option [value]="r[0]">{{ i.tx(r[1]) }}</option>}</select></span></label>
            </div>
            <label class="fld"><span>{{ i.tx('Mot de passe') }}</span><span class="inp"><app-icon name="key" /><input name="rpw" [(ngModel)]="f.password" [type]="show() ? 'text' : 'password'" autocomplete="new-password" dir="ltr">
              <button type="button" class="eye" (click)="show.set(!show())" [attr.aria-label]="i.tx(show() ? 'Masquer' : 'Afficher')"><app-icon name="eye" /></button></span>
              <span class="pw"><i [style.width.%]="strength() * 25" class="s{{ strength() }}"></i></span><small>{{ i.tx(strengthLabel()) }} — {{ i.tx('10 caractères minimum, avec majuscule, minuscule, chiffre et symbole') }}</small></label>
            <label class="fld"><span>{{ i.tx('Confirmer le mot de passe') }}</span><span class="inp"><app-icon name="key" /><input name="rpw2" [(ngModel)]="pw2" [type]="show() ? 'text' : 'password'" autocomplete="new-password" dir="ltr"></span></label>
            <label class="chk"><input type="checkbox" name="charte" [(ngModel)]="charte"> {{ i.tx('Je m’engage à respecter la charte d’usage interne : AFIF prépare, je vérifie et je valide.') }}</label>
            @if (err()) {<p class="au-err" role="alert"><app-icon name="alert" /> {{ err() }}</p>}
            <div class="row2">
              <button class="lp-btn ghost" type="button" (click)="step.set(1); err.set('')"><app-icon name="back" /> {{ i.tx('Retour') }}</button>
              <button class="lp-btn p" type="submit" [disabled]="busy()">@if (busy()) {<span class="spin"></span>} <app-icon name="send" /> {{ i.tx('Envoyer la demande') }}</button>
            </div>
          }
          <p class="au-help"><app-icon name="shield" /> {{ i.tx('Votre compte sera activé après validation par l’administrateur des comptes (Direction informatique).') }}</p>
        </form>
      }
    </div>
    <p class="au-note"><app-icon name="info" /> {{ i.tx('Prototype : comptes de test fournis par l’administrateur. En production, la connexion passera par l’annuaire AFI (SSO).') }}</p>
  </section>
</div>`,
})
export class AuthPage {
  /** Onglet initial (route « / » = connexion, « /inscription » = demande de compte). */
  readonly mode = input<'login' | 'register'>('login');
  i = inject(I18n); private auth = inject(Auth); private router = inject(Router); private ui = inject(Ui);
  domain = EMAIL_DOMAIN;
  tab = signal<'login' | 'register'>('login');
  /* ---------- Connexion ---------- */
  lid = ''; lpw = '';
  show = signal(false); busy = signal(false); err = signal(''); sent = signal<string | null>(null);
  /** Noms de champs aléatoires : le navigateur ne reconnaît pas un formulaire de connexion déjà mémorisé. */
  private salt = Math.random().toString(36).slice(2, 8);
  fid = 'f-' + this.salt + '-a'; fpw = 'f-' + this.salt + '-b';
  armed = signal({ id: false, pw: false });
  private idf = viewChild<ElementRef<HTMLInputElement>>('idf');
  private pwf = viewChild<ElementRef<HTMLInputElement>>('pwf');
  /* ---------- Demande de compte ---------- */
  dirs = Object.entries(DIRECTIONS) as [Direction, string][];
  roles = (Object.entries(ROLES) as [Role, string][]).filter(r => r[0] !== 'sysadmin');
  f = { prenom: '', nom: '', email: '', direction: 'marches' as Direction, role: 'agent' as Role, password: '' };
  pw2 = ''; charte = false; step = signal(1);

  constructor() {
    afterNextRender(() => { if (this.mode() === 'register') this.tab.set('register'); setTimeout(() => this.wipe(), 120); });
    if (this.auth.expired()) setTimeout(() => this.err.set(this.i.tx('Session fermée après inactivité. Veuillez vous reconnecter.')));
  }
  go(t: 'login' | 'register'): void {
    if (this.tab() === t) return;
    this.tab.set(t); this.err.set(''); this.show.set(false); this.armed.set({ id: false, pw: false });
    if (t === 'register') this.sent.set(null);
    setTimeout(() => this.wipe());
  }
  /** Déverrouille le champ immédiatement (DOM) puis dans l'état Angular, pour ne perdre aucune frappe. */
  arm(k: 'id' | 'pw', el: HTMLInputElement): void { el.readOnly = false; if (!this.armed()[k]) this.armed.update(a => ({ ...a, [k]: true })); }
  private wipe(): void {
    this.lid = ''; this.lpw = '';
    for (const r of [this.idf(), this.pwf()]) if (r) r.nativeElement.value = '';
  }

  async doLogin(): Promise<void> {
    this.err.set('');
    if (!this.lid.trim() || !this.lpw) { this.err.set(this.i.tx('Renseignez votre identifiant et votre mot de passe.')); return; }
    this.busy.set(true);
    const r = await this.auth.login(this.lid, this.lpw);
    this.busy.set(false);
    if (r === 'bad') { this.lpw = ''; this.err.set(this.i.tx('Identifiant ou mot de passe incorrect.')); return; }
    if (r === 'pending') { this.lpw = ''; this.err.set(this.i.tx('Votre demande de compte est en attente de validation par l’administrateur.')); return; }
    if (r === 'disabled') { this.lpw = ''; this.err.set(this.i.tx('Compte désactivé. Contactez la Direction informatique (poste 500).')); return; }
    this.wipe();
    if (r === 'change') { this.router.navigateByUrl('/mot-de-passe'); return; }
    this.router.navigateByUrl('/espace/accueil');
    setTimeout(() => this.ui.toast(this.i.tx('Bienvenue dans votre espace AFIF')), 300);
  }

  emailOk = (): boolean => { const e = this.f.email.trim().toLowerCase(), at = e.lastIndexOf('@'); return at > 0 && !/\s/.test(e) && e.slice(at + 1) === EMAIL_DOMAIN; };
  strength(): number {
    const p = this.f.password; let s = 0;
    if (p.length >= 10) s++; if (/[a-z]/.test(p) && /[A-Z]/.test(p)) s++; if (/\d/.test(p)) s++; if (/[^a-zA-Z0-9]/.test(p)) s++;
    return s;
  }
  strengthLabel(): string { return STRENGTH[this.strength()]; }
  next(): void {
    this.err.set('');
    if (!this.f.prenom.trim() || !this.f.nom.trim()) { this.err.set(this.i.tx('Prénom et nom sont obligatoires.')); return; }
    if (!this.emailOk()) { this.err.set(this.i.tx('Utilisez votre adresse professionnelle @{d}.', { d: EMAIL_DOMAIN })); return; }
    this.step.set(2);
  }
  async doRegister(): Promise<void> {
    this.err.set('');
    if (this.f.password !== this.pw2) { this.err.set(this.i.tx('Les deux mots de passe ne correspondent pas.')); return; }
    if (!this.charte) { this.err.set(this.i.tx('Veuillez accepter la charte d’usage interne.')); return; }
    this.busy.set(true);
    const r = await this.auth.requestAccount(this.f);
    this.busy.set(false);
    if (r.error) { this.err.set(this.i.tx(r.error, { d: EMAIL_DOMAIN })); return; }
    this.f = { prenom: '', nom: '', email: '', direction: 'marches', role: 'agent', password: '' };
    this.pw2 = ''; this.charte = false; this.step.set(1);
    this.go('login'); this.sent.set(r.matricule ?? null);
  }
}
