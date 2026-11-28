import { Component, computed, inject, signal } from '@angular/core';
import { CONF, DATA, REC, RISKS, status } from '../core/data';
import { I18n } from '../core/i18n.service';
import type { Market, Risk } from '../core/models';
import { Portfolio } from '../core/portfolio.service';
import { etapes, penalite } from '../core/rules';
import { BarWidth, ExpBar, Icon } from '../shared/shared';

const M = DATA.marches;

/* ---------- Portefeuille ---------- */
@Component({
  selector: 'app-port-tab', imports: [ExpBar, BarWidth],
  template: `<app-exp-bar sec="port" /><h1>{{ i.t('h1') }}</h1><p class="sub">{{ i.t('sub') }}</p>
<div class="kpis">
  <div class="k"><b>{{ M.length }}</b><span>{{ i.t('k1') }}</span></div>
  <div class="k"><b>{{ total }}</b><span>{{ i.t('k2') }}</span></div>
  <div class="k bad"><b>{{ late }}</b><span>{{ i.t('k3') }}</span></div>
  <div class="k"><b>{{ p.pendingDecisions() }}</b><span>{{ i.t('k4') }}</span></div>
  <div class="k"><b>{{ avg }}%</b><span>{{ i.t('kProgress') }}</span></div>
  <div class="k" [class.bad]="alertCount() > 0"><b>{{ alertCount() }}</b><span>{{ i.t('kAlerts') }}</span></div>
</div>
<div class="grid">
  <section class="pn"><h2>{{ i.t('prog') }}</h2>
    <div class="lg"><span><i style="background:var(--pri)"></i>{{ i.t('phys') }}</span><span><i style="background:var(--warn)"></i>{{ i.t('fin') }}</span></div>
    @for (m of ex; track m.id) {<div class="bar"><span>{{ m.id }}<br>{{ i.nm(m) }}</span><div>
      <div class="tr" [title]="i.t('phys') + ' ' + m.phys + '%'"><i [afW]="m.phys" style="background:var(--pri)"></i></div>
      <div class="tr" [title]="i.t('fin') + ' ' + m.fin + '%'"><i [afW]="m.fin" style="background:var(--warn)"></i></div>
      <small>{{ m.phys }}% · {{ m.fin }}%</small></div></div>}
  </section>
  <section class="pn"><h2>{{ i.t('al') }}</h2>
    <ul class="al">@for (m of soon; track m.id) {<li><span>{{ m.id }} – {{ i.nm(m) }}</span><span class="st {{ status(m) }}">{{ m.delay ? m.delay + i.t('d') : m.echeance }}</span></li>}</ul>
    <h2 style="margin-top:18px">{{ i.t('q') }}</h2>
    @for (d of D.decisions; track d.id) {<div class="q"><span>{{ i.nm(d) }}</span>
      @if (p.dec()[d.id]; as r) {<b>{{ i.t(r) }}</b>} @else {<span><button class="btn p" (click)="p.decide(d.id, 'done')">{{ i.t('val') }}</button> <button class="btn" (click)="p.decide(d.id, 'back')">{{ i.t('ret') }}</button></span>}</div>}
  </section>
</div>
<section class="pn"><h2>{{ i.t('tbl') }}</h2><div class="tw"><table><thead><tr><th>ID</th><th>{{ i.t('obj') }}</th><th>{{ i.t('ph') }}</th><th>{{ i.t('k2') }}</th><th>{{ i.t('phys') }} / {{ i.t('fin') }}</th><th>{{ i.t('ech') }}</th><th>{{ i.t('stt') }}</th></tr></thead>
<tbody>@for (m of M; track m.id) {<tr><td>{{ m.id }}</td><td>{{ i.nm(m) }}</td><td>{{ i.t(m.phase === 'exec' ? 'ee' : 'pp') }}</td><td>{{ m.mt }}</td><td>{{ m.phys }}% / {{ m.fin }}%</td><td>{{ m.echeance }}</td><td><span class="st {{ status(m) }}">{{ i.t(status(m)) }}</span></td></tr>}</tbody></table></div></section>`,
})
export class PortTab {
  i = inject(I18n); p = inject(Portfolio); M = M; D = DATA; status = status;
  ex = M.filter(m => m.phase === 'exec');
  total = M.reduce((s, m) => s + m.mt, 0).toFixed(1);
  late = M.filter(m => m.delay > 20).length;
  avg = M.length ? Math.round(M.reduce((s, m) => s + m.phys, 0) / M.length) : 0;
  soon = [...M].filter(m => m.delay > 0 || m.phase === 'pass').sort((a, b) => b.delay - a.delay).slice(0, 5);
  alertCount = computed(() => M.filter(m => { const d = this.p.dl(m.echeance); return m.delay > 0 || (d !== null && d <= 45 && m.phys < 100); }).length + this.p.alerts().length);
}

/* ---------- Finances ---------- */
@Component({
  selector: 'app-fin-tab', imports: [ExpBar, BarWidth],
  template: `<app-exp-bar sec="fin" /><h1>{{ i.t('tfi') }}</h1><p class="sub">{{ i.t('demo') }}</p>
<div class="kpis">
  <div class="k"><b>{{ S('mt').toFixed(1) }}</b><span>{{ i.t('ik1') }}</span></div>
  <div class="k"><b>{{ S('paid').toFixed(1) }}</b><span>{{ i.t('ik2') }}</span></div>
  <div class="k"><b>{{ (S('mt') - S('paid')).toFixed(1) }}</b><span>{{ i.t('ik3') }}</span></div>
  <div class="k bad"><b>{{ Math.round(S('pen')) }}</b><span>{{ i.t('ik4') }}</span></div>
</div>
<section class="pn" style="margin-bottom:14px"><h2>{{ i.t('fp') }}</h2>
  @for (m of ex; track m.id) {<div class="bar"><span>{{ m.id }}<br>{{ i.nm(m) }}</span><div><div class="stk" [style.width.%]="m.mt / mx * 100"><i [afW]="m.fin" style="background:var(--pri)"></i></div><small>{{ m.paid.toFixed(1) }} / {{ m.mt }} M DT</small></div></div>}</section>
<section class="pn"><div class="tw"><table><thead><tr><th>ID</th><th>{{ i.t('ik1') }}</th><th>{{ i.t('ik2') }}</th><th>{{ i.t('ik3') }}</th><th>{{ i.t('fg') }}</th><th>{{ i.t('ik4') }}</th></tr></thead>
<tbody>@for (m of ex; track m.id) {<tr><td>{{ m.id }}</td><td>{{ m.mt }}</td><td>{{ m.paid.toFixed(2) }}</td><td>{{ (m.mt - m.paid).toFixed(2) }}</td>
  <td><span class="st {{ gap(m) > 10 ? 'late' : gap(m) > 0 ? 'risk' : 'ok' }}">{{ gap(m) > 0 ? '+' : '' }}{{ gap(m) }} pts</span></td><td>{{ Math.round(m.pen) }}</td></tr>}</tbody></table></div></section>`,
})
export class FinTab {
  i = inject(I18n); Math = Math;
  ex = M.filter(m => m.phase === 'exec').map(m => ({ ...m, paid: m.mt * m.fin / 100, pen: penalite(m.mt, m.delay).appliquee * 1000 }));
  mx = Math.max(...this.ex.map(m => m.mt));
  S = (k: 'mt' | 'paid' | 'pen') => this.ex.reduce((s, m) => s + m[k], 0);
  gap = (m: Market) => m.fin - m.phys;
}

/* ---------- Planification ---------- */
@Component({
  selector: 'app-plan-tab', imports: [ExpBar, BarWidth],
  template: `<app-exp-bar sec="plan" /><h1>{{ i.t('tpl') }}</h1><p class="sub">{{ i.t('demo') }}</p>
<div class="kpis">
  <div class="k bad"><b>{{ late.length }}</b><span>{{ i.t('pk1') }}</span></div>
  <div class="k"><b>{{ avg }}</b><span>{{ i.t('pk2') }}</span></div>
  <div class="k"><b>{{ soon }}</b><span>{{ i.t('pk3') }}</span></div>
  <div class="k"><b>{{ next === undefined ? '-' : p.dl(next.echeance) }}</b><span>{{ i.t('pk4') }}</span></div>
</div>
<div class="grid">
  <section class="pn"><h2>{{ i.t('pd') }}</h2>@for (m of late; track m.id) {<div class="bar"><span>{{ m.id }}<br>{{ i.nm(m) }}</span><div>
    <div class="stk"><i [afW]="Math.min(100, m.delay / 40 * 100)" [style.background]="m.delay > 20 ? 'var(--bad)' : 'var(--warn)'"></i></div><small>{{ m.delay }} {{ i.t('d') }}</small></div></div>}</section>
  <section class="pn"><h2>{{ i.t('pj') }}</h2><ul class="al">@for (m of sorted; track m.id) {<li><span>{{ m.id }} {{ i.nm(m) }}<br><small class="note">{{ i.t('ech') }} {{ m.echeance }}</small></span>
    <span class="st {{ state(m) }}">{{ label(m) }}</span></li>}</ul></section>
</div>`,
})
export class PlanTab {
  i = inject(I18n); p = inject(Portfolio); Math = Math;
  private d = (m: Market) => this.p.dl(m.echeance);
  sorted = [...M].sort((a, b) => (this.d(a) ?? Infinity) - (this.d(b) ?? Infinity));
  late = this.sorted.filter(m => m.delay > 0);
  soon = this.sorted.filter(m => { const d = this.d(m); return d !== null && d >= 0 && d <= 14; }).length;
  next = this.sorted.find(m => { const d = this.d(m); return d !== null && d >= 0; });
  avg = this.late.length ? Math.round(this.late.reduce((s, m) => s + m.delay, 0) / this.late.length) : 0;
  state(m: Market): string { const d = this.d(m); return d === null ? 'risk' : d < 0 ? 'late' : d <= 7 ? 'risk' : 'ok'; }
  label(m: Market): string { const d = this.d(m); return d === null ? '—' : this.i.t('jr') + (d >= 0 ? '+' : '') + d; }
}

/* ---------- Risques et décisions ---------- */
@Component({
  selector: 'app-ris-tab', imports: [ExpBar, Icon],
  template: `<app-exp-bar sec="ris" /><h1>{{ i.t('tr') }}</h1><p class="sub">{{ i.t('demo') }}</p>
<div class="grid">
  <section class="pn"><h2>{{ i.t('rr') }}</h2><ul class="al">@for (r of reg; track r[0]) {<li><span><b>{{ r[0] }}</b> {{ r[3][i.lang()] }}<div class="tags"><span class="tag">{{ r[4][i.lang()] }}</span></div></span>
    <span class="st {{ r[1] * r[2] >= 6 ? 'late' : r[1] * r[2] >= 3 ? 'risk' : 'ok' }}">{{ r[1] * r[2] }}/9</span></li>}</ul></section>
  <section class="pn"><h2>{{ i.t('rm') }}</h2><div class="mx">@for (im of [3, 2, 1]; track im) { @for (pr of [1, 2, 3]; track pr) {
    <div [class]="cls(pr * im)">@for (r of cell(pr, im); track r[0]) {<b>{{ r[0] }}</b>}</div>}}</div></section>
</div>
<div class="grid">
  <section class="pn"><h2>{{ i.t('rec') }}</h2><ul class="al">@for (r of REC; track $index) {<li><span>{{ r[i.lang()] }}</span></li>}</ul>
    <div class="gov" style="margin:12px 0 0"><app-icon name="scale" /><span>{{ i.t('gov') }}</span></div></section>
  <section class="pn"><h2>{{ i.t('sim') }} – M-2026-021</h2>
    <label>{{ i.t('simd') }} : <b>{{ p.simDays() }}</b><input id="sim" #s type="range" min="0" max="45" [value]="p.simDays()" (input)="p.simDays.set(+s.value)"></label>
    <div class="kpis" style="margin:12px 0 0"><div class="k"><b>{{ rest() }} {{ i.t('d') }}</b><span>{{ i.t('simr') }}</span></div><div class="k"><b>{{ pen() }} k DT</b><span>{{ i.t('simp') }}</span></div></div>
    <p class="note">{{ i.t('simn') }}</p></section>
</div>`,
})
export class RisTab {
  i = inject(I18n); p = inject(Portfolio); REC = REC;
  reg = [...RISKS].sort((a, b) => b[1] * b[2] - a[1] * a[2]);
  cls = (s: number) => s >= 6 ? 'l3' : s >= 3 ? 'l2' : 'l1';
  cell = (pr: number, im: number): Risk[] => RISKS.filter(r => r[1] === pr && r[2] === im);
  rest = computed(() => Math.max(0, 34 - this.p.simDays()));
  pen = computed(() => Math.round(penalite(6.2, this.rest()).appliquee));
}

/* ---------- Conformité (plan de passation) ---------- */
@Component({
  selector: 'app-conf-tab', imports: [ExpBar, Icon],
  template: `<app-exp-bar sec="conf" /><h1>{{ i.t('cfTitre') }}</h1><p class="sub">{{ i.t('cfSous') }}</p>
<div class="gov"><app-icon name="scale" /><span>{{ i.t('cfJuriste') }}</span></div>
<section class="pn plan-import"><h2>{{ i.t('cfImport') }}</h2><p class="note">{{ i.t('cfImportFormat') }}</p>
  <label class="btn p" for="annualPlanFile"><app-icon name="doc" /> {{ i.t('cfImport') }}</label>
  <input id="annualPlanFile" #f type="file" accept=".csv,text/csv" hidden (change)="p.importPlan(f.files?.[0]); f.value = ''"></section>
<section class="pn"><h2>{{ i.t('cfPlan') }}</h2><div class="tw"><table><thead><tr><th>ID</th><th>{{ i.t('obj') }}</th><th>{{ i.t('cfHT') }}</th><th>{{ i.t('cfTTC') }}</th><th>{{ i.t('cfPrev') }}</th><th>{{ i.t('cfReqHT') }}</th><th>{{ i.t('cfReqTTC') }}</th><th>{{ i.t('cfConf') }}</th><th>{{ i.t('cfJ0') }}</th><th>{{ i.t('cfAlert') }}</th></tr></thead>
<tbody>@for (r of rows(); track r.p.id) {<tr><td>{{ r.p.id }}</td><td>{{ i.nm(r.p) }}</td><td>{{ n(r.p.htDT) }}</td><td>{{ n(r.p.ttcDT) }}</td><td>{{ lbl(r.p.prev) }}</td>
  <td>{{ r.ev.ht ? lbl(r.ev.ht.id) : r.ev.hasHT ? i.t('cfHTRuleMissing') : '—' }}</td><td>{{ r.ev.ttc ? lbl(r.ev.ttc.id) : '—' }}</td>
  <td><span class="st {{ r.ev.status }}">{{ r.ev.result }}</span></td>
  <td>{{ r.j ? r.j.J0 : '—' }}<br><small>{{ i.t('cfNot') }} {{ r.j ? i.fmt(r.j.notificationDate) : '—' }}</small></td>
  <td>@if (r.j; as j) {<span class="st {{ j.alertDate <= now ? 'risk' : 'ok' }}">{{ i.t(j.alertDate <= now ? 'cfAlertDue' : 'cfAlertPending') }}</span><br><small>{{ i.fmt(j.alertDate) }}</small>} @else {—}</td></tr>}</tbody></table></div></section>
<div class="grid">
  <section class="pn"><h2>{{ i.t('cfSeuils') }}</h2>@for (s of CONF.seuils; track s.id) {<div class="q"><span>{{ s.label[i.lang()] }}</span><b>{{ s.max === inf ? '—' : i.num(s.max) + ' DT' }}</b></div>}<p class="note">{{ i.t('cfEdit') }}</p></section>
  <section class="pn"><h2>{{ i.t('cfDelais') }}</h2>@for (d of delais; track d[0]) {<div class="q"><span>{{ d[1].label }}</span><b>J+{{ d[1].j }}</b></div>}</section>
</div>
<section class="pn"><h2>{{ i.t('cfAlert') }}</h2><ul class="al">@for (a of p.alerts(); track a.id) {<li><span><b>{{ a.id }}</b> {{ a.subject }}<br><small>{{ i.t('cfAlert') }}: {{ i.fmt(a.alertDate) }} · {{ i.t('cfNot') }} {{ i.fmt(a.notificationDate) }}</small></span>
  <span class="st {{ a.due ? 'risk' : 'ok' }}">{{ i.t(a.due ? 'cfAlertDue' : 'cfAlertPending') }}</span></li>} @empty {<li>{{ i.t('cfNoAlerts') }}</li>}</ul><p class="note">{{ i.t('cfDeadlineNote') }}</p></section>
<section class="pn"><h2>{{ i.t('cfPen') }}</h2>
  <div class="kpis" style="grid-template-columns:1fr 1fr">
    <div><label>{{ i.t('cfPamt') }} (M DT) <input type="number" step="0.1" min="0" #a [value]="amt()" (input)="amt.set(+a.value || 0)"></label></div>
    <div><label>{{ i.t('cfPdays') }} <input type="number" step="1" min="0" #d [value]="days()" (input)="days.set(+d.value || 0)"></label></div></div>
  <div class="kpis" style="margin-top:12px"><div class="k"><b>{{ pen().brut }}</b><span>{{ i.t('cfPbrut') }}</span></div>
    <div class="k bad"><b>{{ pen().appl }}</b><span>{{ i.t('cfPappl') }} (max {{ CONF.penalite.plafondPct }} %)</span></div></div><p class="note">{{ i.t('cfPEdit') }}</p></section>`,
})
export class ConfTab {
  i = inject(I18n); p = inject(Portfolio); CONF = CONF; now = new Date(); inf = Infinity;
  delais = Object.entries(CONF.delais);
  amt = signal(6.2); days = signal(34);
  rows = computed(() => this.p.plan().map(p => ({ p, ev: this.p.evaluate(p), j: this.p.jal(p.j0) })));
  pen = computed(() => { const r = penalite(this.amt(), this.days()); return { brut: Math.round(r.brut) + ' k DT', appl: Math.round(r.appliquee) + ' k DT' + (r.plafonne ? ' *' : '') }; });
  n = (v?: number | null) => Number.isFinite(v) ? this.i.num(v as number) : '—';
  lbl = (id: string) => this.i.t(({ appOffre: 'cfS1', consult: 'cfS2', appelOffres: 'cfS3' } as Record<string, string>)[id] ?? id);
}

/* ---------- Suivi des marchés (J0 → J120) ---------- */
@Component({
  selector: 'app-suivi-tab', imports: [ExpBar],
  template: `<app-exp-bar sec="suivi" /><h1>{{ i.t('tsuivi') }}</h1><p class="sub">{{ i.t('suiviSub') }}</p>
<div class="kpis">
  <div class="k"><b>{{ rows().length }}</b><span>{{ i.t('sk1') }}</span></div>
  <div class="k"><b>{{ soon() }}</b><span>{{ i.t('sk2') }}</span></div>
  <div class="k"><b>{{ nextDays() ?? '-' }}</b><span>{{ i.t('sk3') }}</span></div>
  <div class="k" [class.bad]="p.alerts().length > 0"><b>{{ p.alerts().length }}</b><span>{{ i.t('sk4') }}</span></div>
</div>
<div class="tls">@for (r of rows(); track r.p.id) {
  <section class="pn tlc"><div class="tlh"><div><b>{{ r.p.id }}</b> · {{ i.nm(r.p) }}</div>
    @if (r.next; as n) {<span class="st {{ n.d <= 14 ? 'risk' : 'ok' }}">{{ i.t('nextStep') }} : {{ i.t(n.k) }} · {{ n.d === 0 ? i.t('stToday') : 'J' + (n.d > 0 ? '+' : '') + n.d }}</span>} @else {<span class="st ok">{{ i.t('allDone') }}</span>}</div>
    <div class="tl" role="list">@for (e of r.steps; track e.k) {<div class="ts {{ e.state }}" role="listitem"><i></i><b>{{ i.t(e.k) }}</b><small>{{ i.fmt(e.date) }}</small><em>{{ i.t(e.state === 'done' ? 'stDone' : e.state === 'soon' ? 'stSoon' : e.state === 'today' ? 'stToday' : 'stNext') }}</em></div>}
      <span class="tlbar"><span [style.width.%]="r.pct"></span></span></div>
    <small class="note">{{ i.t('elapsed') }} : {{ r.pct }} % · J0 {{ r.steps[0].date.toLocaleDateString(loc()) }}</small></section>}
  @if (!rows().length) {<section class="pn"><p class="note">{{ i.t('cfNoAlerts') }}</p></section>}
</div>
<p class="note">{{ i.t('cfDeadlineNote') }}</p>`,
})
export class SuiviTab {
  i = inject(I18n); p = inject(Portfolio);
  loc = () => ({ fr: 'fr-FR', ar: 'ar-TN', en: 'en-GB', tnh: 'fr-FR' })[this.i.lang()];
  rows = computed(() => this.p.plan().flatMap(p => {
    const es = etapes(p.j0); if (!es) return [];
    const steps = es.map(e => { const d = this.p.daysTo(e.date); return { ...e, d, state: d < 0 ? 'done' : d === 0 ? 'today' : d <= 14 ? 'soon' : 'next' }; });
    const next = steps.find(s => s.d >= 0) ?? null, total = es[es.length - 1].offset;
    const elapsed = -steps[0].d, pct = Math.max(0, Math.min(100, Math.round(elapsed / total * 100)));
    return [{ p, steps, next, pct }];
  }));
  soon = computed(() => this.rows().reduce((n, r) => n + r.steps.filter(s => s.d >= 0 && s.d <= 14).length, 0));
  nextDays = computed(() => { const d = this.rows().map(r => r.next?.d).filter((x): x is number => x !== undefined); return d.length ? Math.min(...d) : null; });
}
