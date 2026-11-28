import { Component, OnInit, computed, inject } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { I18nService } from '../../../core/services/i18n.service';
import { AcquisitionService } from '../services/acquisition.service';
import { INFRA_LABELS, InfraNeed, NATURE_LABELS } from '../models/acquisition.model';
import { ERROR_MESSAGES } from '../models/acquisition.validators';

/** Étape 3 : le projet industriel. */
@Component({
  selector: 'app-acq-project',
  imports: [ReactiveFormsModule],
  template: `
    <form [formGroup]="form" class="acq-form" (submit)="$event.preventDefault()">
      <div class="acq-grid">
        <label class="acq-field wide"><span>{{ i18n.tr('Nom du projet') }} <em>*</em></span><input formControlName="name">
          @if (err('name'); as e) { <small class="acq-err">{{ i18n.tr(e) }}</small> }</label>
        <label class="acq-field"><span>{{ i18n.tr('Nature du projet') }} <em>*</em></span>
          <select formControlName="nature"><option value="">{{ i18n.tr('— Choisir —') }}</option>
            @for (n of natures; track n[0]) { <option [value]="n[0]">{{ i18n.tr(n[1]) }}</option> }</select>
          @if (err('nature'); as e) { <small class="acq-err">{{ i18n.tr(e) }}</small> }</label>
        <label class="acq-field"><span>{{ i18n.tr('Secteur d’activité') }} <em>*</em></span><input formControlName="sector" [placeholder]="i18n.tr('ex. agroalimentaire, plasturgie')">
          @if (err('sector'); as e) { <small class="acq-err">{{ i18n.tr(e) }}</small> }</label>
        <label class="acq-field wide"><span>{{ i18n.tr('Activité principale') }} <em>*</em></span><input formControlName="mainActivity" [placeholder]="i18n.tr('ex. fabrication d’emballages en carton')">
          @if (err('mainActivity'); as e) { <small class="acq-err">{{ i18n.tr(e) }}</small> }</label>
        <label class="acq-field wide"><span>{{ i18n.tr('Description détaillée du projet') }} <em>*</em></span>
          <textarea rows="4" formControlName="description"></textarea>
          @if (err('description'); as e) { <small class="acq-err">{{ i18n.tr(e) }}</small> }
          @else { <small class="acq-hint">{{ i18n.tr('Procédé, produits, clients visés… (30 caractères minimum)') }} · {{ form.value.description?.length ?? 0 }}</small> }</label>
        <label class="acq-field wide"><span>{{ i18n.tr('Objectifs du projet') }}</span><textarea rows="2" formControlName="objectives"></textarea></label>
        <label class="acq-field"><span>{{ i18n.tr('Superficie nécessaire (m²)') }}</span><input type="number" min="0" formControlName="requiredArea"></label>
        <label class="acq-field"><span>{{ i18n.tr('Budget prévisionnel du projet (TND)') }}</span><input type="number" min="0" formControlName="budget"></label>
        <label class="acq-field"><span>{{ i18n.tr('Source de financement') }}</span><input formControlName="fundingSource" [placeholder]="i18n.tr('fonds propres, crédit bancaire…')"></label>
        <label class="acq-field"><span>{{ i18n.tr('Emplois directs prévus') }} <em>*</em></span><input type="number" min="0" formControlName="directJobs">
          @if (err('directJobs'); as e) { <small class="acq-err">{{ i18n.tr(e) }}</small> }</label>
        <label class="acq-field"><span>{{ i18n.tr('Emplois indirects prévus') }}</span><input type="number" min="0" formControlName="indirectJobs"></label>
        <label class="acq-field"><span>{{ i18n.tr('Date prévisionnelle de démarrage') }} <em>*</em></span><input type="date" formControlName="startDate">
          @if (err('startDate'); as e) { <small class="acq-err">{{ i18n.tr(e) }}</small> }</label>
      </div>
      <fieldset class="acq-checks">
        <legend>{{ i18n.tr('Besoins en infrastructures') }}</legend>
        @for (k of infraKeys; track k) {
          <label class="acq-check"><input type="checkbox" [checked]="hasInfra(k)" (change)="toggleInfra(k)"> {{ i18n.tr(infraLabels[k]) }}</label>
        }
        @if (hasInfra('autre')) { <input class="acq-other" formControlName="infraOther" [placeholder]="i18n.tr('Précisez')"> }
      </fieldset>
    </form>
  `,
})
export class ProjectStep implements OnInit {
  protected readonly i18n = inject(I18nService);
  protected readonly acq = inject(AcquisitionService);
  private readonly fb = inject(FormBuilder);
  protected readonly natures = Object.entries(NATURE_LABELS);
  protected readonly infraLabels = INFRA_LABELS;
  protected readonly infraKeys = Object.keys(INFRA_LABELS) as InfraNeed[];
  private readonly showAll = computed(() => this.acq.attempted().has(2));

  protected readonly form = this.fb.group({
    name: ['', Validators.required], nature: ['', Validators.required], sector: ['', Validators.required],
    mainActivity: ['', Validators.required], description: ['', [Validators.required, Validators.minLength(30)]], objectives: [''],
    requiredArea: [null as number | null], budget: [null as number | null], fundingSource: [''],
    directJobs: [null as number | null, [Validators.required, Validators.min(0)]], indirectJobs: [null as number | null],
    startDate: ['', Validators.required], infraOther: [''],
  });

  constructor() {
    this.form.valueChanges.pipe(takeUntilDestroyed()).subscribe((v) => this.acq.patchProject(v as never));
  }

  ngOnInit(): void { this.form.patchValue(this.acq.draft().project as never, { emitEvent: false }); }

  protected hasInfra(k: InfraNeed): boolean { return this.acq.draft().project.infra.includes(k); }
  protected toggleInfra(k: InfraNeed): void {
    const cur = this.acq.draft().project.infra;
    this.acq.patchProject({ infra: cur.includes(k) ? cur.filter((x) => x !== k) : [...cur, k] });
  }

  protected err(name: string): string | null {
    const c = this.form.get(name);
    if (!c || c.valid || !(c.touched || this.showAll())) return null;
    const key = Object.keys(c.errors ?? {})[0];
    return key === 'minlength' ? 'Description trop courte (30 caractères minimum).' : ERROR_MESSAGES[key] ?? ERROR_MESSAGES['required'];
  }
}
