import { Routes } from '@angular/router';
import { adminGuard, authGuard, guestGuard } from './core/auth.service';
import { PasswordPage } from './features/password-page';
import { Accounts } from './features/espace/accounts';
import { AuthPage } from './features/auth-page';
import { ChatPage } from './features/chat-page';
import { AlertsPage } from './features/espace/alerts-page';
import { Deadlines } from './features/espace/deadlines';
import { Documents } from './features/espace/documents';
import { Overview } from './features/espace/overview';
import { Contacts, Pilotage, PlanPage, SuiviPage } from './features/espace/pages';
import { Penalties } from './features/espace/penalties';
import { Espace } from './features/espace/shell';

export const routes: Routes = [
  /* Site confidentiel : la page de connexion est la page d'entrée. */
  { path: '', pathMatch: 'full', component: AuthPage, canActivate: [guestGuard], title: 'Connexion' },
  /* Demande de compte (onglet « Créer un compte » de la même page). */
  { path: 'inscription', component: AuthPage, canActivate: [guestGuard], data: { mode: 'register' }, title: 'Créer un compte' },
  /* Changement de mot de passe (obligatoire si mot de passe provisoire). */
  { path: 'mot-de-passe', component: PasswordPage, canActivate: [authGuard], title: 'Changer mon mot de passe' },
  /* Ancienne page d'accueil supprimée : l'employé connecté arrive sur la Vue d'ensemble de son espace. */
  { path: 'accueil', redirectTo: 'espace/accueil' },
  {
    path: 'espace', component: Espace, canActivate: [authGuard], canActivateChild: [authGuard], children: [
      { path: '', pathMatch: 'full', redirectTo: 'accueil' },
      { path: 'accueil', component: Overview, title: 'Vue d’ensemble' },
      { path: 'pilotage', component: Pilotage, title: 'Tableau de bord direction' },
      { path: 'plan', component: PlanPage, title: 'Plan annuel & conformité' },
      { path: 'suivi', component: SuiviPage, title: 'Suivi des procédures' },
      { path: 'alertes', component: AlertsPage, title: 'Alertes & rappels' },
      { path: 'delais', component: Deadlines, title: 'Calcul des délais' },
      { path: 'penalites', component: Penalties, title: 'Pénalités de retard' },
      { path: 'documents', component: Documents, title: 'Brouillons de documents' },
      { path: 'assistant', component: ChatPage, title: 'Assistant juridique' },
      { path: 'contacts', component: Contacts, title: 'Contacts & interlocuteurs' },
      { path: 'comptes', component: Accounts, canActivate: [adminGuard], title: 'Administration des comptes' },
    ],
  },
  { path: 'connexion', redirectTo: '' },

  { path: 'login', redirectTo: '' },
  { path: 'assistant', redirectTo: 'espace/assistant' },
  { path: 'passation', redirectTo: 'espace/assistant' },
  { path: 'execution', redirectTo: 'espace/assistant' },
  { path: 'dg', redirectTo: 'espace/pilotage' },
  { path: 'board', redirectTo: 'espace/pilotage' },
  { path: '**', redirectTo: '' },
];
