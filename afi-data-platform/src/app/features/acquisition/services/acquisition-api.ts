import { Injectable, inject } from '@angular/core';
import { PortailService } from '../../../core/services/portail.service';
import { AcquisitionDraft, AcquisitionRequest, RequestStatus } from '../models/acquisition.model';

/**
 * Point d'entrée « serveur » des demandes : le portail local (portail/app.py) les enregistre en base PostgreSQL,
 * identité du demandeur chiffrée. L'agent AFI les traite dans l'espace agent (acceptée, refusée, compléments).
 * Le navigateur garde la liste de SES références pour le suivi ; le statut vient toujours du portail.
 */
const KEY = 'afi-acquisition-requests-v2';

interface Reponse { reference: string; submittedAt: string; status: RequestStatus; history: Array<{ status: RequestStatus; at: string }> }
interface Suivi { reference: string; statut: RequestStatus; historique: Array<{ status: RequestStatus; at: string; motif?: string | null }>; motif: string | null }

@Injectable({ providedIn: 'root' })
export class AcquisitionApi {
  private readonly portail = inject(PortailService);

  list(): AcquisitionRequest[] {
    try { return JSON.parse(localStorage.getItem(KEY) ?? '[]'); } catch { return []; }
  }

  async submit(d: AcquisitionDraft): Promise<AcquisitionRequest> {
    if (!d.lot) throw new Error('Aucun lot sélectionné.');
    // Le portail ne reçoit pas les fichiers eux-mêmes : seulement leurs noms (les pièces sont remises à l'AFI).
    const body = { ...d, documents: d.documents.map((x) => ({ type: x.type, fileName: x.fileName })) };
    const r = await this.portail.call<Reponse>('/demandes', 'POST', body);
    const a = d.applicant;
    const req: AcquisitionRequest = {
      reference: r.reference, submittedAt: r.submittedAt, status: r.status, history: r.history,
      applicantName: a.type === 'morale' ? a.companyName : `${a.firstName} ${a.lastName}`.trim(),
      applicantType: a.type === 'morale' ? 'morale' : 'physique',
      lot: d.lot, projectName: d.project.name, acquisitionType: d.finance.acquisitionType,
      documents: d.documents.map((x) => ({ type: x.type, fileName: x.fileName })),
    };
    this.store([req, ...this.list()]);
    return req;
  }

  /** Relit le statut de chaque demande auprès du portail (décision de l'agent AFI, motif). */
  async refresh(): Promise<AcquisitionRequest[]> {
    const list = this.list();
    const updated = await Promise.all(list.map(async (r) => {
      try {
        const s = await this.portail.call<Suivi>('/demandes/' + encodeURIComponent(r.reference), 'GET', undefined, null);
        return { ...r, status: s.statut, history: s.historique, motif: s.motif } as AcquisitionRequest;
      } catch { return r; }
    }));
    this.store(updated);
    return updated;
  }

  private store(all: AcquisitionRequest[]): void {
    try { localStorage.setItem(KEY, JSON.stringify(all)); } catch { /* stockage plein */ }
  }
}
