import { Component, computed, inject, signal } from '@angular/core';
import { Router } from '@angular/router';
import { AlertItem, AlertLevel, Alerts, LEVEL_LABEL } from '../../core/alerts.service';
import { I18n } from '../../core/i18n.service';
import { Icon } from '../../shared/shared';

@Component({
  selector: 'app-alerts-page', imports: [Icon],
  template: `
<div class="pg-h">
  <div><h1>{{ i.tx('Alertes & rappels') }}</h1><p class="sub">{{ i.tx('Calculées par règles fixes. Chaque alerte affiche son fondement et le détail du calcul pour que vous puissiez le vérifier.') }}</p></div>
  <button class="btn" (click)="alerts.markAll()" [disabled]="!alerts.unseen().length"><app-icon name="check" /> {{ i.tx('Tout marquer comme lu') }}</button>
</div>

<div class="al-sum">
  @for (l of levels; track l) {
    <button class="al-chip lv-{{ l }}" [attr.aria-pressed]="filter() === l" (click)="filter.set(filter() === l ? null : l)">
      <b>{{ count(l) }}</b><span>{{ i.tx(L[l]) }}</span></button>
  }
  <label class="al-rem"><span>{{ i.tx('Rappel {n} j avant échéance', { n: alerts.reminderDays() }) }}</span>
    <input type="range" min="3" max="45" [value]="alerts.reminderDays()" (input)="setRem($event)" [attr.aria-label]="i.tx('Seuil de rappel')">
    <small>{{ i.tx('Paramètre interne : ne crée aucun délai légal.') }}</small></label>
</div>

<div class="al-list">
  @for (a of list(); track a.key) {
    <article class="al-card lv-{{ a.level }}" [class.seen]="isSeen(a)">
      <div class="al-ic"><app-icon [name]="a.level === 'rappel' ? 'bell' : a.level === 'echeance' ? 'cal' : 'alert'" /></div>
      <div class="al-body">
        <div class="al-top"><span class="lv">{{ i.tx(L[a.level]) }}</span><b>{{ a.ref }}</b><span class="al-step">{{ a.step }}</span>
          <span class="when">{{ when(a) }}</span></div>
        <p class="al-subj">{{ a.subject }}</p>
        <div class="al-meta">
          <span><app-icon name="scale" /> <b>{{ i.tx('Fondement :') }}</b> {{ a.basis }}</span>
          <span><app-icon name="calc" /> <b>{{ i.tx('Calcul :') }}</b> {{ a.calc }}</span>
          <span><app-icon name="user" /> <b>{{ i.tx('Responsable :') }}</b> {{ a.owner }}</span>
        </div>
      </div>
      <div class="al-act">
        <button class="btn p" (click)="draft(a)"><app-icon name="file" /> {{ i.tx('Préparer un brouillon') }}</button>
        @if (!isSeen(a)) {<button class="btn" (click)="alerts.markSeen(a.key)"><app-icon name="check" /> {{ i.tx('Marquer comme lu') }}</button>} @else {<span class="note">{{ i.tx('Lu') }}</span>}
      </div>
    </article>
  } @empty {<div class="pn empty-state"><app-icon name="check" /><p>{{ i.tx('Aucune alerte pour ce filtre.') }}</p></div>}
</div>
<p class="note">{{ i.tx('Niveaux : rappel avant échéance → échéance → dépassement → escalade (retard > 20 j). Les suspensions et prorogations doivent être justifiées par une pièce datée et validée.') }}</p>`,
})
export class AlertsPage {
  alerts = inject(Alerts); i = inject(I18n); private router = inject(Router);
  L = LEVEL_LABEL; levels: AlertLevel[] = ['escalade', 'depassement', 'echeance', 'rappel'];
  filter = signal<AlertLevel | null>(null);
  list = computed(() => this.alerts.all().filter(a => !this.filter() || a.level === this.filter()));
  count = (l: AlertLevel) => this.alerts.all().filter(a => a.level === l).length;
  isSeen = (a: AlertItem) => this.alerts.seen().includes(a.key);
  when = (a: AlertItem) => a.days < 0 ? this.i.tx('{n} j de retard', { n: -a.days }) : a.days === 0 ? this.i.tx('Aujourd’hui') : this.i.tx('Dans {n} j · {d}', { n: a.days, d: this.i.fmt(a.date) });
  setRem(e: Event): void { this.alerts.reminderDays.set(+(e.target as HTMLInputElement).value); }
  draft(a: AlertItem): void {
    const tpl = a.level === 'escalade' || a.level === 'depassement' ? 'retard' : 'rappel';
    this.router.navigate(['/espace/documents'], { queryParams: { tpl, ref: a.ref, objet: a.subject, jours: a.days < 0 ? -a.days : '', extra: `${a.step} — ${this.i.fmt(a.date)} — ${this.i.tx('Fondement :')} ${a.basis}` } });
  }
}
