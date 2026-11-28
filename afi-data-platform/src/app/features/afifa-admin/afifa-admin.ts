import { Component, OnDestroy, computed, inject, signal } from '@angular/core';
import { DatePipe } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { I18nService } from '../../core/services/i18n.service';
import { AdminApprentissage, AdminQuestions, AdminSources, AfifaAdminError, AfifaService } from '../../core/services/afifa.service';

type Tab = 'sources' | 'questions' | 'apprentissage';

/**
 * Back-office de l'agent de l'AFI (D-BF12, D-BF15, D-BF19, D-BF21) : état des sources et relance,
 * questions mal comprises (export tableur), apprentissage d'Afifa (annuler, lancer un cycle).
 * Le mot de passe est saisi ici et gardé en mémoire seulement.
 */
@Component({
  selector: 'app-afifa-admin',
  imports: [DatePipe, FormsModule],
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
  protected readonly tabs: Array<[Tab, string]> = [['sources', 'État des sources'], ['questions', 'Questions mal comprises'], ['apprentissage', 'Apprentissage']];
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
  protected readonly hasData = computed(() => !!({ sources: this.sources, questions: this.questions, apprentissage: this.learning }[this.tab()]()));
  private poll?: ReturnType<typeof setTimeout>;

  constructor() { if (this.afifa.adminPassword()) void this.open('sources'); }

  protected async login(): Promise<void> {
    this.afifa.adminPassword.set(this.pw);
    this.pw = '';
    await this.open('sources');
  }

  protected logout(): void {
    this.afifa.adminPassword.set(null);
    this.sources.set(null); this.questions.set(null); this.learning.set(null);
  }

  protected async open(t: Tab): Promise<void> {
    this.tab.set(t);
    await this.run(async () => {
      if (t === 'sources') this.sources.set(await this.afifa.admin<AdminSources>('sources', 'GET', { tous: true }));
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
    try { await fn(); } catch (e) { this.error.set(e instanceof AfifaAdminError ? e.message : 'Erreur inattendue.'); } finally { this.loading.set(false); }
  }

  protected summaryKeys(r: Record<string, number>): string[] { return Object.keys(r).filter((k) => r[k] > 0); }
  protected stateLabel(k: string): string {
    return ({ a_jour: 'À jour', perimee: 'Périmée', jamais_lue: 'Jamais lue', echec_derniere_lecture: 'En échec', desactivee: 'Désactivée' } as Record<string, string>)[k] ?? k;
  }
  protected statusLabel(s: string): string { return ({ publie: 'Publié', rejete: 'Rejeté', annule: 'Annulé' } as Record<string, string>)[s] ?? s; }

  ngOnDestroy(): void { clearTimeout(this.poll); }
}
