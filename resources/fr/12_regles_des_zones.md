---
language: fr (synthèse ; extraits sources en français dans fr/zones/)
document: Règles des zones — synthèse
source: "Chatbot Dalila/Dalila use case 1/cahier_charges/*.pdf" (23, OCR)
---

# Cahiers des charges des zones (23) — règles pour Afifa

**Usage :** pilier 1 « activités autorisées / interdites » et réponses sur les obligations de l'acquéreur (besoins N2, N4). Source : OCR (Tesseract fra+ara) des 23 PDF scannés ; les extraits sources en français sont dans `fr/zones/`. **Chaque valeur vient de l'OCR : vérifier sur le PDF avant de la citer comme définitive.** La base `zone_documents` référence 61 CC ; 38 n'ont pas été fournis.

## ⚠ Constat clé pour les tests

15 des 23 CC (presque tous ceux de 2010 et après) **interdisent les tanneries et les huileries** (art. 1 du règlement d'urbanisme). L'exemple de la présentation (« unité de transformation d'huile d'olive près de Sfax ») doit donc déclencher une vérification : Afifa doit lire le CC de chaque zone proposée et écarter celles qui interdisent l'activité.

## Tableau comparatif

| Code | Zone | Année | Dév. régional | Prix DT/m² | Clôture (mois) | Construction | COS max | Hauteur | CUF | Tanneries / huileries interdites | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 930207 | Mghira 1 | 1999 | non | 100 | 12 (à compter de la prise de possession) | 3 ans | — | 12 m (R+2) | 1.5 | ? (non lisible) | ancien modèle ; pas de découpage Titre V |
| 930208 | Mghira 2 | 2002 | non | 100 | 6 | 18 mois | 0.50 | 12–15 m (R+1…R+3) | 1.5 | ? (non lisible) |  |
| 930209 | Mghira 3 | 2010 | non | 100 | 6 | 18 mois | 0.50 | 12–15 m (R+3) | 1.5 | oui |  |
| 930301 | Ariana Aéroport | 1997 | non | 100 | 12 (à compter du permis de bâtir) | 3 ans | — | R+2…R+4 | 1.5 | ? (non lisible) | ancien modèle ; lots non construits revendus aux enchères |
| 930302 | Kalaat El Andalous | 2013 | non | 50 | 6 | 18 mois | 0.50 (min 0.30) | 12 m (R+2) – 15 m (R+3) | 1.2 | oui |  |
| 930506 | Soliman | 2004 | non | 70 | 6 | 18 mois | 0.50 (min 0.25) | 8 m (R+1) – 12 m (R+2) | 1.5 | oui |  |
| 930902 | Ghazela | 2002 | oui | 32 | 12 (à compter de l'acquisition) | 3 ans | — | 14 m | — | ? (non lisible) | ancien modèle |
| 930918 | Utique | 2019 | non | 70 | 6 | 3 ans | — | 13 m (R+2) – 20 m (R+4) | 1.2–2.0 | oui | nouveau modèle (zones UI) ; interdictions supplémentaires |
| 931208 | Béni Khalled | 2017 | non | 100 | 6 | 3 ans | — | 13 m (R+2) – 20 m (R+4) | 1.2–2.0 | oui | nouveau modèle ; interdictions supplémentaires |
| 931301 | Kasserine | 2011 | oui | 32 | 6 | 18 mois | 0.40–0.50 (min 0.30) | 12 m (R+2) – 15 m (R+3) | 1.35–1.6 | oui |  |
| 931402 | Kairouan 2 | 2010 | oui | 32 | 6 | 18 mois | 0.40–0.50 | 12–14 m (R+1/R+2) | 1.5 | oui |  |
| 931803 | El Krib | 2020 | oui | 32 | 6 | 18 mois | 0.50 (min 0.30); D: 0.40 | 14 m (R+2) – 16 m (R+3) | 1.5 | oui | sous-zones A grands / B moyens / C petits lots / D centre de vie / V espaces verts |
| 931804 | Le Kef extension | 2018 | oui | 32 | 6 | 3 ans | 0.50–0.60 | 15 m (R+3) | 1.2–1.8 | oui |  |
| 9318300 | Le Kef Oued Rmal | 2018 | oui | 32 | 6 | 18 mois | 0.40–0.50 | 14–18 m (R+3/R+4) | 1.5 | oui | sous-zones A/B/C |
| 931897 | Jelma | 2021 | oui | 45 | 12 | 36 mois | — | 15–20 m (R+4) | 1.2–1.8 | oui | nouveau modèle ; interdictions supplémentaires |
| 931900 | Lassouda | 2015 | oui | 32 | 6 | 18 mois | 0.40–0.50 (min 0.30) | 15–19 m (R+2/R+3) | 1.5 | non trouvé | pas d'interdiction tanneries/huileries trouvée |
| 932107 | Sbikha 1 | 2020 | oui | 50 | 12 | 36 mois | — | 15–20 m (R+3) | 1.2–1.8 | oui | nouveau modèle ; interdictions supplémentaires |
| 932108 | Sbeitla | 2013 | oui | 32 | 6 | 18 mois | 0.40 | R+2 | 1.2 | ? (non lisible) | OCR médiocre (pages surtout en arabe) |
| 932112 | Korba | 2017 | non | 70 | 6 | 3 ans | — | 13–15 m (R+2/R+3) | 1.2–1.8 | oui | nouveau modèle ; interdictions supplémentaires |
| 932114 | Kastilia (Tozeur) | 2018 | oui | 35 | 12 | 36 mois | 0.50 | 12–16 m (R+1…R+3) | 1.2–1.6 | oui |  |
| 932117 | Golaa (Kébili) | 2015 | oui | 32 | 6 | 3 ans | 0.30–0.65 (OCR) | 12 m (R+2) – 18 m (R+4) | 1.2–2.5 (OCR) | non trouvé | pas d'interdiction tanneries/huileries trouvée |
| 932119 | Ras El Marj | 2022 | non | 70 | 6 | 3 ans | 0.50 | 15–20 m (R+3) | 1.2–2.0 | oui | nouveau modèle ; interdictions supplémentaires |
| 932128 | Staftimi (Kébili) | 2017 | non | — | non trouvé | non trouvé | 0.50–0.60 | 15–20 m (R+3) | 1.8 | non trouvé | étude de 97 p. + règlement ; délais acquéreur non trouvés |

Délais comptés à partir de la signature du contrat de cession sauf mention contraire. COS = surface de plancher au sol / surface du lot ; CUF = surface totale de plancher / surface du lot. Développement régional et prix : `afi.sql` (`zones.zone_devReg`, `prixunitaire`).

## Clauses communes (modèle type, à citer avec l'article de la zone)

### Titre IV — obligations de l'acquéreur

| Art. (El Krib) | Règle |
|---|---|
| 20 | Maintien de l'affectation : utiliser le lot uniquement pour le projet autorisé ; tout changement d'activité exige l'accord préalable du lotisseur (AFI), qui peut demander une étude d'impact. |
| 21 | Maintien de l'affectation des bâtiments : toute modification exige l'avis du lotisseur et un permis de bâtir modificatif. |
| 23 | Permis de bâtir auprès de la collectivité locale avant toute construction ; extensions de COS indiquées par tranches. |
| 24 | Clôturer dans 6 mois (12 dans certaines zones) et construire dans 18 mois (36 mois / 3 ans dans d'autres) — voir tableau. |
| 25 | Prolongation seulement pour force majeure ; les difficultés techniques ou de financement ne sont pas de la force majeure. |
| 26 | Déchéance des droits si les délais légaux d'entrée en production ne sont pas respectés (loi n° 97-31 du 20 mai 1997 modifiant la loi n° 91-37 du 8 juin 1991 créant l'AFI, art. 2, 5°). |
| 35 | Nuisances et pollution : supprimer les sources ; projets à risque soumis à l'agrément de l'autorité compétente ; traitement des fumées obligatoire ; stockage des déchets solides imposé par l'administration. |

### Titre V — règlement d'urbanisme (par sous-zone)

| Art. | Règle type |
|---|---|
| 1 | **Interdit :** habitation (sauf gardiennage) ; constructions provisoires ; dépôts de déchets et ferrailles ; carrières ; extraction de matériaux ; forages/puits sans autorisation ; centrales à béton ; **tanneries et huileries** (modèle 2010+). Modèle 2017+ ajoute : activités polluantes le long des voies structurantes, bureaux seuls, établissements commerciaux, grandes surfaces, stations-service hors zone UIb. Sous-zone « centre de vie » : toute activité industrielle. |
| 2 | **Autorisé sous conditions :** établissements industriels classés et non classés après inventaire des nuisances et autorisation de l'ANPE ; loge de gardien (≤ 16 m², < 3 m) ; en centre de vie : sièges, agences bancaires, services. |
| 5 | Surface des parcelles par sous-zone (ex. El Krib : A > 4 000 m², B 1 500–2 250 m², C < 1 000 m²). |
| 6–8 | Retraits : voie intérieure 10 m (grands lots) / 5 m (petits) ; ouvrages publics h/2 (min. 10 ou 5 m) ; limites séparatives H/2 (min. 5 m) ; petits lots jumelés deux à deux. |
| 9 / 10 / 14 | COS max (souvent 0,50, min 0,30 au permis) ; hauteur max ; CUF — voir tableau. |
| 12 | Stationnement sur le lot (≥ 15 % de la surface) : 1 place / 30 m² de bureaux, 1 / 50 m² d'ateliers, 1 / 100 m² d'entrepôts ; interdit sur la voirie. |
| 13 | Espaces libres ≥ 50 % du lot (60 % en centre de vie / certains modèles 40 %) ; espaces plantés ≥ 10 % (25 % en centre de vie). |

## Comment Afifa doit l'utiliser

- Répondre en citant zone + article (ex. « CC El Krib, Titre V, art. 1 »), jamais une règle générique sans source.
- Si le CC de la zone n'est pas disponible (38 zones), le dire et proposer un conseiller AFI.
- Les extraits sources (français) sont dans `fr/zones/<code>_<zone>.md`, prêts pour l'indexation (RAG).
