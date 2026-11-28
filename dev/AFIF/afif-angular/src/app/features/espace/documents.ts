import { Component, computed, inject, signal } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { Auth, DIRECTIONS } from '../../core/auth.service';
import { DATA } from '../../core/data';
import { I18n } from '../../core/i18n.service';
import { DraftCtx, TEMPLATES, Template, docLang } from '../../core/templates';
import { Ui } from '../../core/ui.service';
import { Icon } from '../../shared/shared';

interface Draft { id: string; tpl: string; title: string; ref: string; text: string; status: 'brouillon' | 'soumis'; updated: string; validator: string }
const K = 'afif-drafts';
const FIELD_LABEL: Record<keyof DraftCtx, string> = { ref: 'Référence du marché', objet: 'Objet', destinataire: 'Destinataire', date: 'Date', auteur: 'Auteur', service: 'Service', extra: 'Précisions', jours: 'Nombre de jours', montant: 'Montant (DT)' };

@Component({
  selector: 'app-documents', imports: [Icon],
  template: `
<div class="pg-h"><div><h1>{{ i.tx('Brouillons de documents') }}</h1><p class="sub">{{ i.tx('AFIF prépare des projets de courriers, PV et notes. Chaque document porte la mention « PROJET À VALIDER » : vous le relisez, le corrigez et le transmettez à la personne habilitée. AFIF n’envoie et ne signe rien.') }}</p></div></div>

<div class="doc-tpls">
  @for (t of templates; track t.id) {
    <button class="doc-tpl" [class.on]="tpl().id === t.id" (click)="choose(t)"><app-icon name="file" /><b>{{ i.tx(t.title) }}</b><small>{{ i.tx(t.article) }}</small></button>
  }
</div>

<div class="doc-grid">
  <section class="pn">
    <h2><app-icon name="pen" /> {{ i.tx('Informations') }}</h2>
    <label class="fld"><span>{{ i.tx('Marché concerné') }}</span><span class="inp"><app-icon name="layers" /><select (change)="fromMarket($event)"><option value="">{{ i.tx('— Choisir —') }}</option>@for (m of markets; track m.id) {<option [value]="m.id" [selected]="ctx().ref === m.id">{{ m.id }} · {{ i.nm(m) }}</option>}</select></span></label>
    @for (f of tpl().fields; track f) {
      @if (f === 'extra') {
        <label class="fld"><span>{{ i.tx(FL[f]) }}</span><textarea rows="4" [value]="ctx()[f]" (input)="set(f, $event)"></textarea></label>
      } @else if (f !== 'ref') {
        <label class="fld"><span>{{ i.tx(FL[f]) }}</span><span class="inp"><input [value]="ctx()[f]" (input)="set(f, $event)"></span></label>
      }
    }
    <p class="note"><app-icon name="user" /> {{ i.tx('Validation requise :') }} <b>{{ i.tx(tpl().validator) }}</b></p>
    @if (i.lang() === 'tnh') {<p class="note"><app-icon name="info" /> {{ i.tx('Les courriers officiels sont rédigés en français ou en arabe.') }}</p>}
  </section>

  <section class="pn doc-prev">
    <div class="pn-h"><h2><app-icon name="eye" /> {{ i.tx('Aperçu modifiable') }}</h2><span class="doc-stamp">{{ i.tx('PROJET À VALIDER') }}</span></div>
    <textarea class="doc-text" [attr.dir]="dl() === 'ar' ? 'rtl' : 'ltr'" [value]="text()" (input)="edited.set(val($event))" spellcheck="true" [attr.aria-label]="i.tx('Aperçu modifiable')"></textarea>
    <div class="dl-act">
      <button class="btn" (click)="copy()"><app-icon name="copy" /> {{ i.tx('Copier') }}</button>
      <button class="btn" (click)="download()"><app-icon name="doc" /> {{ i.tx('Télécharger (.txt)') }}</button>
      <button class="btn" (click)="save('brouillon')"><app-icon name="check" /> {{ i.tx('Enregistrer le brouillon') }}</button>
      <button class="btn p" (click)="save('soumis')"><app-icon name="send" /> {{ i.tx('Soumettre pour relecture') }}</button>
    </div>
  </section>
</div>

<section class="pn">
  <h2><app-icon name="clock" /> {{ i.tx('Mes brouillons') }}</h2>
  <div class="tw"><table><thead><tr><th>{{ i.tx('Document') }}</th><th>{{ i.tx('Marché') }}</th><th>{{ i.tx('Mis à jour') }}</th><th>{{ i.tx('Validateur') }}</th><th>{{ i.tx('Statut') }}</th><th></th></tr></thead><tbody>
    @for (d of drafts(); track d.id) {
      <tr><td>{{ i.tx(d.title) }}</td><td>{{ d.ref || '—' }}</td><td>{{ d.updated }}</td><td>{{ i.tx(d.validator) }}</td>
        <td><span class="st {{ d.status === 'soumis' ? 'risk' : 'ok' }}">{{ i.tx(d.status === 'soumis' ? 'En attente de validation humaine' : 'Brouillon') }}</span></td>
        <td><button class="btn" (click)="open(d)">{{ i.tx('Ouvrir') }}</button> <button class="btn" (click)="remove(d)" [attr.aria-label]="i.tx('Supprimer')">✕</button></td></tr>
    } @empty {<tr><td colspan="6" class="note">{{ i.tx('Aucun brouillon enregistré pour l’instant.') }}</td></tr>}
  </tbody></table></div>
</section>`,
})
export class Documents {
  i = inject(I18n); private ui = inject(Ui); private auth = inject(Auth); private route = inject(ActivatedRoute);
  templates = TEMPLATES; FL = FIELD_LABEL;
  markets = DATA.marches;
  tpl = signal<Template>(TEMPLATES[0]);
  ctx = signal<DraftCtx>(this.baseCtx());
  edited = signal<string | null>(null);
  dl = computed(() => docLang(this.i.lang()));
  text = computed(() => {
    const c = this.ctx(), u = this.auth.user();
    return this.edited() ?? this.tpl().body[this.dl()]({ ...c, service: this.i.tx(u ? DIRECTIONS[u.direction] : 'Service des marchés') });
  });
  drafts = signal<Draft[]>((() => { try { return JSON.parse(localStorage.getItem(K) || '[]'); } catch { return []; } })());

  constructor() {
    const q = this.route.snapshot.queryParamMap, t = TEMPLATES.find(x => x.id === q.get('tpl'));
    if (t) this.tpl.set(t);
    const patch: Partial<DraftCtx> = {};
    for (const k of ['ref', 'objet', 'destinataire', 'extra', 'jours', 'montant'] as (keyof DraftCtx)[]) { const v = q.get(k); if (v) patch[k] = v; }
    this.ctx.update(c => ({ ...c, ...patch }));
  }
  private baseCtx(): DraftCtx {
    const u = this.auth.user();
    return { ref: '', objet: '', destinataire: '', date: new Date().toLocaleDateString(this.i.loc()), auteur: u ? `${u.prenom} ${u.nom} (${u.matricule})` : '', service: '', extra: '', jours: '', montant: '' };
  }
  val = (e: Event) => (e.target as HTMLInputElement).value;
  choose(t: Template): void { this.tpl.set(t); this.edited.set(null); }
  set(k: keyof DraftCtx, e: Event): void { this.ctx.update(c => ({ ...c, [k]: this.val(e) })); this.edited.set(null); }
  fromMarket(e: Event): void {
    const m = this.markets.find(x => x.id === this.val(e));
    this.ctx.update(c => ({ ...c, ref: m?.id ?? '', objet: m ? this.i.nm(m) : '', montant: m ? Math.round(m.mt * 1e6).toLocaleString(this.i.loc()) : c.montant, jours: m && m.delay ? String(m.delay) : c.jours }));
    this.edited.set(null);
  }
  copy(): void { navigator.clipboard?.writeText(this.text()).then(() => this.ui.toast(this.i.tx('Brouillon copié dans le presse-papiers')), () => this.ui.toast(this.i.tx('Copie impossible'))); }
  download(): void {
    const a = Object.assign(document.createElement('a'), { href: URL.createObjectURL(new Blob(['﻿' + this.text()], { type: 'text/plain;charset=utf-8' })), download: `PROJET_${this.tpl().id}_${this.ctx().ref || 'AFI'}.txt` });
    document.body.appendChild(a); a.click(); a.remove();
  }
  save(status: Draft['status']): void {
    const d: Draft = { id: Math.random().toString(36).slice(2, 9), tpl: this.tpl().id, title: this.tpl().title, ref: this.ctx().ref, text: this.text(), status, updated: new Date().toLocaleString(this.i.loc(), { dateStyle: 'short', timeStyle: 'short' }), validator: this.tpl().validator };
    this.drafts.update(l => [d, ...l]); this.persist();
    this.ui.toast(status === 'soumis' ? this.i.tx('Soumis pour relecture à : {v}. Aucune transmission externe effectuée.', { v: this.i.tx(d.validator) }) : this.i.tx('Brouillon enregistré'));
  }
  open(d: Draft): void { const t = TEMPLATES.find(x => x.id === d.tpl); if (t) this.tpl.set(t); this.edited.set(d.text); window.scrollTo({ top: 0, behavior: 'smooth' }); }
  remove(d: Draft): void { this.drafts.update(l => l.filter(x => x.id !== d.id)); this.persist(); }
  private persist(): void { try { localStorage.setItem(K, JSON.stringify(this.drafts())); } catch { /* ignoré */ } }
}
