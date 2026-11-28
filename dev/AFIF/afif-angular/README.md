# AFIF – Assistant IA (Angular + TypeScript)

Migration complète du site statique (HTML/CSS/JS) vers **Angular 20** (composants standalone, signals) en **TypeScript strict**.
Depuis la v6, c'est l'**espace interne des employés AFI** : site confidentiel, accessible uniquement après connexion.

## Lancer
```bash
npm install
npm start        # http://localhost:4200
npm run build    # production → dist/afif-angular
```
Comptes de test (dont l'administrateur des comptes, AFI-1006) : voir **`COMPTES_TEST.md`**.

## Structure
```
src/app/
  core/        données et logique, sans UI
    models.ts            interfaces (Lang, Market, PlanItem, AfifResponse…)
    i18n.data.ts         textes fr / ar / en / tnh (tableau de bord, chat)
    tx.ts                traductions de l'espace employé (clé = texte français → ar, en, tnh)
    data.ts              données de démo, CONF (seuils/délais), plan, risques
    rules.ts             règles déterministes : procédure requise, jalons, pénalités, import CSV
    legal.ts             délais art. 51–104, fourchettes art. 50, pénalités, annuaire des services
    templates.ts         modèles de brouillons « PROJET À VALIDER » (fr / ar / en)
    alerts.service.ts    alertes (rappel, échéance, dépassement, escalade) et indicateurs
    auth.service.ts      connexion, demandes de compte, administration, session, inactivité
    test-accounts.ts     comptes de test (à supprimer en production)
    mock.ts              réponses de démonstration
    config.ts            CONFIG.AFIF_URL / CONFIG.MOCK
    i18n.service.ts      langue, t(), tx(), formats, RTL
    ui.service.ts        thème clair/sombre, toast
    voice.service.ts     lecture vocale et dictée
    chat.service.ts      historique, pièces jointes, appel API (HttpClient)
    portfolio.service.ts état du tableau de bord, exports CSV/PDF
  features/
    auth-page.ts         page d'entrée : Se connecter / Créer un compte
    password-page.ts     changement de mot de passe (obligatoire si provisoire)
    espace/              espace employé : shell (menu), overview, pages (plan, suivi, pilotage, contacts),
                         alerts-page, deadlines, penalties, documents, accounts
    chat-page, board-tabs, bot
  shared/      icônes, contrôles langue/thème, barre d'export, directive de barres animées
```
Routage par hash (`/#/espace/accueil`) : fonctionne sur tout hébergement statique.

## v6 — Espace interne des employés

**Accès (site confidentiel)**
- `/` : page de connexion avec un sélecteur **Se connecter / Créer un compte**. Aucun pré-remplissage du navigateur.
- « Créer un compte » envoie une **demande** : l'employé choisit son mot de passe, le **matricule est attribué
  automatiquement**, et le compte reste bloqué jusqu'à la validation par l'administrateur des comptes.
- L'administrateur (rôle DSI) peut aussi créer un accès avec un **mot de passe provisoire**, à changer à la première connexion ;
  réinitialiser, désactiver, supprimer ; tout est inscrit dans un journal.
- Session limitée à l'onglet (`sessionStorage`), déconnexion après 15 min d'inactivité, bouton « Se déconnecter ».

**Pages de l'espace employé → exigences**

| Page | Exigences |
|---|---|
| Vue d'ensemble (page initiale après connexion) | A-BF16, A-BF10 |
| Plan annuel & conformité (import CSV, vérificateur de seuil art. 50) | A-BF04, A-CBF1 |
| Suivi des procédures (J0 → ouverture → évaluation +15 j → J60 → J90 → J120) | A-BF08, A-ANX2 |
| Alertes & rappels (fondement + détail du calcul + responsable) | A-BF10, A-ANX2 |
| Calcul des délais (art. 51, 58, 72, 101–104 ; jours calendaires / ouvrables) | A-ANX2, A-BF15 |
| Pénalités de retard (taux × montant × jours, plafond 5 %) | A-BF14 |
| Brouillons de documents « PROJET À VALIDER » | A-BF07, A-BF18 |
| Tableau de bord direction | A-BF16 |
| Assistant juridique (article cité, bon interlocuteur) | A-BF02, A-BF03 |
| Contacts & interlocuteurs | A-BF02 (orientation) |
| Administration des comptes | A-SEC |
| Interface fr / ar (RTL) / en / tunisien | A-UI, A-BF01 |

**Règles respectées** : calculs par règles fixes uniquement (jamais par l'IA) ; Afif ne décide, ne signe, ne notifie
et ne paie jamais ; chaque alerte et chaque délai affichent leur fondement (réglementaire, contractuel, interne AFI).

**Limites du prototype** : comptes et demandes enregistrés dans le navigateur (à remplacer par l'annuaire AFI / SSO,
vérification côté serveur) ; seuils, délais et contacts à valider par l'administrateur juridique AFI.

## Connecter le backend
Dans `src/app/core/config.ts` : `MOCK: false` et `AFIF_URL`. Contrat `POST {AFIF_URL}/chat` inchangé.

## Historique
- **v2** : charte de la Carte interactive AFI (couleur teal `#0B5D6E`, variables CSS dans `src/styles.css`).
- **v3** : onglet Suivi des marchés (frise J0 → J120) ; garde A-BF18 en mode démonstration.
- **v5** : assistant unique (`/assistant`), tableau de bord intégré.
- **v6** : espace employé (ci-dessus). L'ancienne page d'accueil publique et le disque 3D ont été retirés ;
  styles de l'espace dans `src/afif-espace.css`.
