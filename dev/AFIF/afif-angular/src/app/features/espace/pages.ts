import { Component, computed, inject, signal } from '@angular/core';
import { I18n } from '../../core/i18n.service';
import type { Tab } from '../../core/models';
import { ART50, CONTACTS, Contact, checkArt50 } from '../../core/legal';
import { Portfolio } from '../../core/portfolio.service';
import { Ui } from '../../core/ui.service';
import { Icon } from '../../shared/shared';
import { ConfTab, FinTab, PlanTab, PortTab, RisTab, SuiviTab } from '../board-tabs';

/* ---------- Plan annuel & conformité : import + vérificateur art. 50 ---------- */
@Component({
  selector: 'app-plan-page', imports: [ConfTab, Icon],
  template: `
<section class="pn a50">
  <div class="pn-h"><h2><app-icon name="scale" /> {{ i.tx('Vérificateur de seuil — article 50') }}</h2><span class="k k-reglementaire">{{ i.tx('Réglementaire') }}</span></div>
  <p class="note">{{ i.tx('Vérifie si un besoin entre dans la fourchette de la procédure simplifiée, sur la base de la valeur estimée TTC et de la nature de la commande. Ne conclut jamais sur le seul intitulé.') }}</p>
  <div class="a50-form">
    <label class="fld"><span>{{ i.tx('Nature de la commande') }}</span><span class="inp"><select [value]="cat()" (change)="cat.set(val($event))">@for (c of cats; track c.id) {<option [value]="c.id">{{ i.tx(c.label) }}</option>}</select></span></label>
    <label class="fld"><span>{{ i.tx('Valeur estimée TTC (DT)') }}</span><span class="inp"><input type="number" min="0" step="5000" [value]="amount()" (input)="amount.set(+val($event) || 0)"></span></label>
  </div>
  <div class="a50-scale" dir="ltr">
    <div class="a50-track"><span class="z below" [style.width.%]="zone().below"></span><span class="z simp" [style.width.%]="zone().simp"></span><span class="z above"></span>
      <i class="a50-pin" [style.left.%]="zone().pin"></i></div>
    <div class="a50-lbl"><span>0</span><span [style.left.%]="zone().below">{{ fmt(curCat().min) }}</span><span [style.left.%]="zone().below + zone().simp">{{ fmt(curCat().max) }}</span></div>
  </div>
  <div class="a50-res lvl-{{ verdict().level }}">
    <b>{{ i.tx(verdict().title) }}</b>
    <span><app-icon name="users" /> {{ i.tx('Organe compétent :') }} {{ i.tx(verdict().organ) }}</span>
    <span><app-icon name="scale" /> {{ i.tx('Fondement :') }} {{ i.tx(verdict().articles) }} {{ i.tx('— décret n° 2014-1039 modifié') }}</span>
    <small>{{ i.tx(verdict().detail) }}</small>
  </div>
</section>
<div class="embed"><app-conf-tab /></div>`,
})
export class PlanPage {
  i = inject(I18n);
  cats = ART50; cat = signal(ART50[0].id); amount = signal(350_000);
  curCat = computed(() => ART50.find(c => c.id === this.cat()) ?? ART50[0]);
  verdict = computed(() => checkArt50(this.curCat(), this.amount()));
  zone = computed(() => {
    const c = this.curCat(), top = c.max * 1.6;
    return { below: c.min / top * 100, simp: (c.max - c.min) / top * 100, pin: Math.min(100, this.amount() / top * 100) };
  });
  val = (e: Event) => (e.target as HTMLInputElement).value;
  fmt = (n: number) => n.toLocaleString(this.i.loc()) + ' ' + this.i.tx('DT');
}

/* ---------- Suivi des procédures ---------- */
@Component({ selector: 'app-suivi-page', imports: [SuiviTab], template: `<div class="embed"><app-suivi-tab /></div>` })
export class SuiviPage {}

/* ---------- Tableau de bord direction (onglets horizontaux) ---------- */
@Component({
  selector: 'app-pilotage', imports: [PortTab, FinTab, PlanTab, RisTab, Icon],
  template: `
<div class="pg-h"><div><h1>{{ i.tx('Tableau de bord direction') }}</h1><p class="sub">{{ i.tx('Indicateurs vérifiables pour la Direction générale : chaque chiffre distingue faits, alertes et recommandations.') }}</p></div></div>
<div class="pi-tabs" role="tablist">
  @for (t of tabs; track t[0]) {<button role="tab" [attr.aria-selected]="p.tab() === t[0]" (click)="p.tab.set(t[0])"><app-icon [name]="t[2]" /> {{ i.tx(t[1]) }}</button>}
</div>
<div class="embed">
  @switch (p.tab()) {
    @case ('fin') { <app-fin-tab /> } @case ('plan') { <app-plan-tab /> } @case ('ris') { <app-ris-tab /> } @default { <app-port-tab /> }
  }
</div>`,
})
export class Pilotage {
  p = inject(Portfolio); i = inject(I18n);
  tabs: [Tab, string, string][] = [['port', 'Portefeuille', 'board'], ['fin', 'Finances', 'calc'], ['plan', 'Délais & retards', 'cal'], ['ris', 'Risques & décisions', 'alert']];
  constructor() { if (!['port', 'fin', 'plan', 'ris'].includes(this.p.tab())) this.p.tab.set('port'); }
}

/* ---------- Contacts : le bon interlocuteur ---------- */
@Component({
  selector: 'app-contacts', imports: [Icon],
  template: `
<div class="pg-h"><div><h1>{{ i.tx('Contacts & interlocuteurs') }}</h1><p class="sub">{{ i.tx('Quand AFIF ne peut pas répondre — question hors référentiel, conflit entre sources, décision à prendre — il vous oriente vers le service compétent.') }}</p></div></div>

<section class="pn ct-find">
  <h2><app-icon name="search" /> {{ i.tx('Trouver le bon interlocuteur') }}</h2>
  <div class="ct-q"><span class="inp"><app-icon name="search" /><input [value]="q()" (input)="q.set(val($event)); topic.set('')" [placeholder]="i.tx('Ex. : avenant, caution, TUNEPS, décompte, commission…')"></span></div>
  <div class="ct-topics">@for (t of topics; track t) {<button class="chip" [attr.aria-pressed]="topic() === t" (click)="pickTopic(t)">{{ i.tx(t) }}</button>}</div>
</section>

<div class="ct-grid">
  @for (c of list(); track c.id) {
    <article class="ct-card" [class.hit]="(q() || topic()) && match(c)">
      <div class="ct-h"><span class="ct-av">{{ i.tx(c.service)[0] }}</span><div><b>{{ i.tx(c.service) }}</b><small>{{ i.tx(c.role) }}</small></div><span class="tag">{{ i.tx(c.domain) }}</span></div>
      <ul>@for (t of c.topics; track t) {<li><app-icon name="check" /> {{ i.tx(t) }}</li>}</ul>
      <div class="ct-act">
        <span><app-icon name="phone" /> {{ i.tx(c.phone) }}</span>
        <button class="btn" (click)="copy(c.email)" dir="ltr"><app-icon name="mail" /> {{ c.email }}</button>
      </div>
    </article>
  } @empty {<div class="pn empty-state"><app-icon name="info" /><p>{{ i.tx('Aucun service trouvé : contactez le service juridique (poste 230) qui vous orientera.') }}</p></div>}
</div>
<p class="note">{{ i.tx('Coordonnées indicatives du prototype — à remplacer par le répertoire officiel des responsables habilités de l’AFI.') }}</p>`,
})
export class Contacts {
  i = inject(I18n); private ui = inject(Ui);
  q = signal(''); topic = signal('');
  private static readonly TOPIC_KEYS: Record<string, string> = { Avenant: 'avenant', 'Pénalités': 'penalit', TUNEPS: 'tuneps', 'Décompte': 'decompte', Commission: 'commission', 'Plan annuel': 'plan annuel', Garanties: 'garantie' };
  pickTopic(t: string): void { this.topic.set(this.topic() === t ? '' : t); this.q.set(''); }
  topics = ['Avenant', 'Pénalités', 'TUNEPS', 'Décompte', 'Commission', 'Plan annuel', 'Garanties'];
  private norm = (s: string) => s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
  /** Recherche dans les textes français ET dans leur traduction affichée. */
  match = (c: Contact) => {
    const words = [c.service, c.role, c.domain, ...c.topics];
    const tk = Contacts.TOPIC_KEYS[this.topic()]; if (tk) return this.norm(words.join(' ')).includes(tk);
    const q = this.norm(this.q().trim()).replace(/s$/, ''); if (!q) return true;
    return this.norm([...words, ...words.map(w => this.i.tx(w))].join(' ')).includes(q);
  };
  list = computed(() => CONTACTS.filter(this.match));
  val = (e: Event) => (e.target as HTMLInputElement).value;
  copy(email: string): void { navigator.clipboard?.writeText(email).then(() => this.ui.toast(this.i.tx('Adresse copiée : {e}', { e: email }))); }
}
