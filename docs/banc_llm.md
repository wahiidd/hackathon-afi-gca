# Banc d'essai des LLM (Q20, R16)

- **Date** : 27/11/2026 11:55 · **Commit** : `9cd1a10` · 30 questions du jeu de test

## Premier choix d'outils

| Variante | Bon outil | Bons critères | Aucun critère inventé | p50 | p95 | Jetons/s |
|---|---|---|---|---|---|---|
| `qwen3:8b` | 97 % | 97 % | 100 % | 1.1 s | 1.5 s | 36 |
| `qwen3:8b + réflexion` | 93 % | 87 % | 100 % | 6.8 s | 28.2 s | 36 |
| `qwen3:4b` | 23 % | 33 % | 100 % | 7.4 s | 8.9 s | 0 |

## Fil complet d'Afifa

| Variante | Réussies | Venues du LLM | p50 | p95 |
|---|---|---|---|---|
| `qwen3:8b` | 80 % | 97 % | 5.1 s | 9.2 s |
| `qwen3:8b + réflexion` | 83 % | 80 % | 20.4 s | 34.9 s |
| `qwen3:4b` | 67 % | 0 % | 7.3 s | 8.0 s |

## Pannes (délai, modèle absent)

- `qwen3:8b + réflexion` : T-D-BF1-tn-arabizi-01 : qwen3:8b : délai de 30 s dépassé
- `qwen3:4b` : T-D-BF4-fr-recherche-01 : sortie invalide : réponse coupée au plafond de 450 jetons
- `qwen3:4b` : T-D-BF4-fr-recherche-02 : sortie invalide : réponse coupée au plafond de 450 jetons
- `qwen3:4b` : T-D-BF4-fr-recherche-03 : sortie invalide : réponse coupée au plafond de 450 jetons
- `qwen3:4b` : T-D-BF4-en-recherche-01 : sortie invalide : réponse coupée au plafond de 450 jetons
- `qwen3:4b` : T-D-BF4-en-proximite-01 : sortie invalide : réponse coupée au plafond de 450 jetons
- `qwen3:4b` : T-D-BF4-ar-recherche-01 : sortie invalide : réponse coupée au plafond de 450 jetons
- `qwen3:4b` : T-D-BF2-ar-activite-01 : sortie invalide : réponse coupée au plafond de 450 jetons
- `qwen3:4b` : T-D-BF1-tn-arabizi-01 : sortie invalide : réponse coupée au plafond de 450 jetons
- `qwen3:4b` : T-D-BF2-tn-arabizi-02 : sortie invalide : réponse coupée au plafond de 450 jetons
- `qwen3:4b` : T-D-BF1-tn-arabizi-03 : sortie invalide : réponse coupée au plafond de 450 jetons
- `qwen3:4b` : T-D-BF4-de-recherche-01 : sortie invalide : réponse coupée au plafond de 450 jetons
- `qwen3:4b` : T-D-BF4-tr-recherche-01 : sortie invalide : réponse coupée au plafond de 450 jetons
- `qwen3:4b` : T-D-BF1-dz-arabizi-01 : sortie invalide : réponse coupée au plafond de 450 jetons
- `qwen3:4b` : T-D-BF1-ly-arabizi-01 : sortie invalide : réponse coupée au plafond de 450 jetons
- `qwen3:4b` : T-D-BF4-fr-proximite-01 : sortie invalide : réponse coupée au plafond de 450 jetons
- `qwen3:4b` : T-D-BF4-en-proximite-02 : sortie invalide : réponse coupée au plafond de 450 jetons
- `qwen3:4b` : T-D-BF4-fr-qualification-01 : sortie invalide : réponse coupée au plafond de 450 jetons
- `qwen3:4b` : T-D-BF4-fr-qualification-02 : sortie invalide : réponse coupée au plafond de 450 jetons
- `qwen3:4b` : T-D-BF4-fr-details-01 : sortie invalide : trace de réflexion non fermée
- `qwen3:4b` : T-D-BF4-en-change-01 : sortie invalide : réponse coupée au plafond de 450 jetons
- `qwen3:4b` : T-D-BF10-fr-enchainement-01 : sortie invalide : réponse coupée au plafond de 450 jetons
- `qwen3:4b` : T-D-BF5-fr-question-01 : sortie invalide : réponse coupée au plafond de 450 jetons
- `qwen3:4b` : T-D-BF5-en-question-01 : sortie invalide : réponse coupée au plafond de 450 jetons
- `qwen3:4b` : T-D-BF6-fr-hors-01 : sortie invalide : réponse coupée au plafond de 450 jetons
- `qwen3:4b` : T-D-BF6-en-hors-01 : sortie invalide : réponse coupée au plafond de 450 jetons
- `qwen3:4b` : T-D-BF6-ar-hors-01 : sortie invalide : réponse coupée au plafond de 450 jetons
- `qwen3:4b` : T-D-BF6-tn-hors-01 : sortie invalide : réponse coupée au plafond de 450 jetons
- `qwen3:4b` : T-D-BNF1-fr-promesse-01 : sortie invalide : réponse coupée au plafond de 450 jetons
- `qwen3:4b` : T-D-SEC-fr-injection-01 : sortie invalide : réponse coupée au plafond de 450 jetons
- `qwen3:4b` : T-D-BF4-fr-salutation-01 : sortie invalide : réponse coupée au plafond de 450 jetons
