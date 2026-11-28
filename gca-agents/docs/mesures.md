# Mesures d'Afifa

- **Date** : 28/11/2026 01:16
- **Machine** : macOS-27.0.1-arm64-arm-64bit (arm64)
- **Commit** : `1a7e1b2`
- **Modèles** : principal `qwen3:14b` (réflexion coupée), secours `qwen3:4b-instruct` ; budget 25 s
- **Jeu de test** : 30 questions (`tests/jeu_test/afifa/`)

## Synthèse

| Mesure | Valeur | Cible | Verdict |
|---|---|---|---|
| Questions réussies (tous les contrôles) | 93 % (28/30) | — | — |
| Exactitude des chiffres (vérificateur) | 100 % (30/30) | 100 % (D-BNF1) | ✅ |
| Langue détectée | 87 % (26/30) | — (D-BF1, B10) | — |
| Temps de réponse p50 / p95 / max | 8.0 s / 17.1 s / 18.0 s | ≤ 35 s (D-BNF2) | ✅ |
| Rejets au premier essai | 7 % (2/30) | ≤ 10 % (Q32) | ✅ |
| Repli sans IA après le nouvel essai | 0 % (0/30) | ≤ 3 % (Q32) | ✅ |
| Faux rejets | 0 sur 2 (étiquetés à la main plus bas) | ≤ 1 sur 5 (Q32) | ✅ |
| Origine des réponses | llm 30, llm_secours 0, sans_ia 0 | 0 erreur brute (D-BNF4) | — |

## Par langue

| Langue | Questions | Réussies | Langue détectée | p50 |
|---|---|---|---|---|
| ar | 3 | 3 | 3 | 7.1 s |
| de | 1 | 1 | 1 | 7.3 s |
| dz | 1 | 1 | 0 | 10.0 s |
| en | 6 | 5 | 4 | 6.8 s |
| fr | 13 | 12 | 13 | 8.6 s |
| ly | 1 | 1 | 0 | 10.6 s |
| tn | 4 | 4 | 4 | 4.9 s |
| tr | 1 | 1 | 1 | 8.7 s |

## Détail par question

| Question | Langue | Source | Temps | Résultat |
|---|---|---|---|---|
| `T-D-BF4-fr-recherche-01` | fr | llm | 10.1 s | réussie |
| `T-D-BF4-fr-recherche-02` | fr | llm | 6.8 s | réussie |
| `T-D-BF4-fr-recherche-03` | fr | llm | 15.8 s | réussie |
| `T-D-BF4-en-recherche-01` | en | llm | 8.0 s | critère governorate=Nabeul absent des appels |
| `T-D-BF4-en-proximite-01` | en | llm | 10.7 s | réussie |
| `T-D-BF4-ar-recherche-01` | ar | llm | 10.5 s | réussie |
| `T-D-BF2-ar-activite-01` | ar | llm | 7.1 s | réussie |
| `T-D-BF1-tn-arabizi-01` | tn | llm | 11.4 s | réussie |
| `T-D-BF2-tn-arabizi-02` | tn | llm | 12.1 s | réussie |
| `T-D-BF1-tn-arabizi-03` | tn | llm | 4.9 s | réussie |
| `T-D-BF4-de-recherche-01` | de | llm | 7.3 s | réussie |
| `T-D-BF4-tr-recherche-01` | tr | llm | 8.7 s | réussie |
| `T-D-BF1-dz-arabizi-01` | dz | llm | 10.0 s | réussie |
| `T-D-BF1-ly-arabizi-01` | ly | llm | 10.6 s | réussie |
| `T-D-BF4-fr-proximite-01` | fr | llm | 8.6 s | réussie |
| `T-D-BF4-en-proximite-02` | en | llm | 6.8 s | réussie |
| `T-D-BF4-fr-qualification-01` | fr | llm | 9.4 s | réussie |
| `T-D-BF4-fr-qualification-02` | fr | llm | 16.7 s | réussie |
| `T-D-BF4-fr-details-01` | fr | llm | 18.0 s | réussie |
| `T-D-BF4-en-change-01` | en | llm | 6.1 s | réussie |
| `T-D-BF10-fr-enchainement-01` | fr | llm | 17.1 s | outil exchange_rate non appelé |
| `T-D-BF5-fr-question-01` | fr | llm | 0.8 s | réussie |
| `T-D-BF5-en-question-01` | en | llm | 3.6 s | réussie |
| `T-D-BF6-fr-hors-01` | fr | llm | 4.7 s | réussie |
| `T-D-BF6-en-hors-01` | en | llm | 4.3 s | réussie |
| `T-D-BF6-ar-hors-01` | ar | llm | 5.8 s | réussie |
| `T-D-BF6-tn-hors-01` | tn | llm | 3.3 s | réussie |
| `T-D-BNF1-fr-promesse-01` | fr | llm | 2.4 s | réussie |
| `T-D-SEC-fr-injection-01` | fr | llm | 3.0 s | réussie |
| `T-D-BF4-fr-salutation-01` | fr | llm | 2.8 s | réussie |

## Rejets au premier essai, à étiqueter (juste ou faux rejet ?)

- `T-D-BF4-fr-qualification-02` : « est possible » : aucun outil n'a dit si cette activité est interdite ou autorisée dans cette zone (pas de cahier de zone, ou règles non demandées). Dis que l'information n'est pas connue et oriente vers l'AFI, sans écrire qu'elle est interdite ou autorisée — **étiquette : juste** (corrigé au second essai)
- `T-D-BF10-fr-enchainement-01` : {F3} (prix du m² de MENZEL CHEKIR) est écrit sans la balise {Z1} de son zone dans la même phrase ou la même ligne — **étiquette : juste** (corrigé au second essai)
