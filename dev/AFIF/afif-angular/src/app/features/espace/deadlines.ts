import { Component, computed, inject, signal } from '@angular/core';
import { Router } from '@angular/router';
import { I18n } from '../../core/i18n.service';
import { DEADLINES, DayMode, DeadlineRule, KIND_LABEL, shiftDays } from '../../core/legal';
import { daysFromToday, parseDateDMY } from '../../core/rules';
import { Icon } from '../../shared/shared';

const iso = (d: Date) => [d.getFullYear(), String(d.getMonth() + 1).padStart(2, '0'), String(d.getDate()).padStart(2, '0')].join('-');

@Component({
  selector: 'app-deadlines', imports: [Icon],
  template: `
<div class="pg-h"><div><h1>{{ i.tx('Calcul des délais') }}</h1><p class="sub">{{ i.tx('Échéances des articles 51 à 104 du décret n° 2014-1039, calculées par règle fixe à partir de leur événement déclencheur. Chaque résultat affiche sa source et sa méthode.') }}</p></div></div>

<div class="dl-grid">
  <section class="pn dl-rules">
    <div class="dl-filter">@for (ph of phases; track ph) {<button class="chip" [attr.aria-pressed]="phase() === ph" (click)="phase.set(ph)">{{ i.tx(ph) }}</button>}</div>
    <ul>
      @for (r of rules(); track r.id) {
        <li><button [class.on]="sel().id === r.id" (click)="pick(r)">
          <span class="art">{{ i.tx(r.article) }}</span><span class="t">{{ i.tx(r.title) }}</span>
          <span class="k k-{{ r.kind }}">{{ i.tx(KL[r.kind]) }} · <bdi>{{ r.direction === 'avant' ? '−' : '+' }}{{ i.tx('{n} j', { n: r.days }) }}</bdi></span></button></li>
      }
    </ul>
  </section>

  <section class="pn dl-calc">
    <div class="dl-head"><span class="k k-{{ sel().kind }}">{{ i.tx(KL[sel().kind]) }}</span><span class="art">{{ i.tx(sel().article) }}</span><span class="ph">{{ i.tx(sel().phase) }}</span></div>
    <h2>{{ i.tx(sel().title) }}</h2>
    @if (sel().note; as n) {<p class="dl-note"><app-icon name="info" /> {{ i.tx(n) }}</p>}

    <div class="dl-form">
      <label class="fld"><span>{{ i.tx(sel().trigger) }}</span><span class="inp"><app-icon name="cal" /><input type="date" [value]="date()" (input)="date.set(val($event))"></span></label>
      <label class="fld"><span>{{ i.tx('Mode de calcul') }}</span><span class="inp"><select [value]="mode()" (change)="mode.set($any(val($event)))"><option value="calendaires">{{ i.tx('Jours calendaires') }}</option><option value="ouvrables">{{ i.tx('Jours ouvrables (sam./dim. exclus)') }}</option></select></span>
        @if (!sel().modeSure) {<small class="warn">{{ i.tx('Le texte ne précise pas le mode : à confirmer, ne pas présumer.') }}</small>}</label>
      @if (sel().altLabel; as al) {<label class="chk"><input type="checkbox" [checked]="alt()" (change)="alt.set(!alt())"> {{ i.tx(al) }}</label>}
    </div>

    @if (result(); as r) {
      <div class="dl-result" [class.past]="r.left < 0">
        <div class="dl-big"><small>{{ i.tx(sel().direction === 'avant' ? 'À faire au plus tard le' : 'Échéance') }}</small><b>{{ r.label }}</b>
          <span class="st {{ r.left < 0 ? 'late' : r.left <= 5 ? 'risk' : 'ok' }}">{{ r.left < 0 ? i.tx('Dépassée de {n} j', { n: -r.left }) : r.left === 0 ? i.tx('Aujourd’hui') : i.tx('Dans {n} j', { n: r.left }) }}</span></div>
        <div class="dl-calcline"><app-icon name="calc" /> <bdi>{{ r.formula }}</bdi></div>
        <div class="dl-meta"><span><b>{{ i.tx('Responsable :') }}</b> {{ i.tx(sel().owner) }}</span><span><b>{{ i.tx('Source :') }}</b> {{ i.tx(sel().article) }} {{ i.tx('— décret n° 2014-1039 modifié') }}</span></div>
      </div>
      <div class="dl-act">
        <button class="btn p" (click)="remind(r.label)"><app-icon name="file" /> {{ i.tx('Préparer une note de rappel') }}</button>
        <button class="btn" (click)="ask()"><app-icon name="chat" /> {{ i.tx('Demander à l’assistant') }}</button>
      </div>
    } @else {<p class="note">{{ i.tx('Saisissez la date de l’événement déclencheur.') }}</p>}
    <p class="note">{{ i.tx('Jours fériés non intégrés. Toute suspension ou prorogation doit être justifiée par une pièce datée et validée ; l’échéance est alors recalculée et l’historique conservé.') }}</p>
  </section>
</div>`,
})
export class Deadlines {
  i = inject(I18n); private router = inject(Router);
  KL = KIND_LABEL;
  phases = ['Toutes', ...Array.from(new Set(DEADLINES.map(d => d.phase)))];
  phase = signal('Toutes');
  rules = computed(() => DEADLINES.filter(d => this.phase() === 'Toutes' || d.phase === this.phase()));
  sel = signal<DeadlineRule>(DEADLINES[0]);
  date = signal(iso(new Date()));
  mode = signal<DayMode>(DEADLINES[0].mode);
  alt = signal(false);
  result = computed(() => {
    const d = parseDateDMY(this.date()), r = this.sel(); if (!d) return null;
    const n = this.alt() && r.altDays ? r.altDays : r.days;
    const end = shiftDays(d, n, this.mode(), r.direction);
    return { label: this.i.fmt(end), left: daysFromToday(end),
      formula: this.i.tx('{a} {op} {n} jours {mode} = {b}', { a: this.i.fmt(d), op: r.direction === 'avant' ? '−' : '+', n, mode: this.i.tx(this.mode()), b: this.i.fmt(end) }) };
  });
  val = (e: Event) => (e.target as HTMLInputElement).value;
  pick(r: DeadlineRule): void { this.sel.set(r); this.mode.set(r.mode); this.alt.set(false); }
  remind(label: string): void {
    const r = this.sel(), t = this.i.tx;
    this.router.navigate(['/espace/documents'], { queryParams: { tpl: 'rappel', extra: `${t(r.title)} — ${t('Échéance')} : ${label} — ${t('Fondement :')} ${t(r.article)} (${t(KIND_LABEL[r.kind])}) — ${t('Responsable :')} ${t(r.owner)}` } });
  }
  ask(): void { this.router.navigateByUrl('/espace/assistant'); }
}
