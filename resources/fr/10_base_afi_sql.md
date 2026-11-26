---
language: fr (extraction structurée ; les lignes de données restent dans leur langue d'origine)
document: Base afi.sql — dictionnaire
source: "Chatbot Dalila/Dalila use case 1/afi.sql"
---

# Base `afi.sql` — dictionnaire de données

**Usage :** données réelles de la carte interactive et de Afifa (besoins N3, N5). Dump MariaDB ; 13 tables définies, 11 avec des données. Les valeurs restent telles quelles ; seuls les noms et les codes sont expliqués ici.

> **Confidentialité :** `lots.LOT_PROMOTEUR`, `LOT_CONTRAT_*`, `LOT_INV_ID`, `promoteur_id` sont des données personnelles ou contractuelles. Ne jamais les afficher à l'investisseur ni les envoyer à un modèle externe. Pour les voisins d'un lot : secteur uniquement, jamais l'identité (deck, diapo 8).

## Tables

| Table | Lignes | Signification |
|---|---|---|
| zones | 185 | Zones industrielles (50 affichées `zone_show=1`, 66 en développement régional, 24 gouvernorats) |
| lots | 6 579 | Lots (177 zones ont des lots) |
| lots_kml | 5 354 | Géométrie des lots (coordonnées) |
| zone_kml | 0 | Géométrie des zones (vide dans le dump) |
| zone_commodites | 1 501 | Commodités proches (aéroport, port, gare, autoroute, gaz, OTC…) |
| zone_services | 1 628 | Services OSM autour de la zone : 11 catégories × 148 zones |
| zone_documents | 106 | 61 cahiers des charges + 45 plans de lotissement (seuls 23 CC fournis) |
| zone_indicateurs | 0 | Emplois directs par zone (vide) |
| chatbot_connaissances | 85 | Base de connaissances Q/R (81 « toutes langues », 3 fr, 1 ar) |
| chatbot_sources | 150 | Pages officielles aspirées : sicad 127, tia 9, fipa 5, apia 5, apii 4 |
| chatbot_logs | 214 | Historique des questions (fr 192, ar 20, en 2) |
| chatbot_besoins | 38 | Profil du besoin par session, analysé par l'IA |
| chatbot_rapports | 1 | Rapport d'analyse |

## zones

| Colonne | Signification | Valeurs / format |
|---|---|---|
| code_zone | Identifiant de zone (utilisé dans `[[ZONE:id:nom]]`) | ex. 930301 |
| zone_libelle_arabe / _francais | Nom de la zone | varchar(29/33) |
| gouv_id | Gouvernorat | 24 valeurs ; table de libellés absente |
| zone_sup_total / zone_sup_amenager | Surface totale / aménagée | unité non précisée (m² ou ha) |
| zone_devReg | Zone de développement régional | 0/1 (66 × 1) |
| zone_type | Type de zone | 0: 117, 2: 55, 1: 13 — **sens non documenté** |
| niveau_id | Niveau / état d'avancement | 3,1,8,9,6,2,0 — **non documenté** (aménagée / en cours / programmée ?) |
| dirreg_id | Direction régionale AFI | int |
| prixunitaire | Prix au m² (DT) | 0–120 ; ⚠ 2022 pour BIR EL KASSAA 2 (année saisie à la place du prix) ; 0 pour 4 zones affichées |
| zone_prix_prive / zone_prix_taux | Prix privé / taux | taux : toujours NULL |
| datecreation | Année de création | varchar(4) |
| zone_long / zone_lat | Coordonnées (texte) | varchar(20) |
| zone_show | Visible sur la carte | 0/1 |
| zone_assainie / annee_assainissement | Raccordée à l'assainissement / année | 0/1, YYYY |

## lots

| Colonne | Signification | Valeurs / format |
|---|---|---|
| LOT_ID, ZONE_ID, LOT_NUM | Identifiant, zone, n° de lot (`[[LOT:…]]`) |  |
| LOT_SUP_LOTIS / _PIQ / _VENDU | Surface lotie / piquetée / vendue | m² |
| LOT_NATURE | Nature du lot | 1: 6 247 (≈ industriel), autres 0–97 — **non documenté** (industriel / artisanal / petits métiers ?) |
| LOT_ETAT_INIT, LOT_ETAT | État initial / actuel | 5: 2 935, 1: 2 182, 4: 1 050, 2: 233, 3: 145, + rares (0,6,7,8,96–101) — **non documenté** |
| LOT_ETAPE | Étape commerciale | 3: 3 836, 0: 907, 1: 901, 5: 501, 2: 283, 4: 151. Le deck cite 5 étapes : disponible, réservé, attribué, mis aux enchères, non disponible — correspondance à confirmer avec l'AFI |
| LOT_VALID | Validation | 1: 4 851, 2: 758, 0: 606, 3: 363 |
| LOT_PROJET | Activité / projet sur le lot (sert au voisinage, secteur seulement) | texte libre |
| LOT_PROMOTEUR, LOT_INV_ID | 🔒 Acquéreur (5 249 noms réels) | **ne pas exposer** |
| LOT_CONTRAT_DATE / _REF | 🔒 Contrat | **ne pas exposer** |
| MAIN_LEVEE, MAIN_LEVEE_DATE | Mainlevée accordée / date | 0/1, date |
| LOT_NUM_OTC, LOT_SUP_OTC | N° et surface au cadastre (OTC) |  |

## Commodités et services

| Colonne | Signification | Valeurs / format |
|---|---|---|
| zone_commodites.com_id | Type de commodité | 1 aéroport (Tunis-Carthage, Enfidha, Monastir, Thyna, Tabarka) · 2 port (La Goulette, Sousse, Sfax, Bizerte) · 3 gare (Grombalia, Gabès…) · 4 autoroute (A1, A3, A4) · 5 route (GP1–7, RN1, RN13) · 10 gaz (GMG) · 12 OTC · 6/7/8/11 libellé vide — déduit des valeurs, à confirmer |
| zc_distance, zc_unite, value | Distance, unité, valeur |  |
| zone_services.categorie | Catégorie OSM | parking, hotel, restaurant, hospital, bank, poste, clinique, college, lycee, faculte, ecole |
| zone_services.distance_km, source, manuel | Distance, source (osm), saisi à la main |  |

## Tables du chatbot

| Colonne | Signification | Valeurs / format |
|---|---|---|
| chatbot_connaissances.question / reponse / mots_cles | Q/R validées (mode dégradé sans IA) | réponses en français |
| … lang, reponse_directe, actif, nb_utilisations | Langue, réponse directe sans IA, actif, compteur | toutes/fr/ar, 0/1, 0/1, int |
| chatbot_sources.source / url / titre / contenu | Page officielle et son texte | sicad, tia, fipa, apia, apii |
| chatbot_logs.provider | Qui a répondu | gemini 126, qualification 26, lots 17, secours 12, etude 12, ollama 10, base 7, zone 3, proximite 1 |
| chatbot_logs.flagged_as_incomplete, traite, avis | Boucle d'apprentissage : réponse incomplète, traitée, note utilisateur | avis renseigné 8 fois / 214 |
| chatbot_besoins.lieux, superficie, secteurs, budget | Critères extraits de la conversation | JSON |
| chatbot_besoins.analyse | Analyse IA du besoin | JSON: resume, profil, projet, secteur, intention, stade, criteres{lieux, superficie, emplois, investissement}, sentiment, centres_interet, points_bloquants, questions_sans_reponse, action_recommandee |

## Contenu utile pour les tests

- Thèmes de la base de connaissances : contact, missions, chiffres clés, zones aménagées/en cours/programmées, conditions d'achat (développement régional vs littoral/Grand Tunis), pièces, étapes, attestations (situation foncière, hypothèque, mainlevée), acte de précision, leasing, enchères, APII (déclaration, ADD, TRE, fonds propres), études CEPI, monographies, données par gouvernorat (24), obligations de l'acquéreur, règles de construction (COS, hauteur, retraits), réseaux et normes de rejet.
- Questions réelles des logs à rejouer : « Prix des lots ? », « Zones disponibles ? », « المناطق المتاحة؟ », « إجراءات الاقتناء؟ », « Agba lot superier 15000 m2 », « slt, nheb na3mel usine mta3 plastique fi Sousse, kifech nebda? » (tunisien en arabizi), « je veux lancer un projet emballage de poisson ».
- Format de réponse existant : listes par gouvernorat avec balises `[[ZONE:930301:ARIANA AEROPORT]] — 100 DT/m²`.

## Manques

- Pas de tables de libellés pour gouv_id, dirreg_id, niveau_id, zone_type, LOT_ETAT, LOT_ETAPE, LOT_NATURE, LOT_VALID.
- Le CC cite `chatbot_etudes` (6 lignes), des tables d'enchères et 24 vues `carte_v_*` : absentes du dump.
- Indicateurs régionaux (population, emploi) annoncés dans le deck : `zone_indicateurs` est vide.
