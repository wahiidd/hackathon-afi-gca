import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Injectable, inject, signal } from '@angular/core';
import { firstValueFrom, timeout } from 'rxjs';

/**
 * Client du back d'Afifa (gca-agents, port 8810), appelé via le proxy du serveur de dev : /afifa-api → 127.0.0.1:8810.
 * Contrat : gca-agents/afifa/communication/contrat.py (D-BNF11) et le guide « Brancher le front sur le back d'Afifa ».
 * Les chiffres viennent toujours des outils de la plateforme, avec source et date ; le front ne fait qu'afficher.
 */
export const AFIFA_BASE = '/afifa-api';

export interface AfifaHistory { role: 'user' | 'assistant'; content: string }
export interface AfifaElement { id: string; nom: string; famille?: string | null; classe?: string | null }
export interface AfifaLien { de: string; relation: string; vers: string; de_id: string; vers_id: string }
export interface AfifaConseil {
  mot: string; langue: string; concept: AfifaElement; secteurs: AfifaElement[]; organismes: AfifaElement[];
  commodites: AfifaElement[]; zones: Array<{ code_zone: string; nom: string; regional_dev: boolean; proche_de: string[] }>;
  chemin: AfifaLien[]; sources: string[]; requete: string; ontologie: string | null;
}
export interface AfifaGraphe { noeuds: AfifaElement[]; liens: AfifaLien[] }
export interface AfifaEtape {
  n: number;
  cible: { type: 'zone' | 'zones' | 'lot' | 'point' | null; code_zone?: string; codes?: string[]; lot_num?: string } | null;
  camera?: { mode?: string; zoom?: number; inclinaison?: number; duree_ms?: number; position?: [number, number] } | null;
  mise_en_evidence?: Array<{ type: string; id: string; style?: string }>;
  objets?: Array<{ type: string; texte?: string; position?: [number, number] }>;
  note?: string | null; choix?: string[]; avancer?: 'auto' | 'clic' | 'choix';
}
export interface AfifaScore {
  valeur: number; sur: number; niveau: 'faible' | 'favorable' | string; partiel: boolean; eliminatoire?: boolean;
  criteres: Array<{ code: string; points: number; max: number; etat: string; explication: string }>;
  cible?: { code_zone?: string | null; nom?: string | null; note?: string | null };
}
export interface AfifaFait { id: string; valeur: unknown; unite?: string | null; libelle?: string | null; source_id?: string | null; date?: string | null; entite?: string | null }
export interface AfifaReply {
  message: string;
  log_id: string;
  source: 'llm' | 'llm_secours' | 'sans_ia' | 'base_connaissances';
  action?: Record<string, unknown> | null;
  langue: { code: string; ecriture: string; rtl: boolean; confiance: number };
  intention?: string | null;
  criteres?: Record<string, unknown>;
  etapes: AfifaEtape[];
  score?: AfifaScore | null;
  alternatives?: Array<{ code_zone: string; score: number; regional_dev: boolean; raison: string; distance_km?: number | null }>;
  raisonnement?: AfifaConseil | null;
  tableau?: { colonnes: string[]; lignes: string[][] } | null;
  graphique?: { type: string; titre: string; labels: string[]; valeurs: Array<number | null>; unite: string; codes_zone?: string[];
    /** Ligne de référence (le budget du visiteur), source et date des données. */
    reference?: { valeur: number; libelle: string } | null; source?: string | null; date_donnees?: string | null; note?: string | null } | null;
  /** Questions suivantes proposées par Afifa (D-GR5). */
  suggestions?: string[];
  /** Texte à lire et voix à utiliser (D-BF8) ; `note` annonce un repli (dialecte lu avec la voix arabe). */
  voix?: { texte: string; langue: string; voix?: string | null; repli: boolean; note?: string | null } | null;
  faits: AfifaFait[];
  sources: Array<{ source_id?: string | null; citation?: string | null; url?: string | null; date?: string | null; verifie?: boolean | null }>;
  notes: string[];
  verification: { ok: boolean; chiffres_controles: number; rejets: string[] };
  durees_ms?: Record<string, number>;
}

// ---- back-office (D-BF12, D-BF15, D-BF19, D-BF21)
export interface AdminSource {
  id: string; categorie: string | null; etat: string; etat_libelle: string; derniere_lecture: string | null; donnees_du: string | null;
  dernier_echec: string | null; erreur: string | null; prochaine_lecture: string | null; declencheur: string | null; agents: string[];
  relancable: boolean; relance: { demandee_le: string; statut: 'en_cours' | 'terminee' | 'echec'; terminee_le?: string | null; message?: string | null } | null;
}
export interface AdminSources {
  genere_le: string; resume: Record<string, number>; sources: AdminSource[];
  controles_en_echec: Array<{ id: string; description: string | null; gravite: string | null; attendu: unknown; constate: unknown }>;
}
export interface AdminQuestions {
  genere_le: string; total: number; groupes_total: number; par_langue: Record<string, number>;
  groupes: Array<{ question: string; langue: string; dialecte: boolean; motifs: string[]; motifs_libelles: string[]; nombre: number;
    conversations: number; premiere: string; derniere: string; exemples: string[];
    apprentissage: Array<{ id: string; terme: string; cible: string; statut: string; raison: string | null }> }>;
}
export interface AdminAjout {
  id: string; terme: string; cible: { nom?: string; [k: string]: unknown }; similarite: number; conversations: number; langues: string[];
  exemples: string[]; date: string; controles: Array<{ nom: string; ok: boolean; detail: string }>; statut: 'publie' | 'rejete' | 'annule'; annule_le?: string | null;
}
export interface AdminApprentissage { genere_le: string; version: number; resume: Record<string, number>; ajouts: AdminAjout[]; journal: Array<Record<string, unknown>> }

export class AfifaAdminError extends Error {
  constructor(readonly status: number, message: string) { super(message); }
}

@Injectable({ providedIn: 'root' })
export class AfifaService {
  private readonly http = inject(HttpClient);

  /** null = pas encore vérifié ; false = injoignable (on garde alors les réponses par défaut d’Afifa). */
  readonly online = signal<boolean | null>(null);
  private lastCheck = 0;

  /** Vérifie /sante (au plus toutes les 30 s). */
  async check(force = false): Promise<boolean> {
    if (!force && this.online() !== null && Date.now() - this.lastCheck < 30_000) return !!this.online();
    this.lastCheck = Date.now();
    try {
      const r = await firstValueFrom(this.http.get<{ agent: string; pret: boolean }>(`${AFIFA_BASE}/sante`).pipe(timeout(4000)));
      this.online.set(r?.agent === 'afifa' && r.pret);
    } catch {
      this.online.set(false);
    }
    return !!this.online();
  }

  async chat(message: string, history: AfifaHistory[], sessionId: string, contexte: Record<string, unknown>): Promise<AfifaReply> {
    try {
      const r = await firstValueFrom(this.http.post<AfifaReply>(`${AFIFA_BASE}/afifa/chat`, {
        message: message.slice(0, 500),
        history: history.slice(-20).map((h) => ({ role: h.role, content: h.content.slice(0, 4000) })),
        lang: 'auto', session_id: sessionId.slice(0, 64), contexte,
      }).pipe(timeout(90_000)));
      this.online.set(true);
      this.lastCheck = Date.now();
      return r;
    } catch (e) {
      // D-SEC : 429 = trop de messages d'affilée ; Afifa est en ligne, il faut seulement attendre
      if ((e as { status?: number })?.status !== 429) this.online.set(false);
      this.lastCheck = Date.now();
      throw e;
    }
  }

  conseil(mot: string, lang: string, gouvernorat?: string): Promise<AfifaConseil | null> {
    const params: Record<string, string> = { mot, lang };
    if (gouvernorat) params['gouvernorat'] = gouvernorat;
    return firstValueFrom(this.http.get<AfifaConseil | null>(`${AFIFA_BASE}/afifa/graphe/conseil`, { params }));
  }

  voisins(concept: string, lang: string, limite = 12): Promise<AfifaGraphe> {
    return firstValueFrom(this.http.get<AfifaGraphe>(`${AFIFA_BASE}/afifa/graphe/voisins`, { params: { concept, lang, limite } }));
  }

  // ------------------------------------------------------------------ back-office
  /** Mot de passe de l'agent AFI : en mémoire seulement (perdu au rechargement), jamais dans le code ni le stockage. */
  readonly adminPassword = signal<string | null>(null);

  async admin<T>(path: string, method: 'GET' | 'POST' = 'GET', params: Record<string, string | number | boolean> = {}): Promise<T> {
    const pw = this.adminPassword();
    if (!pw) throw new AfifaAdminError(401, 'Mot de passe requis.');
    const headers = new HttpHeaders({ Authorization: `Bearer ${pw}` });
    const url = `${AFIFA_BASE}/afifa/admin/${path}`;
    try {
      const req = method === 'GET'
        ? this.http.get<T>(url, { headers, params, responseType: (path.endsWith('.csv') ? 'text' : 'json') as 'json' })
        : this.http.post<T>(url, null, { headers, params });
      return await firstValueFrom(req.pipe(timeout(60_000)));
    } catch (e: unknown) {
      const status = (e as { status?: number })?.status ?? 0;
      if (status === 401) { this.adminPassword.set(null); throw new AfifaAdminError(401, 'Mot de passe incorrect.'); }
      if (status === 503) throw new AfifaAdminError(503, 'Back-office fermé : AFIFA_ADMIN_PASSWORD est vide dans gca-agents/.env.');
      if (status === 0 || status === 502 || status === 504) throw new AfifaAdminError(status, 'Afifa est injoignable (lancez gca-agents sur le port 8810).');
      throw new AfifaAdminError(status, `Erreur ${status}.`);
    }
  }
}
