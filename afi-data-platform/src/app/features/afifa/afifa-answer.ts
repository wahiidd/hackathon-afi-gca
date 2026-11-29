import { Component, computed, inject, input, output } from '@angular/core';
import { DatePipe, DecimalPipe } from '@angular/common';
import { I18nService } from '../../core/services/i18n.service';
import { InventoryService } from '../../core/services/inventory.service';
import { AfifaReply } from '../../core/services/afifa.service';
import { ReasoningGraph } from './reasoning-graph';
import { AfifaVisual } from './afifa-visual';
import { Segment, segments } from './afifa-answer-segments';

export { segments } from './afifa-answer-segments';
export type { Segment } from './afifa-answer-segments';

/**
 * Réponse riche d'Afifa dans la bulle d'Afifa : texte avec balises, visuels (histogramme, camembert, courbe, tableau,
 * parcours), score avec radar des critères, raisonnement sur le graphe, visite de la carte, sources datées et
 * questions suivantes proposées par Afifa (« Pour aller plus loin »).
 */
@Component({
  selector: 'app-afifa-answer',
  imports: [DatePipe, DecimalPipe, ReasoningGraph, AfifaVisual],
  template: `
    @let r = reply();
    <div class="afa" [attr.dir]="r.langue.rtl ? 'rtl' : 'ltr'">
      <div class="afifa-bubble">
        @for (line of lines(); track $index) {
          <p class="bubble-text afa-line" [class.afa-li]="line.li">
            @for (s of line.segs; track $index) {
              @switch (s.kind) {
                @case ('zone') { <a href="#" class="afa-zone" (click)="$event.preventDefault(); zone.emit(s.id!)"> {{ s.text }}</a> }
                @case ('choix') { <button type="button" class="choice-chip-btn" (click)="choose.emit(s.text)">{{ s.text }}</button> }
                @case ('pdf') { @if (isUrl(s.id)) { <a [href]="s.id" target="_blank" rel="noopener">📄 {{ s.text }}</a> } @else { 📄 {{ s.text }} } }
                @default { {{ s.text }} }
              }
            }
          </p>
        }
      </div>

      @if (r.tableau || r.graphique?.labels?.length) {
        <app-afifa-visual [graphique]="r.graphique" [tableau]="r.tableau" (zone)="zone.emit($event)" />
      }

      @if (r.score; as sc) {
        <div class="afa-card afa-score" [class.low]="sc.niveau === 'faible'">
          <div class="afa-score-row">
            @if (radar(); as rd) {
              <svg class="av-radar" viewBox="0 0 160 160" role="img" [attr.aria-label]="i18n.tr('Détail des critères')">
                @for (k of [1, 0.66, 0.33]; track k) { <polygon class="av-radar-grid" [attr.points]="rd.grille(k)" /> }
                @for (a of rd.axes; track $index) { <line class="av-radar-axe" x1="80" y1="80" [attr.x2]="a.x" [attr.y2]="a.y" /> }
                <polygon class="av-radar-zone" [attr.points]="rd.zone" />
                @for (p of rd.points; track $index) { <circle class="av-radar-pt" [attr.cx]="p.x" [attr.cy]="p.y" r="3" [style.animation-delay.ms]="300 + $index * 80"><title>{{ p.label }}</title></circle> }
              </svg>
            }
            <div class="afa-score-txt">
              <div class="afa-gauge"><i [style.width.%]="(sc.valeur / (sc.sur || 1)) * 100"></i></div>
              <b>{{ i18n.tr('Compatibilité') }} : {{ sc.valeur | number:'1.0-1' }} / {{ sc.sur }}</b>
              @if (sc.cible?.nom) { <span> · {{ sc.cible!.nom }}</span> }
              @if (sc.partiel) { <small> · {{ i18n.tr('partielle (critères inconnus)') }}</small> }
            </div>
          </div>
          <details><summary>{{ i18n.tr('Détail des critères') }}</summary>
            <ul>@for (c of sc.criteres; track c.code) { <li>{{ c.explication }} — <b>{{ c.points }}/{{ c.max }}</b>@if (c.etat === 'inconnu') { <em> ({{ i18n.tr('inconnu') }})</em> }</li> }</ul>
          </details>
        </div>
      }
      @if (r.alternatives?.length) {
        <div class="afa-card"><b class="afa-card-title">{{ i18n.tr('Zones mieux adaptées') }}</b>
          @for (a of r.alternatives; track a.code_zone) {
            <button type="button" class="afa-alt" (click)="zone.emit(a.code_zone)">{{ zoneName(a.code_zone) }} · {{ a.score | number:'1.0-1' }} @if (a.regional_dev) { <em>· {{ i18n.tr('dév. régional') }}</em> }</button>
          }
        </div>
      }

      @if (r.raisonnement; as g) { <app-reasoning-graph [data]="g" (zone)="zone.emit($event)" /> }

      @if (suivantes().length) {
        <div class="afa-next" role="group" [attr.aria-label]="i18n.tr('Pour aller plus loin')">
          <span class="afa-next-title"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z" /></svg>{{ i18n.tr('Pour aller plus loin') }}</span>
          @for (s of suivantes(); track s; let i = $index) {
            <button type="button" class="afa-next-chip" [style.animation-delay.ms]="200 + i * 90" (click)="choose.emit(s)">{{ s }}<i aria-hidden="true">→</i></button>
          }
        </div>
      }

      <div class="afa-foot">
        @if (tourable()) { <button type="button" class="afa-tour-btn" (click)="tour.emit()">{{ i18n.tr('Voir sur la carte') }} ({{ tourable() }})</button> }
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

  /** Les questions suivantes d'Afifa (champ `suggestions`) : montrées à part, retirées des boutons du texte. */
  protected readonly suivantes = computed(() => this.reply().suggestions ?? []);

  /** Lignes du message ; le tableau Markdown est retiré quand le tableau structuré est fourni. */
  protected readonly lines = computed(() => {
    const r = this.reply();
    const suivantes = new Set(this.suivantes());
    const vide = (segs: Segment[]) => segs.every((s) => s.kind === 'text' && !s.text.trim());
    const lignes = r.message.split('\n')
      .filter((l) => !(r.tableau && /^\s*\|/.test(l)))
      .map((l) => ({ li: /^\s*[-•]\s/.test(l), segs: segments(l.replace(/^\s*-\s/, '• ')).filter((s) => !(s.kind === 'choix' && suivantes.has(s.text))) }))
      .filter((l, i, all) => !(vide(l.segs) && i > 0 && vide(all[i - 1].segs)));   // une seule ligne vide à la suite
    while (lignes.length && vide(lignes.at(-1)!.segs)) lignes.pop();
    return lignes;
  });

  /** Radar des critères du score (3 critères ou plus) : chaque axe va de 0 au maximum du critère. */
  protected readonly radar = computed(() => {
    const c = this.reply().score?.criteres ?? [];
    if (c.length < 3) return null;
    const pt = (i: number, k: number) => {
      const a = -Math.PI / 2 + (i * 2 * Math.PI) / c.length;
      return { x: 80 + Math.cos(a) * 62 * k, y: 80 + Math.sin(a) * 62 * k };
    };
    const points = c.map((x, i) => ({ ...pt(i, x.max ? Math.max(0, Math.min(1, x.points / x.max)) : 0), label: `${x.explication} : ${x.points}/${x.max}` }));
    return {
      axes: c.map((_, i) => pt(i, 1)), points,
      zone: points.map((p) => `${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(' '),
      grille: (k: number) => c.map((_, i) => { const p = pt(i, k); return `${p.x.toFixed(1)},${p.y.toFixed(1)}`; }).join(' '),
    };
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

  protected seg(cell: string): Segment[] { return segments(cell); }
  protected isUrl(s?: string): boolean { return !!s && /^https?:\/\//.test(s); }
  protected zoneName(code: string): string { return this.inventory.records().find((r) => r.code === code)?.name ?? code; }
}
