---
language: en (structured extraction; data rows stay in their original language)
document: afi.sql database — dictionary
source: "Chatbot Dalila/Dalila use case 1/afi.sql"
---

# `afi.sql` database — data dictionary

**Use:** real data behind the interactive map and Afifa (needs N3, N5). MariaDB dump; 13 tables defined, 11 with data. Values stay as they are; only names and codes are explained here.

> **Privacy:** `lots.LOT_PROMOTEUR`, `LOT_CONTRAT_*`, `LOT_INV_ID`, `promoteur_id` are personal or contract data. Never show them to the investor or send them to an external model. For a lot's neighbours: sector only, never identity (deck, slide 8).

## Tables

| Table | Rows | Meaning |
|---|---|---|
| zones | 185 | Industrial zones (50 shown `zone_show=1`, 66 regional-development, 24 governorates) |
| lots | 6 579 | Plots (177 zones have plots) |
| lots_kml | 5 354 | Plot geometry (coordinates) |
| zone_kml | 0 | Zone geometry (empty in the dump) |
| zone_commodites | 1 501 | Nearby amenities (airport, port, station, motorway, gas, OTC…) |
| zone_services | 1 628 | OSM services around the zone: 11 categories × 148 zones |
| zone_documents | 106 | 61 specifications + 45 subdivision plans (only 23 specs supplied) |
| zone_indicateurs | 0 | Direct jobs per zone (empty) |
| chatbot_connaissances | 85 | Q&A knowledge base (81 "all languages", 3 fr, 1 ar) |
| chatbot_sources | 150 | Scraped official pages: sicad 127, tia 9, fipa 5, apia 5, apii 4 |
| chatbot_logs | 214 | Question history (fr 192, ar 20, en 2) |
| chatbot_besoins | 38 | Per-session need profile, analysed by AI |
| chatbot_rapports | 1 | Analysis report |

## zones

| Column | Meaning | Values / format |
|---|---|---|
| code_zone | Zone id (used in `[[ZONE:id:nom]]`) | ex. 930301 |
| zone_libelle_arabe / _francais | Zone name | varchar(29/33) |
| gouv_id | Governorate | 24 values; label table missing |
| zone_sup_total / zone_sup_amenager | Total / developed area | unit not stated (m² or ha) |
| zone_devReg | Regional-development zone | 0/1 (66 × 1) |
| zone_type | Zone type | 0: 117, 2: 55, 1: 13 — **meaning undocumented** |
| niveau_id | Level / progress status | 3,1,8,9,6,2,0 — **undocumented** (developed / in progress / planned?) |
| dirreg_id | AFI regional directorate | int |
| prixunitaire | Price per m² (TND) | 0–120; ⚠ 2022 for BIR EL KASSAA 2 (a year typed instead of a price); 0 for 4 shown zones |
| zone_prix_prive / zone_prix_taux | Private price / rate | rate: always NULL |
| datecreation | Creation year | varchar(4) |
| zone_long / zone_lat | Coordinates (text) | varchar(20) |
| zone_show | Shown on the map | 0/1 |
| zone_assainie / annee_assainissement | Connected to sewerage / year | 0/1, YYYY |

## lots

| Column | Meaning | Values / format |
|---|---|---|
| LOT_ID, ZONE_ID, LOT_NUM | Id, zone, plot number (`[[LOT:…]]`) |  |
| LOT_SUP_LOTIS / _PIQ / _VENDU | Subdivided / staked-out / sold area | m² |
| LOT_NATURE | Plot nature | 1: 6,247 (≈ industrial), others 0–97 — **undocumented** (industrial / craft / small trades?) |
| LOT_ETAT_INIT, LOT_ETAT | Initial / current state | 5: 2,935, 1: 2,182, 4: 1,050, 2: 233, 3: 145, + rare (0,6,7,8,96–101) — **undocumented** |
| LOT_ETAPE | Sales stage | 3: 3,836, 0: 907, 1: 901, 5: 501, 2: 283, 4: 151. The deck names 5 stages: available, reserved, allocated, auctioned, not available — mapping to confirm with AFI |
| LOT_VALID | Validation | 1: 4 851, 2: 758, 0: 606, 3: 363 |
| LOT_PROJET | Activity / project on the plot (used for neighbourhood, sector only) | free text |
| LOT_PROMOTEUR, LOT_INV_ID | 🔒 Buyer (5,249 real names) | **do not expose** |
| LOT_CONTRAT_DATE / _REF | 🔒 Contract | **do not expose** |
| MAIN_LEVEE, MAIN_LEVEE_DATE | Release (mainlevée) granted / date | 0/1, date |
| LOT_NUM_OTC, LOT_SUP_OTC | Land-registry (OTC) number and area |  |

## Amenities and services

| Column | Meaning | Values / format |
|---|---|---|
| zone_commodites.com_id | Amenity type | 1 airport (Tunis-Carthage, Enfidha, Monastir, Thyna, Tabarka) · 2 port (La Goulette, Sousse, Sfax, Bizerte) · 3 rail station (Grombalia, Gabès…) · 4 motorway (A1, A3, A4) · 5 road (GP1–7, RN1, RN13) · 10 gas (GMG) · 12 OTC · 6/7/8/11 empty label — inferred from values, to confirm |
| zc_distance, zc_unite, value | Distance, unit, value |  |
| zone_services.categorie | OSM category | parking, hotel, restaurant, hospital, bank, poste, clinique, college, lycee, faculte, ecole |
| zone_services.distance_km, source, manuel | Distance, source (osm), manually entered |  |

## Chatbot tables

| Column | Meaning | Values / format |
|---|---|---|
| chatbot_connaissances.question / reponse / mots_cles | Validated Q&A (degraded mode without AI) | answers in French |
| … lang, reponse_directe, actif, nb_utilisations | Language, direct answer without AI, active, counter | toutes/fr/ar, 0/1, 0/1, int |
| chatbot_sources.source / url / titre / contenu | Official page and its text | sicad, tia, fipa, apia, apii |
| chatbot_logs.provider | Who answered | gemini 126, qualification 26, lots 17, secours 12, etude 12, ollama 10, base 7, zone 3, proximite 1 |
| chatbot_logs.flagged_as_incomplete, traite, avis | Learning loop: incomplete answer, handled, user rating | rating given 8 times / 214 |
| chatbot_besoins.lieux, superficie, secteurs, budget | Criteria extracted from the conversation | JSON |
| chatbot_besoins.analyse | AI analysis of the need | JSON: resume, profil, projet, secteur, intention, stade, criteres{lieux, superficie, emplois, investissement}, sentiment, centres_interet, points_bloquants, questions_sans_reponse, action_recommandee |

## Content useful for tests

- Knowledge-base topics: contact, missions, key figures, developed/in-progress/planned zones, purchase conditions (regional development vs coast/Greater Tunis), documents, steps, certificates (land status, mortgage, release), clarification deed, leasing, auctions, APII (declaration, ADD, Tunisians abroad, equity), CEPI studies, monographs, per-governorate data (24), buyer obligations, building rules (COS, height, setbacks), networks and discharge standards.
- Real log questions to replay: "Prix des lots ?", "Zones disponibles ?", "المناطق المتاحة؟", "إجراءات الاقتناء؟", "Agba lot superier 15000 m2", "slt, nheb na3mel usine mta3 plastique fi Sousse, kifech nebda?" (Tunisian in arabizi), "je veux lancer un projet emballage de poisson".
- Existing answer format: lists by governorate with tags `[[ZONE:930301:ARIANA AEROPORT]] — 100 DT/m²`.

## Gaps

- No label tables for gouv_id, dirreg_id, niveau_id, zone_type, LOT_ETAT, LOT_ETAPE, LOT_NATURE, LOT_VALID.
- The spec mentions `chatbot_etudes` (6 rows), auction tables and 24 `carte_v_*` views: not in the dump.
- Regional indicators (population, jobs) announced in the deck: `zone_indicateurs` is empty.
