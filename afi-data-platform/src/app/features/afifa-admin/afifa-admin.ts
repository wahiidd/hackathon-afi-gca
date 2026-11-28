import { Component, OnDestroy, computed, inject, signal } from '@angular/core';
import { DatePipe, DecimalPipe } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { I18nService } from '../../core/services/i18n.service';
import { AdminApprentissage, AdminQuestions, AdminSource, AdminSources, AfifaAdminError, AfifaService } from '../../core/services/afifa.service';
import { CompteAdmin, DemandeAdmin, PortailError, PortailService } from '../../core/services/portail.service';

type Tab = 'sources' | 'demandes' | 'comptes' | 'questions' | 'apprentissage';

/**
 * Back-office de l'agent de l'AFI (D-BF12, D-BF15, D-BF19, D-BF21) : état des sources et relance,
 * questions mal comprises (export tableur), apprentissage d'Afifa (annuler, lancer un cycle).
 * Le mot de passe est saisi ici et gardé en mémoire seulement.
 */
@Component({
  selector: 'app-afifa-admin',
  imports: [DatePipe, DecimalPipe, FormsModule],
  template: `
    <div class="adm">
      <header class="adm-head">
        <div><span class="eyebrow">{{ i18n.tr('Espace agent AFI') }}</span><h2>{{ i18n.tr('Back-office d’Afifa') }}</h2></div>
        @if (afifa.adminPassword()) { <button class="pill" type="button" (click)="logout()">{{ i18n.tr('Se déconnecter') }}</button> }
      </header>

      @if (!afifa.adminPassword()) {
        <form class="adm-login" (ngSubmit)="login()">
          <p>{{ i18n.tr('Réservé aux agents de l’AFI. Saisissez le mot de passe local du back-office (AFIFA_ADMIN_PASSWORD).') }}</p>
          <input type="password" name="pw" [(ngModel)]="pw" autocomplete="current-password" [attr.aria-label]="i18n.tr('Mot de passe')" [placeholder]="i18n.tr('Mot de passe')">
          <button class="pill primary" type="submit" [disabled]="!pw || loading()">{{ i18n.tr('Se connecter') }}</button>
          @if (error()) { <p class="acq-err">{{ i18n.tr(error()) }}</p> }
        </form>
      } @else {
        <nav class="adm-tabs">
          @for (t of tabs; track t[0]) {
            <button type="button" [class.on]="tab() === t[0]" (click)="open(t[0])">{{ i18n.tr(t[1]) }}</button>
          }
          <button type="button" class="adm-refresh" (click)="open(tab())" [disabled]="loading()">↻ {{ i18n.tr('Actualiser') }}</button>
        </nav>
        @if (error()) { <p class="acq-err-box">{{ i18n.tr(error()) }}</p> }
        @if (loading() && !hasData()) { <div class="ls-loading"><span class="map-spinner dark"></span>{{ i18n.tr('Chargement…') }}</div> }

        @if (tab() === 'sources' && sources(); as s) {
          <div class="adm-summary">
            @for (k of summaryKeys(s.resume); track k) { <span class="adm-pill" [class]="'adm-pill st-' + k">{{ i18n.tr(stateLabel(k)) }} : <b>{{ s.resume[k] }}</b></span> }
            <small>{{ i18n.tr('Généré le') }} {{ s.genere_le | date:'d MMM y, HH:mm' }}</small>
          </div>
          <div class="adm-table-wrap"><table class="adm-table">
            <thead><tr><th></th><th>{{ i18n.tr('Source') }}</th><th>{{ i18n.tr('État') }}</th><th>{{ i18n.tr('Dernière lecture') }}</th><th>{{ i18n.tr('Données du') }}</th><th>{{ i18n.tr('Prochaine lecture') }}</th><th></th></tr></thead>
            <tbody>
              @for (src of s.sources; track src.id) {
                <tr>
                  <td><i class="adm-dot" [class]="'adm-dot st-' + src.etat"></i></td>
                  <td><b>{{ src.id }}</b><small>{{ src.categorie }} · {{ src.agents.join(', ') }}</small></td>
                  <td>{{ src.etat_libelle }}@if (src.erreur) { <small class="adm-errline" [title]="src.erreur">{{ src.erreur }}</small> }</td>
                  <td>{{ src.derniere_lecture ? (src.derniere_lecture | date:'d/MM HH:mm') : '—' }}</td>
                  <td>{{ src.donnees_du ? (src.donnees_du | date:'d/MM/y') : '—' }}</td>
                  <td><small>{{ src.declencheur ?? src.prochaine_lecture ?? '—' }}</small></td>
                  <td>
                    @if (src.relance?.statut === 'en_cours') { <span class="adm-running"><span class="map-spinner dark"></span>{{ i18n.tr('en cours') }}</span> }
                    @else if (src.relancable) { <button class="pill" type="button" (click)="relaunch(src.id)">{{ i18n.tr('Relancer') }}</button> }
                    @if (src.relance && src.relance.statut !== 'en_cours') { <small [class.ko]="src.relance.statut === 'echec'">{{ i18n.tr(src.relance.statut === 'echec' ? 'dernière relance en échec' : 'relance terminée') }}</small> }
                  </td>
                </tr>
              }
            </tbody>
          </table></div>
          @if (s.controles_en_echec.length) {
            <h4>{{ i18n.tr('Contrôles de données en échec') }}</h4>
            <ul class="adm-list">@for (c of s.controles_en_echec; track c.id) { <li><b>{{ c.id }}</b> · {{ c.description }} <small>({{ c.gravite }})</small></li> }</ul>
          }
        }

        @if (tab() === 'demandes' && demandes(); as list) {
          <div class="adm-summary">
            @for (k of statutKeys(list); track k) { <span class="adm-pill" [class]="'adm-pill dm-' + k">{{ i18n.tr(statutLabel(k)) }} : <b>{{ countStatut(list, k) }}</b></span> }
            <select [ngModel]="dFiltre()" (ngModelChange)="dFiltre.set($event)" [attr.aria-label]="i18n.tr('Filtrer par statut')">
              <option value="">{{ i18n.tr('Toutes les demandes') }}</option>
              @for (k of statuts; track k) { <option [value]="k">{{ i18n.tr(statutLabel(k)) }}</option> }
            </select>
            <small>{{ i18n.tr('Identité du demandeur chiffrée : seules les initiales sont affichées.') }}</small>
          </div>
          @for (d of filtrees(list); track d.reference) {
            <article class="adm-card dm-card">
              <header>
                <b class="dm-ref">{{ d.reference }}</b>
                <span class="adm-pill" [class]="'adm-pill dm-' + d.statut">{{ i18n.tr(statutLabel(d.statut)) }}</span>
                <small>{{ d.soumise_le | date:'d MMM y, HH:mm' }}</small>
                <span class="adm-count">{{ d.demandeur_masque }} · {{ i18n.tr(d.demandeur_type === 'morale' ? 'Personne morale' : 'Personne physique') }}@if (d.avec_compte) { · {{ i18n.tr('compte') }} }</span>
              </header>
              <dl class="dm-grid">
                <dt>{{ i18n.tr('Terrain') }}</dt><dd>{{ d.zone_nom }} ({{ d.gouvernorat }}) · {{ i18n.tr('Lot {n}', { n: d.lot_num ?? '?' }) }}@if (d.surface_m2) { · {{ d.surface_m2 | number:'1.0-0' }} m² }</dd>
                <dt>{{ i18n.tr('Projet') }}</dt><dd>{{ d.projet || '—' }}@if (d.dossier.projet['sector']) { · {{ d.dossier.projet['sector'] }} }@if (d.dossier.projet['directJobs']) { · {{ i18n.tr('{n} emplois directs', { n: $any(d.dossier.projet['directJobs']) }) }} }</dd>
                <dt>{{ i18n.tr('Financement') }}</dt><dd>{{ i18n.tr(d.type_acquisition === 'enchere' ? 'Enchère' : 'Vente directe') }}@if (d.dossier.financement['acquisitionBudget']) { · {{ $any(d.dossier.financement['acquisitionBudget']) | number:'1.0-0' }} DT }@if (d.dossier.projet['budget']) { · {{ i18n.tr('budget projet') }} {{ $any(d.dossier.projet['budget']) | number:'1.0-0' }} DT }</dd>
                <dt>{{ i18n.tr('Pièces') }}</dt><dd>@for (x of d.dossier.pieces; track $index) { <span class="chip">{{ x.nom }}</span> } @empty { — }</dd>
                @if (d.motif) { <dt>{{ i18n.tr('Motif') }}</dt><dd>{{ d.motif }}</dd> }
              </dl>
              @if (d.statut !== 'acceptee' && d.statut !== 'refusee' && d.statut !== 'cloturee') {
                <div class="dm-actions">
                  <input [ngModel]="motifs()[d.reference] ?? ''" (ngModelChange)="setMotif(d.reference, $event)" [placeholder]="i18n.tr('Motif (obligatoire pour un refus ou des compléments)')" [attr.aria-label]="i18n.tr('Motif')">
                  @if (d.statut === 'en_attente') { <button class="pill" type="button" (click)="decide(d, 'en_etude')" [disabled]="loading()">{{ i18n.tr('Mettre à l’étude') }}</button> }
                  <button class="pill" type="button" (click)="decide(d, 'complements')" [disabled]="loading()">{{ i18n.tr('Demander des compléments') }}</button>
                  <button class="pill dm-no" type="button" (click)="decide(d, 'refusee')" [disabled]="loading()">{{ i18n.tr('Refuser') }}</button>
                  <button class="pill primary" type="button" (click)="decide(d, 'acceptee')" [disabled]="loading()">{{ i18n.tr('Accepter') }}</button>
                </div>
              }
            </article>
          } @empty { <p class="acq-empty">{{ i18n.tr('Aucune demande d’acquisition.') }}</p> }
        }

        @if (tab() === 'comptes' && comptes(); as list) {
          <div class="adm-summary">
            <span class="adm-pill st-a_jour">{{ i18n.tr('Comptes') }} : <b>{{ list.length }}</b></span>
            <small>{{ i18n.tr('Mots de passe hachés (scrypt) et profils chiffrés : l’AFI ne voit ni les mots de passe ni les données personnelles.') }}</small>
          </div>
          <div class="adm-table-wrap"><table class="adm-table">
            <thead><tr><th>{{ i18n.tr('Investisseur') }}</th><th>{{ i18n.tr('E-mail') }}</th><th>{{ i18n.tr('Créé le') }}</th><th>{{ i18n.tr('Dernière connexion') }}</th><th>{{ i18n.tr('Connexions') }}</th><th>{{ i18n.tr('Demandes') }}</th><th></th></tr></thead>
            <tbody>
              @for (c of list; track c.id) {
                <tr [class.adm-off]="!c.actif">
                  <td><b>{{ c.initiales }}</b><small>{{ c.id.slice(0, 8) }}</small></td>
                  <td>{{ c.email_masque }}</td>
                  <td>{{ c.cree_le | date:'d/MM/y' }}</td>
                  <td>{{ c.derniere_connexion ? (c.derniere_connexion | date:'d/MM/y HH:mm') : '—' }}</td>
                  <td>{{ c.nb_connexions }}</td>
                  <td>{{ c.demandes }}</td>
                  <td><button class="pill" type="button" (click)="toggleCompte(c)" [disabled]="loading()">{{ i18n.tr(c.actif ? 'Désactiver' : 'Réactiver') }}</button></td>
                </tr>
              } @empty { <tr><td colspan="7" class="acq-empty">{{ i18n.tr('Aucun compte pour l’instant.') }}</td></tr> }
            </tbody>
          </table></div>
        }

        @if (tab() === 'questions' && questions(); as q) {
          <div class="adm-filters">
            <select [ngModel]="qLang()" (ngModelChange)="qLang.set($event); open('questions')">
              <option value="">{{ i18n.tr('Toutes les langues') }}</option>
              @for (l of langs; track l) { <option [value]="l">{{ l }}</option> }
            </select>
            <label class="acq-check"><input type="checkbox" [ngModel]="qDialects()" (ngModelChange)="qDialects.set($event); open('questions')"> {{ i18n.tr('Dialectes seulement') }}</label>
            <button class="pill" type="button" (click)="exportCsv()">⬇ {{ i18n.tr('Exporter (CSV)') }}</button>
            <small>{{ i18n.tr('{n} question(s) en {g} groupe(s)', { n: q.total, g: q.groupes_total }) }}</small>
          </div>
          @for (g of q.groupes; track $index) {
            <article class="adm-card">
              <header><b>« {{ g.question }} »</b><span class="adm-pill">{{ g.langue }}@if (g.dialecte) { · {{ i18n.tr('dialecte') }} }</span><span class="adm-count">× {{ g.nombre }}</span></header>
              <p>@for (m of g.motifs_libelles; track $index) { <span class="chip chip-taken">{{ m }}</span> }
                <small>{{ g.premiere | date:'d/MM HH:mm' }} → {{ g.derniere | date:'d/MM HH:mm' }} · {{ i18n.tr('{n} conversation(s)', { n: g.conversations }) }}</small></p>
              @if (g.exemples.length > 1) { <details><summary>{{ i18n.tr('Exemples') }}</summary><ul>@for (e of g.exemples; track $index) { <li>{{ e }}</li> }</ul></details> }
              @if (g.apprentissage.length) { <p class="adm-learned">🧠 @for (a of g.apprentissage; track a.id) { {{ a.terme }} → {{ a.cible }} ({{ a.statut }}) } </p> }
            </article>
          } @empty { <p class="acq-empty">{{ i18n.tr('Aucune question mal comprise.') }}</p> }
        }

        @if (tab() === 'apprentissage' && learning(); as a) {
          <div class="adm-summary">
            <span class="adm-pill st-a_jour">{{ i18n.tr('Publiés') }} : <b>{{ a.resume['publie'] ?? 0 }}</b></span>
            <span class="adm-pill st-echec_derniere_lecture">{{ i18n.tr('Rejetés') }} : <b>{{ a.resume['rejete'] ?? 0 }}</b></span>
            <span class="adm-pill st-desactivee">{{ i18n.tr('Annulés') }} : <b>{{ a.resume['annule'] ?? 0 }}</b></span>
            <small>{{ i18n.tr('Version') }} {{ a.version }}</small>
            <button class="pill primary" type="button" (click)="runCycle()" [disabled]="loading()">🧠 {{ i18n.tr('Lancer l’apprentissage') }}</button>
          </div>
          @if (cycleResult(); as c) { <p class="acq-note">{{ i18n.tr('{n} nouvel(s) ajout(s) traité(s).', { n: c }) }}</p> }
          @for (x of a.ajouts; track x.id) {
            <article class="adm-card">
              <header><b>{{ x.terme }} → {{ x.cible.nom ?? '?' }}</b>
                <span class="adm-pill" [class]="'adm-pill st-' + (x.statut === 'publie' ? 'a_jour' : x.statut === 'rejete' ? 'echec_derniere_lecture' : 'desactivee')">{{ i18n.tr(statusLabel(x.statut)) }}</span>
                @if (x.statut === 'publie') { <button class="pill" type="button" (click)="cancel(x.id)">{{ i18n.tr('Annuler') }}</button> }</header>
              <p><small>{{ x.date | date:'d/MM/y HH:mm' }} · {{ i18n.tr('similarité') }} {{ x.similarite }} · {{ x.langues.join(', ') }} · {{ i18n.tr('{n} conversation(s)', { n: x.conversations }) }}</small></p>
              <ul class="adm-checks">@for (c of x.controles; track c.nom) { <li [class.ko]="!c.ok">{{ c.ok ? '✓' : '✗' }} {{ c.nom }} <small>{{ c.detail }}</small></li> }</ul>
            </article>
          } @empty { <p class="acq-empty">{{ i18n.tr('Afifa n’a encore rien appris.') }}</p> }
        }
      }
    </div>
  `,
})
export class AfifaAdmin implements OnDestroy {
  protected readonly i18n = inject(I18nService);
  protected readonly afifa = inject(AfifaService);
  protected readonly tabs: Array<[Tab, string]> = [['sources', 'État des sources'], ['demandes', 'Demandes d’acquisition'], ['comptes', 'Comptes investisseurs'], ['questions', 'Questions mal comprises'], ['apprentissage', 'Apprentissage']];
  private readonly portail = inject(PortailService);
  protected readonly statuts = ['en_attente', 'en_etude', 'complements', 'acceptee', 'refusee', 'cloturee'];
  protected readonly demandes = signal<DemandeAdmin[] | null>(null);
  protected readonly comptes = signal<CompteAdmin[] | null>(null);
  protected readonly dFiltre = signal('');
  protected readonly motifs = signal<Record<string, string>>({});
  protected readonly langs = ['tn', 'fr', 'en', 'ar', 'dz', 'ly', 'de', 'tr'];
  protected pw = '';
  protected readonly tab = signal<Tab>('sources');
  protected readonly loading = signal(false);
  protected readonly error = signal('');
  protected readonly sources = signal<AdminSources | null>(null);
  protected readonly questions = signal<AdminQuestions | null>(null);
  protected readonly learning = signal<AdminApprentissage | null>(null);
  protected readonly cycleResult = signal<number | null>(null);
  protected readonly qLang = signal('');
  protected readonly qDialects = signal(false);
  protected readonly hasData = computed(() => !!({ sources: this.sources, demandes: this.demandes, comptes: this.comptes, questions: this.questions, apprentissage: this.learning }[this.tab()]()));
  private poll?: ReturnType<typeof setTimeout>;

  constructor() { if (this.afifa.adminPassword()) void this.open('sources'); }

  protected async login(): Promise<void> {
    this.afifa.adminPassword.set(this.pw);
    this.pw = '';
    await this.open('sources');
  }

  protected logout(): void {
    this.afifa.adminPassword.set(null);
    this.sources.set(null); this.questions.set(null); this.learning.set(null); this.demandes.set(null); this.comptes.set(null);
  }

  protected async open(t: Tab): Promise<void> {
    this.tab.set(t);
    await this.run(async () => {
      if (t === 'sources') this.sources.set(withEvents(await this.afifa.admin<AdminSources>('sources', 'GET', { tous: true })));
      if (t === 'demandes') this.demandes.set((await this.portail.call<{ demandes: DemandeAdmin[] }>('/admin/demandes', 'GET', undefined, this.afifa.adminPassword())).demandes);
      if (t === 'comptes') this.comptes.set((await this.portail.call<{ comptes: CompteAdmin[] }>('/admin/comptes', 'GET', undefined, this.afifa.adminPassword())).comptes);
      if (t === 'questions') {
        const p: Record<string, string | boolean> = { dialectes: this.qDialects() };
        if (this.qLang()) p['langue'] = this.qLang();
        this.questions.set(await this.afifa.admin<AdminQuestions>('questions', 'GET', p));
      }
      if (t === 'apprentissage') this.learning.set(await this.afifa.admin<AdminApprentissage>('apprentissage'));
    });
    this.schedulePoll();
  }

  protected async relaunch(id: string): Promise<void> {
    await this.run(() => this.afifa.admin('sources/' + encodeURIComponent(id) + '/relancer', 'POST'));
    await this.open('sources');
  }

  /** Tant qu'une relance est en cours, on relit l'état toutes les 5 s (guide du back). */
  private schedulePoll(): void {
    clearTimeout(this.poll);
    if (this.tab() === 'sources' && this.sources()?.sources.some((s) => s.relance?.statut === 'en_cours')) {
      this.poll = setTimeout(() => void this.open('sources'), 5000);
    }
  }

  protected async exportCsv(): Promise<void> {
    await this.run(async () => {
      const p: Record<string, string | boolean> = { dialectes: this.qDialects() };
      if (this.qLang()) p['langue'] = this.qLang();
      const csv = await this.afifa.admin<string>('questions.csv', 'GET', p);
      const url = URL.createObjectURL(new Blob(['﻿' + csv], { type: 'text/csv;charset=utf-8' }));
      const a = Object.assign(document.createElement('a'), { href: url, download: `afifa-questions-${new Date().toISOString().slice(0, 10)}.csv` });
      a.click();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    });
  }

  protected async cancel(id: string): Promise<void> {
    if (!confirm(this.i18n.tr('Annuler cet ajout ? Afifa l’oubliera immédiatement.'))) return;
    await this.run(() => this.afifa.admin('apprentissage/' + encodeURIComponent(id) + '/annuler', 'POST'));
    await this.open('apprentissage');
  }

  protected async runCycle(): Promise<void> {
    await this.run(async () => {
      const r = await this.afifa.admin<unknown[]>('apprentissage/cycle', 'POST');
      this.cycleResult.set(r.length);
    });
    await this.open('apprentissage');
  }

  private async run(fn: () => Promise<unknown>): Promise<void> {
    this.loading.set(true);
    this.error.set('');
    try { await fn(); } catch (e) { this.error.set(e instanceof AfifaAdminError || e instanceof PortailError ? e.message : 'Erreur inattendue.'); } finally { this.loading.set(false); }
  }

  protected summaryKeys(r: Record<string, number>): string[] { return Object.keys(r).filter((k) => r[k] > 0); }
  protected stateLabel(k: string): string {
    return ({ a_jour: 'À jour', perimee: 'Périmée', jamais_lue: 'Jamais lue', echec_derniere_lecture: 'En échec', desactivee: 'Désactivée', evenement: 'Sur événement', injoignable: 'Site injoignable' } as Record<string, string>)[k] ?? k;
  }
  protected statusLabel(s: string): string { return ({ publie: 'Publié', rejete: 'Rejeté', annule: 'Annulé' } as Record<string, string>)[s] ?? s; }

  // ---------------------------------------------------------------- demandes et comptes
  protected statutLabel(k: string): string {
    return ({ en_attente: 'En attente', en_etude: 'À l’étude', complements: 'Compléments demandés', acceptee: 'Acceptée', refusee: 'Refusée', cloturee: 'Clôturée' } as Record<string, string>)[k] ?? k;
  }
  protected statutKeys(list: DemandeAdmin[]): string[] { return this.statuts.filter((k) => list.some((d) => d.statut === k)); }
  protected countStatut(list: DemandeAdmin[], k: string): number { return list.filter((d) => d.statut === k).length; }
  protected filtrees(list: DemandeAdmin[]): DemandeAdmin[] { return this.dFiltre() ? list.filter((d) => d.statut === this.dFiltre()) : list; }
  protected setMotif(ref: string, v: string): void { this.motifs.update((m) => ({ ...m, [ref]: v })); }

  protected async decide(d: DemandeAdmin, statut: string): Promise<void> {
    const motif = (this.motifs()[d.reference] ?? '').trim();
    if ((statut === 'refusee' || statut === 'complements') && !motif) { this.error.set('Indiquez le motif : il est communiqué au demandeur.'); return; }
    if (statut === 'acceptee' && !confirm(this.i18n.tr('Accepter la demande {r} ?', { r: d.reference }))) return;
    await this.run(() => this.portail.call('/admin/demandes/' + encodeURIComponent(d.reference) + '/decision', 'POST', { statut, motif }, this.afifa.adminPassword()));
    this.setMotif(d.reference, '');
    if (!this.error()) await this.open('demandes');
  }

  protected async toggleCompte(c: CompteAdmin): Promise<void> {
    await this.run(() => this.portail.call('/admin/comptes/' + c.id + '/actif', 'POST', { actif: !c.actif }, this.afifa.adminPassword()));
    if (!this.error()) await this.open('comptes');
  }

  ngOnDestroy(): void { clearTimeout(this.poll); }
}

/**
 * Sources déclenchées par un événement (lot vendu, étape d'appel d'offres) : elles ne se « lisent » pas,
 * elles attendent qu'on leur signale un changement. Ce n'est pas une panne : on l'affiche comme tel, sans « Relancer ».
 * Sites publics qui ne répondent pas : on le dit clairement plutôt que d'afficher l'erreur technique brute.
 */
function withEvents(s: AdminSources): AdminSources {
  const sources = s.sources.map((x): AdminSource => {
    if (x.declencheur === 'event') {
      return { ...x, etat: 'evenement', etat_libelle: 'attend un événement (lot vendu, étape d’appel d’offres)', erreur: null, relancable: false, relance: null };
    }
    if (x.etat === 'a_jour' && x.relance?.statut !== 'en_cours') {
      // lue avec succès depuis le dernier échec : l'ancienne erreur n'a plus lieu d'être affichée
      return { ...x, erreur: null, relance: x.relance?.statut === 'echec' ? null : x.relance };
    }
    if (x.etat === 'jamais_lue' && /ConnectionError: no page could be fetched/.test(x.erreur ?? '')) {
      return { ...x, etat: 'injoignable', etat_libelle: 'site public injoignable pour l’instant', erreur: (x.erreur ?? '').replace(/^ConnectionError: no page could be fetched: /, 'Aucune réponse de ') };
    }
    return x;
  });
  const resume: Record<string, number> = {};
  for (const x of sources) resume[x.etat] = (resume[x.etat] ?? 0) + 1;
  return { ...s, sources, resume };
}
