import { Component, computed, inject, input } from '@angular/core';
import { DatePipe, DecimalPipe } from '@angular/common';
import { I18nService } from '../../../core/services/i18n.service';
import { AccountService } from '../../../core/services/account.service';
import { AcquisitionRequest, DOC_LABELS, RequestStatus, STATUS_LABELS } from '../models/acquisition.model';

/** Étape 7 : confirmation et suivi. Le statut vient du « serveur » (ici la démonstration), l'utilisateur ne peut pas le changer. */
@Component({
  selector: 'app-acq-confirmation',
  imports: [DatePipe, DecimalPipe],
  template: `
    @let r = req();
    <section class="acq-confirm acq-print">
      <div class="acq-ok">✓</div>
      <h2>{{ i18n.tr('Votre demande a bien été enregistrée') }}</h2>
      <p class="acq-demo-tag">{{ i18n.tr('Démonstration : la demande n’a pas été transmise à l’AFI.') }}</p>
      <dl class="acq-dl">
        <dt>{{ i18n.tr('Numéro de la demande') }}</dt><dd><b class="acq-ref">{{ r.reference }}</b></dd>
        <dt>{{ i18n.tr('Date de soumission') }}</dt><dd>{{ r.submittedAt | date:'d MMM y, HH:mm' }}</dd>
        <dt>{{ i18n.tr('Demandeur') }}</dt><dd>{{ r.applicantName }} · {{ i18n.tr(r.applicantType === 'morale' ? 'Personne morale' : 'Personne physique') }}</dd>
        <dt>{{ i18n.tr('Terrain demandé') }}</dt><dd>{{ i18n.tr('Lot {n}', { n: r.lot.lotNum }) }} · {{ r.lot.zoneName }} ({{ r.lot.governorate }})
          @if (r.lot.areaM2) { · {{ r.lot.areaM2 | number:'1.0-0' }} m² }</dd>
        <dt>{{ i18n.tr('Projet') }}</dt><dd>{{ r.projectName }}</dd>
        <dt>{{ i18n.tr('Procédure') }}</dt><dd>{{ i18n.tr(r.acquisitionType === 'enchere' ? 'Participation à une vente aux enchères' : 'Acquisition par vente directe') }}</dd>
        <dt>{{ i18n.tr('Pièces jointes') }}</dt><dd>{{ docs() }}</dd>
      </dl>

      <h4>{{ i18n.tr('Suivi de la demande') }}</h4>
      <ol class="acq-timeline">
        @for (s of flow; track s) {
          <li [class.done]="reached(s)" [class.now]="r.status === s">
            <i></i><span>{{ i18n.tr(labels[s]) }}</span>
            @if (at(s); as t) { <small>{{ t | date:'d MMM, HH:mm' }}</small> }
          </li>
        }
      </ol>
      <p class="fine">{{ i18n.tr('Issues possibles après l’étude : acceptée, refusée ou clôturée. Le statut est mis à jour par l’AFI uniquement.') }}</p>
    </section>
    <div class="acq-actions no-print">
      <button class="pill" type="button" (click)="print()">🖨 {{ i18n.tr('Imprimer l’accusé de réception') }}</button>
      <button class="pill primary" type="button" (click)="account.show()">{{ i18n.tr('Suivre dans mon espace') }}</button>
    </div>
  `,
})
export class RequestConfirmation {
  readonly req = input.required<AcquisitionRequest>();
  protected readonly i18n = inject(I18nService);
  protected readonly account = inject(AccountService);
  protected readonly labels = STATUS_LABELS;
  protected readonly flow: RequestStatus[] = ['soumise', 'en_attente', 'en_etude', 'complements', 'acceptee'];
  protected readonly docs = computed(() => this.req().documents.map((d) => this.i18n.tr(DOC_LABELS[d.type])).join(', '));

  protected at(s: RequestStatus): string | null { return this.req().history.find((h) => h.status === s)?.at ?? null; }
  protected reached(s: RequestStatus): boolean { return !!this.at(s); }
  protected print(): void { window.print(); }
}
