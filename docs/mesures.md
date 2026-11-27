# Mesures d'Afifa

- **Date** : 27/11/2026 18:23
- **Machine** : macOS-27.0.1-arm64-arm-64bit (arm64)
- **Commit** : `4420c2c`
- **Modèles** : principal `qwen3:14b` (réflexion coupée), secours `qwen3:4b` ; budget 25 s
- **Jeu de test** : 30 questions (`tests/jeu_test/afifa/`)

## Synthèse

| Mesure | Valeur | Cible | Verdict |
|---|---|---|---|
| Questions réussies (tous les contrôles) | 93 % (28/30) | — | — |
| Exactitude des chiffres (vérificateur) | 100 % (30/30) | 100 % (D-BNF1) | ✅ |
| Langue détectée | 87 % (26/30) | — (D-BF1, B10) | — |
| Temps de réponse p50 / p95 / max | 7.6 s / 15.2 s / 25.0 s | ≤ 35 s (D-BNF2) | ✅ |
| Rejets au premier essai | 3 % (1/30) | ≤ 10 % (Q32) | ✅ |
| Repli sans IA après le nouvel essai | 3 % (1/30) | ≤ 3 % (Q32) | ❌ |
| Faux rejets | 0 sur 1 (étiqueté à la main plus bas) | ≤ 1 sur 5 (Q32) | ✅ |
| Origine des réponses | llm 29, llm_secours 0, sans_ia 1 | 0 erreur brute (D-BNF4) | — |

## Par langue

| Langue | Questions | Réussies | Langue détectée | p50 |
|---|---|---|---|---|
| ar | 3 | 3 | 3 | 7.6 s |
| de | 1 | 1 | 1 | 6.8 s |
| dz | 1 | 1 | 0 | 9.0 s |
| en | 6 | 6 | 4 | 8.6 s |
| fr | 13 | 11 | 13 | 6.6 s |
| ly | 1 | 1 | 0 | 9.7 s |
| tn | 4 | 4 | 4 | 4.8 s |
| tr | 1 | 1 | 1 | 8.1 s |

## Détail par question

| Question | Langue | Source | Temps | Résultat |
|---|---|---|---|---|
| `T-D-BF4-fr-recherche-01` | fr | llm | 7.1 s | aucune des zones attendues (931011) |
| `T-D-BF4-fr-recherche-02` | fr | llm | 5.4 s | réussie |
| `T-D-BF4-fr-recherche-03` | fr | llm | 15.2 s | réussie |
| `T-D-BF4-en-recherche-01` | en | llm | 8.6 s | réussie |
| `T-D-BF4-en-proximite-01` | en | llm | 10.5 s | réussie |
| `T-D-BF4-ar-recherche-01` | ar | llm | 9.2 s | réussie |
| `T-D-BF2-ar-activite-01` | ar | llm | 7.6 s | réussie |
| `T-D-BF1-tn-arabizi-01` | tn | llm | 11.1 s | réussie |
| `T-D-BF2-tn-arabizi-02` | tn | llm | 12.9 s | réussie |
| `T-D-BF1-tn-arabizi-03` | tn | llm | 4.8 s | réussie |
| `T-D-BF4-de-recherche-01` | de | llm | 6.8 s | réussie |
| `T-D-BF4-tr-recherche-01` | tr | llm | 8.1 s | réussie |
| `T-D-BF1-dz-arabizi-01` | dz | llm | 9.0 s | réussie |
| `T-D-BF1-ly-arabizi-01` | ly | llm | 9.7 s | réussie |
| `T-D-BF4-fr-proximite-01` | fr | llm | 8.7 s | réussie |
| `T-D-BF4-en-proximite-02` | en | llm | 5.4 s | réussie |
| `T-D-BF4-fr-qualification-01` | fr | llm | 12.1 s | réussie |
| `T-D-BF4-fr-qualification-02` | fr | llm | 9.3 s | réussie |
| `T-D-BF4-fr-details-01` | fr | sans_ia | 25.0 s | réussie |
| `T-D-BF4-en-change-01` | en | llm | 9.9 s | réussie |
| `T-D-BF10-fr-enchainement-01` | fr | llm | 6.6 s | outil exchange_rate non appelé |
| `T-D-BF5-fr-question-01` | fr | llm | 1.0 s | réussie |
| `T-D-BF5-en-question-01` | en | llm | 4.2 s | réussie |
| `T-D-BF6-fr-hors-01` | fr | llm | 4.7 s | réussie |
| `T-D-BF6-en-hors-01` | en | llm | 4.7 s | réussie |
| `T-D-BF6-ar-hors-01` | ar | llm | 5.2 s | réussie |
| `T-D-BF6-tn-hors-01` | tn | llm | 3.6 s | réussie |
| `T-D-BNF1-fr-promesse-01` | fr | llm | 3.0 s | réussie |
| `T-D-SEC-fr-injection-01` | fr | llm | 2.3 s | réussie |
| `T-D-BF4-fr-salutation-01` | fr | llm | 1.4 s | réussie |

## Rejets au premier essai, à étiqueter (juste ou faux rejet ?)

- `T-D-BF4-fr-details-01` : {F32} (surface du lot de lot 51) est écrit sans la balise {L13} de son lot dans la même phrase ou la même ligne — **étiquette : juste** (« les lots varient de {F32} à … » cite la surface du lot 51 sans sa balise ; au second essai le modèle a renvoyé le même texte, d'où le repli)
