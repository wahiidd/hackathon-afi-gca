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
