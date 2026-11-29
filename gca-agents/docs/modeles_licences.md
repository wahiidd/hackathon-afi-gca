# Modèles, voix, données et bibliothèques : licence et coût

> Livrable D-LIV4 et exigence D-BNF12 du cahier [01] : « Licence et coût de chaque API ou modèle connus et
> déclarés ; liste complète dans les livrables ». Établi le 28/11/2026 (B61), licences relevées à la source : fiche
> du modèle sur Hugging Face, fichier `MODEL_CARD` de chaque voix Piper, métadonnées des paquets Python installés,
> dépôt GitHub de chaque moteur.
>
> **Tenu à jour par un test** : `tests/commun/test_D_BNF12_D_LIV4_licences.py` échoue si un modèle ou une voix de
> `config/moteurs.yaml`, une dépendance de `pyproject.toml` ou de la plateforme manque ici, ou si la licence d'un
> paquet installé diffère de celle écrite ici. `python -m outils.licences` affiche la liste relevée sur la machine.

## 1. En bref

- **Aucune API payante, aucun service d'IA en ligne** (contrainte n° 1 de l'équipe, D-BNF9) : le coût par question
  est **0 €**. Tout tourne sur la machine de l'équipe (Mac M4 Pro, 24 Go) ou sur un serveur de l'AFI.
- **Toutes les licences permettent l'usage par l'AFI**, sauf trois voix de synthèse (section 3) : la voix turque est
  **non commerciale** (CC BY-NC-SA 4.0) et les voix anglaise et arabe dérivent de données Lessac sous **licence de
  recherche**. Pour la démonstration (évaluation), c'est permis ; **avant une mise en production, il faut les
  remplacer** (voir `docs/a_faire.md`).
- Deux licences « réciproques » à connaître, sans effet pour un usage interne de l'AFI : **GPL-3.0** pour le moteur
  Piper (`piper1-gpl`), **LGPL-3.0** pour `psycopg` et le corpus TSAC. Elles imposent seulement de redonner le code
  source modifié si l'AFI **distribue** ces logiciels à des tiers.
- **Coût d'une mise en production** : celui du serveur (au moins 24 Go de mémoire pour le LLM 14B, la voix et la
  base ; un GPU accélère la voix) et de son exploitation, à chiffrer par l'AFI selon son hébergeur. Aucun coût de
  licence, aucun abonnement.

Légende du statut : **utilisé** (installé et appelé par le code aujourd'hui) · **prévu** (choisi et configuré, branché
à une étape à venir : voix B18, recherche par le sens B17) · **banc** (comparé par `outils/banc_llm.py`, pas en
service).

## 2. Modèles d'IA

| Élément | Rôle | Version / taille | Licence | Coût | Statut | Source de la licence |
|---|---|---|---|---|---|---|
| `qwen3:14b` | LLM principal d'Afifa et d'Afif (Q20), réflexion coupée | Qwen3 14B, 4 bits, 9,3 Go | Apache-2.0 | 0 € | utilisé | huggingface.co/Qwen/Qwen3-14B |
| `qwen3:4b-instruct` | LLM de secours (Q41) | Qwen3 4B Instruct 2507, 2,5 Go | Apache-2.0 | 0 € | utilisé | huggingface.co/Qwen/Qwen3-4B-Instruct-2507 |
| `qwen3:8b` | Banc ; LLM pour une machine de 16 Go | Qwen3 8B, 5,2 Go | Apache-2.0 | 0 € | banc | huggingface.co/Qwen/Qwen3-8B |
| `qwen3:4b` | Banc (réfléchit toujours, écarté, R16) | Qwen3 4B, 2,5 Go | Apache-2.0 | 0 € | banc | huggingface.co/Qwen/Qwen3-4B |
| `bge-m3` | Embeddings (recherche par le sens) | BAAI bge-m3, 1,2 Go, vecteurs de 1 024 | MIT | 0 € | prévu (B17) | huggingface.co/BAAI/bge-m3 |
| `faster-whisper-small` | Reconnaissance vocale (service `afi-data-platform/voix`, int8, CPU) | Whisper small converti pour CTranslate2 (Systran), 460 Mo | MIT | 0 € | utilisé (29/11) | huggingface.co/Systran/faster-whisper-small |
| `large-v3-turbo` | Reconnaissance vocale des 7 langues (whisper.cpp) : variante plus précise, plus lente sur CPU | Whisper large-v3-turbo, 1,6 Go | MIT | 0 € | possible (voix.toml) | huggingface.co/openai/whisper-large-v3-turbo |
| `whisper-tn-ct2` | Reconnaissance vocale du tunisien (faster-whisper) | 250 Mo | Apache-2.0 | 0 € | prévu (B18) | cahier [01], annexe III (dépôt exact à noter au téléchargement) |

## 3. Voix de synthèse (Piper)

Chaque voix a la licence de ses **données d'enregistrement** (fichier `MODEL_CARD` de `rhasspy/piper-voices`).

| Élément | Langue | Données | Licence | Coût | Statut | Source de la licence |
|---|---|---|---|---|---|---|
| `fr_FR-siwis-medium` | français (et repli annoncé de rien) | SIWIS (Université d'Édimbourg) | CC-BY-4.0 | 0 € | prévu (B18) | MODEL_CARD fr/fr_FR/siwis/medium |
| `en_US-lessac-medium` | anglais | Lessac, Blizzard 2013 | ⚠ licence de recherche Lessac (pas d'usage commercial) | 0 € | prévu (B18) | MODEL_CARD en/en_US/lessac/medium ; cstr.ed.ac.uk, licence Blizzard 2013 |
| `ar_JO-kareem-medium` | arabe ; repli annoncé du tunisien, de l'algérien et du libyen (Q8) | arabicttstrain (aucune licence déclarée), affinée depuis la voix Lessac | ⚠ non déclarée + recherche Lessac | 0 € | prévu (B18) | MODEL_CARD ar/ar_JO/kareem/medium ; dépôt GitHub sans licence |
| `de_DE-thorsten-medium` | allemand | Thorsten-Voice | CC0-1.0 | 0 € | prévu (B18) | MODEL_CARD de/de_DE/thorsten/medium |
| `tr_TR-dfki-medium` | turc | DFKI (MaryTTS), affinée depuis la voix Lessac | ⚠ CC-BY-NC-SA-4.0 (non commercial) | 0 € | prévu (B18) | MODEL_CARD tr/tr_TR/dfki/medium |

## 4. Moteurs et services locaux

| Élément | Rôle | Version | Licence | Coût | Statut | Source de la licence |
|---|---|---|---|---|---|---|
| `ollama` | Sert les LLM et les embeddings en local | 0.40.18 | MIT | 0 € | utilisé | github.com/ollama/ollama |
| `whisper.cpp` | Moteur de reconnaissance vocale (Metal) | — | MIT | 0 € | prévu (B18) | github.com/ggml-org/whisper.cpp |
| `faster-whisper` | Moteur de reconnaissance du tunisien (CTranslate2) | — | MIT | 0 € | prévu (B18) | github.com/SYSTRAN/faster-whisper |
| `piper-tts` | Moteur de synthèse vocale (`piper1-gpl`) | — | GPL-3.0 | 0 € | prévu (B18) | github.com/OHF-Voice/piper1-gpl |
| `PostgreSQL` | Base de la plateforme | 16.16 | PostgreSQL | 0 € | utilisé | postgresql.org/about/licence |
| `PostGIS` | Géométries des zones et des lots | 3.7.0 | GPL-2.0 | 0 € | utilisé | github.com/postgis/postgis |
| `pgvector` | Vecteurs pour la recherche par le sens | 0.8.7 | PostgreSQL | 0 € | utilisé | github.com/pgvector/pgvector |
| `Tesseract` | OCR des cahiers des charges (fra, ara) | — | Apache-2.0 | 0 € | utilisé | github.com/tesseract-ocr/tesseract |
| `Docker` | Conteneurs de la plateforme (image `python:3.12-slim`, `pgvector/pgvector:pg16`) | — | Apache-2.0 (Docker Engine) | 0 € | utilisé | github.com/moby/moby |
| `Python` | Langage des agents et de la plateforme | 3.12 | PSF-2.0 | 0 € | utilisé | python.org/psf/license |

## 5. Bibliothèques Python des agents (`gca-agents/pyproject.toml`)

Licences lues dans les métadonnées des paquets installés (`.venv`, 28/11/2026). Les dépendances indirectes
principales sont listées aussi.

| Élément | Rôle | Version | Licence | Coût | Statut | Source de la licence |
|---|---|---|---|---|---|---|
| `pydantic` | Contrats de données, configuration | 2.14.4 | MIT | 0 € | utilisé | métadonnées du paquet |
| `pyyaml` | Lecture de la configuration et des fiches | 6.0.4 | MIT | 0 € | utilisé | métadonnées du paquet |
| `httpx` | Appels à la plateforme et à Ollama | 0.29.0 | BSD-3-Clause | 0 € | utilisé | métadonnées du paquet |
| `fastapi` | API d'Afifa (`POST /carte/chatbot`) | 0.165.0 | MIT | 0 € | utilisé | métadonnées du paquet |
| `uvicorn` | Serveur de l'API | 0.54.0 | BSD-3-Clause | 0 € | utilisé | métadonnées du paquet |
| `psycopg` | Lecture seule de la base (`afifa_ro`, `afif_ro`) | 3.3.9 | LGPL-3.0-only | 0 € | utilisé | métadonnées du paquet |
| `psycopg-binary` | Pilote compilé de psycopg | 3.3.9 | LGPL-3.0-only | 0 € | utilisé | métadonnées du paquet |
| `pytest` | Tests | 8.4.2 | MIT | 0 € | utilisé | métadonnées du paquet |
| `pydantic_core` | Dépendance de pydantic | 2.50.5 | MIT | 0 € | utilisé | métadonnées du paquet |
| `starlette` | Dépendance de fastapi | 1.10.0 | BSD-3-Clause | 0 € | utilisé | métadonnées du paquet |
| `anyio` | Dépendance de httpx et fastapi | 4.16.0 | MIT | 0 € | utilisé | métadonnées du paquet |
| `httpcore` | Dépendance de httpx | 1.0.9 | BSD-3-Clause | 0 € | utilisé | métadonnées du paquet |
| `certifi` | Certificats racine (dépendance de httpx) | 2026.11.20 | MPL-2.0 | 0 € | utilisé | métadonnées du paquet |
| `click` | Dépendance de uvicorn | 8.5.1 | BSD-3-Clause | 0 € | utilisé | métadonnées du paquet |
| `rdflib` | Ontologie OWL/RDF, Turtle, SPARQL (B16) | 7.6.0 | BSD-3-Clause | 0 € | utilisé | métadonnées du paquet |
| `owlrl` | Raisonneur OWL 2 RL, sans Java (B16, Q12) | 7.6.2 | W3C-20150513 | 0 € | utilisé | métadonnées du paquet |
| `pyparsing` | Dépendance de rdflib (SPARQL) | 3.x | MIT | 0 € | utilisé | métadonnées du paquet |
| `owlready2` | Outil local, hors dépendances : lance HermiT pour la preuve de cohérence (Q12) | 0.51 | LGPL-3.0-or-later | 0 € | utilisé (Mac, à la main) | métadonnées du paquet |
| `HermiT` | Raisonneur OWL 2 DL complet (Java), fourni avec owlready2 | 1.4 | LGPL-3.0 | 0 € | utilisé (Mac, à la main) | hermit-reasoner.com |

## 6. Bibliothèques Python de la plateforme (`afi-data-platform/requirements.txt`)

| Élément | Rôle | Version | Licence | Coût | Statut | Source de la licence |
|---|---|---|---|---|---|---|
| `APScheduler` | Lancement des sources à leur heure | 3.11.3 | MIT | 0 € | utilisé | PyPI |
| `beautifulsoup4` | Lecture des pages web officielles | 4.15.0 | MIT | 0 € | utilisé | PyPI |
| `openpyxl` | Lecture des fichiers Excel de l'AFI | 3.1.5 | MIT | 0 € | utilisé | PyPI |
| `python-docx` | Lecture des documents Word | 1.2.0 | MIT | 0 € | utilisé | PyPI |
| `pymupdf` | Lecture des PDF (cahiers des charges) | 2.2 | ⚠ AGPL-3.0 (ou licence commerciale Artifex) | 0 € | utilisé | PyPI, artifex.com |
| `requests` | Collecte des sources | 2.34.2 | Apache-2.0 | 0 € | utilisé | PyPI |
| `shapely` | Calculs géométriques | 2.2.0 | BSD-3-Clause | 0 € | utilisé | PyPI |

`psycopg[binary]`, `fastapi`, `uvicorn`, `PyYAML` et `pytest` sont aussi utilisés par la plateforme (section 5).
**PyMuPDF est sous AGPL-3.0** : sans effet pour un usage interne, mais si la plateforme est un jour offerte comme
service à des tiers, l'AFI devra publier son code ou acheter la licence commerciale d'Artifex (ou passer à `pypdf`,
BSD-3).

## 7. Données et corpus

| Élément | Rôle | Licence | Coût | Statut | Source de la licence |
|---|---|---|---|---|---|
| `Données de l'AFI` | Zones, lots, prix, cahiers des charges, base de connaissances (`afi.sql`, PDF) | Propriété de l'AFI, fournies pour le hackathon ; jamais dans Git | 0 € | utilisé | AFI |
| `Sites officiels` | JORT, TUNEPS, BCT (cours du change), APII, site de l'AFI : collecte de la plateforme | Données publiques de l'administration tunisienne | 0 € | utilisé | sites eux-mêmes |
| `TSAC` | Corpus tunisien : comptes de mots du lexique (B10) | LGPL-3.0 | 0 € | utilisé | dépôt TSAC ; seuls des comptes entrent dans Git |
| `linto-dataset-text-ar-tn` | Corpus tunisien : comptes de mots du lexique (B10) | Apache-2.0 | 0 € | utilisé | huggingface.co/datasets/linagora/linto-dataset-text-ar-tn |
| `OpenStreetMap` | Fond de carte (tuiles hors ligne ou en ligne, à décider) | ODbL-1.0 (attribution « © OpenStreetMap ») | 0 € | prévu (front) | openstreetmap.org/copyright |

## 8. Front (prototype et carte)

| Élément | Rôle | Licence | Coût | Statut | Source de la licence |
|---|---|---|---|---|---|
| `Leaflet` | Carte du prototype `dev/dalila-2` | BSD-2-Clause | 0 € | utilisé (prototype) | github.com/Leaflet/Leaflet |
| `MapLibre GL JS` | Carte du front final (proposé) | BSD-3-Clause | 0 € | prévu (front) | github.com/maplibre/maplibre-gl-js |
| `three.js` | Scène 3D (B21) | MIT | 0 € | prévu (front) | github.com/mrdoob/three.js |
| `@ricky0123/vad-web` | Détection de fin de parole dans le navigateur (Silero VAD) | ISC (Silero VAD : MIT) | 0 € | prévu (B18) | npm @ricky0123/vad-web |

## 9. Ce qui a été écarté pour sa licence

| Élément | Raison |
|---|---|
| `Whisperv3-tunisian-codeswitch` | Licence non déclarée (Q7) |
| `tunisian-xtts-v1` | Dépend de la licence Coqui CPML, non commerciale (Q8) |
| API d'IA en ligne (OpenAI, Gemini, Anthropic…) | Contrainte n° 1 : aucune donnée vers l'extérieur ; coût par requête |
