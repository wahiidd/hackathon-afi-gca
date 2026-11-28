import { Injectable } from '@angular/core';
import { AcquisitionDraft, AcquisitionRequest, RequestStatus } from '../models/acquisition.model';

/**
 * Point d'entrée « serveur » des demandes. Aujourd'hui : DÉMONSTRATION, tout reste dans ce navigateur.
 * Pour brancher le vrai backend AFI, remplacer ces méthodes par des appels HTTP ; le reste du module ne change pas.
 * Le statut et la référence sont fixés ici, jamais par l'interface.
 */
const KEY = 'afi-acquisition-requests-v1';

@Injectable({ providedIn: 'root' })
export class AcquisitionApi {
  list(): AcquisitionRequest[] {
    try { return JSON.parse(localStorage.getItem(KEY) ?? '[]'); } catch { return []; }
  }

  async submit(d: AcquisitionDraft): Promise<AcquisitionRequest> {
    await new Promise((r) => setTimeout(r, 900)); // latence simulée
    if (!d.lot) throw new Error('Aucun lot sélectionné.');
    const now = new Date();
    const a = d.applicant;
    const req: AcquisitionRequest = {
      reference: `AFI-DA-${now.getFullYear()}-${String(Date.now()).slice(-6)}`,
      submittedAt: now.toISOString(),
      status: 'en_attente',
      history: [
        { status: 'soumise', at: now.toISOString() },
        { status: 'en_attente', at: now.toISOString() },
      ] as Array<{ status: RequestStatus; at: string }>,
      applicantName: a.type === 'morale' ? a.companyName : `${a.firstName} ${a.lastName}`.trim(),
      applicantType: a.type === 'morale' ? 'morale' : 'physique',
      lot: d.lot,
      projectName: d.project.name,
      acquisitionType: d.finance.acquisitionType,
      // Seuls les noms de fichiers sont gardés : ni CIN, ni pièces, ni coordonnées personnelles.
      documents: d.documents.map((x) => ({ type: x.type, fileName: x.fileName })),
      demo: true,
    };
    const all = [req, ...this.list()];
    try { localStorage.setItem(KEY, JSON.stringify(all)); } catch { /* stockage plein */ }
    return req;
  }
}
