# Portail : comptes investisseurs et demandes d'acquisition

Petit service local (FastAPI, `http://127.0.0.1:8840`) branché sur la base PostgreSQL de la plateforme.
Le site y accède par le proxy `/api/portail`.

## Ce qui est stocké, et comment

| Donnée | Stockage | Qui la voit |
|---|---|---|
| Mot de passe | empreinte **scrypt** salée (jamais le mot de passe) | personne |
| E-mail | empreinte HMAC (pour retrouver le compte) + version masquée `w•••@domaine` | l'agent voit la version masquée |
| Prénom, nom, téléphone, CIN, sociétés | **chiffrés** (Fernet : AES + HMAC) | le titulaire seul, une fois connecté |
| Identité du demandeur d'une demande | **chiffrée** | personne dans l'interface ; l'agent voit les initiales |
| Projet, financement, lot, noms des pièces | en clair | l'agent, pour décider |
| Jeton de session | empreinte SHA-256 (7 jours) | personne |

- Schéma `portail`, rôle `portail_rw` : ce rôle n'a accès qu'à son schéma (pas à `territory.lots_private`).
- Après 5 mots de passe faux en 15 minutes, la connexion est bloquée 15 minutes.
- L'espace agent (`/api/portail/admin/…`) demande le mot de passe agent (le même que celui d'Afifa).

## Installer (une fois)

```powershell
cd portail
python -m venv .venv            # Python 3.11 ou plus
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python init_db.py ..\.env     # .env de la plateforme (DATABASE_URL d'afi_admin)
```

`init_db.py` crée le schéma et le rôle, puis écrit `portail/.env` (jamais commité) :
- `PORTAIL_SECRET` : clé de chiffrement. **La perdre rend les profils illisibles** ; ne pas la changer.
- `PORTAIL_ADMIN_PASSWORD` : repris de `gca-agents/.env` (`AFIFA_ADMIN_PASSWORD`) s'il existe.

## Lancer et tester

```powershell
.venv\Scripts\python app.py
.venv\Scripts\python -m pytest -q tests
```
