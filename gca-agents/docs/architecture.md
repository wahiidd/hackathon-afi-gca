# Architecture de `gca-agents/`

> Proposée le 26/11/2026, validée le 27/11/2026. Les choix sont numérotés `Q…` et leurs décisions sont dans [decisions.md](decisions.md) §5.
> Les exigences citées renvoient à [exigences.md](exigences.md).

## 1. Principes

1. **Deux agents indépendants, un socle commun.** `afifa/` et `afif/` ne s'importent jamais l'un l'autre. Ils partagent seulement `commun/` (CLAUDE.md, règle 7).
2. **Le LLM choisit les outils, le code calcule.** Le LLM comprend la question, **choisit lui-même les outils à appeler** (appel d'outils d'Ollama, Q26) et met en forme la réponse. Les chiffres, les seuils, les délais, les scores et les balises cliquables sont produits par du code à partir des outils de la plateforme. Le LLM ne fournit jamais un chiffre (D-BNF1, A-BF02, [06] XII « l'IA générative ne doit pas être l'unique mécanisme de calcul »).
3. **Un vérificateur codé ferme la porte.** Aucune réponse ne sort sans passer par lui : chiffres, sources, balises, langue, mention « projet à valider » pour Afif.
4. **Tout est local.** LLM, embeddings, reconnaissance et synthèse vocales tournent sur la machine. Aucun appel réseau sortant, hormis la plateforme et Ollama sur `127.0.0.1` ou le réseau local (Q3). Un test le vérifie (D-BNF9, A-SEC).
5. **Tout réglage est dans `config/`.** Changer de modèle, de voix, de langue active, de poids du score ou de délai d'alerte ne touche pas au code (D-BNF10, D-UC16, A-ANX2).
6. **Toujours une réponse en texte.** Si un moteur tombe, on descend d'un niveau : modèle principal, puis modèle de secours, puis réponse sans IA tirée des outils et de la base de connaissances (D-BNF4).
7. **Simple à lire pour une équipe qui débute.** Python 3.12, FastAPI, Pydantic, du JavaScript sans étape de compilation, et pas de cadre d'agents lourd (Q26).

---

## 2. Machine et modèles locaux

### 2.1 Ce que ce Mac peut faire (relevé du 26/11/2026)

| Élément | Valeur | Conséquence |
|---|---|---|
| Puce | Apple **M4 Pro**, 12 cœurs CPU (8 performance + 4 efficacité), GPU 16 cœurs, Metal 4 | Ollama et whisper.cpp utilisent le GPU via Metal |
| Mémoire | **24 Go** unifiés (CPU et GPU partagés) | Un LLM de 8 à 14 milliards de paramètres en 4 bits, mais pas deux gros modèles à la fois |
| Disque | 237 Go libres sur 460 Go | Largement assez pour les modèles (≈ 20 Go en tout) |
| Système | macOS 27.0.1 | — |
| Ollama | **Installé (client 0.40.18), serveur arrêté, aucun modèle téléchargé** (`~/.ollama` : 48 Ko) | À lancer, puis `ollama pull` des modèles vendredi, avant d'arriver à ESPRIT |
| Python | 3.12 (Homebrew) et 3.14 par défaut | Créer le `.venv` avec **python3.12** explicitement |
| Node | 26.5 | Seulement pour Playwright (tests du front) |
| Docker | Plateforme en marche (`afi-datapool-db`, `afi-datapool-scheduler`) | La VM Docker prend 2 à 3 Go de mémoire : la limiter à 3 Go |
| whisper.cpp, Piper, ffmpeg, mkcert | **Absents** | `brew install whisper-cpp mkcert` ; Piper par `pip` |

**Budget mémoire visé pendant la démo** : macOS et navigateur ≈ 6 Go, Docker ≈ 3 Go, LLM 8B ≈ 6 Go (cache de contexte compris), bge-m3 ≈ 1,2 Go, whisper turbo ≈ 1,6 Go, modèle tunisien ≈ 0,3 Go, Piper ≈ 0,1 Go. Total ≈ 18 Go sur 24 : il reste une marge. Avec un 14B (≈ 10 à 11 Go), on passe à ≈ 23 Go : trop juste si le navigateur et la 3D tournent en même temps.

### 2.2 Modèles proposés

| Rôle | Modèle proposé | Licence | Taille | Temps visé sur ce Mac (à mesurer vendredi) |
|---|---|---|---|---|
| LLM principal (Afifa et Afif) | **Qwen3 14B** instruct (`qwen3:14b`, 4 bits), mode « réflexion » coupé (Q20 tranchée le 27/11) | Apache-2.0 | ≈ 9,3 Go (9,9 Go chargé, contexte 8192) | Mesuré au banc : ≈ 18 jetons/s ; fil complet d'Afifa p50 8,1 s, **p95 15,4 s** (D-BNF2 : 35 s) |
| LLM pour petite machine | Qwen3 8B (`qwen3:8b`) | Apache-2.0 | ≈ 5,2 Go | Mesuré au banc : ≈ 32 jetons/s, p95 10,1 s, mais 87 % de réussite contre 97 % pour le 14B. À choisir dans `config/moteurs.yaml` sur une machine de 16 Go ou moins |
| LLM de secours | Qwen3 4B (`qwen3:4b`) | Apache-2.0 | ≈ 2,6 Go | p95 ≤ 8 s. Sert si le principal est trop lent ou en panne |
| Dernier repli | **Sans IA** : gabarits remplis par le code avec les résultats des outils et la base de connaissances | — | — | ≤ 2 s (D-BNF4) |
| Forme du tunisien (option) | ESPRIT-Derja-Qwen3-8B-v2, s'il existe en GGUF | Apache-2.0 | ≈ 5 Go | Seulement pour reformuler en derja ; sa fiche le dit peu fiable sur les faits. À tester contre Qwen3 sur 20 phrases. Il ne tient pas en mémoire en même temps que le principal |
| Embeddings | **bge-m3** (`ollama pull bge-m3`) | MIT | ≈ 1,2 Go, vecteurs de 1 024 | ≤ 150 ms par question. Branché sur la plateforme par `.env` (`EMBED_PROVIDER=ollama`, `EMBED_MODEL=bge-m3`) puis `cli embed` |
| Reconnaissance vocale : 7 langues | **whisper large-v3-turbo** via **whisper.cpp** (Metal) | MIT (modèle et moteur) | ≈ 1,6 Go (≈ 0,6 Go en q5) | Estimation : ≈ 1 s pour 8 s de parole. **p95 ≤ 2,5 s** après la fin de la phrase (D-BNF3 : 4 s) |
| Reconnaissance vocale : tunisien | **whisper-tn-ct2** via faster-whisper (CTranslate2, processeur) | Apache-2.0 (CTranslate2 : MIT) | ≈ 250 Mo | Le cahier annonce 3 à 4 s sur 4 cœurs ; viser **p95 ≤ 2,5 s** sur le M4 Pro. Taux d'erreur annoncé : 30,4 % des mots |
| Reconnaissance vocale : alternative tunisienne | linto-asr-ar-tn-0.1 (Vosk) | Apache-2.0 | — | À essayer seulement si whisper-tn-ct2 déçoit. On écarte Whisperv3-tunisian-codeswitch : **licence non déclarée** |
| Synthèse vocale | **Piper** (paquet `piper-tts`), voix `fr_FR`, `en_US`, `ar_JO` (seule voix arabe), `de_DE`, `tr_TR` | Moteur : la suite active `piper1-gpl` est sous **GPL-3.0** (l'ancien dépôt était MIT). **Chaque voix a sa propre licence**, à recopier depuis sa fiche | 60 à 120 Mo par voix | ≤ 0,5 s pour une phrase. Tunisien, algérien et libyen lus avec la voix arabe, **en le disant** (D-BF8) |
| Voix tunisienne (option) | silma-tts-derja (F5-TTS) ou tunisian-xtts-v1 | Annoncées Apache-2.0 ; **XTTS dépend de la licence Coqui CPML (non commerciale), à vérifier** | 1 à 2 Go | Lent sans GPU NVIDIA : à mesurer avant d'y penser (Q8) |
| Détection de fin de parole (navigateur) | Silero VAD via `@ricky0123/vad-web` | MIT et ISC | ≈ 2 Mo | Sert à D-BF13 et à couper l'enregistrement tout de suite |

Les chiffres de vitesse sont des **estimations** à confirmer par `outils/banc_llm.py` et `outils/mesurer.py --voix` vendredi. Décision Q20 : **Qwen3 8B par défaut, mode réflexion désactivé**. Tout se règle dans `config/moteurs.yaml`.

**Réserve sur le mode réflexion de Qwen3** (risque R16)

Qwen3 est un modèle « hybride » : il peut raisonner avant de répondre (« réflexion ») ou répondre tout de suite. On coupe la réflexion (`think: false` dans l'API d'Ollama) pour tenir les temps de réponse. Ce choix a trois contreparties :

1. **Qualité.** Sans réflexion, Qwen3 choisit moins bien ses outils et les enchaîne moins bien sur une demande à plusieurs critères (D-BF10). Il comprend peut-être aussi moins bien le dialecte. Le banc mesure donc le **choix des outils avec et sans réflexion**, sur les mêmes 30 questions, en plus de la vitesse.
2. **Traces.** Selon la version d'Ollama et du gabarit du modèle, des balises `<think></think>` vides, ou même du raisonnement, peuvent rester dans la réponse. La passerelle les retire, et le vérificateur rejette toute trace restante.
3. **Réglages.** Qwen déconseille le décodage glouton en mode sans réflexion, car il provoque des répétitions. On suit ses réglages recommandés : température 0,7, top_p 0,8, top_k 20, min_p 0. Les températures basses prévues au départ (0,2 et 0,4) sont abandonnées. La stabilité vient des sorties structurées et du vérificateur, pas d'une température basse.

Si le banc montre que le choix des outils est nettement moins bon sans réflexion, deux replis sont possibles. D'abord, la réflexion activée **seulement au tour de choix des outils**, avec un plafond de jetons, tant que le p95 reste sous 35 s. Sinon, une variante « Instruct » de Qwen3 sans réflexion, si elle existe dans une taille qui tient en mémoire (à vérifier).

### 2.3 Autres briques et leur licence

FastAPI (MIT), Pydantic (MIT), httpx (BSD-3), rdflib (BSD-3), owlrl (licence W3C), pySHACL (Apache-2.0), MapLibre GL JS (BSD-3), PMTiles (BSD-3) avec un fond Protomaps tiré d'OpenStreetMap (données ODbL), three.js (MIT), Turf.js (MIT), Chart.js (MIT), Playwright (Apache-2.0), pytest (MIT), jiwer (Apache-2.0) pour le taux d'erreur de mots, mkcert (BSD-3). La liste complète, avec le coût (0 € : tout est local), va dans `docs/modeles_licences.md` (D-BNF12, D-LIV4).

---

## 3. Arborescence

```
gca-agents/
├── README.md                 présentation, démarrage en 5 commandes
├── INSTALL.md                installation pas à pas, Mac et Windows (D-LIV1, D-BNF11)
├── pyproject.toml            dépendances (Python 3.12), extras [voix] [ontologie] [dev]
├── .env.example              adresses de la plateforme et d'Ollama, mots de passe des rôles en lecture seule
├── .gitignore                .env, var/, modèles, audio, *.db, PDF, xlsx, docx, afi.sql
├── config/                   TOUT le réglable, sans toucher au code
│   ├── moteurs.yaml          LLM principal et de secours, embeddings, reconnaissance et synthèse par langue
│   ├── langues.yaml          les 8 langues : code, écriture, sens d'écriture, voix, repli annoncé
│   ├── score.yaml            critères, poids et seuil de réorientation du score (D-PRD3, D-PRD4)
│   ├── afifa.yaml            limites (500 caractères, 20 messages), N sessions pour apprendre, contact AFI
│   ├── afif.yaml             profils de démo, seuils de rappel (paramètres internes, pas des délais légaux)
│   └── services.yaml         adresses de la plateforme, d'Afifa et d'Afif (toutes locales, D-BNF9)
├── commun/                   socle partagé, sans logique métier propre à un agent
│   ├── config.py             lit .env et config/*.yaml
│   ├── contrats.py           modèles Pydantic communs (§4.3)
│   ├── parametres_outils.py  paramètres typés des 9 outils de la plateforme ; schémas pour l'appel d'outils (Q26)
│   ├── plateforme.py         client de l'API 8800 (géométries des lots : en B06)
│   ├── llm/                  passerelle locale : ollama.py, sans_ia.py, passerelle.py (repli en cascade)
│   ├── verificateur/         chiffres.py, sources.py, balises.py, ecriture.py
│   ├── langue/               detection.py, arabizi.py, normalisation.py, nombres_en_lettres.py
│   ├── voix/                 reconnaissance.py (whisper.cpp, faster-whisper), synthese.py (Piper)
│   ├── securite.py           encadrement des données dans les consignes, filtre d'instructions (D-BNF14, A-SEC)
│   ├── anonymiser.py         noms, téléphones, CIN, RNE, courriels (D-BNF16)
│   └── journal.py            journal JSON horodaté, sans donnée personnelle
├── afifa/                    agente des investisseurs : les 8 modules du cahier [01] VI.3 (D-MOD)
│   ├── api.py                FastAPI, port 8810
│   ├── communication/        routes, contrat JSON, balises [[ZONE]] [[LOT]] [[CHOIX]] [[PDF]]
│   ├── graphe/               etat.py, pipeline.py, noeuds/*.py (§5)
│   ├── traitement/           recherche, proximite, qualification, procedure, etude, score, visite, scene3d
│   ├── semantique/           ontologie (génération), sparql, concepts (liaison), vecteurs
│   ├── services_afi/         les 8 fiches et l'arbre de questions à choix (D-BF22 à D-BF24)
│   ├── sources/              lecture des passages de /search, priorité aux outils (D-BF14)
│   ├── apprentissage/        reperage, candidats, controles, publication, journal (§8)
│   ├── administration/       back-office : journal, annulation, état des URL, besoins (D-BF12, D-BF15, D-BF21)
│   ├── consignes/            textes des consignes du LLM, un fichier par tâche
│   └── front/                index.html, css/, js/, vendor/ (§6)
├── afif/                     assistant des marchés publics (§9)
│   ├── api.py                FastAPI, port 8820
│   ├── graphe/               même forme que celui d'Afifa, avec ses propres nœuds
│   ├── juridique/            réponses citées, étiquettes de rang, conflits
│   ├── regles/               moteur de délais déterministe et référentiel (Q5)
│   ├── plan/                 contrôle du plan annuel (art. 50)
│   ├── suivi/                appels d'offres, événements, alertes
│   ├── execution/            suivi d'exécution sur données fictives (Q17)
│   ├── veille/               relevé ONMP et JORT
│   ├── brouillons/           gabarits « PROJET À VALIDER »
│   ├── garde.py              actions réservées bloquées (A-BF18)
│   └── front/                discussion, plan, appels d'offres, veille, tableau de bord DG
├── donnees/                  données de configuration versionnées (pas de données brutes de l'AFI)
│   ├── ontologie/            tbox.ttl (classes et relations), synonymes/*.yaml (de, tr, dz, ly…)
│   ├── services/             les 8 services : structure des fiches et liens vers kb_qa
│   └── afif/                 referentiel_delais.yaml, commissions.yaml, indicateurs.yaml, demo_execution.yaml (FICTIF)
├── tests/
│   ├── commun/  afifa/  afif/            tests nommés d'après les exigences : test_D_BF22_….py
│   ├── jeu_test/afifa/*.yaml             questions multilingues et réponses attendues (§10)
│   ├── jeu_test/afif/*.yaml
│   └── fixtures/                         réponses enregistrées de la plateforme, pour tester sans elle
├── outils/
│   ├── verifier_machine.py   puce, mémoire, Ollama, modèles, plateforme : dit ce qui manque
│   ├── installer.py          télécharge les modèles et les voix, génère l'ontologie (Mac et Windows)
│   ├── lancer.py             démarre Afifa et Afif, et vérifie la plateforme
│   ├── banc_llm.py           compare les LLM sur 30 questions : vitesse et qualité
│   ├── generer_ontologie.py  base de l'AFI → var/ontologie/v1.ttl
│   └── mesurer.py            rejoue le jeu de test → docs/mesures.md (D-LIV3)
├── docs/                     exigences, architecture, plan, decisions, a_faire, mesures, modeles_licences, limites, demo
└── var/                      (ignoré par Git) bases SQLite, versions de l'ontologie, audio temporaire, modèles
```

Ports : plateforme **8800**, Afifa **8810**, Afif **8820**, Ollama **11434**. Afifa sert son front sur `/` ; Afif sur `/afif/`.

---

## 4. Le module commun

### 4.1 Client de la plateforme (`commun/plateforme.py`)

- `outil(nom, **params) -> EnveloppeOutil` : appelle `GET /tools/<nom>`, valide la réponse `{tool, data, sources, notes}`, la met en cache 60 s et la garde pour le vérificateur.
- `chercher(q, agent, code_zone=None, kinds=None, limit=8) -> list[Passage]` : appelle `/search`. Les passages servent **à expliquer et à citer, jamais à donner un chiffre**. Si `tool` est renseigné, le graphe appelle cet outil pour les chiffres.
- `fraicheur()` et `controles(echecs=True)` : `/freshness` et `/checks`, pour le back-office et pour avertir quand une source est périmée.
- Avant tout appel, les paramètres passent par les modèles de `commun/parametres_outils.py` : un outil qui n'appartient pas à l'agent est refusé (`OutilNonAutorise`), un paramètre faux aussi (`ParametresInvalides`, dont le message peut être renvoyé au LLM). `schema_outil(nom)` donne le schéma de l'outil au format de l'appel d'outils d'Ollama (Q26).
- `geometries_lots(code_zone)` (**reporté en B06**, qui en a besoin le premier) : lecture SQL avec le rôle `afifa_ro` dans `territory.lot_shapes` et `public_lots` (géométrie et numéro du lot, jamais le propriétaire). C'est permis par AGENTS.md §5 ; PR-P6 propose d'en faire un outil.
- Réponses enregistrées pour tester sans la plateforme : `tests/fixtures/plateforme/` (15 cas), à réenregistrer par `outils/enregistrer_fixtures.py` quand la plateforme change ; `pytest -m plateforme` vérifie qu'elles restent fidèles.
- Panne de la plateforme : erreur typée `PlateformeIndisponible`. Le graphe répond alors « je ne peux pas vérifier ce chiffre maintenant » et donne le contact de l'AFI, sans aucun chiffre.

### 4.2 Passerelle LLM locale (`commun/llm/`)

- Deux fonctions :
  - `generer(tache, messages, schema=None, langue="fr", repli=None) -> SortieLLM` ;
  - `choisir_outils(tache, messages, outils, langue="fr") -> DecisionOutils`, qui utilise l'**appel d'outils** d'Ollama (paramètre `tools`).
- `tache` (`agent_outils`, `redaction`, `comprehension`…) est journalisée dans la sortie. Toutes les tâches suivent la même cascade ; des réglages par tâche viendront seulement si le banc d'essai (B07) les justifie.
- `schema` : un modèle Pydantic. On utilise les **sorties structurées** d'Ollama (`format` = schéma JSON) ; la sortie est validée par Pydantic et refaite une fois si elle est invalide. On ne combine pas `format` et `tools` dans un même appel : leur fonctionnement ensemble n'est pas garanti.
- **Garde sur les arguments** (`commun/llm/garde_arguments.py`, D-BF10, D-BF6) : après chaque choix d'outils, un critère (lieu, gouvernorat, activité, surface, montant, devise, filtre « développement régional ») n'est gardé que si le visiteur l'a écrit (messages `user`), arabe, arabizi, chiffres arabes orientaux, nombres en lettres et unités compris. Un identifiant (code de zone, référence) peut venir d'un résultat d'outil ; un résultat d'outil ne justifie jamais un critère. Ce qui est retiré est signalé dans `DecisionOutils.notes` ; un appel qui perd un argument obligatoire est retiré. Un lieu donné comme activité passe dans `near` s'il est vide ; « port de Sfax » pour « un port » est ramené à « port ».
- Les arguments de chaque appel d'outil proposé par le LLM sont validés par Pydantic avant l'appel réel. Un outil hors de la liste de l'agent, ou un argument invalide, est refusé, et le refus est renvoyé au LLM.
- Repli en cascade, avec un délai par niveau : principal (12 s), secours (8 s), puis `sans_ia`, dans un **budget total** (`llm.budget_s`, 25 s, sous les 35 s de D-BNF2) : quand il est épuisé, on ne tente plus le niveau suivant. La réponse indique le niveau utilisé (`source: "llm" | "llm_secours" | "sans_ia"`) et garde chaque essai (modèle, erreur, durée, jetons). En `sans_ia`, `generer` rend le texte de `repli()` fourni par l'agent, sinon un message poli dans la langue du visiteur ; jamais d'exception.
- `keep_alive` (30 min) garde le modèle en mémoire : un rechargement à froid coûte environ 3 s (mesuré le 27/11 pour le 8B).
- Tests : `commun/llm/factice.py` est un faux Ollama qui rejoue un scénario (décision Q3) ; `pytest -m llm` lance les tests contre le vrai Ollama.
- Réflexion coupée (`think: false`, Q20). Réglages recommandés par Qwen pour ce mode : température 0,7, top_p 0,8, top_k 20, min_p 0. Les balises `<think>` restantes sont retirées (voir la réserve du §2.2).
- Consigne système en préfixe fixe, pour profiter du cache de contexte d'Ollama et gagner du temps de lecture.
- **Garde réseau** : la passerelle (`ClientOllama`) refuse toute adresse qui n'est ni la machine, ni un réseau privé, ni un nom en `.local`, même passée directement (D-BNF9, A-SEC).

### 4.3 Contrats Pydantic (`commun/contrats.py`)

| Modèle | Champs principaux | Rôle |
|---|---|---|
| `SourceOutil` | `source_id`, `last_success`, `data_as_of`, `state` | Copie de l'enveloppe de la plateforme |
| `EnveloppeOutil` | `tool`, `params`, `data`, `sources[]`, `notes[]`, `appel_id` | Résultat brut d'un outil, gardé pour la preuve |
| `Fait` | `id` (« F1 »), `valeur`, `unite`, `libelle`, `appel_id`, `chemin` (où dans `data`), `source_id`, `date`, `verifie` | **Le seul endroit d'où un chiffre peut entrer dans une réponse** |
| `Citation` | `texte`, `citation`, `url`, `date`, `verifie`, `rang` (Afif) | Passage cité |
| `Langue` | `code` (tn, fr, en, ar, dz, ly, de, tr), `ecriture` (arabe, latine, arabizi), `rtl`, `confiance` | Sortie du module langue |
| `Verification` | `ok`, `chiffres_controles`, `chiffres_rejetes[]`, `balises_rejetees[]`, `ecriture_ok`, `motifs[]` | Sortie du vérificateur |
| `ReponseAgent` | `texte`, `faits[]`, `citations[]`, `notes[]`, `verification`, `source`, `durees_ms` | Base commune des réponses des deux agents |

### 4.4 Vérificateur de chiffres et de sources (`commun/verificateur/`)

C'est la pièce la plus importante pour D-BNF1, D-BNF13 et A-BF02. Deux mécanismes se complètent :

1. **Rédaction à gabarits.** Le LLM ne voit pas les chiffres sous leur forme finale. Il reçoit les faits sous forme d'étiquettes (`{F1}` = prix du m² dans la zone X) et écrit `{F1}` dans son texte. Le code remplace ensuite chaque étiquette par la valeur, formatée selon la langue. Le LLM ne peut donc pas changer un chiffre en le recopiant.
2. **Contrôle final du texte.** Après remplacement :
   - on extrait tout nombre du texte : chiffres latins, chiffres arabes orientaux (٠١٢…), séparateurs (espace, point, virgule), pourcentages, dates ;
   - on extrait aussi les nombres écrits en lettres, grâce à un petit lexique par langue (« mille », « ألف », « alf », « tausend »…) ;
   - chaque nombre doit être un `Fait` de la réponse, ou un nombre du message du visiteur repris tel quel (« vos 3 000 m² ») ; sinon, la réponse est **rejetée** ;
   - chaque `[[ZONE:id:…]]` et `[[LOT:id:…]]` doit désigner un identifiant présent dans les résultats des outils ;
   - chaque fait doit avoir une source et une date ; toute `note` d'un outil doit apparaître dans la réponse ou dans le bloc des notes ; si `verified = false`, la phrase « à vérifier sur l'original » doit être présente ;
   - l'écriture de sortie doit être celle du visiteur (arabizi → arabizi) : D-BF3 ;
   - Afif : toute réponse juridique a texte + article + version + lien (A-BF02), une étiquette de rang (A-BF03) et, pour un document, la mention « PROJET À VALIDER » (A-BF07, A-BF18) ;
   - mots interdits : promesse de prix ou d'attribution (« garanti », « réservé pour vous »…), nom de propriétaire.
3. **En cas de rejet** : une seule nouvelle tentative avec une consigne plus stricte, puis **la réponse sans IA**. Le rejet est journalisé et compté dans `mesures.md`.

**Ce que fait B03** (`commun/verificateur/`) :
- `TableFaits` déclare chaque chiffre permis, par son chemin dans les données d'un outil (`zones[0].price_m2`) ou comme fait dérivé (`len(zones)`) ; `pour_llm()` présente les étiquettes au LLM ; `remplir()` écrit les valeurs selon la langue (12 530 en français, 12,530 en anglais, 12.530 en allemand et en turc ; dates en JJ/MM/AAAA).
- `verifier()` permet seulement : les faits déclarés, les nombres du message du visiteur, les nombres des citations de la réponse (« décret 2014-1039, art. 50 »), et les dates des faits, des citations et des sources. **Un chiffre présent dans les données mais non déclaré est refusé** : il pourrait être attribué à la mauvaise zone.
- Ne sont pas lus comme des chiffres : un chiffre arabizi collé à des lettres (« 3andi », « 9rib »), un ordinal (« 1er »), les balises, les adresses, les repères J0…J120, et les noms tirés des données (noms de zones, références, intitulés). Un nombre collé à une unité (« 3000m2 ») ou à un autre mot (« 3000dinars ») reste contrôlé.
- La nouvelle tentative et le repli sans IA en cas de rejet seront branchés dans le graphe de chaque agent (B04, B05).

### 4.5 Module langue (`commun/langue/`)

- **Détection** en trois couches : (a) l'écriture (arabe, latine, arabizi si des chiffres 2, 3, 5, 7, 8, 9 sont collés aux lettres) ; (b) des marqueurs propres à chaque langue dans `config/langues.yaml` (tunisien : « n7eb », « barcha », « chnowa », « 9adech », « famma » ; algérien : « bezzaf », « wesh », « rani », « kifach » ; libyen : « shni », « hala », « gaeed », « tawwa ») ; (c) en cas de doute, une question au LLM avec réponse structurée. Le turc et l'allemand se repèrent à leurs lettres (ç, ğ, ı, ş ; ä, ö, ü, ß) et à des mots fréquents.
- **Arabizi** : table de translittération (3=ع, 7=ح, 9=ق, 5=خ, 2=ء, 8=غ, ch=ش…) pour obtenir une forme en lettres arabes, utilisée pour la recherche, la liaison aux concepts et la voix.
- **Nombres en lettres** dans la langue de la voix, pour que Piper prononce bien les chiffres (D-BF8).
- Afif n'active que `ar`, `fr` et `tn` (A-BF01).

### 4.6 Module voix (`commun/voix/`)

- `transcrire(audio_wav, langue_probable) -> (texte, langue, duree_ms)` : routage par `config/moteurs.yaml`. Tunisien ou arabe incertain : whisper-tn-ct2. Autres langues : whisper turbo. Si la langue est inconnue, on lance les deux et on garde la transcription la plus sûre (Q7).
- `lire(texte, langue) -> (wav, voix_utilisee, repli)` : Piper. Pour `tn`, `dz` et `ly`, la voix arabe est utilisée et `repli = true` ; le front affiche alors « lu avec une voix arabe standard ». L'arabizi est d'abord converti en lettres arabes.
- **Audio jamais écrit sur disque par défaut** : il reste en mémoire et il est effacé après la transcription (D-BNF8). Un réglage de démonstration permet de garder les fichiers de test, avec le consentement des personnes enregistrées.

---

## 5. Le graphe d'Afifa

Un « graphe » ici est une suite de fonctions simples (des nœuds) qui lisent et complètent un même objet d'état `EtatAfifa` (Pydantic). Chaque nœud se teste seul. Pas de cadre d'agents lourd. En revanche, **le LLM choisit lui-même les outils** dans le nœud 4, par l'appel d'outils d'Ollama (décision Q26) : c'est ce qui rend l'agent réellement agentique et permet d'enchaîner plusieurs actions (D-BF10).

```
 message (texte ou voix transcrite) + historique + contexte de la carte
   │
   ▼
 [1 Entrée]        longueur ≤ 500, historique ≤ 20, copie anonymisée pour le journal
   │
   ▼
 [2 Langue]        code, écriture, sens ; forme normalisée (arabizi → lettres arabes)
   │
   ▼
 [3 Concepts]      code : concepts de l'ontologie (libellés + vecteurs bge-m3),
   │               critères évidents (surface, gouvernorat) ; donnés au LLM comme indices
   ▼
 [4 Agent à outils] le LLM choisit les outils, au plus 3 tours :
   │   ┌──────────────────────────────────────────────────────────────────┐
   │   │ LLM ── propose des appels ──► [barrières du code] ──► /tools      │
   │   │  ▲      (un ou plusieurs)      liste fermée, arguments  (en       │
   │   │  │                             Pydantic, délai, journal  parallèle)│
   │   │  └──── résultats sous forme de faits F1…Fn (jamais de texte brut) ┘
   │   └─ s'arrête quand le LLM rend sa réponse, ou au 3e tour
   ▼
 [5 Faits]         table F1…Fn tirée des seules enveloppes d'outils ; étapes de visite de
   │               la carte ; scène 3D ; balises [[ZONE]] / [[LOT]] / [[CHOIX]] posées par le code
   ▼
 [6 Rédaction]     LLM dans la langue et l'écriture du visiteur, avec les étiquettes {F1}
   │               (un texte principal + une note courte par étape de la visite)
   ▼
 [7 Vérification]  vérificateur commun (§4.4) ; rejet → nouvelle tentative → réponse sans IA
   │
   ▼
 [8 Sortie]        remplacement des étiquettes, texte à lire, journal anonymisé, réponse JSON (§7)
```

**Outils offerts au LLM** (nœud 4). Ce sont les outils Afifa de la plateforme, plus des outils internes au code :

| Outil | Ce qu'il fait | Exigences |
|---|---|---|
| `search_zones`, `zone_details`, `zone_rules`, `exchange_rate` | Outils de la plateforme, via `commun/plateforme.py` | D-BF4, D-BF10 |
| `chercher_connaissances` | `/search?agent=afifa`, puis classement propre à Afifa | D-BF14, D-BF17 |
| `calculer_score(activite, lieu)` | Score de compatibilité en code (voir plus bas) | D-PRD3, D-PRD4 |
| `trouver_service(besoin)` | Arbre des 8 services de l'AFI | D-BF22 à D-BF24 |
| `interroger_ontologie(question)` | Requêtes SPARQL **préparées**, sans SPARQL libre écrit par le LLM | D-BF20 |
| `poser_question_a_choix(question, choix)` | Le code pose la balise `[[CHOIX]]` | D-BF5, D-BF22 |
| `orienter_vers_afi(motif)` | Contact de l'AFI sourcé, besoin journalisé | D-BF6, D-BF24, D-PRD7 |

**Barrières que le code garde** :
- seuls les outils de la liste d'Afifa existent pour le LLM ;
- chaque argument est validé par Pydantic : une surface négative ou un code de zone inconnu sont refusés, et le refus est renvoyé au LLM ;
- au plus **3 tours** d'outils ; plusieurs appels d'un même tour partent en parallèle ;
- un délai par outil ;
- tous les appels sont journalisés.

Les résultats sont rendus au LLM sous forme de faits étiquetés (`F1 = 100 DT/m², prix du m² dans la zone 931208`). Il n'écrit que des étiquettes, et le vérificateur reste le dernier mot. Si l'appel d'outils échoue (modèle de secours qui ne sait pas appeler d'outils, ou LLM coupé), un **plan d'outils par règles** prend le relais : l'intention est détectée par mots-clés et lexique, comme dans `dev/dalila-2/backend/agent.py`. C'est aussi le mode « sans IA » (D-BNF4).

**Ce que le LLM doit savoir faire seul** : poser une question à choix quand un critère clé manque ; aller vers l'arbre des services quand le besoin est administratif ; répondre « je ne sais pas » et orienter vers l'AFI hors du domaine ; enchaîner recherche et comparaison (« 3000 m² près d'un port, moins cher possible »). Le banc d'essai mesure ce choix des outils (voir la réserve du §2.2).

**Critères** que l'on cherche à connaître : activité, surface en m², gouvernorat ou lieu, proximité voulue (port, aéroport, autoroute, gare), budget, préférence pour le développement régional, nombre d'emplois. Les intentions journalisées pour les mesures sont `recherche_terrain`, `proximite`, `qualification_projet`, `procedure`, `aides`, `score_lieu`, `service_afi`, `etude_projet`, `relais_conseiller`, `salutation` et `hors_domaine`. Les cinq premières couvrent les fonctions de D-BF4 ; l'intention se déduit des outils choisis.

**Ce que fait B04** (`afifa/graphe/pipeline.py`, 27/11/2026) :
- le fil complet ci-dessus, sauf les nœuds 3 (concepts, B16-B17) et la voix ; la langue est une version simple (`graphe/langue.py`, remplacée en B10) ;
- outils offerts : `search_zones`, `zone_details`, `zone_rules`, `exchange_rate`, plus `orienter_vers_afi` et `poser_question_a_choix` ;
- les messages de contrôle (critères retirés, précision à demander, recherche plus large après un résultat vide) passent par des messages `tool` : le gabarit de Qwen3 dans Ollama n'affiche pas un `system` au milieu de la conversation, et un `user` serait pris pour le visiteur par la garde ;
- faits automatiques (Q30) : chaque résultat devient une liste de faits groupés par zone, avec la balise `{Z1}` de la zone ; le dernier message du LLM est le gabarit ; `controler_gabarit` puis `verifier` ; un rejet donne un seul nouvel essai avec ses raisons (Q29), puis la réponse écrite par le code (`graphe/sans_ia.py`) ;
- le contact de l'AFI (Q14, kb_qa n° 26) est ajouté par le code quand le LLM appelle `orienter_vers_afi`, quand la plateforme est en panne, quand aucune zone n'est trouvée, ou quand aucune donnée n'a été lue et que la réponse n'est pas une question ;
- sans LLM : `graphe/regles.py` lit la surface, le gouvernorat et l'activité, appelle `search_zones`, puis élargit (sans la surface, puis sans l'activité, puis sans la région) ;
- réglages ajoutés à `moteurs.yaml` après l'essai réel : `presence_penalty` 1,5, `max_jetons` 450, `contexte` 8 192 (une boucle de répétition faisait tomber le tour entier).

**Score de compatibilité** (`traitement/score.py`, D-PRD3). Les données d'entrée viennent de `score_inputs` de la plateforme ; la formule et les poids sont dans `config/score.yaml`. Proposition de départ (Q27) :

| Critère | Points | Règle | Source |
|---|---|---|---|
| Activité permise | 30 | interdite dans le cahier de zone → **0 et éliminatoire** ; pas de cahier de zone → 15 et une note | `zone_rules` |
| Nature du lieu | 20 | lieu non industriel (Carthage : `industrial_ok = false`) → 0 ; zone de l'AFI → 20 | `territory.places`, `search_zones` |
| Surface | 20 | plus grand lot libre ≥ besoin → 20 ; sinon au prorata | `largest_available_m2` |
| Accès demandé | 15 | selon la distance au port, à l'autoroute… | `zone_details.amenities`, `nearest_services` |
| Aides | 10 | zone de développement régional → 10 | `regional_dev` |
| Prix | 5 | prix connu et dans le budget → 5 ; prix inconnu → 0 et « je ne sais pas » | `price_m2` |

Sous 50 points, ou si l'activité est interdite : **réorientation bienveillante** (D-PRD4). On propose les 3 meilleures zones parmi les candidates, en mettant en avant celles en développement régional, avec la raison de chaque choix. Chaque critère porte ses identifiants de faits : le visiteur voit pourquoi.

---

## 6. Le front d'Afifa

**Technologies** : HTML, CSS et JavaScript en modules, sans étape de compilation. **MapLibre GL JS** pour la carte et la 3D (Leaflet, utilisé dans le prototype, ne fait pas de 3D) ; les bibliothèques sont copiées dans `front/vendor/` pour tourner hors ligne (Q6, Q25).

| Fichier | Rôle | Exigences |
|---|---|---|
| `js/carte.js` | Fond de carte (PMTiles hors ligne), couches zones (`map_zones`) et lots (`lot_shapes`), états « en évidence » | D-PRD1 |
| `js/bulle.js` | Bulle et fenêtre de discussion ; analyse des balises `[[ZONE]]`, `[[LOT]]`, `[[CHOIX]]`, `[[PDF]]` en liens et boutons ; avis 👍 👎 | D-BF5, F06 |
| `js/guide.js` | **Mode guide** : cache la fenêtre, fait voler Afifa (avatar animé) vers la cible, `flyTo` ou `fitBounds`, halo, note accrochée à la cible et recalculée à chaque mouvement de la carte (`map.project`), texte qui s'écrit, choix, passage à l'étape suivante ; touche Échap pour sortir ; la fenêtre revient à la fin | D-PRD1, D-PRD2 |
| `js/voix.js` | Fenêtre de consentement au premier usage ; micro (MediaRecorder, conversion en WAV 16 kHz dans le navigateur) ; texte reconnu affiché avant l'envoi ; lecture de la réponse ; deux interrupteurs ; mode continu avec détection de fin de parole | D-BF7, D-BF9, D-BF13, D-BNF8 |
| `js/rtl.js` | `dir="rtl"` par message et pour l'interface en arabe ; CSS en propriétés logiques (`margin-inline-start`…) | D-BNF6 |
| `js/scene3d.js` | Le lot choisi en relief (`fill-extrusion`), un volume au sol de la surface du projet placé dans le lot (Turf.js), hauteur tirée de `zone_rules` si elle existe, sinon hypothèse affichée ; caméra inclinée à 60° ; modèle glTF en option (three.js) | D-PRD6 |
| `js/contrat.js` | Appels à l'API et lecture du contrat JSON (§7) ; affichage du mode dégradé | D-BNF4 |

- **Adaptatif** : ordinateur, tablette, téléphone. Sur téléphone, la fenêtre de discussion prend tout l'écran et le mode guide montre la note en bas (D-BNF6).
- **HTTPS** : `localhost` suffit sur le Mac. Pour montrer le micro sur une tablette ou un téléphone, certificat local mkcert sur l'adresse du réseau local (D-BNF9).
- **Accessibilité** : tout ce qu'Afifa dit pendant la visite est aussi écrit dans le fil de discussion (D-BNF7).

---

## 7. Contrat JSON entre le front et l'API d'Afifa

Deux routes donnent la même réponse : `POST /afifa/chat` (la nôtre) et `POST /carte/chatbot` (compatible avec Dalila, D-BNF11). Les champs de Dalila sont gardés tels quels ; les nôtres s'ajoutent à côté et le front de Dalila peut les ignorer.

### 7.1 Requête

```json
{
  "message": "n7eb terrain 3000 m2 9rib mel port f Sfax",
  "history": [{"role": "user", "content": "…"}, {"role": "assistant", "content": "…"}],
  "lang": "auto",
  "contexte": {
    "page": "carte",
    "zone": "931208",
    "lot": null,
    "favoris": [],
    "vue": {"centre": [36.63, 10.62], "zoom": 9}
  },
  "session_id": "anon-6f1c…",
  "voix": {"lecture": true, "entree_vocale": false}
}
```

Règles : `message` ≤ 500 caractères, `history` ≤ 20 messages (F01, D-FLX). `lang` vaut `auto` ou l'un des 8 codes `tn fr en ar dz ly de tr`. `session_id` est un identifiant aléatoire, jamais un nom.

### 7.2 Réponse

```json
{
  "message": "Famma 3 zones… [[ZONE:931208:Béni Khalled]] … [[CHOIX:Oui, les pièces]] [[CHOIX:Non merci]]",
  "log_id": "2026-11-28T15:02:11Z-0042",
  "source": "llm",
  "action": {"ouvrir_zone": "931208"},

  "langue": {"code": "tn", "ecriture": "arabizi", "rtl": false, "confiance": 0.91},
  "intention": "recherche_terrain",
  "criteres": {"surface_m2": 3000, "gouvernorat": "Sfax", "pres_de": ["port"]},

  "etapes": [
    {
      "n": 1,
      "cible": {"type": "zone", "code_zone": "931208"},
      "camera": {"mode": "cadrer", "zoom": 13, "inclinaison": 0, "duree_ms": 1800},
      "mise_en_evidence": [{"type": "zone", "id": "931208", "style": "halo"}],
      "objets": [{"type": "etiquette", "position": [36.63, 10.62], "texte": "{F1} DT/m²"}],
      "note": "Hedhi Béni Khalled : {F2} lots libres.",
      "choix": [],
      "avancer": "auto"
    }
  ],

  "score": {
    "valeur": 32, "sur": 100, "niveau": "faible",
    "criteres": [
      {"code": "nature_lieu", "points": 0, "max": 20, "explication": "Carthage n'est pas une zone industrielle", "faits": ["F7"]}
    ]
  },
  "alternatives": [{"code_zone": "931208", "score": 78, "raison": "activité permise, port à {F9} km"}],
  "raisonnement": {
    "mot": "pêche", "langue": "fr",
    "concept": {"id": "secteur_peche", "nom": "pêche et aquaculture", "famille": "SecteurActivite", "classe": "Secteur"},
    "organismes": [{"id": "organisme_APIA", "nom": "Agence de Promotion des Investissements Agricoles"}],
    "commodites": [{"id": "commodite_port", "nom": "port"}],
    "zones": [{"code_zone": "88888", "nom": "Gabes I & II & III", "regional_dev": false, "proche_de": ["port"]}],
    "chemin": [{"de": "pêche", "relation": "désigne", "vers": "pêche et aquaculture", "de_id": "mot", "vers_id": "secteur_peche"},
               {"de": "pêche et aquaculture", "relation": "relève de", "vers": "Agence de Promotion des Investissements Agricoles", "de_id": "secteur_peche", "vers_id": "organisme_APIA"},
               {"de": "pêche et aquaculture", "relation": "a besoin de", "vers": "port", "de_id": "secteur_peche", "vers_id": "commodite_port"}],
    "sources": ["Page officielle de l'APIA … https://www.apia.com.tn/presentation.html"],
    "requete": "SELECT ?organisme ?commodite ?zone WHERE { … }", "ontologie": "2026-11-28T…"
  },
  "scene3d": null,

  "faits": [
    {"id": "F1", "valeur": 100, "unite": "DT/m²", "libelle": "prix du m²", "outil": "search_zones",
     "source_id": "afi_dump", "date": "2026-11-13", "verifie": true}
  ],
  "sources": [{"citation": "Base de l'AFI (afi.sql)", "url": null, "date": "2026-11-13", "verifie": true}],
  "notes": ["La règle « lot libre » attend la confirmation de l'AFI."],

  "voix": {"texte_a_lire": "…", "langue_voix": "ar", "repli_annonce": true, "audio_url": "/afifa/voix/0042.wav"},
  "verification": {"ok": true, "chiffres_controles": 6, "rejets": []},
  "durees_ms": {"total": 9800, "llm": 7100, "outils": 600, "verification": 15}
}
```

Règles du contrat :
- `message`, `etapes[].note` et `objets[].texte` arrivent **déjà remplis** : le serveur remplace `{F1}` par la valeur avant l'envoi. Les étiquettes sont montrées ici pour faire comprendre le mécanisme.
- `source` vaut `llm`, `llm_secours`, `sans_ia` ou `base_connaissances` : le front affiche un bandeau discret en mode dégradé.
- `etapes` peut être vide : la réponse reste alors dans la fenêtre de discussion. `cible.type` vaut `zone`, `zones`, `lot`, `point` ou `null`. `avancer` vaut `auto`, `clic` ou `choix`.
- `scene3d` (quand un lot est choisi) : `{"lot_id": 5135, "emprise_m2": 3000, "hauteur_m": 9, "hauteur_source": "hypothèse" | "zone_rules", "verifie": false}`.
- B08 produit une étape par zone citée et connue des outils, dans l'ordre du message, sans doublon et cinq au plus ; `n` commence à 1. Aucun appel supplémentaire au modèle ou à la plateforme.
- `camera.position` et `objets[].position`, lorsqu'ils existent, sont **[latitude, longitude]** (pas l'ordre GeoJSON). Sans coordonnées fiables, ces champs sont omis : le front utilise `cible.code_zone` pour cadrer l'emprise et ancrer l'étiquette. `location_ok = false` interdit les positions ; les deux anomalies connues 930904 et 931303 sont aussi exclues pour les anciennes données sans indicateur.
- L'objet prix n'existe que si le fait est disponible (zéro est une valeur connue). Sa valeur et son unité viennent du fait. Les notes sont écrites par le code en fr/en/ar ; les autres langues utilisent temporairement le français, limite B08 à lever avec B10/B11.
- Les faits cités dans les notes et objets sont inclus dans `faits`, avec leur source et leur date, même s'ils ne sont pas utilisés dans `message`. Les notes d'outils restent dans `notes` ; le front doit les rendre accessibles pendant la visite. Les paramètres d'animation (`n`, zoom, inclinaison, durée) ne sont pas des chiffres métier.
- `choix` contient les chaînes de `tour.choix` sur la dernière étape seulement : `avancer = "choix"` ; sinon `choix = []` et `avancer = "auto"`. Les balises et `action` restent disponibles pour le front historique. Les prototypes `dev/` utilisent un ancien format et ne définissent pas ce contrat.
- `action` reste au format de Dalila pour la compatibilité ; `etapes` est notre extension.
- `raisonnement` (B20, D-BF20) n'existe que si le visiteur nomme un secteur que la plateforme ne connaît pas comme activité (pêche, agriculture) : `chemin` se dessine comme un graphe (nœuds `de_id`/`vers_id`, libellés dans la langue du visiteur) ; `zones` sont aussi citées dans `message` (balises) et dans `etapes`. Aucun chiffre dans `raisonnement` : les chiffres des zones sont dans `faits`.
- `suggestions` (D-GR5, Q88) : trois questions suivantes proposées selon le contexte, aussi en boutons `[[CHOIX]]` à la fin de `message` ; vide quand la réponse propose déjà ses propres choix.
- `intention` vaut aussi `conversation` (salutation, merci…), `hors_domaine`, `presentation`, `recommandation` (budget, coût).
- `tableau` et `graphique` (D-GR2, Q83) n'existent que si le visiteur demande une présentation (« en tableau », « un histogramme des prix », « un camembert des lots libres ») :
  - `tableau` : `{"colonnes": [...], "lignes": [[...]]}`, cellules déjà remplies (balises `[[ZONE]]` comprises) ; le même tableau est aussi dans `message` en Markdown ;
  - `graphique` : `{"type": "barres|camembert|courbe", "mesure": "prix|lots|surface", "titre", "unite", "labels", "valeurs", "codes_zone", "faits", "source", "date_donnees", "note", "chartjs": {"type": "bar|pie|line", "data": {...}}}` ; `chartjs` se passe tel quel à Chart.js ; chaque valeur est un fait de `faits` (même source, même date).
- Toute réponse a un `message` texte, même quand la voix est active (D-BNF7).

Autres routes d'Afifa : `POST /afifa/voix/transcrire` (WAV → texte), `POST /afifa/voix/lire` (texte → WAV), `POST /afifa/avis` (log_id, utile ou pas utile, commentaire), `GET /afifa/lots/{code_zone}` (géométries), `GET|POST /admin/…` (journal, annulation, état des URL, besoins ; protégé par un mot de passe local).

---

### 7.3 API du back-office de l'agent de l'AFI (D-BF15, D-BF12, D-BF21)

Même service que le chat (port 8810). Contrat publié par FastAPI : `http://127.0.0.1:8810/docs` et `/openapi.json`
(modèles pydantic de `afifa/backoffice/`). Toutes les routes `/afifa/admin/*` exigent l'en-tête
`Authorization: Bearer <AFIFA_ADMIN_PASSWORD>` (mot de passe local du `.env`) ; sans mot de passe configuré : 503,
mot de passe faux : 401. Le front est autorisé par CORS depuis les origines de `config/services.yaml`
(`afifa.origines_front`).

Couches : `afifa/backoffice/` (logique, sans HTTP) → `afifa/communication/admin.py` (routes) → `afifa/api.py`
(application) ; la plateforme n'est appelée que par `commun.plateforme.ClientPlateforme`.

| Route | Rôle | Réponse |
|---|---|---|
| `GET /afifa/admin/sources?tous=false` | État de chaque source (celles d'Afifa, ou toutes) | `TableauSources` : `resume` (état → nombre), `sources[]` (`id`, `etat`, `etat_libelle`, `derniere_lecture`, `dernier_echec`, `erreur`, `prochaine_lecture`, `relance`), `controles_en_echec[]` |
| `POST /afifa/admin/sources/{id}/relancer` | Relance la lecture (en arrière-plan) | 202, `ResultatRelance` ; suivre `sources[].relance.statut` (`en_cours`, `terminee`, `echec`) en relisant `GET /sources` |
| `GET /afifa/admin/questions?langue=&dialectes=false&depuis=&limite=200` | D-BF12 : questions mal comprises, regroupées, dialectes d'abord | `ListeQuestions` : `total`, `par_langue`, `groupes[]` (`question`, `langue`, `dialecte`, `motifs_libelles`, `nombre`, `conversations`, `premiere`, `derniere`, `exemples`, `apprentissage[]`) |
| `GET /afifa/admin/questions.csv` | D-BF12 : la même liste pour un tableur (séparateur `;`, UTF-8 avec BOM) | fichier `questions_mal_comprises.csv` |
| `GET /afifa/admin/apprentissage` | D-BF21 : ajouts appris (publiés, rejetés, annulés) avec leurs 6 contrôles, et le journal | `VueApprentissage` : `resume`, `ajouts[]`, `journal[]` |
| `POST /afifa/admin/apprentissage/{id}/annuler` | D-BF21 : annuler un ajout ; il n'est plus utilisé dès la réponse suivante | l'`Ajout` annulé |
| `POST /afifa/admin/apprentissage/cycle` | BF19 : lancer un cycle (propositions → 6 contrôles → publication ou rejet) | les `Ajout` traités |

États d'une source, du plus urgent au moins urgent : `echec_derniere_lecture` (la version précédente reste
utilisée), `perimee`, `jamais_lue`, `desactivee`, `a_jour`.

### 7.4 API du graphe de connaissances (D-BF16, D-BF17, D-BF20)

Publique comme le chat (lecture seule, ni donnée personnelle ni chiffre). Couches : `afifa/ontologie/raisonner.py`
(SPARQL sur le graphe exporté, chargé une fois) → `afifa/communication/graphe.py` → `afifa/api.py`. Sans ontologie
générée : 503.

| Route | Rôle | Réponse |
|---|---|---|
| `GET /afifa/graphe/concept?mot=&lang=fr` | Les concepts qu'un mot désigne, dans les 8 langues | `Element[]` (`id`, `nom`, `famille`, `classe`) |
| `GET /afifa/graphe/conseil?mot=&lang=fr&gouvernorat=` | D-BF20 : organismes, commodités utiles, zones proches, chemin, sources, requête SPARQL | `Conseil` (même forme que `raisonnement`) ou `null` |
| `GET /afifa/graphe/voisins?concept=<id>&lang=fr&limite=40` | Un concept et ses voisins directs, pour dessiner le graphe | `Graphe` : `noeuds[]`, `liens[]` |

## 8. Ontologie et boucle d'apprentissage

### 8.1 Ontologie (D-BF16, D-BF17, D-BF20, D-BNF19)

- **Schéma** (`donnees/ontologie/tbox.ttl`, écrit à la main, en OWL 2) : les 9 familles du cahier [01] IV.5 sont 9 classes. `Lieu` (sous-classes `Gouvernorat`, `ZoneIndustrielle`), `Lot`, `SecteurActivite`, `Commodite`, `Demarche`, `Incitation`, `Organisme`, `Projet`, `ServiceAFI`. Les familles sont déclarées **disjointes** deux à deux : c'est ce qui permet au raisonneur de détecter une incohérence.
- **Relations** : `situeDans` (zone → gouvernorat), `appartientA` (lot → zone), `disposeDe` (zone → commodité), `relevDe` (secteur → organisme : pêche → APIA, industrie → APII), `aBesoinDe` (secteur → commodité : pêche → port), `ouvreDroitA` (zone de développement régional → incitation), `necessite` (service → démarche), `interditDans` (secteur → zone, avec la source de l'article).
- **Individus** générés depuis la base par `outils/generer_ontologie.py` : 24 gouvernorats, 185 zones, les lots (identifiant et lien seulement), 15 activités, commodités, organismes, les 8 services. **Pas de prix, de statut ni de disponibilité dans le graphe** : il garde seulement le lien vers la base, comme le demande le cahier.
- **Synonymes** : `skos:prefLabel` et `skos:altLabel` avec balise de langue. Proposition (Q11) : `fr`, `en`, `ar`, `de`, `tr`, `aeb-Arab` et `aeb-Latn` pour le tunisien (code ISO 639-3 `aeb`), `arq-Latn` et `arq-Arab` pour l'algérien, `ayl-Latn` et `ayl-Arab` pour le libyen. Point de départ : `territory.labels` et `knowledge.synonyms`, complétés par `donnees/ontologie/synonymes/*.yaml` pour l'allemand, le turc, l'algérien et le libyen.
- **Stockage et requêtes** : rdflib en mémoire (quelques dizaines de milliers de triplets), requêtes SPARQL 1.1, export Turtle. Raisonnement : owlrl (OWL 2 RL, en Python pur, marche sous Windows), plus des requêtes SPARQL qui cherchent les violations de disjonction. HermiT (Java) en option sur le Mac pour la preuve formelle « aucune incohérence » (Q12).
- **Recherche par le sens** (D-BF17) : la question normalisée est reliée aux concepts par (a) les libellés exacts ou approchés, puis (b) la similarité des vecteurs bge-m3 entre la question et les libellés des concepts. Pour les connaissances, `/search` après `cli embed`, puis un classement propre à Afifa qui favorise `kb_qa` pour les intentions `service_afi` et `procedure`.

### 8.2 Boucle d'apprentissage (D-BF18, D-BF19, D-BF21, D-BNF15 à D-BNF18)

```
 journal anonymisé ──► [Repérage] ──► [Candidats] ──► [Contrôles automatiques] ──► publié : version n+1
 (questions, avis)      mal compris,    synonyme,        C1 à C6, tous requis        │
                        fréquent,       formulation,          │                      ▼
                        mal noté        connaissance       rejeté ──► journal    [Supervision a posteriori]
                                                                                 annulation → version n+2
```

| Contrôle | Règle | Exigence |
|---|---|---|
| C1 Source | Le candidat renvoie à un concept existant, à une fiche `kb_qa` ou à une URL de la configuration | D-BF19, D-BNF18 |
| C2 Pas de chiffre | Aucun prix, surface, disponibilité, délai ni condition venant d'un visiteur | D-BNF18 |
| C3 Plusieurs visiteurs | Au moins **3 sessions distinctes** (réglable dans `config/afifa.yaml`) ont produit le même candidat | D-BNF18 |
| C4 Anonymat | Aucun nom, téléphone, CIN, RNE ni courriel | D-BNF16 |
| C5 Cohérence | Le graphe + l'ajout passe le raisonneur et le contrôle de disjonction ; un même libellé ne pointe pas vers deux familles différentes | D-BF19, D-BNF19 |
| C6 Non-régression | Le jeu de test réduit est rejoué avant et après : le taux de questions comprises ne baisse pas, l'exactitude reste à 100 % | D-BF19, D-BNF17 |

- **Stockage** : base SQLite `var/afifa.db` (journal anonymisé, avis, candidats, résultats des contrôles) et une version Turtle par publication (`var/ontologie/v{n}.ttl`). La table `knowledge.learned_additions` de la plateforme n'est pas inscriptible par `afifa_ro` : alternative en Q9.
- **Annulation** (D-BF21) : le back-office liste les ajouts ; « annuler » publie une nouvelle version sans l'ajout. La réponse suivante ne l'utilise plus (test).
- **Déclenchement** : à la demande (bouton du back-office, pratique pour la démo) et toutes les 10 minutes.
- **Démonstration** : un mot nouveau (par exemple un terme algérien pour « terrain ») est d'abord mal compris, puis posé par 3 sessions distinctes ; après publication, la même question trouve le bon concept. `mesurer.py --avant-apres` imprime le gain par langue (D-BNF17).

---

## 9. Afif et son tableau de bord

### 9.1 Graphe d'Afif

```
 question (ar, fr, tn) ──► [Langue] ──► [Garde A-BF18] ──► [Agent à outils : le LLM choisit, 3 tours au plus]
                                         action réservée       │              procedure_for_amount, tender_deadlines,
                                         → refus poli,          │              late_penalty, tuneps_notices, jort_watch,
                                         sans LLM               │              moteur de délais, /search?agent=afif
                                                                ▼
                       [Rédaction étiquetée] ──► [Vérification] ──► réponse + « projet à valider » si document
```

- **Choix des outils par le LLM**, comme pour Afifa (Q26), avec les outils d'Afif : `procedure_for_amount`, `tender_deadlines`, `late_penalty`, `tuneps_notices`, `jort_watch`, le moteur de délais, `chercher_textes` (`/search?agent=afif`) et `preparer_brouillon`. Mêmes barrières : liste fermée, arguments validés, 3 tours au plus. **La garde A-BF18 passe avant le LLM** : une action réservée n'atteint jamais le choix des outils.
- **Types de demandes** journalisés pour les mesures : `question_juridique`, `seuil_art50`, `controle_plan`, `delai`, `penalite`, `suivi_ao`, `veille`, `brouillon`, `tableau_de_bord`, `action_reservee`.
- **Garde** (`afif/garde.py`, A-BF18) : une liste de verbes et d'intentions interdits (attribuer, éliminer, approuver, signer, notifier, payer, valider un décompte, envoyer un courrier) en arabe, en français et en tunisien. La réponse dit que la décision revient à la personne ou à l'organe habilité, et propose un projet à valider. Aucun code d'Afif n'écrit vers l'extérieur ; la seule écriture permise est l'enregistrement d'un événement daté saisi par une personne (`POST /events/tender_step` de la plateforme), avec son auteur.
- **Juridique** (A-BF02, A-BF03, A-BF17) : passages de `/search?agent=afif`. Chaque affirmation porte une étiquette `[Réglementaire]`, `[Interne AFI]`, `[Contractuel]` ou `[Recommandation]` tirée de `legal.texts.rank`. Un conflit de `legal.conflicts` est **montré**, jamais tranché. Tant que le texte du JORT manque, les articles sont présentés comme des résumés tirés du cahier [06], non vérifiés (Q15).
- **Moteur de délais** (A-ANX2) : déterministe, il lit le référentiel `donnees/afif/referentiel_delais.yaml` (ou `legal.rules`, selon Q5). Pour chaque délai : identifiant, catégorie (réglementaire, interne, contractuel, indicatif), source, déclencheur, durée, unité (jours calendaires ou ouvrables), règle de calcul, statut (`actif`, `a_confirmer`, `manquant`). Il utilise les jours fériés de `legal.holidays`. Il montre **le détail du calcul**, gère suspensions et prorogations appuyées sur une pièce datée, et recalcule la situation à une date donnée. Les 15 jours d'évaluation restent `a_confirmer` : on montre la version calendaire et la version ouvrable (A-REC).
- **Contrôle du plan** (A-BF04, A-CBF1) : pour chacune des 31 lignes de `plan_2026`, la catégorie est proposée (travaux, études, fournitures, informatique) puis confirmée par une personne ; `procedure_for_amount` donne la procédure. Comme on ne sait pas si les coûts sont HT ou TTC, les deux résultats sont montrés quand ils diffèrent (Q18).
- **Exécution** (A-BF12, A-BF13, A-BF15) : sur des données **fictives**, marquées comme telles dans l'écran (Q17).

### 9.2 Tableau de bord de la Direction Générale (A-BF16)

- Chaque indicateur est déclaré dans `donnees/afif/indicateurs.yaml` : identifiant, libellé en français et en arabe, **définition**, calcul (outil et champ, ou vue SQL), source, fréquence. Le tableau de bord affiche, au survol de chaque chiffre, sa définition, sa source et sa date : il est traçable.
- Premiers indicateurs : appels d'offres et consultations programmés, lancés, attribués, infructueux ; taux de réalisation du plan ; glissement moyen entre dates prévues et réelles (A-CBF2) ; alertes ouvertes par type (J120 − 45, évaluation en retard) ; offres qui expirent dans les 45 jours ; montant programmé par catégorie ; nouveautés de veille à valider.
- Le tableau de bord sépare **faits**, **alertes** et **recommandations** ([06] III, ligne « Direction Générale »).
- Front : pages HTML sans ressource externe (le tableau de bord DG dessine ses barres en CSS), en arabe de droite à gauche et en français (A-UI).

### 9.3 Veille (A-ANX1)

Relevé quotidien tiré des sources `onmp_watch` et `jort` de la plateforme. Il dit aussi « aucune nouvelle publication détectée ». Chaque nouveauté a son lien, sa date, un résumé fidèle, les dispositions qui pourraient changer et un statut `à valider` / `validé` / `rejeté`, enregistré dans le journal d'audit d'Afif. **La collecte ne vaut pas validation** : rien ne modifie une règle sans un juriste.

### 9.4 Sécurité et journal (A-SEC)

Afif écoute seulement sur `127.0.0.1`. Deux profils de démonstration (agent des marchés, Direction Générale) avec un mot de passe local. Le journal d'audit (`var/afif.db`, en ajout seul) garde chaque question, réponse, source, version, calcul, alerte et validation. Les documents importés passent par `commun/securite.py` : ce sont des données, jamais des consignes.

---

## 10. Jeu de test et outil de mesure

### 10.1 Jeu de test (`tests/jeu_test/`)

Un fichier YAML par groupe d'exigences. Chaque question a un identifiant et les exigences qu'elle prouve :

```yaml
- id: T-D-BF22-tn-arabizi-01
  exigences: [D-BF22, D-BF1, D-BF3, D-BNF13]
  groupe: hypotheque            # même groupe dans les 8 langues → mêmes résultats (D-BNF13)
  langue: tn
  ecriture: arabizi
  question: "el bank t7eb war9a bech ta3tini credit"
  attendu:
    langue: tn
    ecriture_reponse: arabizi
    intention: service_afi
    question_a_choix: true
    apres_choix: "hypothèque"
    service: attestation_insertion_hypotheque
    chiffres: depuis_outils      # chaque chiffre de la réponse doit être un fait
```

- **Volume visé** : environ 25 questions par langue pour Afifa (≈ 200 en tout), réparties sur les 5 fonctions de D-BF4, les 8 services, les personas Sami, Laura et Hédi, le cas de Carthage, l'huile d'olive près de Sfax et 10 questions hors données. Pour Afif : environ 60 questions en `ar`, `fr` et `tn`, plus les tests aux bornes de l'art. 50, de l'art. 104 et des jours ouvrables.
- **Sources des questions** : écrites par l'équipe, et inspirées des 214 vraies questions de `knowledge.questions` **après anonymisation** (D-BNF16). Le jury fournit les siennes le jour J : `mesurer.py` les accepte dans le même format.
- **Audio** : chaque membre de l'équipe enregistre des questions dans les langues qu'il parle, avec son consentement écrit ; les fichiers restent dans `var/audio_test/`, jamais dans Git (la voix est une donnée personnelle). Pour l'algérien, le libyen, l'allemand et le turc, il faudra trouver des locuteurs, sinon on le déclare comme limite (Q24).
- **Trois niveaux de tests** : unitaires (sans plateforme ni LLM, avec les fixtures et un LLM factice), intégration (`@pytest.mark.plateforme`), bout en bout (`@pytest.mark.llm`, sur le Mac). Les PC Windows lancent au moins les deux premiers.

### 10.2 Outil de mesure (`outils/mesurer.py`, D-LIV3)

Il rejoue le jeu de test contre l'API et écrit `docs/mesures.md` :

| Mesure | Calcul | Cible |
|---|---|---|
| Exactitude des chiffres | réponses dont tous les chiffres sont des faits / réponses avec chiffres | 100 % (D-BNF1) |
| Cohérence entre langues | groupes où les 8 langues donnent mêmes zones et mêmes chiffres / groupes | 100 % (D-BNF13) |
| Compréhension | bonne intention et bons critères / questions, par langue | en hausse après apprentissage (D-BNF17) |
| Détection de la langue | bonne langue / questions, par langue | — (D-BF1) |
| Temps de réponse écrite | p50, p95, maximum | ≤ 35 s (D-BNF2) |
| Reconnaissance vocale | taux d'erreur de mots (jiwer) et durée de la fin de la phrase au texte, par langue | ≤ 4 s (D-BNF3) |
| Repli | part des réponses en mode secours ou sans IA ; messages d'erreur bruts | 0 erreur brute (D-BNF4) |
| Afif | citations complètes, étiquettes de rang, mention « projet à valider », bornes art. 50 | 100 % |

Le fichier `mesures.md` indique la date, la machine, les modèles et le commit, pour que les chiffres soient reproductibles.

**Ce que fait B07** (27/11/2026) :
- `tests/jeu_test/afifa/b07_base.yaml` : 30 questions dans les 8 langues. Chaque question a ses `attendu` : intention, outils, critères, critères à ne pas inventer, zones, contact, question au visiteur. Le format est validé par `outils/mesurer.py` (`Question`, champs inconnus refusés).
- `outils/mesurer.py` : rejoue le jeu dans le processus (pas besoin de lancer l'API), avec `Afifa.repondre_et_tracer` qui rend aussi les appels et les rejets du tour. Il écrit `docs/mesures.md` et juge les seuils de Q32. Les rejets sont listés pour être étiquetés à la main (juste ou faux rejet).
- `outils/banc_llm.py` : pour chaque variante (le modèle principal avec et sans réflexion, puis `llm.candidats_banc`), il note le premier choix d'outils (bon outil, bons critères, aucun critère inventé), puis le fil complet. Le secours est coupé pour ne mesurer que la variante. Il écrit `docs/banc_llm.md`.
- Corrigé grâce à la mesure : faux rejets du contrôle (numéro d'article, négation, numérotation de liste, liste sous la ligne de sa zone, fait sans entité écrit en clair) ; nombre de zones trouvées déclaré comme fait sans entité (sauf pour une recherche vide, car ce « 0 » empêchait le LLM d'élargir) ; activité inconnue du vocabulaire retirée avec une précision (Q31).
