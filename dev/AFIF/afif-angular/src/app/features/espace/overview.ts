import { Component, computed, inject } from '@angular/core';
import { RouterLink } from '@angular/router';
import { Alerts, LEVEL_LABEL, STEP_LABEL, estimatedPenaltiesK, indicators, lateMarkets, planStats } from '../../core/alerts.service';
import { Auth, DIRECTIONS } from '../../core/auth.service';
import { DATA } from '../../core/data';
import { I18n } from '../../core/i18n.service';
import { Portfolio } from '../../core/portfolio.service';
import { daysFromToday, etapes } from '../../core/rules';
import { BarWidth, Icon } from '../../shared/shared';

@Component({
  selector: 'app-overview', imports: [RouterLink, Icon, BarWidth],
  template: `
<section class="ov-hello">
  <div>
    <p class="ov-date">{{ today() }}</p>
    <h1>{{ i.tx(greet) }}, {{ auth.user()?.prenom }} 👋</h1>
    <p class="sub">{{ i.tx(dir()) }} {{ i.tx('— voici ce qui demande votre attention aujourd’hui.') }}</p>
  </div>
  <div class="ov-quick">
    @for (q of quick; track q.path) {<a class="ov-q" [routerLink]="'/espace/' + q.path"><app-icon [name]="q.icon" /><span>{{ i.tx(q.label) }}</span></a>}
  </div>
</section>

<div class="ov-kpis">
  <a class="ov-k bad" routerLink="/espace/alertes"><span class="ico"><app-icon name="bell" /></span><div><b>{{ alerts.unseen().length }}</b><span>{{ i.tx('Alertes non lues') }}</span></div></a>
  <a class="ov-k warn" routerLink="/espace/pilotage"><span class="ico"><app-icon name="hourglass" /></span><div><b>{{ late }}</b><span>{{ i.tx('Marchés en retard') }}</span></div></a>
  <a class="ov-k pri" routerLink="/espace/suivi"><span class="ico"><app-icon name="layers" /></span><div><b>{{ p.plan().length }}</b><span>{{ i.tx('Procédures suivies') }}</span></div></a>
  <a class="ov-k ok" routerLink="/espace/penalites"><span class="ico"><app-icon name="calc" /></span><div><b>{{ pen }}<small> {{ i.tx('k DT') }}</small></b><span>{{ i.tx('Pénalités estimées') }}</span></div></a>
</div>

<div class="ov-grid">
  <section class="pn">
    <div class="pn-h"><h2><app-icon name="alert" /> {{ i.tx('Priorités du jour') }}</h2><a routerLink="/espace/alertes" class="lnk">{{ i.tx('Tout voir') }} <app-icon name="chev" /></a></div>
    <ul class="ov-alerts">
      @for (a of top(); track a.key) {
        <li class="lv-{{ a.level }}">
          <span class="lv">{{ i.tx(L[a.level]) }}</span>
          <div><b>{{ a.ref }} · {{ a.step }}</b><small>{{ a.subject }}</small><small class="basis"><app-icon name="scale" /> {{ a.basis }}</small></div>
          <span class="when">{{ when(a.days) }}</span>
        </li>
      } @empty {<li class="empty">{{ i.tx('Aucune alerte : tout est à jour.') }}</li>}
    </ul>
  </section>

  <section class="pn">
    <div class="pn-h"><h2><app-icon name="cal" /> {{ i.tx('Prochaines échéances') }}</h2><a routerLink="/espace/suivi" class="lnk">{{ i.tx('Suivi') }} <app-icon name="chev" /></a></div>
    <ol class="ov-tl">
      @for (e of upcoming(); track e.key) {
        <li><span class="d"><b>{{ e.day }}</b><small>{{ e.month }}</small></span><div><b>{{ i.tx(e.step) }}</b><small>{{ e.ref }} — {{ e.subject }}</small></div><span class="st {{ e.days <= 7 ? 'risk' : 'ok' }}" dir="ltr">J-{{ e.days }}</span></li>
      } @empty {<li class="empty">{{ i.tx('Aucune échéance dans les 60 prochains jours.') }}</li>}
    </ol>
  </section>
</div>

<div class="ov-grid">
  <section class="pn">
    <div class="pn-h"><h2><app-icon name="trend" /> {{ i.tx('Indicateurs clés') }}</h2><a routerLink="/espace/pilotage" class="lnk">{{ i.tx('Tableau de bord') }} <app-icon name="chev" /></a></div>
    @for (k of kpis(); track k.key) {
      <div class="lp-bar" [title]="k.hint"><div class="lp-bar-t"><span>{{ k.label }}</span><b>{{ k.display }}</b></div><div class="lp-track"><i class="t-{{ k.tone }}" [afW]="k.value"></i></div><small>{{ k.hint }}</small></div>
    }
  </section>
  <section class="pn">
    <div class="pn-h"><h2><app-icon name="board" /> {{ i.tx('Marchés en exécution') }}</h2></div>
    @for (m of exec; track m.id) {
      <div class="ov-m"><div><b>{{ m.id }}</b><small>{{ i.nm(m) }}</small></div>
        <div class="ov-m-bars"><div class="lp-track sm" [title]="i.tx('Avancement physique')"><i class="t-pri" [afW]="m.phys"></i></div><div class="lp-track sm" [title]="i.tx('Avancement financier')"><i class="t-warn" [afW]="m.fin"></i></div></div>
        <span class="st {{ m.delay > 20 ? 'late' : m.delay > 0 ? 'risk' : 'ok' }}">{{ m.delay ? i.tx('+{n} j', { n: m.delay }) : i.tx('À l’heure') }}</span></div>
    }
    <div class="lg" style="margin-top:10px"><span><i style="background:var(--pri)"></i>{{ i.tx('Physique') }}</span><span><i style="background:var(--warn)"></i>{{ i.tx('Financier') }}</span></div>
  </section>
</div>

<div class="gov"><app-icon name="shield" /><span>{{ i.tx('Rappel : AFIF ne décide, n’approuve, ne signe, ne notifie et ne paie jamais. Tous les calculs sont faits par règles fixes et doivent être vérifiés ; tous les documents sont des projets à valider.') }}</span></div>`,
})
export class Overview {
  auth = inject(Auth); alerts = inject(Alerts); p = inject(Portfolio); i = inject(I18n);
  L = LEVEL_LABEL;
  today = computed(() => new Date().toLocaleDateString(this.i.loc(), { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' }));
  greet = new Date().getHours() < 18 ? 'Bonjour' : 'Bonsoir';
  dir = computed(() => { const u = this.auth.user(); return u ? DIRECTIONS[u.direction] : ''; });
  quick = [
    { path: 'plan', icon: 'upload', label: 'Importer le plan' },
    { path: 'delais', icon: 'cal', label: 'Calculer un délai' },
    { path: 'assistant', icon: 'chat', label: 'Poser une question' },
    { path: 'documents', icon: 'file', label: 'Rédiger un brouillon' },
  ];
  late = lateMarkets().length; pen = estimatedPenaltiesK();
  exec = DATA.marches.filter(m => m.phase === 'exec');
  top = computed(() => this.alerts.unseen().slice(0, 5));
  private stats = computed(() => planStats(this.p.plan()));
  kpis = computed(() => indicators('all', this.stats().steps, this.stats().conform, this.i.tx));
  when = (d: number) => d < 0 ? this.i.tx('{n} j de retard', { n: -d }) : d === 0 ? this.i.tx('Aujourd’hui') : 'J-' + d;
  upcoming = computed(() => {
    const loc = this.i.loc();
    return this.p.plan().flatMap(p => (etapes(p.j0) ?? []).map(e => ({ e, p, d: daysFromToday(e.date) }))
      .filter(x => x.d >= 0 && x.d <= 60).map(({ e, p, d }) => ({ key: p.id + e.k, step: STEP_LABEL[e.k], ref: p.id, subject: this.i.nm(p), days: d,
        day: e.date.getDate(), month: e.date.toLocaleDateString(loc, { month: 'short' }) })))
      .sort((a, b) => a.days - b.days).slice(0, 6);
  });
}
