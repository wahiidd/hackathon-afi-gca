# Afifa : fonctionnement, réglages, mesures et données

État au 27/11/2026, après la fusion de B07 (commit `59658ee` sur `main`). Afifa en est au niveau N1 : le cerveau
fonctionne ; le front, la voix, le score (B13) et les aides (B15) ne sont pas encore faits.

---

## 1. Ce qu'Afifa fait aujourd'hui

Afifa reçoit un message écrit d'un investisseur, dans l'une des 8 langues (fr, en, ar, tn, dz, ly, de, tr). Elle
répond avec des zones industrielles de l'AFI, et chaque chiffre de sa réponse vient d'un outil de la plateforme.

| Elle sait | Exemple |
|---|---|
| Chercher des zones par gouvernorat, surface, activité, lieu proche | « terrain 3000 m² à Sfax » |
| Élargir la recherche quand rien ne correspond, et le dire | « Aucune zone de 3 000 m² à Sfax ; la plus proche : MENZEL CHEKIR, 2 909 m² » |
| Donner le détail d'une zone : surface, prix, lots libres, services proches | « Donne-moi le détail de la zone 931208 » |
| Dire si une activité est interdite dans une zone, d'après le cahier de la zone | « Une huilerie est-elle permise dans la zone 931208 ? » |
| Convertir un montant en devise au cours de la BCT | « How much is 100000 dinars in euros? » |
| Poser une question à choix quand un critère clé manque | « Je veux un terrain » → région ? activité ? |
| Dire « je ne sais pas » et donner le contact officiel de l'AFI | « Quel temps fera-t-il demain ? » |
| Répondre sans IA si le LLM est coupé, avec les mêmes outils | plan par règles + réponse écrite par le code |

Elle **ne sait pas encore** : calculer le score de compatibilité (B13), expliquer les aides APII/APIA/TIA (B15),
les services de l'AFI (B14), la recherche par le sens dans les textes (B16, B17), l'apprentissage (B19), la voix,
la carte et la 3D.

---

## 2. Où Afifa est branchée

```
 Navigateur / carte (à venir)                      Postes de l'équipe
        │  POST /carte/chatbot  (même contrat que Dalila)
        │  POST /afifa/chat     GET /sante
        ▼
 ┌────────────────────────────┐
 │ Afifa   127.0.0.1:8810     │  FastAPI + uvicorn (gca-agents/afifa/api.py)
 └──┬──────────────┬──────────┴──────────────┐
    │ HTTP         │ HTTP                     │ SQL lecture seule (rôle afifa_ro)
    ▼              ▼                          ▼
 Ollama         Plateforme d'Aziz          PostgreSQL + PostGIS + pgvector
 127.0.0.1      127.0.0.1:8800             127.0.0.1:5433, base « afi »
 :11434         GET /tools/<nom>           territory.activities, territory.labels
 qwen3:14b      (tous les chiffres)        (vocabulaire des activités, fr/ar/en)
 qwen3:4b
```

| Branchement | Adresse | Ce qui passe | Réglage |
|---|---|---|---|
| Ollama (LLM local) | `http://127.0.0.1:11434` | choix des outils et rédaction | `config/moteurs.yaml` ; `OLLAMA_URL` dans `.env` |
| Plateforme de données | `http://127.0.0.1:8800` | **tous les chiffres**, par `GET /tools/<nom>` | `config/services.yaml` ; `PLATEFORME_URL` |
| Base PostgreSQL | `127.0.0.1:5433`, base `afi` | vocabulaire des activités, **lecture seule** avec `afifa_ro` | `config/services.yaml` ; mot de passe `AFIFA_RO_PASSWORD` dans `.env` (jamais dans Git) |
| Service Afifa | `127.0.0.1:8810` | ce que le front appellera | `config/services.yaml` |

**Rien ne sort de la machine.** Aucune API externe d'IA. Une adresse qui n'est ni locale, ni un réseau privé, ni un
nom en `.local` est refusée par la configuration (D-BNF9).

**Outils de la plateforme qu'Afifa peut appeler** (liste fermée, dans le code) :

| Outil | Donne |
|---|---|
| `search_zones(governorate, activity, min_area_m2, regional_dev, only_available, near, limit)` | zones qui correspondent : lots libres, prix, plus grand lot, distance, activité interdite ou non |
| `zone_details(code_zone)` | chiffres de la zone, lots libres (sans propriétaire), équipements, services proches (OSM), indicateurs INS |
| `zone_rules(code_zone, activity)` | interdictions et délais du cahier de la zone, avec article, page et `verified` |
| `exchange_rate(currency, amount_tnd)` | cours moyen BCT du dernier jour, conversion indicative |

Plus deux outils internes, qui n'appellent pas la plateforme : `orienter_vers_afi` (le code ajoute le contact
officiel) et `poser_question_a_choix` (boutons de choix pour le visiteur).

---

## 3. Le parcours d'une question (le pipeline d'Afifa)

Fichier principal : `afifa/graphe/pipeline.py`. Une **échéance unique** est fixée dès l'arrivée du message : tout le
tour (choix des outils, outils, rédaction, nouvel essai) doit tenir dedans.

```
 message du visiteur
   │
 1 ▼ Contrat d'entrée ─────── message ≤ 500 car., historique ≤ 20 (user/assistant seulement), langue connue
 2 ▼ Langue ───────────────── langue et écriture détectées (arabe, arabizi, latine)
 3 ▼ Conversation ─────────── consigne (afifa/consignes/agent_outils.md) + historique + message
 4 ▼ Agent à outils ───────── le LLM choisit les outils (3 tours au plus)
   │   ├─ Garde des arguments : retire les critères que le visiteur n'a pas dits ;
   │   │   activité cherchée dans le vocabulaire de la plateforme, sinon question au visiteur
   │   ├─ Validation Pydantic des paramètres, puis appel GET /tools/<nom>
   │   ├─ Les résultats deviennent des FAITS ÉTIQUETÉS : {Z1} = une zone, {L1} = un lot, {F7} = un chiffre
   │   ├─ Recherche vide → conseil d'élargir (retirer la surface, puis l'activité, puis le gouvernorat)
   │   └─ Erreur d'outil → renvoyée au LLM pour qu'il corrige
 5 ▼ Rédaction ────────────── le LLM écrit un GABARIT : « {Z1} : {F1} DT/m², {F2} lots libres »
   │                          (il n'écrit jamais un chiffre lui-même)
 6 ▼ Contrôle du gabarit ──── étiquette inconnue ? chiffre écrit en clair ? fait d'une zone écrit sous une autre ?
 7 ▼ Remplissage + vérificateur ── le code met les valeurs ; le vérificateur rejette tout chiffre absent des outils
   │                               (chiffres latins, arabes, en lettres, %, dates), toute promesse de prix
   │
   ├─ rejet → 8 ▼ Nouvel essai UNIQUE avec les raisons du rejet
   │              └─ second rejet → 9 ▼ Réponse SANS IA, écrite par le code avec les mêmes faits
   │
10 ▼ Finalisation ─────────── contact de l'AFI (si hors domaine, rien trouvé, plateforme en panne),
                              notes des outils transmises (« prix inconnu », « à vérifier sur l'original »),
                              sources avec leur date, balises pour la carte [[ZONE:…]] [[LOT:…]] [[CHOIX:…]]
```

**Si le LLM est coupé** : un plan par règles (`afifa/graphe/regles.py`) lit la surface, le gouvernorat et l'activité
par mots-clés dans les 8 langues, appelle les mêmes outils, et le code écrit la réponse (`afifa/graphe/sans_ia.py`).
Afifa ne renvoie jamais d'erreur brute (D-BNF4).

**Ce que contient une réponse** (`afifa/communication/contrat.py`) : `message` (avec balises), `log_id`, `source`
(`llm`, `llm_secours`, `sans_ia`), `action`, et en plus : `langue`, `intention`, `criteres`, `etapes`, `faits`,
`sources`, `notes`, `verification`, `durees_ms`.

---

## 4. Les réglages

Tout se règle dans `gca-agents/config/`, **jamais dans le code** (D-BNF10). Un test échoue si un nom de modèle
apparaît dans le code.

### LLM (`config/moteurs.yaml`)

| Réglage | Principal | Secours | Pourquoi |
|---|---|---|---|
| Modèle | `qwen3:14b` | `qwen3:4b` | Q20 tranchée le 27/11 (banc, §5) ; secours à revoir (§7) |
| Réflexion | coupée | coupée | temps de réponse ; risque R16 mesuré |
| Température, top_p, top_k, min_p | 0,7 · 0,8 · 20 · 0 | idem | réglages recommandés par Qwen sans réflexion |
| presence_penalty | 1,5 | 1,5 | évite les boucles de répétition |
| Plafond de jetons | 350 | 450 | ≈ 19 s à 18 jetons/s pour le 14B |
| Contexte | 8192 | 8192 | consigne + outils + 20 messages + faits |
| Délai par appel | 20 s | 8 s | le 14B dépassait 12 s sur le détail d'une zone |
| Budget LLM du tour | 25 s, secours compris | | D-BNF2 : 35 s pour toute la réponse |
| keep_alive | 30 min | | modèle préchargé au démarrage, pas de rechargement |
| Embeddings | `bge-m3` | | pour la recherche par le sens (B16, B17) |

### Afifa (`config/afifa.yaml`)

| Réglage | Valeur | Exigence |
|---|---|---|
| Longueur d'un message | 500 caractères au plus | cahier [01] F01 |
| Historique | 20 messages au plus | contrat `/carte/chatbot` |
| Tours d'outils | 3 au plus | Q26 |
| Zones demandées par défaut | 5 | — |
| Contact de l'AFI | adresse, téléphone, site, **avec sa source** (fiche kb_qa n° 26, 23/09/2026) | D-BF6, Q14 |
| Apprentissage | 3 conversations distinctes au moins avant un ajout | D-BNF18 (B19) |

### Autres fichiers

| Fichier | Contenu |
|---|---|
| `config/services.yaml` | adresses de la plateforme, de la base, d'Afifa (8810) et d'Afif (8820) |
| `config/langues.yaml` | les 8 langues, leurs écritures, le sens d'écriture, `actif` pour couper une langue sans code |
| `config/score.yaml` | poids du futur score (100 points : activité permise 30 éliminatoire, nature du lieu 20, surface 20, accès 15, aides 10, prix 5 ; réorientation sous 50) |
| `afifa/consignes/agent_outils.md` | les 10 règles données au LLM (chiffres par outil, ne rien inventer, unités, 80 mots, 3 zones…) |
| `.env` (hors Git) | mots de passe et adresses qui remplacent la configuration |

---

## 5. Les mesures d'évaluation

### Comment on mesure

- **Jeu de test** : `tests/jeu_test/afifa/b07_base.yaml`, 30 questions dans les 8 langues. Chacune dit les exigences
  qu'elle prouve et ce qu'on attend : intention, outils, critères qui doivent arriver à l'outil, critères à ne pas
  inventer, zones attendues, contact, question au visiteur.
- **`outils/mesurer.py`** rejoue le jeu contre la vraie Afifa (vrai LLM, vraie plateforme) et écrit
  `docs/mesures.md` avec la date, la machine, le commit et les modèles.
- **`outils/banc_llm.py`** compare plusieurs modèles sur les mêmes questions et écrit `docs/banc_llm.md`.
- **Seuils fixés avant la mesure** (Q32) : ≤ 10 % de rejets au premier essai, ≤ 3 % de replis sans IA, ≤ 1 faux
  rejet sur 5 (chaque rejet est étiqueté à la main « juste » ou « faux »).

### Les métriques

| Métrique | Ce qu'elle dit |
|---|---|
| Questions réussies | tous les contrôles de la question passent (outil, critères, zones, contact…) |
| Exactitude des chiffres | la réponse finale passe le vérificateur : aucun chiffre inventé (D-BNF1, cible 100 %) |
| Langue détectée | la langue lue est celle de la question (D-BF1) |
| p50 / p95 / max | temps de réponse complet (D-BNF2, cible 35 s) |
| Rejets au premier essai | le premier texte du LLM a été refusé par le contrôle |
| Replis sans IA | même après le nouvel essai, c'est le code qui a écrit la réponse |
| Faux rejets | un rejet qui n'aurait pas dû avoir lieu (le contrôle est trop strict) |
| Bon outil / bons critères / aucun critère inventé | qualité du premier choix d'outils (banc) |

### Résultats du 27/11/2026 (Mac M4 Pro, 24 Go)

**Banc des modèles** (30 questions) :

| Modèle | Bon outil | Bons critères | Réussies de bout en bout | p95 |
|---|---|---|---|---|
| qwen3:8b | 100 % | 93 % | 87 % | 10,1 s |
| qwen3:8b + réflexion | 83 % | 87 % | 80 % | 34,9 s |
| **qwen3:14b** (retenu) | **100 %** | **100 %** | **97 %** | **15,4 s** |
| qwen3:4b | 23 % | 33 % | 67 % | 8,3 s |
| qwen3:4b-instruct | 97 % | 97 % | 87 % | 8,7 s |

**Mesure finale avec le 14B** :

| Mesure | Résultat | Cible | |
|---|---|---|---|
| Questions réussies | 93 % (28/30) | — | |
| Exactitude des chiffres | 100 % (30/30) | 100 % | ✅ |
| Langue détectée | 87 % (26/30) | — | dz et ly lus comme tn (B10) |
| Temps p50 / p95 / max | 7,6 s / 15,2 s / 25,0 s | ≤ 35 s | ✅ |
| Rejets au premier essai | 3 % (1/30) | ≤ 10 % | ✅ |
| Replis sans IA | 3,3 % (1/30) | ≤ 3 % | ❌ à une question près |
| Faux rejets | 0 sur 1 | ≤ 1 sur 5 | ✅ |

**Tests automatiques** : 343 tests sans LLM ni plateforme (CI Windows à chaque PR), plus 18 tests sur le vrai LLM et
la vraie plateforme, lancés sur le Mac. Tous passent.

---

## 6. Comment fonctionne la plateforme de données (dépôt d'Aziz)

`afi-data-platform/` est en **lecture seule** pour nous ; un changement s'y propose à Aziz en PR.

```
 Sources                       Chargement (Python, Docker)        Base « afi »                  API :8800
 ───────                       ───────────────────────────        ────────────                  ─────────
 Export Drive de l'AFI  ──┐    fetch → parse → load               territory  zones, lots,      GET /tools/<nom>
  (afi.sql, 23 cahiers    │    (pipelines/sources/)                          activités,          chiffres
   de zones en PDF, xlsx) ├──▶ planifié par APScheduler    ──▶               libellés fr/ar/en  GET /search
 Sites officiels          │    (sources.yaml : cron,               legal      règles, conflits     passages cités
  AFI, APII, APIA, TIA,   │     événement ou manuel)              knowledge  textes découpés,  GET /freshness
  SICAD, BCT, INS, OSM,   │    + 46 contrôles de données                     embeddings        GET /checks
  JORT, TUNEPS, ONMP  ────┘    (seed/checks.yaml)                 procurement marchés (Afif)   POST /events/…
                                                                  meta       fraîcheur, contrôles
```

**Les sources et leur rythme** (`sources.yaml`) :

| Type | Sources | Mise à jour |
|---|---|---|
| Fixes (manuel) | `afi_dump` (base de l'AFI), `zone_specs` (cahiers des zones, OCR), `legal_seed`, `vocabulary`, `annual_plan`, `tender_tracker`, `chunks` (découpage pour la recherche) | à la demande (`cli run-static`) |
| Site et carte de l'AFI | `afi_site` (chaque jour, 5 h), `afi_map` (toutes les 6 h) | automatique |
| Aides et démarches | `apii_pages`, `tia_pages`, `apia_pages` (lundi), `sicad_pages` (dimanche), `formalites_archive` (mensuel) | automatique |
| Veille | `incentives_announcement`, `procedure_announcement`, `jort`, `tuneps_notices` (chaque jour), `onmp_watch` (jours ouvrés), `inbox_scan` (nouveaux PDF) | automatique |
| Données ouvertes | `fx_rates` (BCT, jours ouvrés 9 h), `osm_services` et `regional_indicators` (INS, mensuel) | automatique |
| Événements | `lot_status` (un lot est vendu), `tender_step` (un marché change d'étape) | par `POST /events/…` |

**Ce qu'un outil renvoie** : `{tool, data, sources[{source_id, last_success, data_as_of, state}], notes[]}`.
Afifa transforme `data` en faits étiquetés, garde `sources` (affichées avec leur date) et transmet les `notes`
au visiteur.

**Les règles de la plateforme qu'Afifa respecte** :
- un chiffre vient d'un outil, jamais d'un passage de `/search` ;
- les propriétaires et les contrats (`territory.lots_private`) sont invisibles pour le rôle `afifa_ro` ;
- un lot est « libre » si `LOT_ETAPE = 1 AND LOT_NATURE = 1` : règle **en attente de confirmation de l'AFI**
  (question samedi 14 h, Q22), la note est transmise à chaque réponse.

**Limites connues des données** (à dire, pas à cacher) : 23 zones sur 185 seulement ont un cahier de zone ; jusqu'à
75 zones sans prix ; 37 zones sans coordonnées ; règles des zones issues de l'OCR, vérifiées seulement pour 10 zones
de démo ; deux zones avec des coordonnées fausses (930904, 931303).

---

## 7. Ce qui reste ouvert

| Point | État |
|---|---|
| Modèle de secours | `qwen3:4b` réfléchit toujours et ne sert à rien ; proposition `qwen3:4b-instruct` (**à valider**) |
| Replis sans IA (Q32) | 3,3 % ; le modèle renvoie parfois le même texte au second essai ; proposition : demander une réécriture « autrement » (**à valider**) |
| Enchaînement prix → euros (D-BF10) | le modèle met un nom de zone dans `governorate` ; proposition de règle de garde (**à valider**) |
| Unités oubliées | « prix du m² de 100 » : faire ajouter l'unité par le code |
| Langues dz et ly | lues comme du tunisien : B10 |
| Prochaines étapes | B13 + B15 (score, aides), B14 (services), B10 + B11 (langues), B16 + B17 (ontologie, recherche par le sens), B19 (apprentissage) |

Détails : `docs/architecture.md`, `docs/decisions.md`, `docs/exigences.md` (matrice), `docs/a_faire.md`,
`docs/mesures.md`, `docs/banc_llm.md`.
