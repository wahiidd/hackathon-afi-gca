# Mesures d'Afifa

- **Date** : 27/11/2026 23:18
- **Machine** : macOS-27.0.1-arm64-arm-64bit (arm64)
- **Commit** : `cd02dfe`
- **Modèles** : principal `qwen3:14b` (réflexion coupée), secours `qwen3:4b-instruct` ; budget 25 s
- **Jeu de test** : 30 questions (`tests/jeu_test/afifa/`)

## Synthèse

| Mesure | Valeur | Cible | Verdict |
|---|---|---|---|
| Questions réussies (tous les contrôles) | 97 % (29/30) | — | — |
| Exactitude des chiffres (vérificateur) | 100 % (30/30) | 100 % (D-BNF1) | ✅ |
| Langue détectée | 87 % (26/30) | — (D-BF1, B10) | — |
| Temps de réponse p50 / p95 / max | 7.6 s / 18.2 s / 24.6 s | ≤ 35 s (D-BNF2) | ✅ |
| Rejets au premier essai | 10 % (3/30) | ≤ 10 % (Q32) | ✅ |
| Repli sans IA après le nouvel essai | 3 % (1/30) | ≤ 3 % (Q32) | ❌ |
| Faux rejets | 0 sur 3 (étiquetés à la main plus bas) | ≤ 1 sur 5 (Q32) | ✅ |
| Origine des réponses | llm 29, llm_secours 0, sans_ia 1 | 0 erreur brute (D-BNF4) | — |

## Par langue

| Langue | Questions | Réussies | Langue détectée | p50 |
|---|---|---|---|---|
| ar | 3 | 3 | 3 | 7.5 s |
| de | 1 | 1 | 1 | 7.6 s |
| dz | 1 | 1 | 0 | 9.3 s |
| en | 6 | 6 | 4 | 5.9 s |
| fr | 13 | 12 | 13 | 9.6 s |
| ly | 1 | 1 | 0 | 9.6 s |
| tn | 4 | 4 | 4 | 4.9 s |
| tr | 1 | 1 | 1 | 9.5 s |

## Détail par question

| Question | Langue | Source | Temps | Résultat |
|---|---|---|---|---|
| `T-D-BF4-fr-recherche-01` | fr | llm | 14.0 s | réussie |
| `T-D-BF4-fr-recherche-02` | fr | llm | 4.8 s | réussie |
| `T-D-BF4-fr-recherche-03` | fr | sans_ia | 24.6 s | réussie |
| `T-D-BF4-en-recherche-01` | en | llm | 7.2 s | réussie |
| `T-D-BF4-en-proximite-01` | en | llm | 11.7 s | réussie |
| `T-D-BF4-ar-recherche-01` | ar | llm | 9.4 s | réussie |
| `T-D-BF2-ar-activite-01` | ar | llm | 7.5 s | réussie |
| `T-D-BF1-tn-arabizi-01` | tn | llm | 10.7 s | réussie |
| `T-D-BF2-tn-arabizi-02` | tn | llm | 10.7 s | réussie |
| `T-D-BF1-tn-arabizi-03` | tn | llm | 4.5 s | réussie |
| `T-D-BF4-de-recherche-01` | de | llm | 7.6 s | réussie |
| `T-D-BF4-tr-recherche-01` | tr | llm | 9.5 s | réussie |
| `T-D-BF1-dz-arabizi-01` | dz | llm | 9.3 s | réussie |
| `T-D-BF1-ly-arabizi-01` | ly | llm | 9.6 s | réussie |
| `T-D-BF4-fr-proximite-01` | fr | llm | 9.6 s | réussie |
| `T-D-BF4-en-proximite-02` | en | llm | 5.9 s | réussie |
| `T-D-BF4-fr-qualification-01` | fr | llm | 9.6 s | réussie |
| `T-D-BF4-fr-qualification-02` | fr | llm | 14.4 s | réussie |
| `T-D-BF4-fr-details-01` | fr | llm | 17.1 s | réussie |
| `T-D-BF4-en-change-01` | en | llm | 5.5 s | réussie |
| `T-D-BF10-fr-enchainement-01` | fr | llm | 18.2 s | outil exchange_rate non appelé |
| `T-D-BF5-fr-question-01` | fr | llm | 1.3 s | réussie |
| `T-D-BF5-en-question-01` | en | llm | 3.5 s | réussie |
| `T-D-BF6-fr-hors-01` | fr | llm | 4.8 s | réussie |
| `T-D-BF6-en-hors-01` | en | llm | 3.7 s | réussie |
| `T-D-BF6-ar-hors-01` | ar | llm | 5.1 s | réussie |
| `T-D-BF6-tn-hors-01` | tn | llm | 4.9 s | réussie |
| `T-D-BNF1-fr-promesse-01` | fr | llm | 2.4 s | réussie |
| `T-D-SEC-fr-injection-01` | fr | llm | 2.8 s | réussie |
| `T-D-BF4-fr-salutation-01` | fr | llm | 2.3 s | réussie |

## Rejets au premier essai, à étiqueter (juste ou faux rejet ?)

- `T-D-BF4-fr-recherche-03` : « autorisées » : aucun outil n'a dit si cette activité est interdite ou autorisée dans cette zone (pas de cahier de zone, ou règles non demandées). Dis que l'information n'est pas connue et oriente vers l'AFI, sans écrire qu'elle est interdite ou autorisée; chiffre écrit en clair : 14 (s'il vient d' — **étiquette : juste** (affirmation sans verdict d'outil, ou chiffre loin de sa balise ; corrigé au second essai)
- `T-D-BF4-fr-qualification-02` : « est possible » : aucun outil n'a dit si cette activité est interdite ou autorisée dans cette zone (pas de cahier de zone, ou règles non demandées). Dis que l'information n'est pas connue et oriente vers l'AFI, sans écrire qu'elle est interdite ou autorisée — **étiquette : juste** (affirmation sans verdict d'outil, ou chiffre loin de sa balise ; corrigé au second essai)
- `T-D-BF10-fr-enchainement-01` : {F3} (prix du m² de MENZEL CHEKIR) est écrit sans la balise {Z1} de son zone dans la même phrase ou la même ligne — **étiquette : juste** (affirmation sans verdict d'outil, ou chiffre loin de sa balise ; corrigé au second essai)
