# gca-agents : Afifa et Afif

Code des deux agents IA de l'équipe GCA pour le hackathon agentique de l'AFI (Agence Foncière Industrielle, Tunisie), les 28 et 29 novembre 2026.

| Agent | Pour qui | Cahier des charges |
|---|---|---|
| **Afifa** (« Dalila » pour l'AFI) | Investisseurs, sur la carte des zones industrielles | `afi-data-platform/resources/fr/01_dalila_cahier_des_charges.md` |
| **Afif** | Agents internes de l'AFI, pour les marchés publics | `…/05_marches_cahier_des_besoins_fonctionnels.md`, `…/06_marches_cahier_des_charges_assistant_ia.md` |

**Tout tourne en local**, sans aucune API externe d'IA : LLM et embeddings avec Ollama, voix avec whisper et Piper. Les données viennent de la plateforme `afi-data-platform` (API sur `127.0.0.1:8800`).

## Démarrer

L'installation pas à pas, pour Mac et Windows, est dans **[INSTALL.md](INSTALL.md)**. En bref, sur Mac :

```bash
python3.12 -m venv .venv && .venv/bin/pip install -e ".[dev]"
cp .env.example .env
.venv/bin/python outils/verifier_machine.py
.venv/bin/python -m pytest
```

Lancer Afifa (plateforme et Ollama démarrés) puis lui poser une question :

```bash
.venv/bin/python -m afifa.api
curl -s -X POST 127.0.0.1:8810/carte/chatbot -H 'Content-Type: application/json' -d '{"message": "terrain 3000 m² à Sfax"}'
```

Lancer l’interface de démonstration autonome d’Afifa (réponses et carte fictives) :

```powershell
python afifa/front/serve_demo.py
```

Ouvrir ensuite `http://127.0.0.1:8000`. Les détails de branchement au service `/chat` et à la carte AFI sont dans [afifa/front/README.md](afifa/front/README.md).

## Où sont les choses

| Dossier | Contenu |
|---|---|
| `config/` | **Tous les réglages** : moteurs, langues, score, adresses. On change un modèle ici, jamais dans le code (D-BNF10) |
| `commun/` | Socle partagé par les deux agents : configuration, client de la plateforme, passerelle LLM avec repli, garde des arguments, vérificateur des chiffres, vocabulaire des activités |
| `afifa/` | Afifa : API (`api.py`), contrat JSON, graphe (`graphe/pipeline.py`), consignes du LLM, widget web autonome (`front/`) |
| `afif/` | Afif (à venir) |
| `outils/` | Scripts : `verifier_machine.py` (bilan du poste), `verifier_depot.py` (aucune clé ni fichier interdit dans Git) |
| `tests/` | Tests nommés d'après les exigences : `test_D_BNF9_…` prouve D-BNF9 |
| `docs/` | [Matrice des exigences](docs/exigences.md), [architecture](docs/architecture.md), [plan](docs/plan.md), [décisions](docs/decisions.md), [à faire](docs/a_faire.md) |

## Règles de travail

Les règles permanentes sont dans le `CLAUDE.md` du dossier parent. Les plus importantes :
- une branche par petit groupe d'exigences : `<type>/<ID>-<description>` ;
- des commits qui commencent par l'identifiant, par exemple `[D-BNF9] …` ;
- les tests d'abord, et la matrice `docs/exigences.md` mise à jour dans la même PR ;
- jamais de `.env`, de données brutes de l'AFI (SQL, PDF, Excel, Word) ni d'audio dans Git. Pour le vérifier : `python outils/verifier_depot.py`.
