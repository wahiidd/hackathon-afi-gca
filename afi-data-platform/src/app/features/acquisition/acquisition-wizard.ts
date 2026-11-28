import { Component, computed, inject } from '@angular/core';
import { DatePipe, DecimalPipe } from '@angular/common';
import { I18nService } from '../../core/services/i18n.service';
import { UiStateService } from '../../core/services/ui-state.service';
import { AcquisitionService } from './services/acquisition.service';
import { STATUS_LABELS, STEPS } from './models/acquisition.model';
import { ApplicantStep } from './components/applicant-step';
import { TerrainStep } from './components/terrain-step';
import { ProjectStep } from './components/project-step';
import { FinanceStep } from './components/finance-step';
import { DocumentsStep } from './components/documents-step';
import { ReviewStep } from './components/review-step';
import { RequestConfirmation } from './components/request-confirmation';

/** Page « Demande d'acquisition » : parcours en 6 étapes + confirmation, sur le dossier partagé avec l'assistant. */
@Component({
  selector: 'app-acquisition-wizard',
  imports: [DatePipe, DecimalPipe, ApplicantStep, TerrainStep, ProjectStep, FinanceStep, DocumentsStep, ReviewStep, RequestConfirmation],
  template: `
    <div class="acq-page">
      <div class="acq-main">
        @if (acq.submitted(); as r) {
          <app-acq-confirmation [req]="r" />
          <div class="acq-actions no-print"><button class="pill" type="button" (click)="acq.reset()">{{ i18n.tr('Nouvelle demande') }}</button></div>
        } @else {
          <header class="acq-head">
            <div>
              <span class="eyebrow">{{ i18n.tr('Agence Foncière Industrielle') }}</span>
              <h2>{{ i18n.tr('Demande d’acquisition d’un terrain industriel') }}</h2>
            </div>
            <div class="acq-head-actions">
              <button class="pill" type="button" (click)="askAssistant()">{{ i18n.tr('Me faire aider par Afifa') }}</button>
              @if (acq.started()) { <button class="pill" type="button" (click)="restart()">{{ i18n.tr('Recommencer') }}</button> }
            </div>
          </header>

          @if (acq.draft().lot; as l) {
            <p class="acq-banner">{{ i18n.tr('Lot {n}', { n: l.lotNum }) }} · {{ l.zoneName }} ({{ l.governorate }})
              @if (l.areaM2) { · {{ l.areaM2 | number:'1.0-0' }} m² }
              <button type="button" class="link-btn" (click)="acq.goTo(1)">{{ i18n.tr('Modifier') }}</button></p>
          }

          <ol class="acq-steps" [attr.aria-label]="i18n.tr('Étapes de la demande')">
            @for (s of steps; track $index) {
              <li [class.on]="acq.step() === $index" [class.done]="$index < acq.step() && !acq.errors($index).length">
                <button type="button" [disabled]="$index > maxReachable()" (click)="acq.goTo($index)">
                  <i>{{ $index < acq.step() && !acq.errors($index).length ? '✓' : $index + 1 }}</i><span>{{ i18n.tr(s) }}</span>
                </button>
              </li>
            }
          </ol>
          <div class="acq-bar"><i [style.width.%]="(acq.step() / (steps.length - 1)) * 100"></i></div>

          <section class="acq-card">
            @switch (acq.step()) {
              @case (0) { <app-acq-applicant /> }
              @case (1) { <app-acq-terrain /> }
              @case (2) { <app-acq-project /> }
              @case (3) { <app-acq-finance /> }
              @case (4) { <app-acq-documents /> }
              @case (5) { <app-acq-review /> }
            }

            @if (acq.attempted().has(acq.step()) && acq.errors(acq.step()).length) {
              <div class="acq-err-box" role="alert">
                <b>{{ i18n.tr('À compléter avant de continuer :') }}</b>
                <ul>@for (e of acq.errors(acq.step()); track e) { <li>{{ i18n.tr(e) }}</li> }</ul>
              </div>
            }
          </section>

          <nav class="acq-nav">
            <button class="pill" type="button" [disabled]="acq.step() === 0" (click)="acq.goTo(acq.step() - 1)">← {{ i18n.tr('Précédent') }}</button>
            <small>{{ i18n.tr('Brouillon enregistré automatiquement dans cet onglet.') }}</small>
            @if (acq.step() < steps.length - 1) {
              <button class="pill primary" type="button" (click)="acq.next()">{{ i18n.tr('Suivant') }} →</button>
            } @else {
              <button class="pill primary" type="button" [disabled]="acq.submitting()" (click)="acq.submit()">
                {{ i18n.tr(acq.submitting() ? 'Envoi en cours…' : 'Confirmer et envoyer ma demande') }}</button>
              @if (acq.submitError()) { <p class="acq-err" role="alert">{{ i18n.tr(acq.submitError()) }}</p> }
            }
          </nav>
        }
      </div>

      @if (acq.requests().length) {
        <aside class="acq-side no-print">
          <h4>{{ i18n.tr('Mes demandes') }}</h4>
          @for (r of acq.requests(); track r.reference) {
            <button type="button" class="acq-req" (click)="acq.submitted.set(r)">
              <b>{{ r.reference }}</b>
              <span>{{ i18n.tr('Lot {n}', { n: r.lot.lotNum }) }} · {{ r.lot.zoneName }}</span>
              <small>{{ r.submittedAt | date:'d MMM y' }} · <em>{{ i18n.tr(statusLabels[r.status]) }}</em></small>
            </button>
          }
        </aside>
      }
    </div>
  `,
})
export class AcquisitionWizard {
  protected readonly i18n = inject(I18nService);
  protected readonly acq = inject(AcquisitionService);
  private readonly ui = inject(UiStateService);
  protected readonly steps = STEPS;
  protected readonly statusLabels = STATUS_LABELS;
  /** On peut revenir à toute étape déjà atteinte, et aller jusqu'à la première étape incomplète. */
  protected readonly maxReachable = computed(() => { this.acq.draft(); return Math.max(this.acq.step(), this.acq.firstIncompleteStep()); });

  protected askAssistant(): void {
    this.ui.assistantRequest.update((n) => n + 1);
    this.ui.tab.set('afifa');
  }

  protected restart(): void {
    if (confirm(this.i18n.tr('Effacer le brouillon et recommencer ?'))) this.acq.reset();
  }
}
