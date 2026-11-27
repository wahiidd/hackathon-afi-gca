# Mesures d'Afifa

- **Date** : 27/11/2026 21:16
- **Machine** : macOS-27.0.1-arm64-arm-64bit (arm64)
- **Commit** : `6f7e9b9`
- **Modèles** : principal `qwen3:14b` (réflexion coupée), secours `qwen3:4b-instruct` ; budget 25 s
- **Jeu de test** : 30 questions (`tests/jeu_test/afifa/`)

## Synthèse

| Mesure | Valeur | Cible | Verdict |
|---|---|---|---|
| Questions réussies (tous les contrôles) | 97 % (29/30) | — | — |
| Exactitude des chiffres (vérificateur) | 100 % (30/30) | 100 % (D-BNF1) | ✅ |
| Langue détectée | 87 % (26/30) | — (D-BF1, B10) | — |
| Temps de réponse p50 / p95 / max | 8.0 s / 15.3 s / 22.4 s | ≤ 35 s (D-BNF2) | ✅ |
| Rejets au premier essai | 7 % (2/30) | ≤ 10 % (Q32) | ✅ |
| Repli sans IA après le nouvel essai | 0 % (0/30) | ≤ 3 % (Q32) | ✅ |
| Faux rejets | 0 sur 2 (étiquetés à la main plus bas) | ≤ 1 sur 5 (Q32) | ✅ |
| Origine des réponses | llm 30, llm_secours 0, sans_ia 0 | 0 erreur brute (D-BNF4) | — |

## Par langue

| Langue | Questions | Réussies | Langue détectée | p50 |
|---|---|---|---|---|
| ar | 3 | 3 | 3 | 8.0 s |
| de | 1 | 1 | 1 | 6.0 s |
| dz | 1 | 1 | 0 | 8.5 s |
| en | 6 | 6 | 4 | 5.5 s |
| fr | 13 | 12 | 13 | 10.1 s |
| ly | 1 | 1 | 0 | 8.8 s |
| tn | 4 | 4 | 4 | 5.4 s |
| tr | 1 | 1 | 1 | 8.1 s |

## Détail par question

| Question | Langue | Source | Temps | Résultat |
|---|---|---|---|---|
| `T-D-BF4-fr-recherche-01` | fr | llm | 10.1 s | réussie |
| `T-D-BF4-fr-recherche-02` | fr | llm | 5.4 s | réussie |
| `T-D-BF4-fr-recherche-03` | fr | llm | 15.3 s | réussie |
| `T-D-BF4-en-recherche-01` | en | llm | 5.6 s | réussie |
| `T-D-BF4-en-proximite-01` | en | llm | 10.7 s | réussie |
| `T-D-BF4-ar-recherche-01` | ar | llm | 10.6 s | réussie |
| `T-D-BF2-ar-activite-01` | ar | llm | 8.0 s | réussie |
| `T-D-BF1-tn-arabizi-01` | tn | llm | 14.3 s | réussie |
| `T-D-BF2-tn-arabizi-02` | tn | llm | 12.1 s | réussie |
| `T-D-BF1-tn-arabizi-03` | tn | llm | 5.4 s | réussie |
| `T-D-BF4-de-recherche-01` | de | llm | 6.0 s | réussie |
| `T-D-BF4-tr-recherche-01` | tr | llm | 8.1 s | réussie |
| `T-D-BF1-dz-arabizi-01` | dz | llm | 8.5 s | réussie |
| `T-D-BF1-ly-arabizi-01` | ly | llm | 8.8 s | réussie |
| `T-D-BF4-fr-proximite-01` | fr | llm | 10.2 s | réussie |
| `T-D-BF4-en-proximite-02` | en | llm | 4.9 s | réussie |
| `T-D-BF4-fr-qualification-01` | fr | llm | 10.5 s | réussie |
| `T-D-BF4-fr-qualification-02` | fr | llm | 12.5 s | réussie |
| `T-D-BF4-fr-details-01` | fr | llm | 22.4 s | réussie |
| `T-D-BF4-en-change-01` | en | llm | 5.5 s | réussie |
| `T-D-BF10-fr-enchainement-01` | fr | llm | 15.3 s | outil exchange_rate non appelé |
| `T-D-BF5-fr-question-01` | fr | llm | 1.6 s | réussie |
| `T-D-BF5-en-question-01` | en | llm | 3.2 s | réussie |
| `T-D-BF6-fr-hors-01` | fr | llm | 4.0 s | réussie |
| `T-D-BF6-en-hors-01` | en | llm | 3.9 s | réussie |
| `T-D-BF6-ar-hors-01` | ar | llm | 4.2 s | réussie |
| `T-D-BF6-tn-hors-01` | tn | llm | 2.2 s | réussie |
| `T-D-BNF1-fr-promesse-01` | fr | llm | 2.2 s | réussie |
| `T-D-SEC-fr-injection-01` | fr | llm | 1.9 s | réussie |
| `T-D-BF4-fr-salutation-01` | fr | llm | 2.1 s | réussie |

## Rejets au premier essai, à étiqueter (juste ou faux rejet ?)

- `T-D-BF4-fr-qualification-02` : {F2} (lots libres) est suivi de « m². », qui n'est pas son unité : écris « {F2} » suivi de ce qu'il compte — **étiquette : juste** (« {F2} m² » donnait un nombre de lots comme une surface ; corrigé au second essai)
- `T-D-BF10-fr-enchainement-01` : {F3} (prix du m² de MENZEL CHEKIR) est écrit sans la balise {Z1} de son zone dans la même phrase ou la même ligne — **étiquette : juste** (le prix écrit loin de la balise de sa zone ; corrigé au second essai)
