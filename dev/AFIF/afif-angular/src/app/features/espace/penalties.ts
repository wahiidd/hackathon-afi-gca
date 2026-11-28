import { Component, computed, inject, signal } from '@angular/core';
import { Router } from '@angular/router';
import { CONF, DATA } from '../../core/data';
import { I18n } from '../../core/i18n.service';
import { computePenalty } from '../../core/legal';
import { Icon } from '../../shared/shared';

@Component({
  selector: 'app-penalties', imports: [Icon],
  template: `
<div class="pg-h"><div><h1>{{ i.tx('Pénalités de retard') }}</h1><p class="sub">{{ i.tx('Règle fixe :') }} <b>{{ i.tx('pénalité = taux journalier × montant × jours de retard') }}</b>{{ i.tx(', plafonnée à {c} % du montant. Le résultat est une estimation à vérifier au regard du CCAP et du CCAG applicables.', { c: cap() }) }}</p></div></div>

<div class="pe-grid">
  <section class="pn">
    <h2><app-icon name="calc" /> {{ i.tx('Données du calcul') }}</h2>
    <label class="fld"><span>{{ i.tx('Pré-remplir depuis un marché') }}</span><span class="inp"><app-icon name="layers" />
      <select (change)="fromMarket($event)"><option value="">{{ i.tx('— Saisie libre —') }}</option>@for (m of markets; track m.id) {<option [value]="m.id">{{ m.id }} · {{ i.nm(m) }} ({{ i.tx('{n} j', { n: m.delay }) }})</option>}</select></span></label>
    <label class="fld"><span>{{ i.tx('Montant du marché (DT TTC)') }}</span><span class="inp"><input type="number" min="0" step="1000" [value]="amount()" (input)="amount.set(num($event))"></span></label>
    <label class="fld"><span>{{ i.tx('Taux journalier (%)') }} <small>{{ i.tx('— selon CCAP') }}</small></span><span class="inp"><input type="number" min="0" step="0.01" [value]="rate()" (input)="rate.set(num($event))"></span></label>
    <label class="fld"><span>{{ i.tx('Jours de retard :') }} <b>{{ days() }}</b></span><input type="range" min="0" max="120" [value]="days()" (input)="days.set(num($event))"></label>
    <label class="fld"><span>{{ i.tx('Plafond (%)') }} <small>{{ i.tx('— 5 % maximum') }}</small></span><span class="inp"><input type="number" min="0" max="5" step="0.5" [value]="cap()" (input)="cap.set(Math.min(5, num($event)))"></span></label>
  </section>

  <section class="pn pe-res">
    <h2><app-icon name="trend" /> {{ i.tx('Résultat') }}</h2>
    <div class="pe-big" [class.capped]="r().plafonne"><small>{{ i.tx('Pénalité estimée') }}</small><b><bdi>{{ fmt(r().appliquee) }} {{ i.tx('DT') }}</bdi></b>
      @if (r().plafonne) {<span class="st late">{{ i.tx('Plafond de {c} % atteint', { c: cap() }) }}</span>} @else {<span class="st ok">{{ i.tx('Sous le plafond') }}</span>}</div>
    <div class="pe-gauge"><div class="lp-track lg"><i [style.width.%]="r().ratio" [class]="r().ratio >= 100 ? 't-bad' : r().ratio >= 70 ? 't-warn' : 't-pri'"></i></div>
      <small>{{ i.tx('{p} % du plafond consommé · plafond atteint après {d} j de retard', { p: Math.round(r().ratio), d: capDays() }) }}</small></div>
    <table class="pe-tbl"><tbody>
      <tr><td>{{ i.tx('Pénalité brute') }}</td><td dir="ltr">{{ fmt(amount()) }} × {{ rate() }} % × {{ days() }}</td><td><b><bdi>{{ fmt(r().brut) }} {{ i.tx('DT') }}</bdi></b></td></tr>
      <tr><td>{{ i.tx('Plafond') }}</td><td dir="ltr">{{ fmt(amount()) }} × {{ cap() }} %</td><td><b><bdi>{{ fmt(r().plafond) }} {{ i.tx('DT') }}</bdi></b></td></tr>
      <tr class="tot"><td>{{ i.tx('Pénalité retenue') }}</td><td>{{ i.tx('min(brute ; plafond)') }}</td><td><b><bdi>{{ fmt(r().appliquee) }} {{ i.tx('DT') }}</bdi></b></td></tr>
    </tbody></table>
    <div class="dl-act">
      <button class="btn p" (click)="draft()"><app-icon name="file" /> {{ i.tx('Générer la note de calcul (projet)') }}</button>
    </div>
    <div class="gov"><app-icon name="shield" /><span>{{ i.tx('Aucune pénalité n’est appliquée par AFIF. Vérifiez exonérations, suspensions et prorogations ; la décision revient à la personne habilitée.') }}</span></div>
  </section>
</div>`,
})
export class Penalties {
  i = inject(I18n); private router = inject(Router); Math = Math;
  markets = DATA.marches.filter(m => m.phase === 'exec');
  ref = signal(''); objet = signal('');
  amount = signal(6_200_000); rate = signal(CONF.penalite.tauxJournalierPct); days = signal(34); cap = signal(CONF.penalite.plafondPct);
  r = computed(() => computePenalty(this.amount(), this.rate(), this.days(), this.cap()));
  capDays = computed(() => this.rate() > 0 ? Math.ceil(this.cap() / this.rate()) : '∞');
  num = (e: Event) => Math.max(0, +(e.target as HTMLInputElement).value || 0);
  fmt = (n: number) => Math.round(n).toLocaleString(this.i.loc());
  fromMarket(e: Event): void {
    const m = this.markets.find(x => x.id === (e.target as HTMLSelectElement).value); if (!m) return;
    this.amount.set(m.mt * 1e6); this.days.set(m.delay); this.ref.set(m.id); this.objet.set(this.i.nm(m));
  }
  draft(): void {
    const t = this.i.tx, r = this.r();
    this.router.navigate(['/espace/documents'], { queryParams: { tpl: 'penalite', ref: this.ref(), objet: this.objet(), montant: this.fmt(this.amount()), jours: this.days(),
      extra: t('Taux {r} %/j, plafond {c} % — pénalité brute {b} DT, retenue {a} DT', { r: this.rate(), c: this.cap(), b: this.fmt(r.brut), a: this.fmt(r.appliquee) }) + (r.plafonne ? t(' (plafonnée)') : '') } });
  }
}
