import { Component, computed, effect, inject, input, output, signal } from '@angular/core';
import { I18nService } from '../../core/services/i18n.service';
import { AfifaReply } from '../../core/services/afifa.service';
import { Segment, segments } from './afifa-answer-segments';

/**
 * Visuels d'Afifa dans la discussion (grille du jury, D-GR2) : histogramme, camembert, courbe, tableau triable et
 * schéma de parcours, dessinés en SVG animé à partir du JSON de la réponse (`graphique`, `tableau`).
 * Aucune bibliothèque, aucun calcul de chiffre : les valeurs sont celles des outils de l'AFI, vérifiées par le back.
 * Le visiteur passe d'une forme à l'autre sans nouvel appel à Afifa (ni au LLM) : la réponse reste immédiate.
 */
type Mode = 'barres' | 'camembert' | 'courbe' | 'tableau' | 'parcours';
type Graphique = NonNullable<AfifaReply['graphique']> & {
  reference?: { valeur: number; libelle: string } | null; source?: string | null; date_donnees?: string | null; note?: string | null;
};
interface Serie { titre: string; unite: string; labels: string[]; valeurs: Array<number | null>; codes: Array<string | undefined>;
  reference: { valeur: number; libelle: string } | null }

const COULEURS = ['#007684', '#04b4e3', '#e94e1b', '#008d36', '#0a6fa9', '#ce651b', '#6a4ce2', '#94a3b8'];
const MODES: Record<Mode, string> = { barres: 'Histogramme', camembert: 'Camembert', courbe: 'Courbe', tableau: 'Tableau', parcours: 'Parcours' };

/** « 2 909 », « 38 DT/m² », « 1 823,5 » → nombre ; un texte sans nombre → null. */
export function nombre(cellule: string): number | null {
  // séparateur de milliers : espace fine (fr), espace, point (de : « 6.080 »), virgule (en : « 6,080 »)
  const t = cellule.replace(/\[\[[^\]]*\]\]/g, '').replace(/(?<=\d)[  \s.,](?=\d{3}(?!\d))/g, '');
  const m = t.match(/-?\d+(?:[.,]\d+)?/);
  return m ? Number(m[0].replace(',', '.')) : null;
}

@Component({
  selector: 'app-afifa-visual',
  template: `
    @let s = serie();
    <div class="afa-card av" [class.av-dense]="(s?.labels?.length ?? 0) > 6">
      <div class="av-head">
        <b class="afa-card-title">{{ titre() }}</b>
        @if (modes().length > 1) {
          <div class="av-modes" role="tablist" [attr.aria-label]="i18n.tr('Changer de présentation')">
            @for (m of modes(); track m) {
              <button type="button" role="tab" class="av-mode" [class.on]="mode() === m" [attr.aria-selected]="mode() === m"
                      [attr.title]="i18n.tr(label(m))" (click)="choisir(m)">
                <svg viewBox="0 0 24 24" aria-hidden="true">
                  @switch (m) {
                    @case ('barres') { <path d="M4 20V10M10 20V4M16 20v-7M22 20H2" /> }
                    @case ('camembert') { <path d="M12 3a9 9 0 1 0 9 9h-9z" /><path d="M15 3.5A9 9 0 0 1 20.5 9H15z" /> }
                    @case ('courbe') { <path d="M3 17l5-6 4 3 8-9" /><path d="M3 21h18" /> }
                    @case ('tableau') { <path d="M3 5h18v14H3zM3 10h18M3 15h18M9 5v14" /> }
                    @case ('parcours') { <circle cx="6" cy="5" r="2.5" /><circle cx="6" cy="19" r="2.5" /><path d="M6 7.5v9M11 5h9M11 19h9M11 12h7" /> }
                  }
                </svg>
                <span>{{ i18n.tr(label(m)) }}</span>
              </button>
            }
          </div>
        }
      </div>

      @if (colonnesNumeriques().length > (graphique()?.labels?.length ? 0 : 1) && mode() !== 'tableau' && mode() !== 'parcours') {
        <div class="av-cols" role="group" [attr.aria-label]="i18n.tr('Mesure dessinée')">
          @for (c of colonnesNumeriques(); track c) {
            <button type="button" class="av-col" [class.on]="colonneActive() === c" (click)="colonne.set(c)">{{ tableau()!.colonnes[c] }}</button>
          }
        </div>
      }

      @switch (mode()) {
        @case ('barres') {
          @if (s) {
            <svg class="av-svg" dir="ltr" [attr.viewBox]="'0 0 560 ' + (s.labels.length * 34 + (s.reference ? 34 : 14))" role="img" [attr.aria-label]="titre()">
              <defs>
                <linearGradient id="av-grad" x1="0" x2="1"><stop offset="0" stop-color="#007684" /><stop offset="1" stop-color="#04b4e3" /></linearGradient>
                <linearGradient id="av-grad-min" x1="0" x2="1"><stop offset="0" stop-color="#008d36" /><stop offset="1" stop-color="#34d399" /></linearGradient>
              </defs>
              @for (v of s.valeurs; track $index; let i = $index) {
                <g class="av-row" [class.hover]="survol() === i" (mouseenter)="survol.set(i)" (mouseleave)="survol.set(null)"
                   (click)="ouvrir(i)" [class.lien]="!!s.codes[i]">
                  <text class="av-label" x="150" [attr.y]="i * 34 + 22" text-anchor="end">{{ court(s.labels[i]) }}</text>
                  <rect class="av-track" x="160" [attr.y]="i * 34 + 8" width="320" height="20" rx="6" />
                  @if (v != null) {
                    <rect class="av-bar" x="160" [attr.y]="i * 34 + 8" [attr.width]="largeur(v)" height="20" rx="6"
                          [attr.fill]="v === min() ? 'url(#av-grad-min)' : 'url(#av-grad)'" [style.animation-delay.ms]="i * 90" />
                    <text class="av-val" [class.av-val-in]="largeur(v) > 250" [attr.x]="largeur(v) > 250 ? 154 + largeur(v) : 166 + largeur(v)"
                          [attr.text-anchor]="largeur(v) > 250 ? 'end' : 'start'" [attr.y]="i * 34 + 22" [style.animation-delay.ms]="i * 90 + 350">{{ fmt(v) }}</text>
                  } @else { <text class="av-val" x="166" [attr.y]="i * 34 + 22">—</text> }
                </g>
              }
              @if (s.reference; as ref) {
                <g class="av-ref">
                  <line [attr.x1]="160 + largeur(ref.valeur)" [attr.x2]="160 + largeur(ref.valeur)" y1="2" [attr.y2]="s.labels.length * 34 + 6" />
                  <text [attr.x]="160 + largeur(ref.valeur)" [attr.y]="s.labels.length * 34 + 24" text-anchor="middle">{{ ref.libelle }} : {{ fmt(ref.valeur) }}</text>
                </g>
              }
            </svg>
          }
        }
        @case ('camembert') {
          @if (s) {
            <div class="av-pie">
              <svg class="av-svg av-donut" viewBox="0 0 200 200" role="img" [attr.aria-label]="titre()">
                @for (p of parts(); track $index; let i = $index) {
                  <circle cx="100" cy="100" r="70" class="av-seg" [class.hover]="survol() === i" [attr.stroke]="p.couleur"
                          [style.--len]="p.len" [style.--off]="-p.off" [style.animation-delay.ms]="i * 120"
                          (mouseenter)="survol.set(i)" (mouseleave)="survol.set(null)" (click)="ouvrir(i)" />
                }
                <text x="100" y="96" text-anchor="middle" class="av-center">{{ centre().valeur }}</text>
                <text x="100" y="116" text-anchor="middle" class="av-center-sub">{{ centre().libelle }}</text>
              </svg>
              <ul class="av-legend">
                @for (p of parts(); track $index; let i = $index) {
                  <li [class.hover]="survol() === i" (mouseenter)="survol.set(i)" (mouseleave)="survol.set(null)" (click)="ouvrir(i)" [style.animation-delay.ms]="i * 80">
                    <i [style.background]="p.couleur"></i><span>{{ p.label }}</span><b>{{ p.pct }} %</b>
                  </li>
                }
              </ul>
            </div>
          }
        }
        @case ('courbe') {
          @if (s) {
            <svg class="av-svg av-svg-courbe" dir="ltr" viewBox="0 0 560 230" role="img" [attr.aria-label]="titre()">
              <defs><linearGradient id="av-aire" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#04b4e3" stop-opacity=".35" /><stop offset="1" stop-color="#04b4e3" stop-opacity="0" /></linearGradient></defs>
              <line x1="40" x2="540" y1="190" y2="190" class="av-axe" />
              @if (s.reference; as ref) {
                <g class="av-ref"><line x1="40" x2="540" [attr.y1]="y(ref.valeur)" [attr.y2]="y(ref.valeur)" />
                  <text x="540" [attr.y]="y(ref.valeur) - 6" text-anchor="end">{{ ref.libelle }} : {{ fmt(ref.valeur) }}</text></g>
              }
              <path class="av-aire" [attr.d]="courbe().aire" />
              <path class="av-ligne" pathLength="1" [attr.d]="courbe().ligne" />
              @for (pt of courbe().points; track $index; let i = $index) {
                <g (mouseenter)="survol.set(i)" (mouseleave)="survol.set(null)" (click)="ouvrir(i)" [class.lien]="!!s.codes[i]">
                  <circle class="av-pt" [class.hover]="survol() === i" [attr.cx]="pt.x" [attr.cy]="pt.y" r="5" [style.animation-delay.ms]="500 + i * 90" />
                  <text class="av-val" [attr.x]="pt.x" [attr.y]="pt.y - 10" text-anchor="middle" [style.animation-delay.ms]="600 + i * 90">{{ fmt(pt.v) }}</text>
                  <text class="av-label" [attr.x]="pt.x" y="208" text-anchor="middle">{{ court(s.labels[i], 12) }}</text>
                </g>
              }
            </svg>
          }
        }
        @case ('tableau') {
          <div class="afa-table-wrap av-table">
            <table class="afa-table">
              <thead><tr>
                @for (c of lignesTableau().colonnes; track $index; let j = $index) {
                  <th><button type="button" class="av-sort" (click)="trier(j)">{{ c }}
                    <span aria-hidden="true">{{ tri()?.col === j ? (tri()!.asc ? '▲' : '▼') : '↕' }}</span></button></th>
                }
              </tr></thead>
              <tbody>
                @for (row of lignesTableau().lignes; track $index; let i = $index) {
                  <tr [style.animation-delay.ms]="i * 50">
                    @for (cell of row; track $index) {
                      <td>@for (sg of seg(cell); track $index) {
                        @if (sg.kind === 'zone') { <a href="#" class="afa-zone" (click)="$event.preventDefault(); zone.emit(sg.id!)">{{ sg.text }}</a> } @else { {{ sg.text }} }
                      }</td>
                    }
                  </tr>
                }
              </tbody>
            </table>
          </div>
        }
        @case ('parcours') {
          <ol class="av-steps">
            @for (g of groupes(); track g.titre; let i = $index) {
              <li [style.animation-delay.ms]="i * 160">
                <span class="av-step-num">{{ i + 1 }}</span>
                <div><b>{{ g.titre }}</b>
                  <ul>@for (e of g.elements; track $index) { <li>@for (sg of seg(e); track $index) { {{ sg.text }} }</li> }</ul>
                </div>
              </li>
            }
          </ol>
        }
      }

      @if (survol() !== null && s && mode() !== 'tableau' && mode() !== 'parcours') {
        <p class="av-info">{{ s.labels[survol()!] }} · <b>{{ fmt(s.valeurs[survol()!]) }}</b> {{ s.unite }}
          @if (s.codes[survol()!]) { · <span class="av-hint">{{ i18n.tr('cliquer pour voir la zone sur la carte') }}</span> }</p>
      }
      @if (graphique(); as g) {
        <p class="av-meta">{{ i18n.tr('Source') }} : {{ g.source || 'AFI' }}@if (g.date_donnees) { · {{ i18n.tr('données du') }} {{ g.date_donnees }} }@if (g.note) { · {{ g.note }} }</p>
      }
    </div>
  `,
})
export class AfifaVisual {
  readonly graphique = input<Graphique | null | undefined>(null);
  readonly tableau = input<{ colonnes: string[]; lignes: string[][] } | null | undefined>(null);
  readonly zone = output<string>();
  protected readonly i18n = inject(I18nService);

  protected readonly survol = signal<number | null>(null);
  protected readonly tri = signal<{ col: number; asc: boolean } | null>(null);
  private readonly choix = signal<Mode | null>(null);
  /** Colonne du tableau choisie par le visiteur (null : la mesure choisie par Afifa). */
  protected readonly colonne = signal<number | null>(null);
  protected readonly colonneActive = computed(() => this.colonne() ?? (this.graphique()?.labels?.length ? null : this.colonnesNumeriques()[0] ?? null));

  /** Colonnes du tableau dont chaque ligne a un nombre (prix, lots libres…) : on peut les dessiner. */
  protected readonly colonnesNumeriques = computed(() => {
    const t = this.tableau();
    if (!t || t.lignes.length < 2) return [];
    return t.colonnes.map((_, j) => j).filter((j) => j > 0 && t.lignes.every((l) => l[j] != null && nombre(l[j]) != null));
  });

  /** Le schéma de parcours : la 1re colonne répète des étapes (conditions, pièces, frais, dépôt…). */
  protected readonly groupes = computed(() => {
    const t = this.tableau();
    if (!t || t.colonnes.length !== 2) return [];
    const g: Array<{ titre: string; elements: string[] }> = [];
    for (const [a, b] of t.lignes) {
      const last = g.at(-1);
      if (last && last.titre === a) last.elements.push(b); else g.push({ titre: a, elements: [b] });
    }
    return g.length >= 2 && g.length < t.lignes.length ? g : [];
  });

  protected readonly modes = computed<Mode[]>(() => {
    const out: Mode[] = [];
    if (this.graphique()?.labels?.length || this.colonnesNumeriques().length) out.push('barres', 'camembert', 'courbe');
    if (this.tableau() || this.graphique()) out.push('tableau');
    if (this.groupes().length) out.push('parcours');
    return out;
  });

  protected readonly mode = computed<Mode>(() => {
    const c = this.choix();
    if (c && this.modes().includes(c)) return c;
    const g = this.graphique();
    if (g) return g.type === 'camembert' ? 'camembert' : g.type === 'courbe' ? 'courbe' : 'barres';
    return 'tableau';
  });

  constructor() {
    // Nouvelle réponse : on revient à la forme choisie par Afifa ; la 1re colonne chiffrée est dessinée par défaut.
    effect(() => { this.graphique(); this.tableau(); this.choix.set(null); this.tri.set(null); this.colonne.set(null); });
  }

  /** La série dessinée : celle du graphique d'Afifa, sinon la colonne chiffrée choisie du tableau. */
  protected readonly serie = computed<Serie | null>(() => {
    const g = this.graphique();
    if (g?.labels?.length && this.colonne() === null) {
      return { titre: g.titre, unite: g.unite, labels: g.labels, valeurs: g.valeurs, reference: g.reference ?? null,
        codes: g.labels.map((_, i) => g.codes_zone?.[i]) };
    }
    const t = this.tableau();
    const j = this.colonneActive();
    if (!t || j === null || !this.colonnesNumeriques().includes(j)) return null;
    return { titre: t.colonnes[j], unite: '', reference: null,
      labels: t.lignes.map((l) => segments(l[0]).map((s) => s.text).join('').trim()),
      valeurs: t.lignes.map((l) => nombre(l[j])),
      codes: t.lignes.map((l) => segments(l[0]).find((s) => s.kind === 'zone')?.id) };
  });

  protected readonly titre = computed(() => {
    const s = this.serie();
    if (this.mode() === 'tableau' || this.mode() === 'parcours' || !s) return this.graphique()?.titre ?? '';
    // l'unité une seule fois : « Prix au m² (DT) » a déjà la sienne entre parenthèses
    return s.unite && !s.titre.includes(s.unite) && !/\)\s*$/.test(s.titre) ? `${s.titre} (${s.unite})` : s.titre;
  });

  private readonly max = computed(() => {
    const s = this.serie();
    if (!s) return 1;
    return Math.max(...s.valeurs.map((v) => v ?? 0), s.reference?.valeur ?? 0, 1);
  });
  protected readonly min = computed(() => {
    const v = (this.serie()?.valeurs ?? []).filter((x): x is number => x != null && x > 0);
    return v.length > 1 ? Math.min(...v) : null;
  });

  protected readonly parts = computed(() => {
    const s = this.serie();
    if (!s) return [];
    const total = s.valeurs.reduce<number>((a, v) => a + Math.max(v ?? 0, 0), 0) || 1;
    const c = 2 * Math.PI * 70;
    let off = 0;
    return s.valeurs.map((v, i) => {
      const len = (Math.max(v ?? 0, 0) / total) * c;
      const p = { label: s.labels[i], couleur: COULEURS[i % COULEURS.length], len, off, pct: Math.round((Math.max(v ?? 0, 0) / total) * 100) };
      off += len;
      return p;
    });
  });

  protected readonly centre = computed(() => {
    const s = this.serie();
    const i = this.survol();
    if (!s) return { valeur: '', libelle: '' };
    if (i != null) return { valeur: this.fmt(s.valeurs[i]), libelle: this.court(s.labels[i], 16) };
    return { valeur: this.fmt(s.valeurs.reduce<number>((a, v) => a + (v ?? 0), 0)), libelle: s.unite ? `total (${s.unite})` : 'total' };
  });

  protected readonly courbe = computed(() => {
    const s = this.serie();
    if (!s) return { ligne: '', aire: '', points: [] as Array<{ x: number; y: number; v: number }> };
    const n = s.valeurs.length;
    const pts = s.valeurs.map((v, i) => ({ x: 40 + (n === 1 ? 250 : (i * 500) / (n - 1)), y: this.y(v ?? 0), v: v ?? 0 }));
    const ligne = pts.map((p, i) => `${i ? 'L' : 'M'}${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(' ');
    return { ligne, aire: `${ligne} L${pts.at(-1)!.x},190 L${pts[0].x},190 Z`, points: pts };
  });

  protected readonly lignesTableau = computed(() => {
    const t = this.tableau();
    const g = this.graphique();
    const base = t ?? { colonnes: [g?.titre ?? '', g?.unite ?? ''], lignes: (g?.labels ?? []).map((l, i) => {
      const code = g?.codes_zone?.[i];
      return [code ? `[[ZONE:${code}:${l}]]` : l, this.fmt(g?.valeurs[i] ?? null)];
    }) };
    const tr = this.tri();
    if (!tr) return base;
    const cle = (c: string) => nombre(c) ?? segments(c).map((s) => s.text).join('').toLowerCase();
    const lignes = [...base.lignes].sort((a, b) => {
      const x = cle(a[tr.col] ?? ''), y = cle(b[tr.col] ?? '');
      const r = typeof x === 'number' && typeof y === 'number' ? x - y : String(x).localeCompare(String(y));
      return tr.asc ? r : -r;
    });
    return { colonnes: base.colonnes, lignes };
  });

  protected choisir(m: Mode): void { this.survol.set(null); this.choix.set(m); }
  protected trier(col: number): void { const t = this.tri(); this.tri.set({ col, asc: t?.col === col ? !t.asc : true }); }
  protected label(m: Mode): string { return MODES[m]; }
  protected largeur(v: number): number { return Math.max((v / this.max()) * 300, 2); }
  protected y(v: number): number { return 190 - (v / this.max()) * 160; }
  protected seg(c: string): Segment[] { return segments(c); }
  protected court(t: string, n = 20): string { return t.length > n ? t.slice(0, n - 1) + '…' : t; }
  protected ouvrir(i: number): void { const code = this.serie()?.codes[i]; if (code) this.zone.emit(code); }
  protected fmt(v: number | null | undefined): string {
    if (v == null) return '—';
    const locale = this.i18n.lang() === 'en' ? 'en-GB' : this.i18n.lang() === 'ar' ? 'ar-TN-u-nu-latn' : 'fr-FR';
    return new Intl.NumberFormat(locale, { maximumFractionDigits: 1 }).format(v);
  }
}
