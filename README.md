# Hackathon AFI : équipe GCA

Dépôt unique de l'équipe GCA pour le hackathon agentique de l'AFI (Agence Foncière Industrielle, Tunisie),
les 28 et 29 novembre 2026 à ESPRIT. **Dépôt privé** : il contient des documents de l'AFI.

On livre deux agents IA indépendants, qui tournent entièrement en local :
- **Afifa** (« Dalila » pour l'AFI) : l'agente des investisseurs sur la carte des zones industrielles ;
- **Afif** : l'assistant interne des marchés publics de l'AFI.

## Ce qu'il y a dans le dépôt

| Dossier | Contenu | Qui y travaille |
|---|---|---|
| `gca-agents/` | Le code des deux agents, leurs tests, la configuration, la documentation (`docs/`) | toute l'équipe |
| `afi-data-platform/` | La plateforme de données (PostgreSQL + PostGIS + pgvector, sources, API sur `127.0.0.1:8800`). **Lisez son `AGENTS.md` avant tout** | Aziz ; un changement passe par une PR à part, relue par Aziz |
| `Notes préparatives/` | Contexte métier (`CONTEXT.md`), toutes les exigences (`exigences.md`), suivi des exigences | référence |
| `dev/` | Prototypes jetables de la carte (`dalila-2`, `dalila-guide`) : des idées, pas du code à livrer | référence |
| `logo et designs/` | Logos et visuels de l'équipe | référence |
| `CLAUDE.md` | Les règles permanentes pour les agents de code et pour l'équipe | tous |
| `AGENTS.md` | L'essentiel pour tout agent de code (Codex, Claude) : qui fait quoi, environnement, façon de fusionner, pièges | tous |

Les deux premiers dossiers ont été importés avec **tout leur historique** (`git log -- gca-agents/`,
`git log -- afi-data-platform/`). Les anciens dépôts `wahiidd/gca-agents` (archivé) et `AzizGh69/afi-data-platform`
restent consultables.

**Jamais dans Git** : les fichiers originaux de l'AFI (`Agentic hackathon/` : `afi.sql`, PDF, xlsx), les `.env`,
les bases de données, les PDF et documents bureautiques. Le `.gitignore` les bloque, et
`gca-agents/outils/verifier_depot.py` le vérifie à chaque PR.

## Installer (une fois)

1. Cloner : `git clone git@github.com:wahiidd/hackathon-afi-gca.git`
2. Placer l'export Drive de l'AFI **à la racine du dépôt**, sous le nom `Agentic hackathon/` (noms de fichiers
   inchangés). Il est ignoré par Git. S'il est ailleurs, indiquez son chemin dans `afi-data-platform/.env`
   (`AFI_SOURCE_DIR`).
3. Plateforme de données : suivez la section 4 de `afi-data-platform/AGENTS.md` (Docker, `cli doctor`,
   `cli migrate`, `cli run-static`).
4. Agents : suivez `gca-agents/INSTALL.md` (Python 3.12, Ollama, modèles `qwen3:14b`, `qwen3:4b`, `bge-m3`).

## Travailler

- Une branche par petit groupe d'exigences : `<type>/<ID>-description` (par exemple `feat/D-BF16-ontologie`).
- Commits préfixés par l'identifiant : `[D-BF16] …`.
- Chaque PR dit les exigences couvertes et le test qui prouve chacune ; la matrice
  `gca-agents/docs/exigences.md` est mise à jour dans la même PR.
- La CI (`.github/workflows/tests.yml`) lance les tests de `gca-agents/` sous Windows à chaque PR ; macOS en
  lancement manuel.

Le fonctionnement d'Afifa est expliqué dans `gca-agents/docs/rapport_afifa.html` (à imprimer en PDF).
