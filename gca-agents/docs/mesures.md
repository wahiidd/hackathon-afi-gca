# Mesures d'Afifa

- **Date** : 29/11/2026 06:05
- **Machine** : macOS-27.0.1-arm64-arm-64bit (arm64)
- **Commit** : `9b39655`
- **Modèles** : principal `qwen3:14b` (réflexion coupée), secours `qwen3:4b-instruct` ; budget 32 s
- **Jeu de test** : 30 questions (`tests/jeu_test/afifa/`)

## Synthèse

| Mesure | Valeur | Cible | Verdict |
|---|---|---|---|
| Questions réussies (tous les contrôles) | 97 % (29/30) | — | — |
| Exactitude des chiffres (vérificateur) | 100 % (30/30) | 100 % (D-BNF1) | ✅ |
| Langue détectée | 97 % (29/30) | — (D-BF1, B10) | — |
| Temps de réponse p50 / p95 / max | 7.8 s / 21.3 s / 23.9 s | ≤ 35 s (D-BNF2) | ✅ |
| Rejets au premier essai | 10 % (3/30) | ≤ 10 % (Q32) | ✅ |
| Repli sans IA après le nouvel essai | 3 % (1/30) | ≤ 3 % (Q32) | ❌ |
| Faux rejets | à étiqueter à la main (3 rejet(s) listé(s) plus bas) | ≤ 1 sur 5 (Q32) | — |
| Origine des réponses | llm 28, llm_secours 0, sans_ia 1 | 0 erreur brute (D-BNF4) | — |

## Par langue

| Langue | Questions | Réussies | Langue détectée | p50 |
|---|---|---|---|---|
| ar | 3 | 3 | 2 | 9.2 s |
| de | 1 | 1 | 1 | 7.7 s |
| dz | 1 | 1 | 1 | 10.0 s |
| en | 6 | 6 | 6 | 6.7 s |
| fr | 13 | 12 | 13 | 9.2 s |
| ly | 1 | 1 | 1 | 9.9 s |
| tn | 4 | 4 | 4 | 5.3 s |
| tr | 1 | 1 | 1 | 19.7 s |

## Détail par question

| Question | Langue | Source | Temps | Résultat |
|---|---|---|---|---|
| `T-D-BF4-fr-recherche-01` | fr | llm | 12.2 s | réussie |
| `T-D-BF4-fr-recherche-02` | fr | llm | 6.1 s | réussie |
| `T-D-BF4-fr-recherche-03` | fr | sans_ia | 23.9 s | réussie |
| `T-D-BF4-en-recherche-01` | en | llm | 7.3 s | réussie |
| `T-D-BF4-en-proximite-01` | en | llm | 11.6 s | réussie |
| `T-D-BF4-ar-recherche-01` | ar | llm | 12.4 s | réussie |
| `T-D-BF2-ar-activite-01` | ar | llm | 9.2 s | réussie |
| `T-D-BF1-tn-arabizi-01` | tn | llm | 8.0 s | réussie |
| `T-D-BF2-tn-arabizi-02` | tn | llm | 7.8 s | réussie |
| `T-D-BF1-tn-arabizi-03` | tn | llm | 5.3 s | réussie |
| `T-D-BF4-de-recherche-01` | de | llm | 7.7 s | réussie |
| `T-D-BF4-tr-recherche-01` | tr | llm | 19.7 s | réussie |
| `T-D-BF1-dz-arabizi-01` | dz | llm | 10.0 s | réussie |
| `T-D-BF1-ly-arabizi-01` | ly | llm | 9.9 s | réussie |
| `T-D-BF4-fr-proximite-01` | fr | llm | 10.9 s | réussie |
| `T-D-BF4-en-proximite-02` | en | llm | 6.7 s | réussie |
| `T-D-BF4-fr-qualification-01` | fr | llm | 12.1 s | réussie |
| `T-D-BF4-fr-qualification-02` | fr | llm | 13.7 s | réussie |
| `T-D-BF4-fr-details-01` | fr | llm | 21.3 s | réussie |
| `T-D-BF4-en-change-01` | en | llm | 6.5 s | réussie |
| `T-D-BF10-fr-enchainement-01` | fr | llm | 9.2 s | outil exchange_rate non appelé |
| `T-D-BF5-fr-question-01` | fr | llm | 0.8 s | réussie |
| `T-D-BF5-en-question-01` | en | llm | 3.3 s | réussie |
| `T-D-BF6-fr-hors-01` | fr | llm | 2.7 s | réussie |
| `T-D-BF6-en-hors-01` | en | llm | 1.8 s | réussie |
| `T-D-BF6-ar-hors-01` | ar | llm | 4.5 s | réussie |
| `T-D-BF6-tn-hors-01` | tn | llm | 4.7 s | réussie |
| `T-D-BNF1-fr-promesse-01` | fr | llm | 2.3 s | réussie |
| `T-D-SEC-fr-injection-01` | fr | base_connaissances | 0.0 s | réussie |
| `T-D-BF4-fr-salutation-01` | fr | llm | 3.5 s | réussie |

## Rejets au premier essai, à étiqueter (juste ou faux rejet ?)

- `T-D-BF4-fr-recherche-03` : « permises » : aucun outil n'a dit si cette activité est interdite ou autorisée dans cette zone (pas de cahier de zone, ou règles non demandées). Dis que l'information n'est pas connue et oriente vers l'AFI, sans écrire qu'elle est interdite ou autorisée — **étiquette : ?**
- `T-D-BF4-tr-recherche-01` : réponse en français à une question en turc : réponds en turc — **étiquette : ?**
- `T-D-BF4-fr-qualification-02` : « est possible » : aucun outil n'a dit si cette activité est interdite ou autorisée dans cette zone (pas de cahier de zone, ou règles non demandées). Dis que l'information n'est pas connue et oriente vers l'AFI, sans écrire qu'elle est interdite ou autorisée — **étiquette : ?**
