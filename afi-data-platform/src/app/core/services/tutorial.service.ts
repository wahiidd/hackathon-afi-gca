import { Injectable, computed, inject, signal } from '@angular/core';
import { InventoryService } from './inventory.service';
import { MapActionsService } from './map-actions.service';
import { UiStateService, SidebarTab } from './ui-state.service';
import { ZoneFilterService } from './zone-filter.service';

/** Étape du tutoriel : élément mis en lumière, onglet à afficher et action à jouer avant (déclaratif). */
export interface TutorialStep {
  target?: string;               // sélecteur CSS de l'élément mis en lumière (sinon bulle centrée)
  tab?: SidebarTab;
  prepare?: 'reset' | 'zone' | 'zone3d' | 'closeZone';
  title: string;
  text: string;
}

const DONE_KEY = 'afi-tutoriel-v1';
const DEMO_ZONE = '930301'; // Ariana Aéroport : lots, indicateurs et photos disponibles

const STEPS: TutorialStep[] = [
  { tab: 'zones', prepare: 'reset', target: '.float-left', title: 'Recherche et filtres',
    text: 'Choisissez un gouvernorat, une zone ou affinez par prix, surface, commodités et type de vente. Le panneau se replie avec la flèche pour libérer la carte.' },
  { tab: 'zones', target: '.map-card-wrapper', title: 'Les zones sur la carte',
    text: 'Chaque bulle regroupe des zones industrielles : cliquez pour zoomer, puis sur un marqueur pour ouvrir la zone. Seule la Tunisie est détaillée.' },
  { tab: 'zones', prepare: 'zone', target: '.float-left', title: 'La fiche de la zone',
    text: 'Prix au m², lots libres, commodités, règles du cahier des charges, documents : chaque chiffre vient des données de l’AFI, avec sa date.' },
  { tab: 'zones', target: '.mode-switch button:nth-child(2)', title: 'Indicateurs',
    text: 'Ventes, occupation, emplois et transactions de la zone, plus les indicateurs du gouvernorat (INS).' },
  { tab: 'zones', target: '.map-poi-pills', title: 'Itinéraires',
    text: 'Calculez le trajet vers l’aéroport, le port, la gare ou l’autoroute la plus proche, avec la distance et la durée.' },
  { tab: 'zones', prepare: 'zone3d', target: '.mode-switch button:nth-child(3)', title: 'Vue 3D des lots',
    text: 'Les lots s’élèvent en 3D : vert = disponible, rouge = occupé. Cliquez sur un lot pour sa fiche, et appuyez sur la touche I pour afficher ses détails.' },
  { tab: 'zones', target: '.mode-switch button:nth-child(4)', title: 'Survol satellite',
    text: 'Un survol en images satellite, pilotable au clavier comme un drone.' },
  { tab: 'zones', target: '.mode-switch .seg-walk', title: 'Visite à pied',
    text: 'Promenez-vous dans la zone comme dans un jeu, avec une mini-carte (touche M) pour vous téléporter.' },
  { tab: 'zones', prepare: 'closeZone', target: '.nav-acquisition-btn', title: 'Demande d’acquisition',
    text: 'Un parcours guidé en 6 étapes : demandeur, terrain, projet, financement, pièces et vérification. Afifa peut aussi le remplir avec vous.' },
  { tab: 'zones', target: '.nav-auctions-btn:not(.nav-acquisition-btn)', title: 'Ventes aux enchères',
    text: 'Les lots mis aux enchères par l’AFI, avec mise à prix, garantie et calendrier.' },
  { tab: 'zones', target: '.nav-favorites-round', title: 'Favoris',
    text: 'Gardez les zones qui vous intéressent pour les comparer plus tard.' },
  { tab: 'zones', target: '.nav-lang-picker-custom', title: 'Langues',
    text: 'Le site et Afifa parlent français, anglais et arabe.' },
  { tab: 'afifa', target: '.dchat-dock', title: 'Afifa, votre conseillère',
    text: 'Posez vos questions librement : elle répond avec les données de l’AFI, montre les zones sur la carte et garde l’historique de vos conversations.' },
  { tab: 'afifa', target: '.btn-input-mic', title: 'À la voix',
    text: 'Dictez votre question au micro, et faites lire les réponses avec ♫. Tout est traité sur ce poste, rien n’est envoyé à l’extérieur.' },
  { tab: 'zones', target: '.footer-admin-link', title: 'Espace agent AFI',
    text: 'Réservé aux agents : état des sources de données, questions mal comprises et apprentissage d’Afifa.' },
  { tab: 'zones', target: '.nav-help-btn', title: 'Besoin d’aide ?',
    text: 'Relancez ce tutoriel à tout moment avec ce bouton. Bonne exploration !' },
];

/**
 * Tutoriel : didacticiel d'accueil (LandingGuide) puis visite des fonctionnalités par Afifa.
 * Automatique au premier passage (localStorage), relancé par le bouton « Aide » du header.
 */
@Injectable({ providedIn: 'root' })
export class TutorialService {
  private readonly ui = inject(UiStateService);
  private readonly filters = inject(ZoneFilterService);
  private readonly inventory = inject(InventoryService);
  private readonly actions = inject(MapActionsService);

  readonly steps = STEPS;
  readonly landingVisible = signal(!this.isDone());
  readonly index = signal(-1);            // -1 = visite des fonctionnalités inactive
  readonly active = computed(() => this.index() >= 0);
  readonly step = computed(() => (this.index() >= 0 ? STEPS[this.index()] : null));
  /** Incrémenté quand l'étape est prête (onglet ouvert, carte en place) : l'overlay recalcule la cible. */
  readonly ready = signal(0);

  /** Bouton « Aide » : tout reprendre depuis l'accueil. */
  restart(): void {
    this.index.set(-1);
    this.ui.tab.set('zones');
    this.landingVisible.set(true);
  }

  /** Fin du didacticiel d'accueil : on enchaîne sur la visite (sauf si l'utilisateur a choisi « Passer »). */
  landingDone(skip: boolean): void {
    this.landingVisible.set(false);
    if (skip) { this.finish(); return; }
    void this.go(0);
  }

  next(): void { if (this.index() < STEPS.length - 1) void this.go(this.index() + 1); else this.finish(); }
  prev(): void { if (this.index() > 0) void this.go(this.index() - 1); }

  finish(): void {
    this.index.set(-1);
    try { localStorage.setItem(DONE_KEY, '1'); } catch { /* ignoré */ }
    if (this.ui.tab() === 'afifa') this.ui.tab.set('zones');
  }

  private async go(i: number): Promise<void> {
    const s = STEPS[i];
    this.index.set(i);
    if (s.tab && this.ui.tab() !== s.tab) this.ui.tab.set(s.tab);
    if (s.tab === 'zones') this.ui.filtersCollapsed.set(false);
    try {
      if (s.prepare === 'reset' || s.prepare === 'closeZone') { this.filters.clearSelection(); this.actions.reset(); }
      if (s.prepare === 'zone' || s.prepare === 'zone3d') {
        const rec = this.inventory.records().find((r) => r.code === DEMO_ZONE) ?? this.inventory.records().find((r) => r.mapData.availableLots > 0);
        if (rec && this.filters.selected()?.code !== rec.code) this.filters.select(rec);
        if (s.prepare === 'zone3d' && rec) await this.actions.flyToZone(rec.code);
      }
    } catch { /* une action de carte qui échoue ne bloque pas le tutoriel */ }
    await new Promise((r) => setTimeout(r, s.prepare ? 900 : 350));
    if (this.index() === i) this.ready.update((n) => n + 1);
  }

  private isDone(): boolean {
    try { return localStorage.getItem(DONE_KEY) === '1'; } catch { return false; }
  }
}
