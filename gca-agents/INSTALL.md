# Installation de gca-agents

Comptez environ 10 minutes, plus le téléchargement des modèles sur le poste qui les fait tourner. Aucune clé d'API n'est nécessaire : tout tourne en local.

## Ce qu'il faut avant

| Quoi | Pourquoi | Comment vérifier |
|---|---|---|
| **Python 3.12** | Version de l'équipe (CLAUDE.md) | Mac : `python3.12 --version` ; Windows : `py -3.12 --version` |
| **Git** | Branches et commits | `git --version` |
| **La plateforme `afi-data-platform`** installée et en marche, avec ses tests verts | Toutes les données et tous les chiffres viennent de son API, sur `http://127.0.0.1:8800` | Suivre son `AGENTS.md`, section 4, puis ouvrir http://127.0.0.1:8800/tools |
| **Ollama** (selon le poste, voir plus bas) | LLM et embeddings locaux | `ollama --version` |

Placez `gca-agents/` à côté de `afi-data-platform/`, dans le même dossier parent.

## Mac

```bash
cd gca-agents
python3.12 -m venv .venv
.venv/bin/pip install -e ".[dev]"
cp .env.example .env
```

Ouvrez `.env` et recopiez les mots de passe des rôles en lecture seule (`AFIFA_RO_PASSWORD`, `AFIF_RO_PASSWORD`) depuis le `.env` de `afi-data-platform`. Puis :

```bash
.venv/bin/python outils/verifier_machine.py     # bilan du poste : lisez les lignes AVERT et ERREUR
.venv/bin/python -m pytest                      # les tests doivent passer
```

**Ollama sur le Mac de l'équipe** (le poste de démonstration). Les noms des modèles sont ceux de `config/moteurs.yaml` :

```bash
ollama serve                 # ou lancez l'application Ollama
ollama pull qwen3:14b        # LLM principal (≈ 9,3 Go ; machine de 16 Go ou moins : qwen3:8b dans config/moteurs.yaml)
ollama pull qwen3:4b         # LLM de secours
ollama pull bge-m3           # embeddings
```

Pour que les PC de l'équipe utilisent cet Ollama (décision Q3), lancez-le sur le **partage de connexion de l'équipe** seulement, jamais sur le réseau de l'école :

```bash
OLLAMA_HOST=0.0.0.0 ollama serve
```

## Windows

Dans PowerShell :

```powershell
cd gca-agents
py -3.12 -m venv .venv
.venv\Scripts\pip install -e ".[dev]"
copy .env.example .env
```

Ouvrez `.env` avec le Bloc-notes et recopiez les mots de passe des rôles en lecture seule depuis le `.env` de `afi-data-platform`. Puis :

```powershell
.venv\Scripts\python outils\verifier_machine.py
.venv\Scripts\python -m pytest
```

**Quel LLM sur un PC Windows ?** `verifier_machine.py` vous le dit, selon la mémoire (décision Q3) :
- **16 Go ou plus** : installez Ollama pour Windows, puis `ollama pull qwen3:4b` ;
- **moins de 16 Go** : pas de LLM en local. Les tests utilisent un LLM factice. Pour les essais réels, mettez dans `.env` l'adresse du Mac sur le partage de connexion de l'équipe, par exemple `OLLAMA_URL=http://172.20.10.2:11434`.

Seules les adresses locales ou privées sont acceptées : une adresse sur internet est refusée au démarrage (D-BNF9).

## Lancer Afifa

Voir `Notes explicatives/Guide_lancer_Afifa.html` : `python -m afifa.api`, puis la page de test `http://127.0.0.1:8810/afifa/demo`.

## Si quelque chose ne va pas

Lancez d'abord `outils/verifier_machine.py` et lisez la ligne `→` sous chaque `AVERT` ou `ERREUR`.

| Message | Que faire |
|---|---|
| `Python … il faut Python 3.12` | Installez Python 3.12 et recréez le `.venv` avec lui |
| `Configuration … invalide` | Le message nomme le fichier de `config/` et la clé à corriger |
| `D-BNF9 : … n'est pas une adresse locale` | Une adresse de `config/` ou de `.env` pointe vers internet : remettez une adresse locale |
| `Plateforme injoignable` | Dans `afi-data-platform` : `docker compose up -d db scheduler` (son `AGENTS.md`, section 4) |
| `Contrôles … en échec` | Dans `afi-data-platform` : `cli checks --failed` ; une source jamais chargée se charge par `cli run <id>` |
| `Ollama injoignable` | Lancez Ollama, ou mettez `OLLAMA_URL` vers le Mac de l'équipe |
| `modèles manquants` | Lancez les commandes `ollama pull …` affichées |
| `pytest` ne trouve pas `commun` | Lancez `pytest` depuis le dossier `gca-agents/`, avec le Python du `.venv` |

## Avant chaque commit

```bash
.venv/bin/python outils/verifier_depot.py        # Windows : .venv\Scripts\python outils\verifier_depot.py
.venv/bin/python -m pytest
```

`verifier_depot.py` refuse les clés, les mots de passe écrits en clair et les fichiers interdits : `.env`, SQL, PDF, Excel, Word, bases de données, audio, modèles.
