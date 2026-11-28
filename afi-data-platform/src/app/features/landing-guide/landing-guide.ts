import { Component, computed, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { I18nService } from '../../core/services/i18n.service';
import { TutorialService } from '../../core/services/tutorial.service';


interface GuideStep {
  prefix?: string;
  bold: string;
  body: string;
}

const GUIDE_STEPS: GuideStep[] = [
  {
    prefix: 'Bonjour et bienvenue ! Je suis',
    bold: "Afifa, votre assistante IA de l'AFI",
    body: "Je suis là pour vous accompagner dans votre projet d'investissement industriel en Tunisie, de la recherche du terrain idéal jusqu'à la préparation de votre demande d'affectation.",
  },
  {
    bold: 'Explorez les zones industrielles sur la carte :',
    body: 'Cliquez sur un marqueur ou zoomez sur un gouvernorat pour consulter les lots disponibles, les prix au m² et les avantages de développement régional.',
  },
  {
    bold: 'Vue 3D, indicateurs et itinéraires :',
    body: "Sélectionnez une zone pour afficher ses lots en 3D, comparer les indicateurs ou tracer l'itinéraire vers l'aéroport, le port ou l'autoroute le plus proche.",
  },
  {
    bold: 'Assistance vocale et demande guidée :',
    body: "Ouvrez l'assistant à tout moment pour poser vos questions à l'écrit ou à la voix, et lancez votre demande d'acquisition étape par étape.",
  },
];

@Component({
  selector: 'app-landing-guide',
  imports: [CommonModule],
  template: `
    @if (visible()) {
      <section class="landing-guide" role="region" aria-label="Afifa">
        <div class="landing-content">
          <img class="landing-avatar" src="images/afifa-landing.webp" alt="Afifa" />
          <div class="landing-copy">
            <p class="landing-text">
              @if (current().prefix; as prefix) {
                {{ i18n.tr(prefix) }}
              }
              <strong>{{ i18n.tr(current().bold) }}</strong>{{ current().prefix ? '.' : '' }}
              {{ i18n.tr(current().body) }}
            </p>
            <div class="landing-footer">
              <div class="landing-dots" aria-hidden="true">
                @for (s of steps; track $index) {
                  <span [class.is-active]="$index === stepIndex()"></span>
                }
              </div>
              <div class="landing-actions">
                <button class="landing-skip" type="button" (click)="dismiss(true)">
                  {{ i18n.tr('Passer') }}
                </button>
                @if (stepIndex() > 0) {
                  <button class="landing-prev" type="button" (click)="prev()">
                    <span aria-hidden="true">←</span>
                    <span>{{ i18n.tr('Précédent') }}</span>
                  </button>
                }
                <button class="landing-continue" type="button" (click)="next()">
                  <span>{{ i18n.tr(isLast() ? 'Explorer la carte' : 'Continuer') }}</span>
                  <span aria-hidden="true">{{ isLast() ? '✓' : '→' }}</span>
                </button>
              </div>
            </div>
          </div>
        </div>
      </section>
    }
  `,
})
export class LandingGuide {
  protected readonly i18n = inject(I18nService);
  protected readonly steps = GUIDE_STEPS;
  protected readonly stepIndex = signal(0);
  private readonly tuto = inject(TutorialService);
  protected readonly visible = this.tuto.landingVisible;
  protected readonly current = computed(() => this.steps[this.stepIndex()]);
  protected readonly isLast = computed(() => this.stepIndex() >= this.steps.length - 1);

  protected next(): void {
    if (this.isLast()) {
      this.dismiss(false);
      return;
    }
    this.stepIndex.update((i) => i + 1);
  }

  protected prev(): void {
    this.stepIndex.update((i) => Math.max(0, i - 1));
  }

  /** « Passer » arrête tout ; « Explorer la carte » enchaîne sur la visite des fonctionnalités par Afifa. */
  protected dismiss(skip: boolean): void {
    this.stepIndex.set(0);
    this.tuto.landingDone(skip);
  }
}
