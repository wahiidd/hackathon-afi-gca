# Lancer la démo de la carte AFI+

Tout tourne sur le poste : aucun service d'IA ou de voix en ligne.

| Service | Port | Sert à | Sans lui |
|---|---|---|---|
| Plateforme de données (Docker) | 8800 | zones, lots, prix, 3D, indicateurs, enchères | la carte n'a plus de données : **obligatoire** |
| Afifa (`gca-agents`) | 8810 | réponses sourcées d’Afifa, visite guidée, graphe, espace agent | Afifa garde ses réponses par défaut |
| Voix locale (`voix/`) | 8830 | dictée (Whisper) et lecture (Piper) fr / en / ar | lecture par les voix du système, pas de dictée |
| Portail (`portail/`) | 8840 | comptes investisseurs, demandes d'acquisition, leur traitement dans l'espace agent | pas de connexion ni de dépôt de demande |
| Site Angular | 4202 | l'interface | — |

## En une commande

Windows : `powershell -ExecutionPolicy Bypass -File scripts\demarrer.ps1`
Mac / Linux : `bash scripts/demarrer.sh`

Le script lance ce qui ne tourne pas encore, génère le graphe d'Afifa la première fois, puis vérifie chaque service.

## Première installation (une fois)

1. **Plateforme** : `AGENTS.md`, section 4 (Docker, `cli migrate`, `cli run-static`).
2. **Afifa** : `gca-agents/INSTALL.md`. Dans `gca-agents/.env`, recopier `AFIFA_RO_PASSWORD` et choisir `AFIFA_ADMIN_PASSWORD`
   (mot de passe de l'« Espace agent AFI », jamais commité).
3. **Voix** : `voix/README.md` (Python 3.11 ou 3.12, puis `telecharger_modeles.py`, ≈ 560 Mo ;
   ou copier un dossier `voix/models/voice/` déjà téléchargé). Les modèles ne sont pas dans Git.
4. **Portail** : `portail/README.md` (venv, puis `init_db.py` : schéma `portail`, rôle `portail_rw`, `portail/.env` avec les secrets).
5. **Site** : `npm ci`.

## Premiers pas

Au premier lancement, un tutoriel présente le site (accueil, puis 16 étapes avec Afifa). Le bouton **?** du bandeau le relance.
En vue 3D, la touche **I** affiche la fiche détaillée du lot survolé.
