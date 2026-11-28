import { Component, computed, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Auth, DIRECTIONS, Direction, EMAIL_DOMAIN, Employee, ManagedAccount, ROLES, Role } from '../../core/auth.service';
import { I18n } from '../../core/i18n.service';
import { TEST_ACCOUNTS } from '../../core/test-accounts';
import { Ui } from '../../core/ui.service';
import { Icon } from '../../shared/shared';

interface Row { user: Employee; kind: 'test' | 'managed'; m?: ManagedAccount }

/** Administration des comptes : création par l'administrateur uniquement (aucune inscription libre). */
@Component({
  selector: 'app-accounts', imports: [FormsModule, Icon],
  template: `
<div class="pg-h"><div><h1>{{ i.tx('Administration des comptes') }}</h1><p class="sub">{{ i.tx('Les employés demandent un compte depuis la page de connexion ; vous validez ou refusez chaque demande. Vous pouvez aussi créer directement un accès avec un mot de passe provisoire, à changer à la première connexion.') }}</p></div></div>

<div class="ac-kpis">
  <div class="ov-k pri"><span class="ico"><app-icon name="users" /></span><div><b>{{ rows().length }}</b><span>{{ i.tx('Comptes') }}</span></div></div>
  <div class="ov-k ok"><span class="ico"><app-icon name="check" /></span><div><b>{{ activeN() }}</b><span>{{ i.tx('Actifs') }}</span></div></div>
  <div class="ov-k warn"><span class="ico"><app-icon name="key" /></span><div><b>{{ pendingN() }}</b><span>{{ i.tx('Première connexion en attente') }}</span></div></div>
  <div class="ov-k bad"><span class="ico"><app-icon name="lock" /></span><div><b>{{ disabledN() }}</b><span>{{ i.tx('Désactivés') }}</span></div></div>
</div>

@if (auth.pendingRequests().length) {
  <section class="pn ac-req">
    <h2><app-icon name="bell" /> {{ i.tx('Demandes de compte en attente') }} <em class="ws-badge">{{ auth.pendingRequests().length }}</em></h2>
    <p class="note">{{ i.tx('Vérifiez l’identité, le matricule et la fonction avant d’approuver. Une demande refusée est supprimée.') }}</p>
    <ul class="ac-reqs">
      @for (m of auth.pendingRequests(); track m.user.id) {
        <li>
          <span class="ws-av">{{ (m.user.prenom[0] + m.user.nom[0]).toUpperCase() }}</span>
          <div><b>{{ m.user.prenom }} {{ m.user.nom }}</b> · <span dir="ltr">{{ m.user.matricule }}</span><br>
            <small class="note"><bdi>{{ m.user.email }}</bdi> · {{ i.tx(D[m.user.direction]) }} · {{ i.tx(R[m.user.role]) }} · {{ i.tx('demandé le {d}', { d: m.user.createdAt }) }}</small></div>
          <span class="ac-act">
            <button class="btn p" (click)="approve(m.user.id)"><app-icon name="check" /> {{ i.tx('Approuver') }}</button>
            <button class="btn" (click)="rejectReq(m.user.id)"><app-icon name="x" /> {{ i.tx('Refuser') }}</button>
          </span>
        </li>
      }
    </ul>
  </section>
}

<div class="ac-grid">
  <section class="pn">
    <h2><app-icon name="plus" /> {{ i.tx('Créer un compte employé') }}</h2>
    <form (ngSubmit)="create()" autocomplete="off" novalidate>
      <div class="row2">
        <label class="fld"><span>{{ i.tx('Prénom') }}</span><span class="inp"><input name="p" [(ngModel)]="f.prenom" autocomplete="off"></span></label>
        <label class="fld"><span>{{ i.tx('Nom') }}</span><span class="inp"><input name="n" [(ngModel)]="f.nom" autocomplete="off"></span></label>
      </div>
      <div class="row2">
        <label class="fld"><span>{{ i.tx('Matricule') }}</span><span class="inp"><input name="m" [(ngModel)]="f.matricule" autocomplete="off" dir="ltr" [placeholder]="i.tx('Automatique si vide')"></span></label>
        <label class="fld"><span>{{ i.tx('Adresse e-mail professionnelle') }}</span><span class="inp"><input name="e" [(ngModel)]="f.email" autocomplete="off" dir="ltr" placeholder="prenom.nom@{{ domain }}"></span></label>
      </div>
      <div class="row2">
        <label class="fld"><span>{{ i.tx('Direction / service') }}</span><span class="inp"><select name="d" [(ngModel)]="f.direction">@for (d of dirs; track d[0]) {<option [value]="d[0]">{{ i.tx(d[1]) }}</option>}</select></span></label>
        <label class="fld"><span>{{ i.tx('Fonction') }}</span><span class="inp"><select name="r" [(ngModel)]="f.role">@for (r of roles; track r[0]) {<option [value]="r[0]">{{ i.tx(r[1]) }}</option>}</select></span></label>
      </div>
      @if (err()) {<p class="au-err" role="alert"><app-icon name="alert" /> {{ err() }}</p>}
      <button class="lp-btn p wide" type="submit" [disabled]="busy()"><app-icon name="plus" /> {{ i.tx('Créer le compte') }}</button>
    </form>
  </section>

  <section class="pn ac-secret" [class.on]="!!secret()">
    <h2><app-icon name="key" /> {{ i.tx('Mot de passe provisoire') }}</h2>
    @if (secret(); as s) {
      <p class="note">{{ i.tx('Compte : {e}', { e: s.email }) }}@if (s.mat) { · {{ i.tx('Matricule') }} : <b dir="ltr">{{ s.mat }}</b>}</p>
      <div class="ac-pw" dir="ltr"><code>{{ reveal() ? s.pw : '••••••••••••' }}</code>
        <button class="btn" type="button" (click)="reveal.set(!reveal())"><app-icon name="eye" /> {{ i.tx(reveal() ? 'Masquer' : 'Afficher') }}</button>
        <button class="btn" type="button" (click)="copy(s.pw)"><app-icon name="copy" /> {{ i.tx('Copier') }}</button></div>
      <ul class="ac-rules">
        <li><app-icon name="alert" /> {{ i.tx('Affiché une seule fois : il n’est pas conservé en clair.') }}</li>
        <li><app-icon name="user" /> {{ i.tx('À remettre en main propre à l’employé, jamais par e-mail.') }}</li>
        <li><app-icon name="lock" /> {{ i.tx('L’employé devra le changer dès sa première connexion.') }}</li>
      </ul>
      <button class="btn" type="button" (click)="secret.set(null)"><app-icon name="check" /> {{ i.tx('J’ai remis le mot de passe') }}</button>
    } @else {
      <p class="note">{{ i.tx('Le mot de passe provisoire s’affichera ici après la création ou la réinitialisation d’un compte.') }}</p>
    }
  </section>
</div>

<section class="pn">
  <div class="pn-h"><h2><app-icon name="users" /> {{ i.tx('Comptes d’accès') }}</h2>
    <span class="inp ac-search"><app-icon name="search" /><input [value]="q()" (input)="q.set(val($event))" [placeholder]="i.tx('Rechercher un nom, un e-mail, un matricule…')" autocomplete="off"></span></div>
  <div class="tw"><table><thead><tr><th>{{ i.tx('Employé') }}</th><th>{{ i.tx('Matricule') }}</th><th>{{ i.tx('Direction / service') }}</th><th>{{ i.tx('Fonction') }}</th><th>{{ i.tx('Statut') }}</th><th>{{ i.tx('Actions') }}</th></tr></thead><tbody>
    @for (r of filtered(); track r.user.id) {
      <tr>
        <td><b>{{ r.user.prenom }} {{ r.user.nom }}</b><br><small class="note" dir="ltr">{{ r.user.email }}</small></td>
        <td dir="ltr">{{ r.user.matricule }}</td>
        <td>{{ i.tx(D[r.user.direction]) }}</td>
        <td>{{ i.tx(R[r.user.role]) }}</td>
        <td>
          @if (r.kind === 'test') {<span class="st ok">{{ i.tx('Compte de test') }}</span>}
          @else if (r.m!.pending) {<span class="st risk">{{ i.tx('Demande en attente') }}</span>}
          @else if (!r.m!.active) {<span class="st late">{{ i.tx('Désactivé') }}</span>}
          @else if (r.m!.mustChange) {<span class="st risk">{{ i.tx('Première connexion en attente') }}</span>}
          @else {<span class="st ok">{{ i.tx('Actif') }}</span>}
        </td>
        <td class="ac-act">
          @if (r.kind === 'managed' && r.m!.pending) {
            <button class="btn p" (click)="approve(r.user.id)"><app-icon name="check" /> {{ i.tx('Approuver') }}</button>
            <button class="btn" (click)="rejectReq(r.user.id)"><app-icon name="x" /> {{ i.tx('Refuser') }}</button>
          } @else if (r.kind === 'managed') {
            <button class="btn" (click)="reset(r)" [title]="i.tx('Réinitialiser le mot de passe')"><app-icon name="key" /> {{ i.tx('Réinitialiser') }}</button>
            <button class="btn" (click)="toggle(r)"><app-icon [name]="r.m!.active ? 'lock' : 'check'" /> {{ i.tx(r.m!.active ? 'Désactiver' : 'Réactiver') }}</button>
            @if (confirmId() === r.user.id) {
              <button class="btn danger" (click)="del(r)">{{ i.tx('Confirmer la suppression') }}</button><button class="btn" (click)="confirmId.set('')">{{ i.tx('Annuler') }}</button>
            } @else {<button class="btn" (click)="confirmId.set(r.user.id)" [attr.aria-label]="i.tx('Supprimer')">✕</button>}
          } @else {<span class="note">{{ i.tx('Lecture seule') }}</span>}
        </td>
      </tr>
    } @empty {<tr><td colspan="6" class="note">{{ i.tx('Aucun compte trouvé.') }}</td></tr>}
  </tbody></table></div>
</section>

<section class="pn">
  <h2><app-icon name="clock" /> {{ i.tx('Journal des actions d’administration') }}</h2>
  <ul class="al">
    @for (e of auth.audit().slice(0, 12); track e.at + e.target) {
      <li><span><b>{{ i.tx(e.action) }}</b> — <bdi>{{ e.target }}</bdi><br><small class="note">{{ i.tx('par {b}', { b: e.by }) }}</small></span><span class="note">{{ fmtDate(e.at) }}</span></li>
    } @empty {<li class="note">{{ i.tx('Aucune action enregistrée.') }}</li>}
  </ul>
</section>`,
})
export class Accounts {
  auth = inject(Auth); i = inject(I18n); private ui = inject(Ui);
  domain = EMAIL_DOMAIN; D = DIRECTIONS; R = ROLES;
  dirs = Object.entries(DIRECTIONS) as [Direction, string][];
  roles = Object.entries(ROLES) as [Role, string][];
  f = { prenom: '', nom: '', matricule: '', email: '', direction: 'marches' as Direction, role: 'agent' as Role };
  err = signal(''); busy = signal(false); q = signal(''); confirmId = signal('');
  secret = signal<{ email: string; pw: string; mat?: string } | null>(null); reveal = signal(false);
  rows = computed<Row[]>(() => [
    ...this.auth.registry().map(m => ({ user: m.user, kind: 'managed' as const, m })),
    ...TEST_ACCOUNTS.map(t => ({ user: t.user, kind: 'test' as const })),
  ]);
  filtered = computed(() => { const q = this.q().trim().toLowerCase(); return q ? this.rows().filter(r => [r.user.prenom, r.user.nom, r.user.email, r.user.matricule].join(' ').toLowerCase().includes(q)) : this.rows(); });
  activeN = computed(() => this.rows().filter(r => r.kind === 'test' || (r.m!.active && !r.m!.mustChange)).length);
  pendingN = computed(() => this.auth.registry().filter(m => (m.active && m.mustChange) || m.pending).length);
  disabledN = computed(() => this.auth.registry().filter(m => !m.active && !m.pending).length);
  val = (e: Event) => (e.target as HTMLInputElement).value;
  fmtDate = (iso: string) => new Date(iso).toLocaleString(this.i.loc(), { dateStyle: 'short', timeStyle: 'short' });

  async create(): Promise<void> {
    this.err.set(''); this.busy.set(true);
    const r = await this.auth.createAccount(this.f);
    this.busy.set(false);
    if (r.error) { this.err.set(this.i.tx(r.error, { d: EMAIL_DOMAIN })); return; }
    this.secret.set({ email: this.f.email.trim().toLowerCase(), pw: r.temp!, mat: r.matricule }); this.reveal.set(false);
    this.f = { prenom: '', nom: '', matricule: '', email: '', direction: 'marches', role: 'agent' };
    this.ui.toast(this.i.tx('Compte créé'));
  }
  async reset(r: Row): Promise<void> {
    const pw = await this.auth.resetPassword(r.user.id);
    if (pw) { this.secret.set({ email: r.user.email, pw, mat: r.user.matricule }); this.reveal.set(false); this.ui.toast(this.i.tx('Mot de passe réinitialisé')); window.scrollTo({ top: 0, behavior: 'smooth' }); }
  }
  toggle(r: Row): void { const next = !r.m!.active; this.auth.setActive(r.user.id, next); this.ui.toast(this.i.tx(next ? 'Compte réactivé' : 'Compte désactivé')); }
  del(r: Row): void { this.auth.remove(r.user.id); this.confirmId.set(''); this.ui.toast(this.i.tx('Compte supprimé')); }
  approve(id: string): void { this.auth.approve(id); this.ui.toast(this.i.tx('Demande approuvée')); }
  rejectReq(id: string): void { this.auth.reject(id); this.ui.toast(this.i.tx('Demande refusée')); }
  copy(pw: string): void { navigator.clipboard?.writeText(pw).then(() => this.ui.toast(this.i.tx('Mot de passe copié'))); }
}
