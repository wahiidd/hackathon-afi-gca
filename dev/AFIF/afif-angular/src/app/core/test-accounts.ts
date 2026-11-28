import type { Employee } from './auth.service';

/**
 * Comptes de TEST du prototype (démonstration Hackathon) — un par direction, pour montrer la personnalisation.
 * Mots de passe fictifs, valables uniquement dans ce prototype front-end. À SUPPRIMER avant toute mise en production
 * (la connexion réelle passera par l'annuaire AFI / SSO). Liste documentée dans COMPTES_TEST.md à la racine du projet.
 */
export interface TestAccount { user: Employee; password: string }

export const TEST_ACCOUNTS: TestAccount[] = [
  { password: 'Marches2026!', user: { id: 't-marches', prenom: 'Sami', nom: 'Ben Salah', matricule: 'AFI-1001', email: 'test.marches@afi.nat.tn', direction: 'marches', role: 'chef', createdAt: '2026-11-28' } },
  { password: 'Technique2026!', user: { id: 't-technique', prenom: 'Leila', nom: 'Trabelsi', matricule: 'AFI-1002', email: 'test.technique@afi.nat.tn', direction: 'technique', role: 'chef', createdAt: '2026-11-28' } },
  { password: 'Finance2026!', user: { id: 't-finance', prenom: 'Karim', nom: 'Jaziri', matricule: 'AFI-1003', email: 'test.finance@afi.nat.tn', direction: 'finance', role: 'agent', createdAt: '2026-11-28' } },
  { password: 'Juridique2026!', user: { id: 't-juridique', prenom: 'Amel', nom: 'Gharbi', matricule: 'AFI-1004', email: 'test.juridique@afi.nat.tn', direction: 'juridique', role: 'admin', createdAt: '2026-11-28' } },
  { password: 'Direction2026!', user: { id: 't-dg', prenom: 'Nabil', nom: 'Mansouri', matricule: 'AFI-1005', email: 'test.direction@afi.nat.tn', direction: 'dg', role: 'direction', createdAt: '2026-11-28' } },
  /* Administrateur des comptes : seul habilité à créer, désactiver ou réinitialiser des comptes. */
  { password: 'Admin2026!DSI', user: { id: 't-admin', prenom: 'Hichem', nom: 'Bouzid', matricule: 'AFI-1006', email: 'admin.comptes@afi.nat.tn', direction: 'dsi', role: 'sysadmin', createdAt: '2026-11-28' } },
];

export const findTestAccount = (identifier: string): TestAccount | undefined => {
  const id = identifier.trim().toLowerCase();
  return TEST_ACCOUNTS.find(a => a.user.email === id || a.user.matricule.toLowerCase() === id);
};
