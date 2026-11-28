import { Component, OnInit, computed, inject } from '@angular/core';
import { DecimalPipe } from '@angular/common';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { I18nService } from '../../../core/services/i18n.service';
import { AcquisitionService } from '../services/acquisition.service';
import { ERROR_MESSAGES } from '../models/acquisition.validators';

/**
 * Étape 4 : financement et modalité d'acquisition.
 * La modalité n'est pas choisie librement : elle découle du lot (vente directe ou enchère publiée par l'AFI).
 */
@Component({
  selector: 'app-acq-finance',
  imports: [ReactiveFormsModule, DecimalPipe],
  template: `
    <form [formGroup]="form" class="acq-form" (submit)="$event.preventDefault()">
      <div class="acq-grid">
        <label class="acq-field"><span>{{ i18n.tr('Budget total prévu pour l’acquisition (TND)') }} <em>*</em></span>
          <input type="number" min="0" formControlName="acquisitionBudget">
          @if (err('acquisitionBudget'); as e) { <small class="acq-err">{{ i18n.tr(e) }}</small> }</label>
        <div class="acq-field"><span>{{ i18n.tr('Prix du terrain estimé') }}</span>
          <output class="acq-out">{{ lot()?.indicativePrice ? '≈ ' + (lot()!.indicativePrice! | number:'1.0-0') + ' ' + i18n.tr('TND') : i18n.tr('Non publié') }}</output>
          <small class="acq-hint">{{ i18n.tr('Prix de la zone × surface, indicatif.') }}</small></div>
        <label class="acq-field"><span>{{ i18n.tr('Mode de financement') }} <em>*</em></span>
          <select formControlName="fundingMode"><option value="">{{ i18n.tr('— Choisir —') }}</option>
            @for (m of modes; track m) { <option [value]="m">{{ i18n.tr(m) }}</option> }</select>
          @if (err('fundingMode'); as e) { <small class="acq-err">{{ i18n.tr(e) }}</small> }</label>
        <label class="acq-field"><span>{{ i18n.tr('Capacité financière') }}</span>
          <input formControlName="financialCapacity" [placeholder]="i18n.tr('ex. fonds propres disponibles, accord bancaire…')"></label>
      </div>

      <section class="acq-block">
        <h4>{{ i18n.tr('Type d’acquisition') }}</h4>
        @if (!lot()) {
          <p class="acq-empty">{{ i18n.tr('Choisissez d’abord un lot (étape Terrain).') }}</p>
        } @else if (lot()!.atAuction) {
          <p><span class="chip chip-auction">{{ i18n.tr('Participation à une vente aux enchères') }}</span></p>
          <p class="acq-hint">{{ i18n.tr('Ce lot est publié aux enchères par l’AFI : la garantie et le calendrier sont indiqués dans la page Enchères.') }}</p>
        } @else {
          <p><span class="chip chip-free">{{ i18n.tr('Acquisition par vente directe') }}</span></p>
          <p class="acq-hint">{{ i18n.tr('Lot disponible à la vente directe selon les données de l’AFI. Aucune autre procédure n’est publiée pour ce lot.') }}</p>
        }
        @if (lot()?.regionalDev) {
          <p class="acq-note">ℹ️ {{ i18n.tr('Zone de développement régional : des avantages peuvent s’appliquer. Taux et conditions à confirmer par l’AFI, aucun avantage n’est appliqué ici.') }}</p>
        }
      </section>
    </form>
  `,
})
export class FinanceStep implements OnInit {
  protected readonly i18n = inject(I18nService);
  protected readonly acq = inject(AcquisitionService);
  private readonly fb = inject(FormBuilder);
  protected readonly lot = computed(() => this.acq.draft().lot);
  protected readonly modes = ['Fonds propres', 'Crédit bancaire', 'Fonds propres et crédit', 'Leasing', 'Autre'];
  private readonly showAll = computed(() => this.acq.attempted().has(3));

  protected readonly form = this.fb.group({
    acquisitionBudget: [null as number | null, [Validators.required, Validators.min(1)]],
    fundingMode: ['', Validators.required],
    financialCapacity: [''],
  });

  constructor() {
    this.form.valueChanges.pipe(takeUntilDestroyed()).subscribe((v) => this.acq.patchFinance(v as never));
  }

  ngOnInit(): void { this.form.patchValue(this.acq.draft().finance as never, { emitEvent: false }); }

  protected err(name: string): string | null {
    const c = this.form.get(name);
    if (!c || c.valid || !(c.touched || this.showAll())) return null;
    const key = Object.keys(c.errors ?? {})[0];
    return ERROR_MESSAGES[key] ?? ERROR_MESSAGES['required'];
  }
}
