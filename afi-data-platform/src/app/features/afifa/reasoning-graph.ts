import { Component, computed, inject, input, output, signal } from '@angular/core';
import { I18nService } from '../../core/services/i18n.service';
import { AfifaConseil, AfifaElement, AfifaLien, AfifaService } from '../../core/services/afifa.service';

interface Node { id: string; nom: string; famille: string; x: number; y: number }

/**
 * Raisonnement d'Afifa sur l'ontologie (D-BF20) : nœuds et relations du `chemin`, en colonnes par profondeur.
 * Clic sur un nœud → /afifa/graphe/voisins pour l'étendre ; clic sur « zones » → ouvre ces zones sur la carte.
 * Aucun chiffre ici : les prix et lots sont dans la réponse elle-même.
 */
@Component({
  selector: 'app-reasoning-graph',
  template: `
    <div class="rg">
      <div class="rg-head">
        <b>🧭 {{ i18n.tr('Raisonnement') }}</b>
        <small>{{ i18n.tr('Cliquez sur un nœud pour voir ses relations.') }}</small>
      </div>
      <svg [attr.viewBox]="'0 0 ' + width() + ' ' + height()" class="rg-svg" role="img" [attr.aria-label]="i18n.tr('Graphe du raisonnement')">
        <defs><marker id="rg-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#94a3b8"/></marker></defs>
        @for (l of edges(); track $index) {
          <path [attr.d]="l.d" class="rg-edge" marker-end="url(#rg-arrow)" />
          <text [attr.x]="l.mx" [attr.y]="l.my - 4" class="rg-rel" text-anchor="middle">{{ l.relation }}</text>
        }
        @for (n of nodes(); track n.id) {
          <g class="rg-node" [class]="'rg-node fam-' + n.famille" [class.busy]="busy() === n.id" (click)="click(n)" tabindex="0" (keydown.enter)="click(n)">
            <rect [attr.x]="n.x - 78" [attr.y]="n.y - 17" width="156" height="34" rx="17" />
            <text [attr.x]="n.x" [attr.y]="n.y + 4" text-anchor="middle">{{ short(n.nom) }}</text>
          </g>
        }
      </svg>
      @if (data().zones.length) {
        <div class="rg-zones">
          <small>{{ i18n.tr('Zones proches de ces besoins :') }}</small>
          @for (z of data().zones.slice(0, 6); track z.code_zone) {
            <button type="button" class="rg-zone" (click)="zone.emit(z.code_zone)">📍 {{ z.nom }}@if (z.regional_dev) { <em>· {{ i18n.tr('dév. régional') }}</em> }</button>
          }
        </div>
      }
      <details class="rg-sparql"><summary>{{ i18n.tr('Voir la requête') }}</summary><pre>{{ data().requete }}</pre>
        @for (s of data().sources; track s) { <a [href]="s" target="_blank" rel="noopener">{{ s }}</a> }
      </details>
    </div>
  `,
})
export class ReasoningGraph {
  readonly data = input.required<AfifaConseil>();
  readonly zone = output<string>();
  protected readonly i18n = inject(I18nService);
  private readonly afifa = inject(AfifaService);
  protected readonly busy = signal<string | null>(null);
  private readonly extra = signal<{ noeuds: AfifaElement[]; liens: AfifaLien[] }>({ noeuds: [], liens: [] });

  private readonly graph = computed(() => {
    const d = this.data();
    const fam = new Map<string, string>();
    for (const e of [d.concept, ...d.secteurs, ...d.organismes, ...d.commodites, ...this.extra().noeuds]) fam.set(e.id, e.famille ?? 'Autre');
    fam.set('mot', 'Mot');
    fam.set('zones', 'Zones');
    const links = [...d.chemin];
    for (const l of this.extra().liens) if (!links.some((x) => x.de_id === l.de_id && x.vers_id === l.vers_id && x.relation === l.relation)) links.push(l);
    const names = new Map<string, string>();
    for (const l of links) { names.set(l.de_id, l.de); names.set(l.vers_id, l.vers); }
    // profondeur depuis le mot du visiteur (parcours en largeur, dans les deux sens : les voisins ajoutés
    // au clic se placent dans la colonne suivante, quel que soit le sens de leur relation)
    const depth = new Map<string, number>([[links[0]?.de_id ?? 'mot', 0]]);
    for (let changed = true, guard = 0; changed && guard < 20; guard++) {
      changed = false;
      for (const l of links) {
        if (depth.has(l.de_id) && !depth.has(l.vers_id)) { depth.set(l.vers_id, depth.get(l.de_id)! + 1); changed = true; }
        else if (depth.has(l.vers_id) && !depth.has(l.de_id)) { depth.set(l.de_id, depth.get(l.vers_id)! + 1); changed = true; }
      }
    }
    for (const id of names.keys()) if (!depth.has(id)) depth.set(id, 1);
    const cols = new Map<number, string[]>();
    for (const [id, dpt] of depth) cols.set(dpt, [...(cols.get(dpt) ?? []), id]);
    const maxRows = Math.max(...[...cols.values()].map((c) => c.length), 1);
    const nodes = new Map<string, Node>();
    for (const [dpt, ids] of cols) ids.forEach((id, i) => nodes.set(id, {
      id, nom: names.get(id) ?? id, famille: fam.get(id) ?? 'Autre',
      x: 90 + dpt * 190, y: 30 + (i + (maxRows - ids.length) / 2) * 52,
    }));
    return { nodes: [...nodes.values()], links, maxDepth: Math.max(...depth.values()), maxRows };
  });

  protected readonly nodes = computed(() => this.graph().nodes);
  protected readonly width = computed(() => 180 + this.graph().maxDepth * 190);
  protected readonly height = computed(() => 10 + this.graph().maxRows * 52);
  protected readonly edges = computed(() => {
    const byId = new Map(this.graph().nodes.map((n) => [n.id, n]));
    return this.graph().links.flatMap((l) => {
      const a = byId.get(l.de_id), b = byId.get(l.vers_id);
      if (!a || !b) return [];
      const fwd = b.x >= a.x;
      const x1 = a.x + (fwd ? 78 : -78), x2 = b.x + (fwd ? -80 : 80);
      const mid = (x1 + x2) / 2;
      return [{ d: `M${x1},${a.y} C${mid},${a.y} ${mid},${b.y} ${x2},${b.y}`, mx: mid, my: (a.y + b.y) / 2, relation: l.relation }];
    });
  });

  protected short(s: string): string { return s.length > 24 ? s.slice(0, 23) + '…' : s; }

  protected async click(n: Node): Promise<void> {
    if (n.id === 'zones') { const z = this.data().zones[0]; if (z) this.zone.emit(z.code_zone); return; }
    if (n.id === 'mot' || this.busy()) return;
    this.busy.set(n.id);
    try {
      const g = await this.afifa.voisins(n.id, this.data().langue || this.i18n.lang(), 8);
      this.extra.update((x) => ({
        noeuds: [...x.noeuds, ...g.noeuds.filter((e) => !x.noeuds.some((y) => y.id === e.id))],
        liens: [...x.liens, ...g.liens],
      }));
    } catch { /* graphe indisponible : on garde le dessin actuel */ } finally { this.busy.set(null); }
  }
}
