# À faire (remarqué en chemin, hors du périmètre de la branche en cours)

| Date | Remarqué dans | Quoi | Pour quelle exigence |
|---|---|---|---|
| 27/11/2026 | B00 | Faire tourner `pytest` et `outils/verifier_machine.py` sur un PC Windows : B00 n'a été vérifié que sur le Mac | D-BNF11, D-LIV1 |
| 27/11/2026 | B00 | Ajouter un contrôle automatique avant chaque commit (crochet Git qui lance `outils/verifier_depot.py`) | D-BNF9 |
| 27/11/2026 | B00 | `config/afifa.yaml` : remplir `contact_afi` avec sa source (Q14) | D-BF6, D-BF24, D-PRD7 |
| 27/11/2026 | B00 | Proposer PR-P1 (embeddings bge-m3) à Aziz aujourd'hui, en priorité (Q13). Prête sur la branche locale `feat/embeddings-bge-m3` de afi-data-platform, pas encore poussée | D-BF17 |
| 27/11/2026 | B01 | Signaler à Aziz : `GET /tools/search_zones?min_area_m2=abc` répond **HTTP 500** (paramètre mal typé non intercepté). Notre client valide avant d'appeler, mais la plateforme devrait répondre 400 | D-BNF4 |
| 27/11/2026 | B01 | `geometries_lots(code_zone)` reporté en B06 (carte), avec la lecture SQL `afifa_ro` ou l'outil PR-P6 | D-PRD1, D-PRD6 |
| 27/11/2026 | B01 | Réenregistrer les fixtures (`outils/enregistrer_fixtures.py`) quand la plateforme change ; `pytest -m plateforme` le signale | D-BNF1 |
| 27/11/2026 | B01 | Les données de la plateforme ont changé dans la nuit du 26 au 27/11 (JORT chargé, tous les contrôles passent) : vérifier qui lance les sources et le noter | D-BF15, A-ANX1 |
| 27/11/2026 | B02 | Faire relire les messages « sans IA » (`commun/llm/sans_ia.py`) par des locuteurs du tunisien, de l'algérien, du libyen et du turc | D-BNF4, D-BF3 |
| 27/11/2026 | B02 | Essai réel : sur « Lot de 3000 m² près d'un port, le moins cher possible », qwen3:8b **invente des arguments** (Sfax, activité « port »). La consigne système de B04 doit interdire d'inventer un critère ; à mesurer au banc (B07) | D-BF10, D-BNF1 |
| 27/11/2026 | B03 | Faire relire par des locuteurs : la mention « à vérifier sur l'original » dans les 8 langues (`commun/verificateur/sources.py`) et les nombres en lettres (`commun/verificateur/chiffres.py`) | D-BNF1, D-BF3 |
| 27/11/2026 | B03 | Le vérificateur est strict : « plan 2026 » ou « 31 EUR » sont rejetés s'ils ne sont pas déclarés comme faits. Les agents (B04, B05) doivent déclarer ces chiffres ; mesurer le taux de rejet (risque R4) au banc (B07) | D-BNF1, D-BNF4 |
| 27/11/2026 | B03 | Le contrôle de l'écriture arabizi repose sur la présence d'au moins un mot avec un chiffre (« 9rib ») : à mesurer sur le jeu de test tunisien (B10) | D-BF3 |
| 27/11/2026 | B03 | **Seuil du banc B07, fixé avant la mesure** : au premier essai, le vérificateur rejette au plus **10 %** des réponses du jeu de test ; après le nouvel essai, au plus **3 %** finissent en repli sans IA ; parmi les rejets, au plus **1 sur 5** est un faux rejet (chiffre pourtant juste, arabizi lu comme un nombre…). Si un seuil est dépassé : (1) classer les rejets par motif et par langue ; (2) si « chiffre non déclaré » domine, passer à la déclaration automatique des faits ; (3) si c'est une langue, corriger le lexique avec un test ; (4) revoir la consigne de rédaction. On ne relâche jamais la règle « chiffre inventé = rejet » (D-BNF1 : 100 %), et on ne change pas le seuil après la mesure | D-BNF1, D-BNF4, R4 |
| 27/11/2026 | garde des arguments | Remplacer les noms de gouvernorats et de lieux écrits à la main dans `commun/llm/garde_arguments.py` (`GOUVERNORATS`, `LIEUX_GENERIQUES`) par `territory.labels` de la plateforme, quand un outil les expose ; faire relire les variantes arabizi et arabes | D-BF2, D-BF10 |
| 27/11/2026 | garde des arguments | Une activité traduite par le LLM (« usine plastique » pour « مصنع بلاستيك ») est retirée. **Décidé le 27/11** : la chercher d'abord dans `territory.activities` et `territory.labels` (FR/AR/EN) ; sinon la retirer et faire demander une précision au visiteur (B04) | D-BF2, D-BF16 |
| 27/11/2026 | garde des arguments | Essai réel : le modèle ajoute presque toujours un critère inventé (Sfax, « zone industrielle », « usine », `regional_dev`). La consigne de B04 doit le dire, et le banc B07 doit compter les critères retirés par la garde | D-BF10, D-BNF17 |
| 27/11/2026 | B04 | Signaler à Aziz : la fiche `kb_qa` n° 3 donne le téléphone de l'AFI avec les chiffres à l'envers (« +216 260 124 71 » pour « +216 71 124 260 », fiche n° 26) | D-BF6, D-BF24 |
| 27/11/2026 | B04 | Les `notes` des outils sont en anglais : les traduire dans la langue du visiteur sans en changer le sens (table de traductions des notes connues) | D-BF3, D-BNF5 |
| 27/11/2026 | B04 | Rédaction réelle encore faible : le nom de la zone est répété devant sa balise ; en tunisien, répétitions et mélange ; en arabe, réponse trop pauvre. À mesurer au banc (B07) et à travailler en B10 | D-BF3, D-BNF17 |
| 27/11/2026 | B04 | « Près d'un port » sans ville : la plateforme ne connaît que des lieux nommés (`near`), une recherche par type de lieu manque (catégorie de `nearest_services` ou outil à proposer à Aziz) | D-BF10 (B50) |
| 27/11/2026 | B04 | Gabarits de la réponse sans IA seulement en fr, en, ar : les 5 autres langues reçoivent le français | D-BNF4, D-BNF5 (B10) |
| 27/11/2026 | B04 | Journal des tours (log_id, outils, durées, rejets) à écrire, sans le texte du visiteur tant que l'anonymiseur n'existe pas | D-BF12, D-BNF16 (B19) |
| 27/11/2026 | B04 | Avertissement de Starlette (`httpx` pour le TestClient) : sans effet, à suivre à la prochaine mise à jour de FastAPI | — |
