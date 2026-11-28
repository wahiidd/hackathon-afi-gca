import { Injectable, computed, inject, signal } from '@angular/core';
import { CanActivateFn, Router } from '@angular/router';
import { TEST_ACCOUNTS, findTestAccount } from './test-accounts';

/**
 * Authentification des employés AFI — prototype front-end.
 * Site confidentiel : AUCUNE inscription libre. Les comptes sont créés uniquement par un administrateur des comptes
 * (Direction informatique) depuis l'espace « Administration des comptes ». Chaque compte créé reçoit un mot de passe
 * provisoire que l'employé doit changer à sa première connexion.
 * Registre = comptes de test (test-accounts.ts) + comptes créés par l'administrateur (navigateur, mots de passe hachés).
 * En production : remplacer par l'annuaire AFI (LDAP / SSO) et vérifier les habilitations côté serveur.
 */
export type Direction = 'marches' | 'technique' | 'finance' | 'juridique' | 'dg' | 'dsi';
export type Role = 'agent' | 'chef' | 'commission' | 'direction' | 'admin' | 'sysadmin';

export interface Employee {
  id: string; prenom: string; nom: string; matricule: string; email: string;
  direction: Direction; role: Role; createdAt: string;
}
/** Compte créé par l'administrateur (le mot de passe n'est jamais stocké en clair). */
export interface ManagedAccount { user: Employee; salt: string; hash: string; active: boolean; mustChange: boolean; createdBy: string; lastLogin?: string; /** Demande de compte faite par l'employé, en attente de validation par l'administrateur. */ pending?: boolean }
export interface AuditEntry { at: string; by: string; action: string; target: string }
export type LoginResult = 'ok' | 'change' | 'bad' | 'disabled' | 'pending';

export const DIRECTIONS: Record<Direction, string> = {
  marches: 'Service des marchés',
  technique: 'Direction technique',
  finance: 'Direction financière',
  juridique: 'Service juridique',
  dg: 'Direction générale',
  dsi: 'Direction informatique',
};
export const ROLES: Record<Role, string> = {
  agent: 'Agent',
  chef: 'Chef de service / chef de projet',
  commission: 'Membre de commission',
  direction: 'Directeur / Direction générale',
  admin: 'Administrateur juridique',
  sysadmin: 'Administrateur des comptes (DSI)',
};
export const EMAIL_DOMAIN = 'afi.nat.tn';
/** Déconnexion automatique après inactivité (paramètre interne). */
export const IDLE_MINUTES = 15;

const K_SESSION = 'afif-session', K_REGISTRY = 'afif-registry', K_AUDIT = 'afif-audit';
/** Ancien stockage des comptes auto-inscrits (inscription supprimée) : purgé au démarrage. */
const K_OLD_ACCOUNTS = 'afif-accounts';
/** Session limitée à l'onglet : fermée à la fermeture du navigateur (sessionStorage, jamais localStorage). */
const store = (): Storage | null => { try { return sessionStorage; } catch { return null; } };
const readLS = <T>(k: string, d: T): T => { try { const v = localStorage.getItem(k); return v ? JSON.parse(v) as T : d; } catch { return d; } };
const writeLS = (k: string, v: unknown) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch { /* stockage indisponible */ } };

async function digest(text: string): Promise<string> {
  if (globalThis.crypto?.subtle) {
    const buf = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text));
    return Array.from(new Uint8Array(buf), b => b.toString(16).padStart(2, '0')).join('');
  }
  let h = 5381; for (let i = 0; i < text.length; i++) h = (h * 33) ^ text.charCodeAt(i);
  return 'x' + (h >>> 0).toString(16);
}
const rnd = (n: number): number[] => { const a = new Uint32Array(n); crypto.getRandomValues(a); return Array.from(a); };
const newId = () => rnd(2).map(x => x.toString(36)).join('').slice(0, 12);
/** Mot de passe provisoire : 12 caractères, majuscules, minuscules, chiffres, symbole (caractères ambigus exclus). */
export function tempPassword(): string {
  const U = 'ABCDEFGHJKLMNPQRSTUVWXYZ', L = 'abcdefghijkmnpqrstuvwxyz', D = '23456789', S = '!@#$%*?';
  const all = U + L + D + S, r = rnd(12);
  const chars = [U[r[0] % U.length], L[r[1] % L.length], D[r[2] % D.length], S[r[3] % S.length], ...r.slice(4).map(x => all[x % all.length])];
  const order = rnd(chars.length);
  return chars.map((c, i) => [order[i], c] as const).sort((a, b) => a[0] - b[0]).map(x => x[1]).join('');
}
export const passwordOk = (p: string) => p.length >= 10 && /[a-z]/.test(p) && /[A-Z]/.test(p) && /\d/.test(p) && /[^a-zA-Z0-9]/.test(p);

export interface NewAccount { prenom: string; nom: string; matricule: string; email: string; direction: Direction; role: Role }
/** Demande faite par l'employé : le matricule n'est pas saisi, il est attribué automatiquement. */
export interface AccountRequest extends Omit<NewAccount, 'matricule'> { password: string }

@Injectable({ providedIn: 'root' })
export class Auth {
  private router = inject(Router);
  readonly registry = signal<ManagedAccount[]>(readLS<ManagedAccount[]>(K_REGISTRY, []));
  readonly audit = signal<AuditEntry[]>(readLS<AuditEntry[]>(K_AUDIT, []));
  readonly user = signal<Employee | null>(null);
  /** L'employé doit remplacer son mot de passe provisoire avant d'accéder au site. */
  readonly mustChange = signal(false);
  readonly logged = computed(() => !!this.user());
  readonly isAdmin = computed(() => this.user()?.role === 'sysadmin');
  readonly isTestAccount = computed(() => { const u = this.user(); return !!u && TEST_ACCOUNTS.some(a => a.user.id === u.id); });
  readonly initials = computed(() => { const u = this.user(); return u ? (u.prenom[0] + u.nom[0]).toUpperCase() : ''; });
  /** Vrai si la dernière session a été fermée pour inactivité (message affiché sur la page de connexion). */
  readonly expired = signal(false);
  private idle?: ReturnType<typeof setTimeout>;
  private last = 0;

  constructor() {
    this.restore();
    const bump = () => { const n = Date.now(); if (n - this.last > 5000) { this.last = n; this.arm(); } };
    for (const ev of ['pointerdown', 'keydown', 'wheel', 'touchstart', 'mousemove']) document.addEventListener(ev, bump, { passive: true });
    this.arm();
  }

  /** Une session n'est valide que si elle correspond à un compte actif du registre AFI. */
  private restore(): void {
    try {
      localStorage.removeItem(K_OLD_ACCOUNTS);
      localStorage.removeItem(K_SESSION); /* ancienne session persistante : supprimée */
      const raw = store()?.getItem(K_SESSION), s = raw ? JSON.parse(raw) as { id: string } : null;
      const u = s ? this.findById(s.id) : null;
      if (u) { this.user.set(u.user); this.mustChange.set(u.mustChange); return; }
      store()?.removeItem(K_SESSION);
    } catch { /* stockage indisponible */ }
  }
  private findById(id: string): { user: Employee; mustChange: boolean } | null {
    const t = TEST_ACCOUNTS.find(a => a.user.id === id); if (t) return { user: t.user, mustChange: false };
    const m = this.registry().find(a => a.user.id === id && a.active); return m ? { user: m.user, mustChange: m.mustChange } : null;
  }
  private findManaged(identifier: string): ManagedAccount | undefined {
    const id = identifier.trim().toLowerCase();
    return this.registry().find(a => a.user.email === id || a.user.matricule.toLowerCase() === id);
  }
  private arm(): void {
    clearTimeout(this.idle);
    if (this.user()) this.idle = setTimeout(() => { this.expired.set(true); this.logout(); }, IDLE_MINUTES * 60_000);
  }
  private open(u: Employee, mustChange: boolean): void {
    this.user.set(u); this.mustChange.set(mustChange); this.expired.set(false);
    try { store()?.setItem(K_SESSION, JSON.stringify({ id: u.id })); } catch { /* ignoré */ }
    this.arm();
  }

  /** Connexion par e-mail professionnel ou matricule + mot de passe. */
  async login(identifier: string, password: string): Promise<LoginResult> {
    const test = findTestAccount(identifier);
    if (test) { if (test.password !== password) return 'bad'; this.open(test.user, false); return 'ok'; }
    const m = this.findManaged(identifier);
    if (!m || await digest(m.salt + password) !== m.hash) return 'bad';
    if (m.pending) return 'pending';
    if (!m.active) return 'disabled';
    this.patch(m.user.id, { lastLogin: new Date().toISOString() });
    this.open(m.user, m.mustChange);
    return m.mustChange ? 'change' : 'ok';
  }

  logout(): void {
    this.user.set(null); this.mustChange.set(false); clearTimeout(this.idle);
    try { store()?.removeItem(K_SESSION); } catch { /* ignoré */ }
    this.router.navigateByUrl('/');
  }

  /** Changement de mot de passe (comptes créés par l'administrateur). Renvoie une clé d'erreur ou null. */
  async changePassword(current: string, next: string): Promise<string | null> {
    const u = this.user(); if (!u) return 'Session expirée.';
    const m = this.registry().find(a => a.user.id === u.id);
    if (!m) return 'Les comptes de test ont un mot de passe fixe.';
    if (await digest(m.salt + current) !== m.hash) return 'Mot de passe actuel incorrect.';
    if (!passwordOk(next)) return 'Le nouveau mot de passe doit contenir au moins 10 caractères, avec majuscule, minuscule, chiffre et symbole.';
    if (next === current) return 'Le nouveau mot de passe doit être différent de l’ancien.';
    const salt = newId() + newId();
    this.patch(u.id, { salt, hash: await digest(salt + next), mustChange: false });
    this.mustChange.set(false);
    this.log('Mot de passe changé par l’employé', u.email);
    return null;
  }

  /* ---------- Demande de compte par l'employé (validée ensuite par l'administrateur) ---------- */
  /** Enregistre une demande : le compte reste inactif tant que l'administrateur ne l'a pas approuvé. Renvoie une erreur ou null. */
  async requestAccount(f: AccountRequest): Promise<{ error?: string; matricule?: string }> {
    const email = f.email.trim().toLowerCase();
    if (!f.prenom.trim() || !f.nom.trim()) return { error: 'Prénom et nom sont obligatoires.' };
    if (!email.endsWith('@' + EMAIL_DOMAIN) || email.indexOf('@') < 1) return { error: 'Utilisez une adresse professionnelle @{d}.' };
    if (findTestAccount(email) || this.findManaged(email)) return { error: 'Un compte existe déjà avec cette adresse.' };
    if (!passwordOk(f.password)) return { error: 'Le nouveau mot de passe doit contenir au moins 10 caractères, avec majuscule, minuscule, chiffre et symbole.' };
    const matricule = this.nextMatricule();
    const role: Role = f.role === 'sysadmin' ? 'agent' : f.role; /* le rôle administrateur ne peut pas être demandé */
    const salt = newId() + newId();
    const user: Employee = { id: newId(), prenom: f.prenom.trim(), nom: f.nom.trim(), matricule, email, direction: f.direction, role, createdAt: new Date().toISOString().slice(0, 10) };
    this.saveRegistry([...this.registry(), { user, salt, hash: await digest(salt + f.password), active: false, pending: true, mustChange: false, createdBy: email }]);
    this.log('Demande de compte reçue', email + ' · ' + matricule, email);
    return { matricule };
  }
  /** Matricule attribué automatiquement : AFI-NNNN, à la suite du plus grand matricule existant (minimum AFI-2001). */
  nextMatricule(): string {
    const nums = [...TEST_ACCOUNTS.map(a => a.user.matricule), ...this.registry().map(a => a.user.matricule)]
      .map(m => /^AFI-(\d+)$/i.exec(m)).filter((x): x is RegExpExecArray => !!x).map(x => +x[1]);
    return 'AFI-' + String(Math.max(2000, ...nums) + 1).padStart(4, '0');
  }
  readonly pendingRequests = computed(() => this.registry().filter(a => a.pending));
  approve(id: string): void {
    const m = this.registry().find(a => a.user.id === id); if (!this.isAdmin() || !m) return;
    this.patch(id, { pending: false, active: true }); this.log('Demande approuvée', m.user.email);
  }
  reject(id: string): void {
    const m = this.registry().find(a => a.user.id === id); if (!this.isAdmin() || !m) return;
    this.saveRegistry(this.registry().filter(a => a.user.id !== id)); this.log('Demande refusée', m.user.email);
  }

  /* ---------- Administration des comptes (réservée au rôle sysadmin) ---------- */
  /** Crée un compte et renvoie le mot de passe provisoire (affiché UNE seule fois à l'administrateur), ou une erreur. */
  async createAccount(f: NewAccount): Promise<{ temp?: string; error?: string; matricule?: string }> {
    if (!this.isAdmin()) return { error: 'Action réservée à l’administrateur des comptes.' };
    const email = f.email.trim().toLowerCase(), matricule = f.matricule.trim().toUpperCase() || this.nextMatricule();
    if (!f.prenom.trim() || !f.nom.trim()) return { error: 'Prénom et nom sont obligatoires.' };
    if (!email.endsWith('@' + EMAIL_DOMAIN) || email.indexOf('@') < 1) return { error: 'Utilisez une adresse professionnelle @{d}.' };
    if (findTestAccount(email) || this.findManaged(email)) return { error: 'Un compte existe déjà avec cette adresse.' };
    if (findTestAccount(matricule) || this.findManaged(matricule)) return { error: 'Ce matricule est déjà enregistré.' };
    const temp = tempPassword(), salt = newId() + newId();
    const user: Employee = { id: newId(), prenom: f.prenom.trim(), nom: f.nom.trim(), matricule, email, direction: f.direction, role: f.role, createdAt: new Date().toISOString().slice(0, 10) };
    this.saveRegistry([...this.registry(), { user, salt, hash: await digest(salt + temp), active: true, mustChange: true, createdBy: this.user()!.email }]);
    this.log('Compte créé', email + ' · ' + matricule);
    return { temp, matricule };
  }
  async resetPassword(id: string): Promise<string | null> {
    const m = this.registry().find(a => a.user.id === id); if (!this.isAdmin() || !m) return null;
    const temp = tempPassword(), salt = newId() + newId();
    this.patch(id, { salt, hash: await digest(salt + temp), mustChange: true });
    this.log('Mot de passe réinitialisé', m.user.email);
    return temp;
  }
  setActive(id: string, active: boolean): void {
    const m = this.registry().find(a => a.user.id === id); if (!this.isAdmin() || !m) return;
    this.patch(id, { active }); this.log(active ? 'Compte réactivé' : 'Compte désactivé', m.user.email);
  }
  remove(id: string): void {
    const m = this.registry().find(a => a.user.id === id); if (!this.isAdmin() || !m) return;
    this.saveRegistry(this.registry().filter(a => a.user.id !== id)); this.log('Compte supprimé', m.user.email);
  }

  private patch(id: string, p: Partial<ManagedAccount>): void { this.saveRegistry(this.registry().map(a => a.user.id === id ? { ...a, ...p } : a)); }
  private saveRegistry(l: ManagedAccount[]): void { this.registry.set(l); writeLS(K_REGISTRY, l); }
  private log(action: string, target: string, by?: string): void {
    const e: AuditEntry = { at: new Date().toISOString(), by: by ?? this.user()?.email ?? '—', action, target };
    this.audit.update(a => [e, ...a].slice(0, 100)); writeLS(K_AUDIT, this.audit());
  }
}

/** Site confidentiel : tout exige une connexion ; un mot de passe provisoire doit d'abord être changé. */
export const authGuard: CanActivateFn = (_r, state) => {
  const a = inject(Auth), r = inject(Router);
  if (!a.logged()) return r.parseUrl('/');
  if (a.mustChange() && !state.url.startsWith('/mot-de-passe')) return r.parseUrl('/mot-de-passe');
  return true;
};
/** Administration des comptes : rôle « Administrateur des comptes (DSI) » uniquement. */
export const adminGuard: CanActivateFn = () => inject(Auth).isAdmin() ? true : inject(Router).parseUrl('/espace/accueil');
/** Page de connexion : renvoie vers l'accueil du portail si déjà connecté. */
export const guestGuard: CanActivateFn = () => { const a = inject(Auth); return a.logged() ? inject(Router).parseUrl(a.mustChange() ? '/mot-de-passe' : '/espace/accueil') : true; };
