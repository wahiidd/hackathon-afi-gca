import { HttpClient, HttpErrorResponse, HttpHeaders } from '@angular/common/http';
import { Injectable, inject, signal } from '@angular/core';
import { firstValueFrom } from 'rxjs';

/** Portail local (portail/app.py, port 8840) : comptes investisseurs et demandes d'acquisition, en base PostgreSQL. */
export const PORTAIL = '/api/portail';
const JETON = 'afi-portail-jeton';

export interface Profil { prenom: string; nom: string; email: string; telephone: string; cin: string; societes: Array<{ name: string; rne: string; sector: string }> }
export interface DemandeResume { reference: string; statut: string; soumise_le: string; code_zone: string | null; zone_nom: string | null; lot_num: string | null; projet: string | null; motif: string | null }
export interface Moi { id: string; profil: Profil; cree_le: string; demandes: DemandeResume[] }
export interface CompteAdmin { id: string; email_masque: string; initiales: string; cree_le: string; derniere_connexion: string | null; nb_connexions: number; actif: boolean; demandes: number }
export interface DemandeAdmin {
  reference: string; statut: string; soumise_le: string; demandeur_type: string; demandeur_masque: string; code_zone: string | null;
  zone_nom: string | null; gouvernorat: string | null; lot_num: string | null; surface_m2: number | null; projet: string | null;
  type_acquisition: string | null; motif: string | null; traitee_le: string | null; avec_compte: boolean;
  dossier: { projet: Record<string, unknown>; financement: Record<string, unknown>; lot: Record<string, unknown>; pieces: Array<{ type: string; nom: string }> };
  historique: Array<{ status: string; at: string; motif?: string | null }>;
}

export class PortailError extends Error {
  constructor(readonly status: number, message: string) { super(message); }
}

@Injectable({ providedIn: 'root' })
export class PortailService {
  private readonly http = inject(HttpClient);
  readonly jeton = signal<string | null>(this.lireJeton());

  private lireJeton(): string | null { try { return localStorage.getItem(JETON); } catch { return null; } }
  setJeton(j: string | null): void {
    this.jeton.set(j);
    try { j ? localStorage.setItem(JETON, j) : localStorage.removeItem(JETON); } catch { /* ignoré */ }
  }

  /** Appel au portail ; auth = jeton de l'investisseur (par défaut) ou mot de passe de l'espace agent. */
  async call<T>(path: string, method: 'GET' | 'POST' | 'PUT' | 'DELETE' = 'GET', body?: unknown, auth?: string | null): Promise<T> {
    const token = auth === undefined ? this.jeton() : auth;
    const headers = token ? new HttpHeaders({ Authorization: `Bearer ${token}` }) : undefined;
    try {
      return await firstValueFrom(this.http.request<T>(method, PORTAIL + path, { body, headers }));
    } catch (e) {
      if (e instanceof HttpErrorResponse) {
        const detail = typeof e.error?.detail === 'string' ? e.error.detail : null;
        if (e.status === 0 || e.status >= 502) throw new PortailError(e.status, 'Le service des comptes ne répond pas (portail, port 8840).');
        throw new PortailError(e.status, detail ?? 'Erreur du service des comptes.');
      }
      throw e;
    }
  }
}
