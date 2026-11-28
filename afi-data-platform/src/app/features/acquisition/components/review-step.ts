import { Component, computed, inject } from '@angular/core';
import { DatePipe, DecimalPipe } from '@angular/common';
import { I18nService } from '../../../core/services/i18n.service';
import { AcquisitionService } from '../services/acquisition.service';
import { DOC_LABELS, INFRA_LABELS, NATURE_LABELS } from '../models/acquisition.model';

/** Étape 6 : vérification complète, retour possible à chaque section, consentements. */
@Component({
  selector: 'app-acq-review',
  imports: [DecimalPipe, DatePipe],
  template: `
    @let d = acq.draft();
    @let a = d.applicant;
    <section class="acq-recap">
      <header><h3>1. {{ i18n.tr('Demandeur') }}</h3><button class="pill" type="button" (click)="acq.goTo(0)">{{ i18n.tr('Modifier') }}</button></header>
      @if (a.type === 'morale') {
        <dl class="acq-dl">
          <dt>{{ i18n.tr('Raison sociale') }}</dt><dd>{{ a.companyName }} ({{ a.legalForm }})</dd>
          <dt>{{ i18n.tr('Numéro RNE') }}</dt><dd>{{ a.rne }}</dd>
          <dt>{{ i18n.tr('Représentant légal') }}</dt><dd>{{ a.repFirstName }} {{ a.repLastName }} · CIN {{ mask(a.repCin) }}</dd>
          <dt>{{ i18n.tr('Siège social') }}</dt><dd>{{ a.hqAddress }}</dd>
          <dt>{{ i18n.tr('Contact') }}</dt><dd>{{ a.companyPhone }} · {{ a.companyEmail }}</dd>
        </dl>
      } @else {
        <dl class="acq-dl">
          <dt>{{ i18n.tr('Nom et prénom') }}</dt><dd>{{ a.firstName }} {{ a.lastName }}</dd>
          <dt>{{ i18n.tr('Numéro de CIN') }}</dt><dd>{{ mask(a.cin) }} · {{ a.cinDate | date:'d MMM y' }}</dd>
          <dt>{{ i18n.tr('Adresse') }}</dt><dd>{{ a.address }}, {{ a.governorate }}</dd>
          <dt>{{ i18n.tr('Contact') }}</dt><dd>{{ a.phone }} · {{ a.email }}</dd>
        </dl>
      }
    </section>

    <section class="acq-recap">
      <header><h3>2. {{ i18n.tr('Terrain') }}</h3><button class="pill" type="button" (click)="acq.goTo(1)">{{ i18n.tr('Modifier') }}</button></header>
      @if (d.lot; as l) {
        <dl class="acq-dl">
          <dt>{{ i18n.tr('Lot') }}</dt><dd>{{ i18n.tr('Lot {n}', { n: l.lotNum }) }} · {{ l.zoneName }} ({{ l.governorate }})</dd>
          <dt>{{ i18n.tr('Superficie') }}</dt><dd>{{ l.areaM2 ? (l.areaM2 | number:'1.0-0') + ' m²' : '—' }}</dd>
          <dt>{{ i18n.tr('Prix total estimé') }}</dt><dd>{{ l.indicativePrice ? '≈ ' + (l.indicativePrice | number:'1.0-0') + ' ' + i18n.tr('TND') : i18n.tr('Non publié') }}</dd>
        </dl>
      }
    </section>

    <section class="acq-recap">
      <header><h3>3. {{ i18n.tr('Projet') }}</h3><button class="pill" type="button" (click)="acq.goTo(2)">{{ i18n.tr('Modifier') }}</button></header>
      @let p = d.project;
      <dl class="acq-dl">
        <dt>{{ i18n.tr('Nom du projet') }}</dt><dd>{{ p.name }} · {{ p.nature ? i18n.tr(natures[p.nature]) : '' }}</dd>
        <dt>{{ i18n.tr('Activité') }}</dt><dd>{{ p.sector }} — {{ p.mainActivity }}</dd>
        <dt>{{ i18n.tr('Emplois') }}</dt><dd>{{ p.directJobs ?? 0 }} {{ i18n.tr('directs') }} · {{ p.indirectJobs ?? 0 }} {{ i18n.tr('indirects') }}</dd>
        <dt>{{ i18n.tr('Démarrage') }}</dt><dd>{{ p.startDate | date:'MMM y' }}</dd>
        <dt>{{ i18n.tr('Infrastructures') }}</dt><dd>{{ infra() || '—' }}</dd>
      </dl>
      <p class="acq-desc">{{ p.description }}</p>
    </section>

    <section class="acq-recap">
      <header><h3>4. {{ i18n.tr('Financement') }}</h3><button class="pill" type="button" (click)="acq.goTo(3)">{{ i18n.tr('Modifier') }}</button></header>
      <dl class="acq-dl">
        <dt>{{ i18n.tr('Budget d’acquisition') }}</dt><dd>{{ d.finance.acquisitionBudget | number:'1.0-0' }} {{ i18n.tr('TND') }}</dd>
        <dt>{{ i18n.tr('Mode de financement') }}</dt><dd>{{ i18n.tr(d.finance.fundingMode) }}</dd>
        <dt>{{ i18n.tr('Type d’acquisition') }}</dt><dd>{{ i18n.tr(d.finance.acquisitionType === 'enchere' ? 'Participation à une vente aux enchères' : 'Acquisition par vente directe') }}</dd>
      </dl>
    </section>

    <section class="acq-recap">
      <header><h3>5. {{ i18n.tr('Documents') }}</h3><button class="pill" type="button" (click)="acq.goTo(4)">{{ i18n.tr('Modifier') }}</button></header>
      <ul class="acq-doclist">
        @for (x of d.documents; track x.type) { <li>📎 {{ i18n.tr(docLabels[x.type]) }} — {{ x.fileName }}</li> }
      </ul>
    </section>

    <section class="acq-consent">
      <label class="acq-check"><input type="checkbox" [checked]="d.consentAccuracy" (change)="acq.setConsent('consentAccuracy', $any($event.target).checked)">
        {{ i18n.tr('Je certifie l’exactitude des informations fournies.') }}</label>
      <label class="acq-check"><input type="checkbox" [checked]="d.consentTerms" (change)="acq.setConsent('consentTerms', $any($event.target).checked)">
        {{ i18n.tr('J’accepte les conditions d’utilisation et le traitement de mes données personnelles pour l’étude de ma demande (loi organique n° 2004-63).') }}</label>
    </section>
  `,
})
export class ReviewStep {
  protected readonly i18n = inject(I18nService);
  protected readonly acq = inject(AcquisitionService);
  protected readonly natures = NATURE_LABELS as Record<string, string>;
  protected readonly docLabels = DOC_LABELS;
  protected readonly infra = computed(() => {
    const p = this.acq.draft().project;
    return p.infra.map((k) => k === 'autre' && p.infraOther ? p.infraOther : this.i18n.tr(INFRA_LABELS[k])).join(', ');
  });

  /** La CIN n'est jamais affichée en entier. */
  protected mask(v: string): string { return v ? `••••${v.slice(-3)}` : '—'; }
}
