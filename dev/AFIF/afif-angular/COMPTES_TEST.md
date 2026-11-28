# Comptes de test — AFIF (prototype Hackathon)

Comptes fictifs intégrés au prototype (`src/app/core/test-accounts.ts`). Ils fonctionnent dans n'importe quel
navigateur. On peut se connecter avec l'**e-mail** ou le **matricule**.

| Direction | Fonction | Nom | E-mail | Matricule | Mot de passe |
|---|---|---|---|---|---|
| Service des marchés | Chef de service | Sami Ben Salah | test.marches@afi.nat.tn | AFI-1001 | Marches2026! |
| Direction technique | Chef de projet | Leila Trabelsi | test.technique@afi.nat.tn | AFI-1002 | Technique2026! |
| Direction financière | Agent | Karim Jaziri | test.finance@afi.nat.tn | AFI-1003 | Finance2026! |
| Service juridique | Administrateur juridique | Amel Gharbi | test.juridique@afi.nat.tn | AFI-1004 | Juridique2026! |
| Direction générale | Directeur | Nabil Mansouri | test.direction@afi.nat.tn | AFI-1005 | Direction2026! |
| **Direction informatique** | **Administrateur des comptes** | Hichem Bouzid | admin.comptes@afi.nat.tn | AFI-1006 | Admin2026!DSI |

Chaque compte affiche des **raccourcis différents** sur l'accueil (selon la direction) — utile pour la démonstration.

Il n'y a **ni inscription libre ni mode démonstration**.

## Créer un compte — côté employé (demande)
1. Sur la page de connexion, basculer le sélecteur sur **« Créer un compte »**.
2. Renseigner prénom, nom, e-mail `@afi.nat.tn`, direction, fonction et **choisir son mot de passe** (pas de matricule à saisir).
3. **Envoyer la demande** : le **matricule est attribué automatiquement** (ex. `AFI-3002`) et affiché à l'employé ;
   le compte reste bloqué (« en attente de validation ») jusqu'à l'accord de l'administrateur.
4. Une fois la demande **approuvée** par l'administrateur, l'employé se connecte avec son e-mail (ou matricule) et son mot de passe.

## Créer un compte — côté administrateur
1. Se connecter avec le compte **AFI-1006** (administrateur des comptes).
2. Menu **Administration → Administration des comptes**.
3. Remplir le formulaire (adresse `@afi.nat.tn` obligatoire) → **Créer le compte**.
4. Un **mot de passe provisoire** s'affiche une seule fois : le remettre en main propre à l'employé.
5. À sa première connexion, l'employé doit **choisir son propre mot de passe**
   (10 caractères minimum, avec majuscule, minuscule, chiffre et symbole).

L'administrateur **approuve ou refuse** les demandes des employés (section « Demandes de compte en attente », badge dans le menu).
Il peut aussi **réinitialiser** un mot de passe, **désactiver / réactiver** ou **supprimer** un compte.
Toutes ces actions sont inscrites dans le **journal d'administration**. Les comptes créés sont enregistrés dans ce navigateur.

> ⚠️ À supprimer avant toute mise en production : la connexion réelle passera par l'annuaire AFI (SSO).
