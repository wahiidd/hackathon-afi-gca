import { Injectable, inject, signal } from '@angular/core';
import { Moi, PortailError, PortailService } from './portail.service';

/**
 * Compte investisseur, enregistré dans la base PostgreSQL par le portail local (portail/app.py) :
 * mot de passe haché (scrypt), profil chiffré, l'AFI ne voit que les initiales et un e-mail masqué.
 * Le navigateur ne garde que le jeton de session (et la préférence d'alertes).
 */
export interface DemoUser { firstName: string; lastName: string; email: string; phone: string; cin: string }
export interface DemoCompany { name: string; rne: string; sector: string }
export interface DemoRequest { id: string; code: string; lot: string; zoneName: string; date: string; status: string; motif?: string | null }
type Mode = 'login' | 'register' | 'space';

const ALERTS = 'afi-alertes-encheres';
const STATUTS: Record<string, string> = {
  en_attente: 'En attente de traitement', en_etude: 'En cours d’étude', complements: 'Documents complémentaires demandés',
  acceptee: 'Acceptée', refusee: 'Refusée', cloturee: 'Clôturée',
};

@Injectable({ providedIn: 'root' })
export class AccountService {
  private readonly portail = inject(PortailService);
  readonly open = signal(false);
  readonly mode = signal<Mode>('login');
  readonly user = signal<DemoUser | null>(null);
  readonly companies = signal<DemoCompany[]>([]);
  readonly requests = signal<DemoRequest[]>([]);
  readonly auctionAlerts = signal(this.readAlerts());
  readonly busy = signal(false);

  constructor() {
    if (this.portail.jeton()) void this.refresh();
  }

  show(mode?: Mode): void {
    this.mode.set(mode ?? (this.user() ? 'space' : 'login'));
    this.open.set(true);
    if (this.user()) void this.refresh();
  }

  async login(email: string, password: string): Promise<void> {
    await this.session(() => this.portail.call<{ jeton: string }>('/session', 'POST', { email, mot_de_passe: password }, null));
  }

  async register(u: Omit<DemoUser, 'cin'>, password: string): Promise<void> {
    await this.session(() => this.portail.call<{ jeton: string }>('/comptes', 'POST',
      { prenom: u.firstName, nom: u.lastName, email: u.email, telephone: u.phone, mot_de_passe: password }, null));
  }

  async logout(): Promise<void> {
    try { await this.portail.call('/session', 'DELETE'); } catch { /* session déjà expirée */ }
    this.portail.setJeton(null);
    this.user.set(null); this.companies.set([]); this.requests.set([]);
    this.mode.set('login');
  }

  /** Relit le compte (profil déchiffré pour son titulaire, demandes et leurs statuts). */
  async refresh(): Promise<void> {
    try {
      this.apply(await this.portail.call<Moi>('/moi'));
    } catch (e) {
      if (e instanceof PortailError && e.status === 401) { this.portail.setJeton(null); this.user.set(null); this.mode.set('login'); }
    }
  }

  async updateUser(u: DemoUser): Promise<void> {
    await this.portail.call('/moi', 'PUT', { prenom: u.firstName, nom: u.lastName, telephone: u.phone, cin: u.cin });
    await this.refresh();
  }
  async addCompany(c: DemoCompany): Promise<void> { await this.saveCompanies([...this.companies(), c]); }
  async removeCompany(i: number): Promise<void> { await this.saveCompanies(this.companies().filter((_, k) => k !== i)); }
  setAlerts(v: boolean): void { this.auctionAlerts.set(v); try { localStorage.setItem(ALERTS, v ? '1' : ''); } catch { /* ignoré */ } }

  /** Après le dépôt d'une demande : on relit la liste depuis la base. */
  request(_code: string, _lot: string, _zoneName: string, _reference?: string): void { if (this.user()) void this.refresh(); }
  hasRequested(code: string, lot: string): boolean { return this.requests().some((r) => r.code === code && r.lot === lot); }

  private async saveCompanies(list: DemoCompany[]): Promise<void> {
    await this.portail.call('/moi', 'PUT', { societes: list });
    await this.refresh();
  }

  private async session(fn: () => Promise<{ jeton: string }>): Promise<void> {
    this.busy.set(true);
    try {
      const r = await fn();
      this.portail.setJeton(r.jeton);
      await this.refresh();
      this.mode.set('space');
    } finally { this.busy.set(false); }
  }

  private apply(m: Moi): void {
    const p = m.profil;
    this.user.set({ firstName: p.prenom, lastName: p.nom, email: p.email, phone: p.telephone, cin: p.cin });
    this.companies.set(p.societes ?? []);
    this.requests.set(m.demandes.map((d) => ({ id: d.reference, code: d.code_zone ?? '', lot: d.lot_num ?? '', zoneName: d.zone_nom ?? '',
      date: d.soumise_le, status: STATUTS[d.statut] ?? d.statut, motif: d.motif })));
  }

  private readAlerts(): boolean { try { return !!localStorage.getItem(ALERTS); } catch { return false; } }
}
