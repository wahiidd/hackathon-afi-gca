import { Component, computed, inject, input, output } from '@angular/core';
import { DatePipe, DecimalPipe } from '@angular/common';
import { I18nService } from '../../core/services/i18n.service';
import { InventoryService } from '../../core/services/inventory.service';
import { AfifaReply } from '../../core/services/afifa.service';
import { ReasoningGraph } from './reasoning-graph';

export type Segment = { kind: 'text' | 'zone' | 'lot' | 'choix' | 'pdf'; text: string; id?: string };
const BALISE = /\[\[(ZONE|LOT|CHOIX|PDF):([^\]]*)\]\]/g;

/** Découpe un texte d'Afifa en segments (texte, lien de zone, bouton de choix…), sans jamais injecter de HTML. */
export function segments(text: string): Segment[] {
  const out: Segment[] = [];
  let last = 0;
  for (const m of text.matchAll(BALISE)) {
    if (m.index! > last) out.push({ kind: 'text', text: text.slice(last, m.index) });
    const [id, ...rest] = m[2].split(':');
    const kind = m[1].toLowerCase() as Segment['kind'];
    out.push(kind === 'choix' ? { kind, text: m[2] } : kind === 'pdf' ? { kind, text: rest.join(':') || id, id } : { kind, text: rest.join(':') || id, id });
    last = m.index! + m[0].length;
  }
  if (last < text.length) out.push({ kind: 'text', text: text.slice(last) });
  return out;
}

/**
 * Réponse riche d'Afifa dans la bulle de Dalila : texte avec balises, tableau, graphique, score,
 * raisonnement sur le graphe, visite de la carte et sources datées.
 */
@Component({
  selector: 'app-afifa-answer',
  imports: [DatePipe, DecimalPipe, ReasoningGraph],
  template: `
    @let r = reply();
    <div class="afa" [attr.dir]="r.langue.rtl ? 'rtl' : null">
      <div class="dalila-bubble">
        @for (line of lines(); track $index) {
          <p class="bubble-text afa-line" [class.afa-li]="line.li">
            @for (s of line.segs; track $index) {
              @switch (s.kind) {
                @case ('zone') { <a href="#" class="afa-zone" (click)="$event.preventDefault(); zone.emit(s.id!)">📍 {{ s.text }}</a> }
                @case ('choix') { <button type="button" class="choice-chip-btn" (click)="choose.emit(s.text)">{{ s.text }}</button> }
                @case ('pdf') { @if (isUrl(s.id)) { <a [href]="s.id" target="_blank" rel="noopener">📄 {{ s.text }}</a> } @else { 📄 {{ s.text }} } }
                @default { {{ s.text }} }
              }
            }
          </p>
        }
      </div>

      @if (r.tableau; as t) {
        <div class="afa-card afa-table-wrap">
          <table class="afa-table">
            <thead><tr>@for (c of t.colonnes; track $index) { <th>{{ c }}</th> }</tr></thead>
            <tbody>@for (row of t.lignes; track $index) {
              <tr>@for (cell of row; track $index) {
                <td>@for (s of seg(cell); track $index) {
                  @if (s.kind === 'zone') { <a href="#" class="afa-zone" (click)="$event.preventDefault(); zone.emit(s.id!)">{{ s.text }}</a> } @else { {{ s.text }} }
                }</td>
              }</tr>
            }</tbody>
          </table>
        </div>
      }

      @if (chart(); as g) {
        <div class="afa-card">
          <b class="afa-card-title">{{ g.titre }} ({{ g.unite }})</b>
          @if (g.type === 'camembert') {
            <div class="afa-pie-row">
              <div class="afa-pie" [style.background]="g.pie"></div>
              <ul class="afa-legend">@for (b of g.bars; track $index) { <li><i [style.background]="b.color"></i>{{ b.label }} · {{ b.value | number:'1.0-0' }}</li> }</ul>
            </div>
          } @else {
            <div class="afa-bars">
              @for (b of g.bars; track $index) {
                <div class="afa-bar"><span class="afa-bar-label">{{ b.label }}</span>
                  <span class="afa-bar-track"><i [style.width.%]="b.pct" [style.background]="b.color"></i></span>
                  <b>{{ b.value == null ? '—' : (b.value | number:'1.0-0') }}</b></div>
              }
            </div>
          }
        </div>
      }

      @if (r.score; as sc) {
        <div class="afa-card afa-score" [class.low]="sc.niveau === 'faible'">
          <div class="afa-gauge"><i [style.width.%]="(sc.valeur / (sc.sur || 1)) * 100"></i></div>
          <b>{{ i18n.tr('Compatibilité') }} : {{ sc.valeur | number:'1.0-1' }} / {{ sc.sur }}</b>
          @if (sc.cible?.nom) { <span> · {{ sc.cible!.nom }}</span> }
          @if (sc.partiel) { <small> · {{ i18n.tr('partielle (critères inconnus)') }}</small> }
          <details><summary>{{ i18n.tr('Détail des critères') }}</summary>
            <ul>@for (c of sc.criteres; track c.code) { <li>{{ c.explication }} — <b>{{ c.points }}/{{ c.max }}</b>@if (c.etat === 'inconnu') { <em> ({{ i18n.tr('inconnu') }})</em> }</li> }</ul>
          </details>
        </div>
      }
      @if (r.alternatives?.length) {
        <div class="afa-card"><b class="afa-card-title">{{ i18n.tr('Zones mieux adaptées') }}</b>
          @for (a of r.alternatives; track a.code_zone) {
            <button type="button" class="afa-alt" (click)="zone.emit(a.code_zone)">📍 {{ zoneName(a.code_zone) }} · {{ a.score | number:'1.0-1' }} @if (a.regional_dev) { <em>· {{ i18n.tr('dév. régional') }}</em> }</button>
          }
        </div>
      }

      @if (r.raisonnement; as g) { <app-reasoning-graph [data]="g" (zone)="zone.emit($event)" /> }

      <div class="afa-foot">
        @if (tourable()) { <button type="button" class="afa-tour-btn" (click)="tour.emit()">🗺 {{ i18n.tr('Voir sur la carte') }} ({{ tourable() }})</button> }
        @if (r.source === 'sans_ia') { <span class="afa-tag" [title]="i18n.tr('Rédigée sans modèle de langage, à partir des données de l’AFI.')">{{ i18n.tr('Réponse simplifiée') }}</span> }
        @if (r.verification.chiffres_controles) { <span class="afa-tag ok">✓ {{ i18n.tr('{n} chiffre(s) vérifié(s)', { n: r.verification.chiffres_controles }) }}</span> }
      </div>
      @if (sources().length) {
        <p class="afa-sources">{{ i18n.tr('Sources') }} :
          @for (s of sources(); track $index) {
            <span>@if (s.url) { <a [href]="s.url" target="_blank" rel="noopener">{{ s.label }}</a> } @else { {{ s.label }} }@if (s.date) { ({{ s.date | date:'d/MM/y' }}) }@if (!$last) { ; }</span>
          }
        </p>
      }
    </div>
  `,
})
export class AfifaAnswer {
  readonly reply = input.required<AfifaReply>();
  readonly choose = output<string>();
  readonly zone = output<string>();
  readonly tour = output<void>();
  protected readonly i18n = inject(I18nService);
  private readonly inventory = inject(InventoryService);

  /** Lignes du message ; le tableau Markdown est retiré quand le tableau structuré est fourni. */
  protected readonly lines = computed(() => {
    const r = this.reply();
    return r.message.split('\n')
      .filter((l) => !(r.tableau && /^\s*\|/.test(l)))
      .reduce<string[]>((acc, l) => (l.trim() === '' && acc.at(-1)?.trim() === '' ? acc : [...acc, l]), [])
      .map((l) => ({ li: /^\s*[-•]\s/.test(l), segs: segments(l.replace(/^\s*-\s/, '• ')) }));
  });

  protected readonly tourable = computed(() => this.reply().etapes.filter((e) => e.cible?.code_zone || e.camera?.position).length);

  protected readonly sources = computed(() => {
    const seen = new Set<string>();
    return this.reply().sources.flatMap((s) => {
      const label = (s.citation ?? s.source_id ?? '').replace(/^Plateforme de données de l'AFI, source « (.+) »$/, 'AFI ($1)');
      if (!label || seen.has(label)) return [];
      seen.add(label);
      return [{ label, url: s.url ?? null, date: s.date ?? null }];
    });
  });

  protected readonly chart = computed(() => {
    const g = this.reply().graphique;
    if (!g?.labels?.length) return null;
    const colors = ['#007684', '#04b4e3', '#e94e1b', '#008d36', '#0a6fa9', '#ce651b', '#6a4ce2', '#94a3b8'];
    const max = Math.max(...g.valeurs.map((v) => v ?? 0), 1);
    const total = g.valeurs.reduce<number>((s, v) => s + (v ?? 0), 0) || 1;
    const bars = g.labels.map((label, i) => ({ label, value: g.valeurs[i], pct: ((g.valeurs[i] ?? 0) / max) * 100, color: colors[i % colors.length] }));
    let acc = 0;
    const pie = 'conic-gradient(' + bars.map((b) => { const a = acc; acc += ((b.value ?? 0) / total) * 360; return `${b.color} ${a}deg ${acc}deg`; }).join(', ') + ')';
    return { ...g, bars, pie };
  });

  protected seg(cell: string): Segment[] { return segments(cell); }
  protected isUrl(s?: string): boolean { return !!s && /^https?:\/\//.test(s); }
  protected zoneName(code: string): string { return this.inventory.records().find((r) => r.code === code)?.name ?? code; }
}
