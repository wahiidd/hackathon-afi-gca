import { Component, OnInit, computed, inject } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { I18nService } from '../../../core/services/i18n.service';
import { AcquisitionService } from '../services/acquisition.service';
import { LEGAL_FORMS } from '../models/acquisition.model';
import { ERROR_MESSAGES, fieldValidator, isCin, isEmail, isPastDate, isPhone, isRne } from '../models/acquisition.validators';

/** Étape 1 : identification du demandeur (personne physique ou morale). */
@Component({
  selector: 'app-acq-applicant',
  imports: [ReactiveFormsModule],
  template: `
    <form [formGroup]="form" class="acq-form" (submit)="$event.preventDefault()">
      <fieldset class="acq-type">
        <legend>{{ i18n.tr('Vous êtes :') }}</legend>
        <label class="acq-type-card" [class.on]="form.value.type === 'physique'">
          <input type="radio" formControlName="type" value="physique">
          <span class="acq-type-ico">👤</span><b>{{ i18n.tr('Personne physique') }}</b><small>{{ i18n.tr('Investisseur individuel, artisan') }}</small>
        </label>
        <label class="acq-type-card" [class.on]="form.value.type === 'morale'">
          <input type="radio" formControlName="type" value="morale">
          <span class="acq-type-ico">🏢</span><b>{{ i18n.tr('Personne morale') }}</b><small>{{ i18n.tr('Entreprise, société') }}</small>
        </label>
      </fieldset>

      @if (form.value.type === 'physique') {
        <div class="acq-grid">
          @for (f of physique; track f.name) {
            <label class="acq-field" [class.wide]="f.wide">
              <span>{{ i18n.tr(f.label) }} <em>*</em></span>
              @if (f.name === 'governorate') {
                <select [formControlName]="f.name">
                  <option value="">{{ i18n.tr('— Choisir —') }}</option>
                  @for (g of acq.governorates(); track g) { <option [value]="g">{{ g }}</option> }
                </select>
              } @else {
                <input [type]="f.type ?? 'text'" [formControlName]="f.name" [attr.placeholder]="f.ph ?? null" [attr.inputmode]="f.mode ?? null" [attr.autocomplete]="f.ac ?? null">
              }
              @if (err(f.name); as e) { <small class="acq-err">{{ i18n.tr(e) }}</small> } @else if (f.hint) { <small class="acq-hint">{{ i18n.tr(f.hint) }}</small> }
            </label>
          }
        </div>
      } @else if (form.value.type === 'morale') {
        <div class="acq-grid">
          @for (f of morale; track f.name) {
            <label class="acq-field" [class.wide]="f.wide">
              <span>{{ i18n.tr(f.label) }} @if (!f.optional) { <em>*</em> }</span>
              @if (f.name === 'legalForm') {
                <select formControlName="legalForm">
                  <option value="">{{ i18n.tr('— Choisir —') }}</option>
                  @for (l of legalForms; track l) { <option [value]="l">{{ i18n.tr(l) }}</option> }
                </select>
              } @else {
                <input [type]="f.type ?? 'text'" [formControlName]="f.name" [attr.placeholder]="f.ph ?? null" [attr.inputmode]="f.mode ?? null">
              }
              @if (err(f.name); as e) { <small class="acq-err">{{ i18n.tr(e) }}</small> } @else if (f.hint) { <small class="acq-hint">{{ i18n.tr(f.hint) }}</small> }
            </label>
          }
        </div>
      } @else {
        <p class="acq-empty">{{ i18n.tr('Choisissez votre type de demandeur pour afficher les champs correspondants.') }}</p>
      }
    </form>
  `,
})
export class ApplicantStep implements OnInit {
  protected readonly i18n = inject(I18nService);
  protected readonly acq = inject(AcquisitionService);
  private readonly fb = inject(FormBuilder);
  protected readonly legalForms = LEGAL_FORMS;
  private readonly showAll = computed(() => this.acq.attempted().has(0));

  protected readonly form = this.fb.nonNullable.group({
    type: [''],
    lastName: ['', Validators.required], firstName: ['', Validators.required],
    cin: ['', [Validators.required, fieldValidator(isCin, 'cin')]], cinDate: ['', [Validators.required, fieldValidator(isPastDate, 'pastDate')]],
    address: ['', Validators.required], governorate: ['', Validators.required],
    phone: ['', [Validators.required, fieldValidator(isPhone, 'phone')]], email: ['', [Validators.required, fieldValidator(isEmail, 'email')]],
    companyName: ['', Validators.required], legalForm: ['', Validators.required], taxId: [''],
    rne: ['', [Validators.required, fieldValidator(isRne, 'rne')]], hqAddress: ['', Validators.required],
    repLastName: ['', Validators.required], repFirstName: ['', Validators.required],
    repCin: ['', [Validators.required, fieldValidator(isCin, 'cin')]], repCinDate: ['', [Validators.required, fieldValidator(isPastDate, 'pastDate')]],
    companyPhone: ['', [Validators.required, fieldValidator(isPhone, 'phone')]], companyEmail: ['', [Validators.required, fieldValidator(isEmail, 'email')]],
  });

  protected readonly physique: Field[] = [
    { name: 'lastName', label: 'Nom', ac: 'family-name' },
    { name: 'firstName', label: 'Prénom', ac: 'given-name' },
    { name: 'cin', label: 'Numéro de CIN', ph: '01234567', mode: 'numeric', hint: '8 chiffres, comme sur la carte d’identité.' },
    { name: 'cinDate', label: 'Date de délivrance de la CIN', type: 'date' },
    { name: 'address', label: 'Adresse personnelle', wide: true, ac: 'street-address' },
    { name: 'governorate', label: 'Gouvernorat de résidence' },
    { name: 'phone', label: 'Téléphone', type: 'tel', ph: '+216 20 123 456', ac: 'tel' },
    { name: 'email', label: 'Adresse e-mail', type: 'email', ac: 'email', wide: true },
  ];
  protected readonly morale: Field[] = [
    { name: 'companyName', label: 'Raison sociale', wide: true },
    { name: 'legalForm', label: 'Forme juridique' },
    { name: 'rne', label: 'Numéro RNE', ph: '1234567A', hint: 'Identifiant unique au Registre national des entreprises.' },
    { name: 'taxId', label: 'Identifiant fiscal (si différent)', optional: true, hint: 'Matricule fiscal, facultatif.' },
    { name: 'hqAddress', label: 'Adresse du siège social', wide: true },
    { name: 'repLastName', label: 'Nom du représentant légal' },
    { name: 'repFirstName', label: 'Prénom du représentant légal' },
    { name: 'repCin', label: 'CIN du représentant légal', ph: '01234567', mode: 'numeric' },
    { name: 'repCinDate', label: 'Date de délivrance de la CIN', type: 'date' },
    { name: 'companyPhone', label: 'Téléphone de l’entreprise', type: 'tel', ph: '+216 71 123 456' },
    { name: 'companyEmail', label: 'E-mail professionnel', type: 'email' },
  ];

  constructor() {
    this.form.valueChanges.pipe(takeUntilDestroyed()).subscribe((v) => this.acq.patchApplicant(v as never));
  }

  ngOnInit(): void {
    this.form.patchValue(this.acq.draft().applicant, { emitEvent: false });
  }

  protected err(name: string): string | null {
    const c = this.form.get(name);
    if (!c || c.valid || !(c.touched || this.showAll())) return null;
    const key = Object.keys(c.errors ?? {})[0];
    return ERROR_MESSAGES[key] ?? ERROR_MESSAGES['required'];
  }
}

interface Field { name: string; label: string; type?: string; ph?: string; hint?: string; wide?: boolean; mode?: string; ac?: string; optional?: boolean }
