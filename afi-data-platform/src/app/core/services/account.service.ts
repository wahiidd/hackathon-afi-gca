import { Injectable, signal } from '@angular/core';

/**
 * Compte investisseur — INTERFACE SEULEMENT (démonstration).
 * Reproduit le parcours de la carte officielle (inscription, code reçu par e-mail, espace personnel, demandes,
 * alertes d'enchères) sans aucun serveur : tout reste dans le navigateur (localStorage), rien n'est envoyé.
 */
export interface DemoUser { firstName: string; lastName: string; email: string; phone: string; cin: string }
export interface DemoCompany { name: string; rne: string; sector: string }
export interface DemoRequest { id: string; code: string; lot: string; zoneName: string; date: string; status: string }
type Mode = 'login' | 'register' | 'code' | 'space';

const KEY = 'afi-demo-account-v1';

@Injectable({ providedIn: 'root' })
export class AccountService {
  readonly open = signal(false);
  readonly mode = signal<Mode>('login');
  readonly user = signal<DemoUser | null>(null);
  readonly companies = signal<DemoCompany[]>([]);
  readonly requests = signal<DemoRequest[]>([]);
  readonly auctionAlerts = signal(false);
  readonly pendingEmail = signal('');
  private pendingUser: DemoUser | null = null;

  constructor() {
    try {
      const s = JSON.parse(localStorage.getItem(KEY) ?? 'null');
      if (s) {
        this.user.set(s.user ?? null);
        this.companies.set(s.companies ?? []);
        this.requests.set(s.requests ?? []);
        this.auctionAlerts.set(!!s.auctionAlerts);
      }
    } catch { /* stockage indisponible */ }
  }

  show(mode?: Mode): void {
    this.mode.set(mode ?? (this.user() ? 'space' : 'login'));
    this.open.set(true);
  }

  /** Étape 1 de la connexion : e-mail -> « code envoyé » (simulé). */
  startLogin(email: string): void {
    this.pendingEmail.set(email.trim());
    this.pendingUser = null;
    this.mode.set('code');
  }

  startRegister(u: DemoUser): void {
    this.pendingEmail.set(u.email.trim());
    this.pendingUser = u;
    this.mode.set('code');
  }

  /** Étape 2 : n'importe quel code à 6 chiffres est accepté (démonstration). */
  verify(code: string): boolean {
    if (!/^\d{6}$/.test(code.trim())) return false;
    const known = this.user();
    const u = this.pendingUser ?? (known && known.email === this.pendingEmail() ? known
      : { firstName: '', lastName: '', email: this.pendingEmail(), phone: '', cin: '' });
    this.user.set(u);
    this.mode.set('space');
    this.save();
    return true;
  }

  logout(): void {
    this.user.set(null);
    this.mode.set('login');
    this.save();
  }

  updateUser(u: DemoUser): void { this.user.set(u); this.save(); }
  addCompany(c: DemoCompany): void { this.companies.update((l) => [...l, c]); this.save(); }
  removeCompany(i: number): void { this.companies.update((l) => l.filter((_, k) => k !== i)); this.save(); }
  setAlerts(v: boolean): void { this.auctionAlerts.set(v); this.save(); }

  /** Demande d'acquisition d'un lot (enregistrée localement, jamais transmise). */
  request(code: string, lot: string, zoneName: string, reference?: string): void {
    if (this.requests().some((r) => r.code === code && r.lot === lot)) return;
    this.requests.update((l) => [{ id: reference ?? `DEM-${Date.now().toString().slice(-6)}`, code, lot, zoneName, date: new Date().toISOString(), status: reference ? 'En attente de traitement' : 'Déposée' }, ...l]);
    this.save();
  }

  hasRequested(code: string, lot: string): boolean { return this.requests().some((r) => r.code === code && r.lot === lot); }

  private save(): void {
    try {
      localStorage.setItem(KEY, JSON.stringify({ user: this.user(), companies: this.companies(), requests: this.requests(), auctionAlerts: this.auctionAlerts() }));
    } catch { /* ignoré */ }
  }
}
