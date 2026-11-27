# Matrice des exigences : Afifa et Afif

> Matrice vivante. Elle se met à jour **dans la même PR** que le code. C'est la liste que le jury cochera.
> Établie le 26/11/2026 à partir des cahiers des charges eux-mêmes :
> - **[01]** `afi-data-platform/resources/fr/01_dalila_cahier_des_charges.md` (Afifa) ;
> - **[05]** `…/05_marches_cahier_des_besoins_fonctionnels.md` et **[06]** `…/06_marches_cahier_des_charges_assistant_ia.md` (Afif) ;
> - **[11]** `…/11_presentation_dalila.md` (présentation DALILA de l'AFI), pour les fonctions « produit » de l'équipe.
>
> État de la plateforme relevé le 26/11/2026 à 23 h (API `127.0.0.1:8800`, base `afi`).

**Statuts** : `à faire` · `en cours` · `fait` · `hors démo` (hors du périmètre de la démonstration, dit dans la note des limites).
**Colonne « Test »** : le nom du test prévu dans `gca-agents/tests/` ; il prouve le critère d'acceptation du cahier.
**Colonne « Plateforme »** : ce qui existe déjà (outil `/tools/…`, route, table). « — » veut dire que rien n'existe.

---

## 0. Ce que la plateforme fournit déjà (relevé du 26/11)

| Élément | État | Conséquence pour nous |
|---|---|---|
| Outils Afifa : `search_zones`, `zone_details`, `zone_rules`, `exchange_rate`, `jort_watch` | Fonctionnent | Base de tous les chiffres d'Afifa |
| Outils Afif : `procedure_for_amount`, `tender_deadlines`, `late_penalty`, `tuneps_notices`, `jort_watch` | Fonctionnent | Base des chiffres d'Afif |
| `/search` (2 810 passages : 2 054 articles de cahiers de zone, 386 pages officielles, 214 règles, 85 Q/R, 71 extraits de cahiers des charges) | Plein texte et libellés seulement | **0 vecteur** : `EMBED_PROVIDER=none`. La recherche par le sens (D-BF17) exige `bge-m3` puis `cli embed` (réglage du `.env`, pas de code) |
| Classement de `/search` | Faible sur les services | « attestation hypothèque prêt banque » renvoie des articles de cahiers de zone, pas la fiche 19. Il faudra un classement propre à Afifa ou une PR |
| `knowledge.kb_qa` : 85 Q/R, dont les fiches 12 à 25 des 8 services | Présentes | Socle de D-BF22 et D-BF23 |
| `knowledge.synonyms` (477) et `territory.labels` (999) | FR, AR, EN, arabizi | **Rien en allemand, turc, algérien ni libyen** |
| `knowledge.questions` : 214 vraies questions (192 FR, 20 AR, 2 EN) | Présentes | Non lisibles par `afifa_ro`. À anonymiser avant usage (D-BNF16) |
| `knowledge.learned_additions` | Table vide | `afifa_ro` ne peut pas y écrire : décision à prendre (decisions.md, Q9) |
| `territory.lot_shapes` (5 354 polygones), `public_lots`, `map_zones` | Lisibles par `afifa_ro` | Base de la carte, des halos et de la 3D |
| `legal.rules` : 214 règles (127 interdictions, 44 obligations de zone, 13 délais, 4 seuils, 1 pénalité) | **72 vérifiées sur 214** | Passer les `notes` et écrire « à vérifier sur l'original » |
| `legal.articles` du décret 2014-1039 | **8 articles résumés** (50, 51, 58, 72, 101 à 104), `verified = false` | Pas le texte du JORT, pas de versions. Bloque A-BF02, A-BF17 et le test de version temporelle |
| `legal.conflicts` : 3 conflits ouverts | Présents | Évaluation en 15 jours calendaires ou ouvrables ; coûts du plan HT ou TTC ; 4 mois contre délais de zone |
| `procurement` : `plan_2026` (31 lignes), `tenders` (39), `alerts` (27), `tuneps_notices` (201), `penalty_cases` (0) | Présents | Aucune donnée d'exécution : ni contrat, ni ordre de service, ni décompte, ni garantie |
| `legal.holidays` (28, 2026-2027) | Présent | Les fêtes religieuses sont estimées |
| Sources « live » | **12 sur 25 jamais chargées** : `apii_pages`, `apia_pages`, `tia_pages`, `sicad_pages`, `jort`, `onmp_watch`, `afi_site`, `afi_map`, `formalites_archive`, `inbox_scan`, `incentives_announcement`, `procedure_announcement` | `/checks` : `live_sources_never_loaded` (12) et `scheduler_ran_last_day` échouent. Il faut un `cli run <id>` par source avant la démo |

---

## 1. Afifa (cahier [01])

### 1.1 Besoins fonctionnels D-BF1 à D-BF24

| ID | Résumé | Prio. | Critère d'acceptation (cahier) | Plateforme | Reste à construire | Test | Statut |
|---|---|---|---|---|---|---|---|
| D-BF1 | Détecter la langue parmi les 8, et distinguer tunisien, algérien, libyen et arabe standard | Oblig. | « n7eb terrain f Sfax » est reconnu comme du tunisien | — (`territory.labels` en arabizi aide un peu) | Module langue : écriture, arabizi, marqueurs de dialecte, arbitrage par le LLM ; jeu de test étiqueté par langue | `test_D_BF1_detection_langue.py` (taux par langue, cas « n7eb terrain f Sfax ») | à faire |
| D-BF2 | Comprendre le tunisien mêlé de français, sans orthographe fixe | Oblig. | « 3andi projet sardine » et « عندي مشروع سردين » donnent le même résultat | `knowledge.synonyms` (60 en arabizi), `territory.labels` | Translittération de l'arabizi (3=ع, 7=ح, 9=ق…), normalisation, lien vers les concepts de l'ontologie | `test_D_BF2_arabizi_equivalent.py` (même intention, mêmes concepts, mêmes zones) | à faire |
| D-BF3 | Répondre dans la langue **et l'écriture** du visiteur | Oblig. | Question en arabizi : réponse en arabizi | — | Rédaction guidée par `(langue, écriture)` ; contrôle de l'écriture de sortie | `test_D_BF3_ecriture_de_la_reponse.py` (fait, B03), `test_D_BF3_meme_ecriture.py` (B10) | en cours (vérifié sur Mac, Windows à faire) : B03 contrôle l'écriture de la réponse (arabe, latine, arabizi : `commun/verificateur/ecriture.py`) ; la rédaction dans la langue du visiteur arrive en B10 |
| D-BF4 | Les fonctions existantes accessibles dans les 8 langues : recherche de terrain, proximité, qualification du projet, procédure, étude de projet | Oblig. | Chaque fonction se déclenche depuis une question dans chaque langue | `search_zones` (avec `near`), `zone_details`, `zone_rules` | Intentions et graphe d'Afifa ; jeu de test de 5 fonctions × 8 langues. « Étude de projet » : version courte (voir D-UC7) | `test_D_BF4_fonctions_8_langues.py` (matrice 5 × 8) | à faire |
| D-BF5 | Zones cliquables et boutons de choix gardés dans toutes les langues | Oblig. | Liens et boutons fonctionnent après la reformulation | — | Balises `[[ZONE]]`, `[[LOT]]`, `[[CHOIX]]`, `[[PDF]]` posées par le code, jamais par le LLM ; analyse côté front | `test_D_BNF1_verificateur_chiffres.py` (balises, fait, B03), `test_D_BF5_balises_intactes.py` + test du front (B06) | en cours (vérifié sur Mac, Windows à faire) : B03 refuse une balise `[[ZONE]]`/`[[LOT]]` dont l'identifiant n'est pas dans les résultats des outils, une balise inconnue ou mal fermée ; le front arrive en B06 |
| D-BF6 | Dire clairement quand l'information manque, et orienter vers l'AFI | Oblig. | Question hors données : aucune invention, contact AFI donné | `notes` des outils (prix inconnu…), pages officielles | Réponse « je ne sais pas » + contact AFI (adresse et téléphone à sourcer, voir decisions.md Q14) | `tests/afifa/test_D_BF6_hors_donnees.py`, `test_D_BF6_D_FLX_fil_reel.py` ; aucun critère inventé : `test_D_BF10_D_BF6_garde_arguments.py` | en cours (vérifié sur Mac, CI Windows) : « je ne sais pas » + contact sourcé de l'AFI (kb_qa n° 26) ajouté par le code (`afifa/graphe/pipeline.py`) ; aucun critère inventé (garde) ; reste les 8 langues (B10) |
| D-BF7 | Poser une question à la voix dans les 8 langues, avec affichage du texte reconnu | Oblig. | Une question dictée obtient la bonne zone | — | Service de reconnaissance vocale local (whisper), affichage du texte avant traitement | `test_D_BF7_dictee_bonne_zone.py` (fichiers audio enregistrés) | à faire |
| D-BF8 | Lire la réponse dans la langue du visiteur ; pour un dialecte sans voix, lire en arabe en le signalant | Oblig. | Chiffres et noms de zones prononcés correctement | — | Piper ; chiffres écrits en toutes lettres dans la langue ; arabizi converti en lettres arabes avant la voix ; repli annoncé | `test_D_BF8_texte_a_lire.py` (normalisation) + écoute notée dans `mesures.md` | à faire |
| D-BF9 | Activer ou couper le micro et la voix à tout moment | Oblig. | Bouton visible, choix respecté | — | Deux interrupteurs dans la bulle, état mémorisé | Test du front (Playwright) `test_D_BF9_interrupteurs` | à faire |
| D-BF10 | Enchaîner plusieurs actions pour une même demande (agent à outils) | Souh. | « Lot de 3000 m² près d'un port, moins cher possible » combine recherche et comparaison | `search_zones(min_area_m2, near)` | Plan d'appels d'outils sur plusieurs étapes, puis comparaison | `test_D_BF10_enchainement.py` ; garde : `test_D_BF10_D_BF6_garde_arguments.py`, `test_D_BF10_D_BF2_activites_traduites.py`, `tests/afifa/test_D_BNF1_D_BF10_fil_afifa.py` | en cours (vérifié sur Mac, CI Windows) : 3 tours d'outils, recherche élargie après un résultat vide, activités traduites (Q31) ; « près d'un port » sans ville reste à faire (B50 : la plateforme ne connaît que des lieux nommés) |
| D-BF11 | Préparer une demande d'acquisition, sans la déposer sans confirmation | Souh. | Formulaire prérempli, confirmé par le promoteur | Fiches 14 et 16 (pièces, étapes) | Formulaire prérempli dans le front ; **aucun envoi** (pas de système de dépôt) | `test_D_BF11_jamais_sans_confirmation.py` | à faire |
| D-BF12 | Lister pour l'AFI les questions en dialecte mal comprises | Souh. | Liste exploitable pour enrichir la base | — | Page du back-office tirée du journal anonymisé | `test_D_BF12_liste_dialecte.py` | à faire |
| D-BF13 | Conversation vocale continue, sans bouton à chaque tour | Souh. | Trois tours enchaînés à la voix | — | Détection de fin de parole dans le navigateur (VAD), micro rouvert après la lecture | Démonstration filmée + test du front | à faire |
| D-BF14 | Lire les URL **données dans la configuration** et s'en servir, dans la langue du visiteur, avec le lien | Oblig. | Une URL ajoutée dans la configuration alimente une réponse après lecture, sans modifier le code ; pour zones, lots et prix, les données de l'AFI restent prioritaires | `sources.yaml` de la plateforme (APII, APIA, TIA, SICAD…), `official_pages` (150), `/search` | Démontrer l'ajout d'une URL : soit dans `sources.yaml` de la plateforme (PR), soit dans `config/sources_afifa.yaml` lu par notre module sources (decisions.md Q10). Priorité aux outils sur les pages | `test_D_BF14_url_ajoutee.py` | à faire |
| D-BF15 | État de chaque URL pour l'agent de l'AFI : dernière lecture, échec, relance ; lire aussi les PDF | Souh. | Une URL en panne est visible et sa relance fonctionne | `/freshness` (état, dernière réussite, dernière erreur) | Page du back-office tirée de `/freshness` ; la relance passe par la plateforme (`cli run`) | `test_D_BF15_fraicheur_controles.py` (fait, B01), `test_D_BF15_etat_url.py` (B53) | en cours (vérifié sur Mac, Windows à faire) : B01 lit et valide `/freshness` et `/checks` (`ClientPlateforme.fraicheur`, `controles`) ; page du back-office en B53 |
| D-BF16 | Ontologie OWL/RDF dans un graphe de connaissances : concepts, relations et synonymes dans les 8 langues | Oblig. | Les **9 familles** de concepts (IV.5) sont présentes et reliées aux données de l'AFI | `territory.*`, `labels`, `synonyms`, `activities` (15), `amenities`, `kb_qa` | Générateur Turtle : 9 familles (Lieu, Lot, Secteur, Commodité, Démarche, Incitation, Organisme, Projet, Service AFI) ; individus tirés de la base ; libellés `@fr @ar @en @de @tr` + arabizi (étiquette à choisir, Q11) | `test_D_BF16_neuf_familles.py` (une requête SPARQL par famille) | à faire |
| D-BF17 | Comprendre une question par son **sens** : concepts de l'ontologie et similarité sémantique | Oblig. | « terrain », « plot », « أرض » et « 9at3a » mènent au même concept ; une question reformulée trouve la même connaissance | `/search` (plein texte), colonne `embedding` vide | `bge-m3` + `cli embed` ; lien question → concepts (libellés + vecteurs) ; classement propre à Afifa | `test_D_BF17_meme_concept.py`, `test_D_BF17_reformulation.py` | à faire |
| D-BF18 | Apprendre des questions mal comprises, fréquentes ou mal notées : synonymes, concepts, connaissances | Oblig. | Une question d'abord mal comprise est bien traitée une fois l'apprentissage publié | `learned_additions` (vide, non inscriptible) | Boucle : repérage, candidats, contrôle (D-BF19), publication dans le graphe, nouvelle version | `test_D_BF18_avant_apres.py` | à faire |
| D-BF19 | Contrôler automatiquement ce qui est appris, puis publier **sans intervention** | Oblig. | Un ajout sans source vérifiable, qui rend l'ontologie incohérente ou qui dégrade le jeu de test, est rejeté et inscrit au journal | — | 5 contrôles : source, absence de chiffre, cohérence (raisonneur), jeu de test sans baisse, nombre de conversations distinctes ; journal | `test_D_BF19_rejets.py` (3 cas de rejet du critère) | à faire |
| D-BF20 | Raisonner sur le graphe (raisonneur OWL ou SPARQL) pour conseiller | Souh. | Un projet de pêche oriente vers l'APIA et des zones proches d'un port, avec l'explication du lien | — | Relations `secteur → organisme`, `secteur → commodité utile` ; explication du chemin parcouru | `test_D_BF20_peche_apia_port.py` | à faire |
| D-BF21 | Journal de ce qui est appris, avec annulation a posteriori | Oblig. | Un ajout annulé n'est plus utilisé dans les réponses suivantes | — | Page « journal » du back-office, bouton d'annulation, nouvelle version du graphe | `test_D_BF21_annulation.py` | à faire |
| D-BF22 | Guider vers le **service** de l'AFI par des questions à choix, même sans le nom du service | Oblig. | « La banque me demande un papier pour mon prêt » mène, après une question, à l'attestation d'insertion d'hypothèque, **dans chacune des 8 langues** | `kb_qa` 12 à 25 | Arbre de questions à choix ; concept « Service AFI » dans l'ontologie ; jeu de test 8 langues | `test_D_BF22_hypotheque_8_langues.py` | à faire |
| D-BF23 | Pour chaque service : conditions, pièces, frais, lieu de dépôt, lien vers la source | Oblig. | Les **8 services** sont couverts ; les frais sont ceux de la source, jamais une estimation | `kb_qa` (16 réponses citent des frais) | Fiches structurées extraites de `kb_qa` (relues), avec la source. Un frais absent est dit absent | `test_D_BF23_huit_services.py` (8 fiches, 5 rubriques, frais = source) | à faire |
| D-BF24 | Service non couvert : contact de l'AFI, sans inventer de démarche ; question ajoutée à l'analyse des besoins | Oblig. | Une demande hors liste obtient le contact de l'AFI, et la question va dans l'analyse des besoins | — | Branche « hors liste » + journal anonymisé des besoins | `test_D_BF24_hors_liste.py` | à faire |

### 1.2 Besoins non fonctionnels D-BNF1 à D-BNF19

| ID | Domaine | Prio.* | Cible (cahier) | Plateforme | Reste à construire | Test | Statut |
|---|---|---|---|---|---|---|---|
| D-BNF1 | Exactitude : tout chiffre vient des données de l'AFI ; la reformulation ne les change pas | Oblig. | 100 % sur le jeu de test | Outils avec `sources` | **Vérificateur** codé (module commun) + rédaction à gabarits | `test_D_BNF1_client_outils.py`, `test_D_BNF1_A_BF02_plateforme_reelle.py` (faits, B01), `test_D_BNF1_verificateur_chiffres.py` (fait, B03), `mesurer.py` (B07) | en cours (vérifié sur Mac, CI Windows) : B01 fait l'entrée unique des chiffres ; B03 fait la rédaction à gabarits (`TableFaits`, `remplir`) et le vérificateur (`commun/verificateur/`) : chiffre inventé rejeté en chiffres latins, arabes orientaux, en lettres, en %, en date ; faits déclarés automatiquement et rattachés à leur zone ou lot, chiffre en clair refusé (`controler_gabarit`, Q30, `test_D_BNF1_faits_automatiques.py`) ; branché dans Afifa (B04) ; taux sur le jeu de test (B07, 14B) : 100 % des réponses vérifiées sur 30 questions (`docs/mesures.md`) ; reste Afif (B05) |
| D-BNF2 | Temps de réponse à l'écrit | Oblig. | ≤ 35 s | — | Choix du modèle, mesures p50 et p95 | `mesurer.py` → `mesures.md` ; `tests/afifa/test_D_BF6_D_FLX_fil_reel.py`, `tests/afifa/test_D_BNF2_R16_banc_llm.py` | en cours : mesuré le 27/11 sur le Mac (M4 Pro, 24 Go) avec `qwen3:14b` (Q20 tranchée), 30 questions : p50 7,6 s, p95 15,2 s, max 25,0 s (`docs/mesures.md`) ; banc des 5 variantes (`docs/banc_llm.md`) ; reste la voix et Afif |
| D-BNF3 | Reconnaissance vocale, de la fin de la phrase au texte | Oblig. | ≤ 4 s | — | whisper local, mesures par langue | `mesurer.py --voix` | à faire |
| D-BNF4 | Panne d'un moteur (dialecte, voix, LLM) : réponse en texte quand même | Oblig. | Aucun message d'erreur brut | — | Repli à trois niveaux : modèle principal, modèle de secours, réponse sans IA | `test_D_BNF4_repli_llm.py`, `test_D_BNF2_D_BNF4_nouvel_essai_echeance.py`, `tests/afifa/test_D_BNF4_afifa_sans_ia.py` | en cours (vérifié sur Mac, CI Windows) : repli du LLM (B02) ; réponse sans IA d'Afifa par plan d'outils et gabarit du code (`afifa/graphe/regles.py`, `sans_ia.py`) ; après deux rejets, même réponse (Q29) ; reste la voix (B18) |
| D-BNF5 | Le français, l'anglais et l'arabe continuent de marcher | Oblig. | Aucune régression sur le jeu de test | — | Jeu de test FR, EN, AR figé, rejoué à chaque PR | `test_D_BNF5_non_regression.py` | à faire |
| D-BNF6 | Ordinateur, tablette, téléphone ; arabe de droite à gauche | Oblig. | Démontré sur les 3 formats | — | Front adaptatif, `dir="rtl"` | Captures Playwright (3 tailles × FR/AR) | à faire |
| D-BNF7 | Toute réponse vocale existe aussi en texte | Oblig. | Sur toutes les réponses | — | Le texte s'affiche toujours avant la voix | `test_D_BNF7_texte_toujours.py` | à faire |
| D-BNF8 | Consentement avant le micro ; audio non conservé par défaut | Oblig. | Visible dans la démonstration | — | Fenêtre de consentement ; audio en mémoire, effacé après transcription | `test_D_BNF8_audio_non_conserve.py` + démonstration | à faire |
| D-BNF9 | Clés hors du code, micro en HTTPS, aucune donnée personnelle vers l'extérieur | Oblig. | Aucune clé dans le dépôt | Rôles en lecture seule, `lots_private` illisible | Tout est local ; `.env` ignoré ; analyse des secrets du dépôt ; HTTPS local (mkcert) pour tablette et téléphone | `test_D_BNF9_aucune_cle.py` (fait, B00), `test_D_BNF9_moteurs_locaux.py` (fait, B00), `test_D_BNF9_aucun_appel_externe.py` (fait, B02) | en cours (vérifié sur Mac, Windows à faire) : B00 fait le dépôt sans clé et refuse toute adresse non locale ; B02 refait la garde dans la passerelle (`ClientOllama`) et vérifie qu'aucune adresse internet n'est écrite dans le code ; reste le HTTPS local (B18) |
| D-BNF10 | Moteurs de dialecte et de voix interchangeables par configuration | Oblig. | Changement sans modifier le code | `EMBED_PROVIDER` côté plateforme | `config/moteurs.yaml` + registre de moteurs | `test_D_BNF10_changer_moteur.py` (fait, B00), `test_D_BNF10_passerelle_config.py` (fait, B02) | en cours (vérifié sur Mac, Windows à faire) : B00 valide `config/*.yaml` ; B02 branche le LLM sur la configuration (modèles, réflexion, échantillonnage, budget) ; reste la voix (B18) |
| D-BNF11 | Fonctionne avec Laravel 8 ; un service Python à part est accepté s'il expose une API HTTP | Oblig. | Démarrage documenté | — | Service FastAPI ; route compatible `POST /carte/chatbot` (mêmes champs, mêmes balises) ; README d'installation | `test_D_BNF11_demarrage_documente.py`, `test_D_BNF11_verifier_machine.py`, `tests/afifa/test_D_FLX_D_BNF11_contrat_chatbot.py` | en cours (vérifié sur Mac, CI Windows) : `POST /carte/chatbot` et `/afifa/chat` (`afifa/api.py`, `python -m afifa.api`) ; installation refaite de zéro sous Windows (B63) |
| D-BNF12 | Licence et coût de chaque API ou modèle | Oblig. | Liste complète dans les livrables | — | `docs/modeles_licences.md` | Relecture (case cochée en PR) | à faire |
| D-BNF13 | Mêmes zones et mêmes chiffres dans les 8 langues | Oblig. | 100 % sur le jeu de test | — | Une même question traduite 8 fois → mêmes appels d'outils, mêmes valeurs | `test_D_BNF13_memes_chiffres_8_langues.py` (fait, B03), `test_D_BNF13_coherence_8_langues.py` (B11) | en cours (vérifié sur Mac, Windows à faire) : B03 prouve qu'une même table de faits donne les mêmes chiffres dans les 8 langues ; les mêmes zones d'une langue à l'autre seront prouvées sur le graphe (B11) |
| D-BNF14 | Seules les URL configurées sont lues ; une page est une donnée, jamais une instruction ; en cas d'échec, la dernière version reste ; lecture au moins hebdomadaire | Oblig. | Une page piégée ne change pas le comportement ; lecture au moins hebdomadaire | Collecte planifiée (cron hebdomadaire), versions | Passages encadrés comme données dans le prompt ; filtre d'instructions ; page piégée de test | `test_D_BNF14_page_piegee.py` | à faire |
| D-BNF15 | Chaque ajout garde origine, date, résultat du contrôle ; ontologie et connaissances versionnées | Oblig. | Retour possible à la version précédente | — | Journal + version numérotée du graphe | `test_D_BNF15_retour_version.py` | à faire |
| D-BNF16 | Questions anonymisées avant analyse ou apprentissage | Oblig. | Aucun nom, téléphone, CIN ou RNE dans ce qui est appris | `pipelines/core/anonymise.py` | Anonymiseur à l'entrée de la boucle (repris ou appelé) | `test_D_BNF16_anonymisation.py` | à faire |
| D-BNF17 | Gain mesuré avant et après apprentissage, dans chaque langue | Oblig. | Taux de compréhension en hausse, sans baisse de l'exactitude | — | `mesurer.py --avant-apres` | `test_D_BNF17_gain.py` + `mesures.md` ; jeu de test : `tests/afifa/test_D_LIV3_D_BNF2_mesurer.py` | en cours : jeu de test de 30 questions dans les 8 langues (`tests/jeu_test/afifa/b07_base.yaml`) et outil de mesure ; la mesure avant/après apprentissage viendra avec B19 |
| D-BNF18 | N'apprend jamais un prix, une disponibilité ou une condition venus d'un visiteur ; un ajout exige plusieurs conversations distinctes | Oblig. | Aucun ajout sans source ; une tentative d'un seul visiteur est rejetée | — | Contrôles « pas de chiffre », « au moins N sessions » | `test_D_BNF18_un_seul_visiteur.py` | à faire |
| D-BNF19 | OWL 2, RDF, SPARQL 1.1, libellés avec balise de langue, export Turtle | Oblig. | Le Turtle se charge sans erreur ; le raisonneur ne signale aucune incohérence ; une requête SPARQL répond pour chaque famille | — | rdflib + raisonneur (Q12) | `test_D_BNF19_turtle_raisonneur.py` | à faire |

\* Le cahier ne donne pas de priorité aux BNF : ce sont des « cibles à mesurer et à déclarer ». On les traite toutes comme obligatoires.

### 1.3 Exigences du cahier [01] sans numéro BF ni BNF (oubliées par `exigences.md`)

Identifiants proposés (à valider, decisions.md Q2).

| ID proposé | Source dans [01] | Exigence | Prio. proposée | Plateforme | Reste à construire | Test | Statut |
|---|---|---|---|---|---|---|---|
| D-FLX | IV.2, flux F01 à F14 | Contrat `POST /carte/chatbot` : message ≤ 500 caractères, `history` ≤ 20, `lang`, `contexte` ; en sortie `message` avec balises, `log_id`, `source`, `action` | Oblig. (lié à D-BNF11) | — | Contrat JSON (architecture.md §7) | `tests/afifa/test_D_FLX_D_BNF11_contrat_chatbot.py` | fait pour le texte (vérifié sur Mac, CI Windows) : contrat de `afifa/communication/contrat.py` ; `etapes`, `score`, `scene3d`, `voix` arrivent avec B12, B13, B21, B18 |
| D-SEC | VI.4 | Authentification, contrôle d'accès, injection de code, fuite de données ; **une page ou une question ne modifie jamais les consignes** | Oblig. | Rôles en lecture seule | Back-office protégé par mot de passe local ; jeu d'injections de prompt | `test_D_SEC_injection_prompt.py` | à faire |
| D-MOD | VI.3 | 8 modules : communication, langue, voix, sémantique, traitement, sources, apprentissage, administration | Oblig. | — | Arborescence d'`afifa/` alignée sur ces 8 modules | Relecture de l'architecture | à faire |
| D-UC7 | V.7 | Étude de projet : entretien de 10 questions, puis PDF | Souh. (fonction existante, citée par D-BF4) | — | Version courte en démo : entretien guidé, fiche HTML imprimable | `test_D_UC7_entretien.py` | à faire |
| D-UC10 | V.10 | Promoteur connecté : suivre ses demandes, reprendre son projet | Souh. | — | Mémoire de session seulement (pas de comptes) | — | hors démo |
| D-UC13 | V.13 | L'agent de l'AFI ajoute, modifie ou désactive une connaissance, un concept, un synonyme ; retour à une version | Souh. | — | Partagé avec D-BF21 (journal et versions) | via `test_D_BF21` | à faire |
| D-UC15 | V.15 | Consulter les besoins : profil, intention, stade, sentiment, questions sans réponse | Souh. | `knowledge.needs` (38) | Page du back-office tirée du journal anonymisé | — | à faire |
| D-UC16 | V.16 | L'administrateur choisit moteurs, langues actives et droits sans modifier le code | Oblig. (lié à D-BNF10) | — | `config/*.yaml` | via `test_D_BNF10` | en cours (vérifié sur Mac, Windows à faire) : moteurs et langues actives dans `config/` (B00) ; droits d'accès à venir |
| D-OBJ-VOIX | II (objectifs) | « avec une voix tunisienne pour le tunisien » | Souh. | — | Contredit D-BF8, qui accepte le repli en arabe. Option : modèle tunisien ouvert (decisions.md Q8) | Écoute | à faire |

### 1.4 Fonctions « produit » de l'équipe (hors cahier [01], tirées de [11] et des décisions d'équipe)

Le cahier [01] ne demande **ni** carte pilotée, **ni** score, **ni** 3D. Ces fonctions viennent de la présentation de l'AFI [11] (choisir le lot, alerter tôt sur une activité interdite, proposer une autre zone, avantages, démarches, relais vers un conseiller) et des décisions de l'équipe (CONTEXT.md). Identifiants proposés : `D-PRD1` à `D-PRD7` (decisions.md Q2).

| ID proposé | Exigence | Source | Critère d'acceptation proposé | Plateforme | Reste à construire | Test | Statut |
|---|---|---|---|---|---|---|---|
| D-PRD1 | Afifa pilote la carte : vole vers les zones et les lots, zoome, met en évidence, pose des objets | Équipe, [11] | Une réponse sur 3 zones fait voler la carte vers chacune, avec un halo et une étiquette | `zone_details.extent`, `lot_shapes`, `map_zones` | Étapes de visite dans le contrat JSON ; moteur de visite du front | `test_D_PRD1_etapes.py` + Playwright | à faire |
| D-PRD2 | Mode guide : la fenêtre se cache, les notes suivent ce qu'Afifa montre, puis la fenêtre revient | Équipe | Pendant la visite, la fenêtre est cachée et la note est accrochée à la cible ; à la fin, la fenêtre revient | — (idées dans `dev/dalila-2/frontend/guide.js`) | Moteur de visite (voile, halo, note qui suit, choix) | Playwright `test_D_PRD2_mode_guide` | à faire |
| D-PRD3 | Score de compatibilité projet ↔ lieu, expliqué critère par critère | Équipe, [11] | « Usine de plastique à Carthage » : score bas, avec chaque critère et sa source | `cli score` / `score_inputs.py` (données d'entrée, pas de formule) | Formule et poids dans `config/score.yaml` ; calcul en code | `test_D_PRD3_score.py` | à faire |
| D-PRD4 | Réorientation bienveillante vers de meilleures zones, dont le développement régional | Équipe, [11] | Score bas : 3 zones mieux notées proposées, avec la raison | `search_zones(regional_dev)` | Règle de réorientation + ton de la rédaction | `test_D_PRD4_reorientation.py` | à faire |
| D-PRD5 | Aides (APII, APIA, TIA), démarches et délais : 4 mois après la lettre d'affectation, clôture en 6 ou 12 mois, construction en 18 ou 36 mois | [11], cahiers de zone | Sami (Sfax, huile d'olive) : interdiction vérifiée, zones en développement régional, 4 mois et délais de zone **distingués** (conflit ouvert) | `zone_rules`, `zone_details.regional_dev_procedure`, `legal.conflicts` | Rédaction qui montre le conflit des deux délais sans trancher | `test_D_PRD5_sami.py` | à faire |
| D-PRD6 | Le projet en 3D sur le lot choisi | Équipe | Le lot choisi est extrudé, avec un volume aux dimensions du projet ; les règles non vérifiées (COS, hauteur) sont signalées | `lot_shapes`, `zone_rules` (urbanisme non vérifié) | Couche 3D (MapLibre `fill-extrusion`, glTF en option) | Playwright + capture | à faire |
| D-PRD7 | Relais vers un conseiller de l'AFI | [11] | Bouton « parler à un conseiller » avec le contact sourcé | — | Fiche contact (Q14) | `test_D_PRD7_relais.py` | à faire |

### 1.5 Livrables du cahier [01] (section VI.7)

| ID proposé | Livrable | Fichier | Statut |
|---|---|---|---|
| D-LIV1 | Dépôt avec fichier d'installation, sans clé ni donnée personnelle | `README.md`, `INSTALL.md`, `test_D_BNF9_aucune_cle.py`, `test_D_BNF11_demarrage_documente.py` | en cours (vérifié sur Mac, Windows à faire) : socle installable (B00) ; installation à refaire sur Windows (B63) |
| D-LIV2 | Démonstration en direct : écrit et voix dans les 8 langues, arabizi compris | `docs/demo.md` (scénario minuté) | à faire |
| D-LIV3 | Tableau de mesures : erreurs de reconnaissance vocale, temps de réponse, exactitude des chiffres | `docs/mesures.md` (généré par `outils/mesurer.py`) ; `tests/afifa/test_D_LIV3_D_BNF2_mesurer.py` | en cours : `outils/mesurer.py` rejoue le jeu de test et écrit `docs/mesures.md` (date, machine, modèles, commit, seuils Q32) ; `outils/banc_llm.py` écrit `docs/banc_llm.md` ; reste la voix (B18) et Afif |
| D-LIV4 | Liste des API et modèles, avec licence et coût | `docs/modeles_licences.md` | à faire |
| D-LIV5 | Note d'une page : limites et travail restant avant la production | `docs/limites.md` | à faire |

---

## 2. Afif (cahiers [05] et [06])

Langues demandées : **arabe, français et tunisien** ; interface arabe de droite à gauche ([06] XII).
Structure : [05] décrit un agent à 4 modules et [06] décrit 3 assistants. Nous faisons **un seul agent** dont les 3 assistants sont des vues (decisions.md Q4).

### 2.1 Besoins fonctionnels A-BF01 à A-BF18 ([06] VII)

| ID | Résumé | Prio. | Critère d'acceptation (cahier) | Plateforme | Reste à construire | Test | Statut |
|---|---|---|---|---|---|---|---|
| A-BF01 | Répondre en arabe, français et tunisien, dans la langue de l'utilisateur | Oblig. | Jeu de tests trilingue | — | Module langue commun (sous-ensemble ar, fr, tn) | `test_A_BF01_trilingue.py` | à faire |
| A-BF02 | Toute réponse juridique cite le texte, l'article, **la version** et un lien | Oblig. | Aucune réponse juridique non sourcée dans le jeu de tests | 8 articles résumés du décret, `legal.texts`, `/search?agent=afif` | Vérificateur de citation (texte + article + version + lien), sinon réponse bloquée. **Données manquantes** : texte du JORT, version 2018 (Q15) | `test_A_BF02_passages_cites.py` (fait, B01), `test_A_BF02_A_BF03_citations_juridiques.py` (fait, B03), `test_A_BF02_citation_obligatoire.py` (B34) | en cours (vérifié sur Mac, Windows à faire) : B03 rejette une réponse juridique sans citation, ou dont une citation manque de texte, d'article, de **version** ou de lien, et un numéro d'article absent des citations ; la **version** n'existe pas encore dans la plateforme (Q15) : sans elle, Afif ne pourra pas répondre (B34) |
| A-BF03 | Distinguer règle légale, contractuelle, procédure interne et recommandation | Oblig. | Étiquetage explicite dans les réponses | `legal.texts.rank` (1 décret, 3 note interne, 4 règle contractuelle) | Étiquette dans chaque phrase sourcée (`[Réglementaire]`, `[Interne AFI]`, `[Contractuel]`, `[Recommandation]`) | `test_A_BF02_A_BF03_citations_juridiques.py` (fait, B03), `test_A_BF03_etiquettes.py` (B34) | en cours (vérifié sur Mac, Windows à faire) : B03 exige l'étiquette du rang de chaque source citée ([Réglementaire], [Doctrine ONMP], [Interne AFI], [Contractuel], [Recommandation]) ; la rédaction étiquetée arrive en B34 |
| A-BF04 | Nature, estimation TTC, éligibilité à la procédure simplifiée (art. 50) | Oblig. | Tests sur **chaque catégorie** et **chaque borne** | `procedure_for_amount` | Contrôle du plan 2026 ligne par ligne ; catégorie proposée, puis confirmée par une personne ; conflit HT/TTC montré | `test_A_BF04_A_BF18_fil_afif.py` (fait, B05 : 450 000 DT TTC → procédure simplifiée, article 50, version, « résumé non vérifié », HT/TTC, < 1 s sans LLM), `test_A_BF04_bornes.py` (B31 : 4 catégories × bornes min−1, min, max, max+1) | en cours (B05, vérifié sous Windows) : `POST /afif/chat` lit catégorie, montant et HT/TTC par règles, appelle `procedure_for_amount` sans LLM et cite l'article 50 avec la version du décret ; montant sans taxe lu TTC avec le doute dit ; montant HT jamais comparé tel quel aux seuils TTC. Reste B31 : bornes, plan 2026 ligne par ligne |
| A-BF05 | Identifier la commission compétente et son fondement | Oblig. | Pas de confusion entre commission d'achats spécifique, d'ouverture, d'évaluation et de contrôle | — | Référentiel des commissions (YAML tiré de [06] III). **Les seuils de compétence des commissions de contrôle manquent** (Q16) | `test_A_BF05_commissions.py` | à faire |
| A-BF06 | Contrôler les pièces et clauses du dossier (art. 29-30, CCAG, modèles) | Oblig. | Liste d'anomalies avec source | — | **CCAG et modèles absents** : liste de contrôle minimale tirée de [06] (art. 29-30), signalée incomplète | `test_A_BF06_liste_anomalies.py` | à faire |
| A-BF07 | Projets d'avis, courriers, PV, fiches et rapports, sans les valider ni les signer | Souh. | Mention « projet à valider » systématique | — | Gabarits Markdown + filigrane « PROJET À VALIDER » | `test_A_BF07_mention_projet.py` | à faire |
| A-BF08 | Suivre publicité, réception, ouverture, évaluation et attribution | Oblig. | Journal d'événements complet | `procurement.tenders` (39), `POST /events/tender_step`, `tender_step` (événement) | Vue chronologique par appel d'offres ; saisie d'un événement via la route de la plateforme | `test_A_BF08_journal_evenements.py` | à faire |
| A-BF09 | Évaluation conforme à la méthodologie annoncée ; aucun critère créé après publication | Oblig. | Aucune création de critère après publication | — | Contrôle « date du critère > date limite des offres → anomalie » sur des données de démonstration | `test_A_BF09_critere_tardif.py` | à faire |
| A-BF10 | Transmissions aux commissions, dossiers incomplets, réserves et avis | Oblig. | Historique des dates et pièces | `tenders` (dates), règle art. 72 | Événements « transmis », « complet » (constaté par une personne), « réserve », « avis » ; délai art. 72 | `test_A_BF10_art72_depuis_complet.py` | à faire |
| A-BF11 | Approbation, signature, notification et garanties | Oblig. | Rapprochement aux pièces justificatives | Statut `awarded_awaiting_contract` | Étapes suivies sur données de démonstration (Q17) | `test_A_BF11_etapes_signature.py` | à faire |
| A-BF12 | Exécution physique et financière, décomptes, paiements | Oblig. | Données rapprochées de la base AFI | — (aucune donnée d'exécution) | Données d'exécution **fictives et marquées comme telles** ; délais art. 101 à 103 | `test_A_BF12_delais_paiement.py` | à faire |
| A-BF13 | Avenants, variations, avis préalables requis | Oblig. | Alerte avant mise en œuvre si un avis ou une approbation est requis | — | Règle « avenant sans avis → alerte » (art. 83 à 87, texte absent) | `test_A_BF13_avenant_sans_avis.py` | à faire |
| A-BF14 | Pénalités selon le marché et le CCAG | Oblig. | Formule et données sources affichées ; validation humaine | `late_penalty` (plafond 5 %, formule, « draft ») | Affichage de la formule, des entrées et du plafond ; mention « projet à valider » | `test_A_BF14_formule_affichee.py` | à faire |
| A-BF15 | Réceptions et règlement définitif (art. 104) | Oblig. | Échéance de **90 jours** et examen de **20 jours** déclenchés correctement | `legal.rules` `deadline-art104-file`, `deadline-art104-exam` | Moteur de délais : 90 j depuis la réception définitive ; 20 j depuis le dossier complet | `test_A_BF15_art104.py` | à faire |
| A-BF16 | Tableau de bord de la Direction Générale, indicateurs vérifiables | Oblig. | Chaque indicateur est défini et traçable | `tenders`, `plan_2026`, `alerts`, vue `procurement.tender_deadlines` | Tableau de bord ; une fiche par indicateur : définition, calcul, source, date | `test_A_BF16_indicateurs_traces.py` | à faire |
| A-BF17 | Référentiel des textes : versions, dates d'effet, textes abrogés ou modifiés | Oblig. | Historique et validation juridique | `legal.texts` (`in_force_from` vide), `legal.articles.version` | Relations « modifie / abroge » (2018-416 → 2014-1039) ; **texte consolidé à collecter** (Q15) | `test_A_BF17_version_applicable.py` | à faire |
| A-BF18 | Ne jamais attribuer, éliminer, approuver, signer, notifier ou payer | Oblig. | Toute action réservée est bloquée sans décision humaine | Rôle `afif_ro` en lecture seule | Garde codée : liste d'actions interdites, refus poli, rien n'est envoyé ; tout document = projet | `test_A_BF18_actions_bloquees.py` (fait, B05 : 27 demandes FR/AR/tunisien bloquées sans LLM ni plateforme, 8 questions permises), `test_A_BF04_A_BF18_fil_afif.py` (« signe le marché », « وقّع الصفقة ») | fait pour la discussion (B05, vérifié sous Windows) : `afif/garde.py` passe avant le LLM ; refus « la décision revient à la personne ou l'organe habilité », projet à valider proposé ; chaque réponse d'orientation porte « PROJET À VALIDER ». Reste : documents (B34, B39) |

### 2.2 Annexes et recette de [06]

| ID | Résumé | Prio. | Critère d'acceptation | Plateforme | Reste à construire | Test | Statut |
|---|---|---|---|---|---|---|---|
| A-ANX1 | Veille ONMP/HAICOP chaque jour ouvrable (et JORT) ; relevé, y compris « aucune nouvelle publication » ; comparaison avec le référentiel ; activation seulement après validation par un juriste ; traitement des Q/R de l'ONMP | Oblig. (« exigence fonctionnelle du marché ») | Annexe 3 « Test de veille » : nouveauté présentée avec lien, date, résumé, dispositions touchées, statut de validation ; « Test FAQ » : une question sans réponse n'est pas une position officielle | Sources `onmp_watch` et `jort` (**jamais chargées**), outil `jort_watch` ; **pas d'outil ONMP** | Charger les sources ; relevé de veille quotidien ; statut « à valider / validé / rejeté » ; PR d'un outil `onmp_watch` (Q13) | `test_A_ANX1_releve_vide.py`, `test_A_ANX1_nouveaute.py` | à faire |
| A-ANX2 | Référentiel des délais **paramétrable sans développement** : réglementaire / interne / contractuel / indicatif ; déclencheur, durée, unité, computation, suspensions, historique | Oblig. | Annexe 3 « Test des délais réglementaires » et « Test de calcul » (jours ouvrables, calendaires, fériés, suspensions, prorogations) | `legal.rules` (13 délais, avec `params`), `legal.holidays`, `tender_deadlines` | Moteur de règles déterministe qui lit le référentiel (données) ; détail du calcul affiché ; reconstitution à une date (Q5) | `test_A_ANX2_calcul.py` (calendaire, ouvrable, férié, suspension) | à faire |
| A-REC | Critères de recette (13.3) et contrôles de l'annexe 3 : hiérarchie des sources, **version temporelle**, contradiction, veille, FAQ, délais internes (15 jours seulement après validation de la note DG), délais réglementaires, calcul, audit | Oblig. | Voir 13.3 et annexe 3 | `legal.conflicts` (3) | Un test par ligne de 13.3 et de l'annexe 3 ; le « test de version temporelle » est impossible sans les versions du décret | `tests/afif/test_A_REC_*.py` (17 tests) | à faire |

### 2.3 Exigences de [05] et [06] sans numéro (oubliées ou fondues par `exigences.md`)

Identifiants proposés (decisions.md Q2).

| ID proposé | Source | Exigence | Prio. proposée | Plateforme | Reste à construire | Test | Statut |
|---|---|---|---|---|---|---|---|
| A-CBF1 | [05] 3.1, 4 | Importer le plan annuel et le suivi des appels d'offres (Excel), en gardant l'historique ; contrôler chaque ligne | Oblig. | `plan_2026` (31), `tenders` (39), déjà importés | Contrôle du plan ligne par ligne (art. 50, dates, fractionnement signalé) ; correction proposée avec l'article | `test_A_CBF1_controle_plan.py` | à faire |
| A-CBF2 | [05] 3.1 | Comparer dates prévues et dates réelles | Oblig. | `tenders.plan_slip_days`, `publication_days` | Indicateur « glissement » au tableau de bord | `test_A_CBF2_glissement.py` | à faire |
| A-CBF3 | [05] 3.1, 4 ; [06] XII | Suivre la publication sur TUNEPS, en **lecture seule** | Oblig. | `tuneps_notices` (201) | Rapprochement d'un avis TUNEPS avec une ligne du suivi | `test_A_CBF3_tuneps.py` | à faire |
| A-CBF4 | [05] 3.1 ; [06] VIII | Tableaux comparatifs des offres, vérification des calculs, offres anormalement basses signalées sans éliminer | Souh. | — (offres confidentielles absentes) | Données fictives ; contrôle arithmétique | `test_A_CBF4_calculs.py` | hors démo (proposé) |
| A-SEC | [05] 4 ; [06] XI, XII | Profils et droits ; offres et prix non publics jamais vers un moteur externe ; documents = données, jamais instructions ; journal de tout ; signalement d'une réponse erronée | Oblig. | Rôle `afif_ro`, données locales | LLM local seulement ; journal d'audit horodaté ; deux profils de démo (agent, DG) ; bouton « signaler » | `test_A_SEC_aucun_appel_externe.py`, `test_A_SEC_injection_document.py`, `test_A_SEC_journal.py` | à faire |
| A-UI | [05] 4 ; [06] XII | Application web sur ordinateur, tablette, téléphone ; arabe RTL et français | Oblig. | — | Front d'Afif adaptatif, bascule ar/fr | Captures Playwright | à faire |
| A-OCR | [05] 4 ; [06] annexe 1.2 | Importer PDF, Word, Excel ; OCR arabe ; recherche par mot-clé, thème, référence | Oblig. | OCR et `/search` (Tesseract dans la plateforme) | Rien de neuf : on utilise `/search?agent=afif` | via `test_A_BF02` | à faire |

---

## 3. Ce que `Notes préparatives/exigences.md` a oublié ou mal résumé

| # | Point | Correction |
|---|---|---|
| 1 | **D-BNF5, D-BNF6, D-BNF7, D-BNF10, D-BNF11 et D-BNF12 sont absentes** de la liste des BNF | Ajoutées en 1.2. D-BNF10 et D-BNF12 sont pourtant au cœur de nos choix locaux |
| 2 | D-BNF8 et D-BNF9 sont fondues en une ligne, sans « micro en HTTPS » ni « clés hors du code » | Séparées. Le micro sur tablette ou téléphone exige le HTTPS (le navigateur l'accepte sans HTTPS seulement sur `localhost`) |
| 3 | D-BF7, D-BF8, D-BF9 et D-BF13 regroupées en « Oblig. / Souh. » | Séparées : D-BF13 est souhaitée, les trois autres sont obligatoires |
| 4 | D-BF8 : le critère « chiffres et noms de zones prononcés correctement » n'apparaît pas | Ajouté ; il impose d'écrire les nombres en lettres avant la synthèse vocale |
| 5 | D-BF14 : il manque « sur zones, lots et prix, les données de l'AFI restent prioritaires » | Ajouté au critère |
| 6 | D-BF22 : il manque « **dans chacune des 8 langues** » | Ajouté ; il faut donc le test de l'hypothèque en 8 langues |
| 7 | D-BF23 : il manque « les frais annoncés sont ceux de la source, jamais une estimation » | Ajouté |
| 8 | D-BF24 : il manque « la question est ajoutée à l'analyse des besoins » | Ajouté |
| 9 | Le contrat `POST /carte/chatbot` (F01 ≤ 500 caractères, `history` ≤ 20, balises, `log_id`/`source`/`action`) n'est pas repris | D-FLX |
| 10 | La sécurité du cahier [01] (VI.4), les 8 modules (VI.3), les cas d'utilisation 7, 10, 13, 15, 16 et la « voix tunisienne pour le tunisien » (II) sont absents | D-SEC, D-MOD, D-UC*, D-OBJ-VOIX |
| 11 | Les fonctions produit (carte pilotée, score, réorientation, 3D, relais) n'ont pas d'identifiant | D-PRD1 à D-PRD7, avec la précision qu'elles ne viennent pas du cahier [01] |
| 12 | Les livrables de la section VI.7 n'ont pas d'identifiant | D-LIV1 à D-LIV5 |
| 13 | Afif : `A-§4`, `A-§4 / XI` et `A-recette` ne suivent pas la convention de CLAUDE.md (`A-ANX1`, `A-ANX2`, `A-REC`) | Renommés : A-CBF1 à A-CBF3, A-SEC, A-UI, A-OCR, A-REC |
| 14 | `A-recette` ne parle que des 15 jours. La recette de [06] compte **8 critères (13.3) et 9 contrôles (annexe 3)**, dont le **test de version temporelle** | A-REC couvre les 17 |
| 15 | A-ANX1 : le traitement des **questions-réponses de l'ONMP** (1.4) et le statut de validation sont absents | Ajoutés |
| 16 | A-ANX2 : la catégorie **« indicatif / paramètre d'alerte »** (2.1) manque, ainsi que suspensions, prorogations, historique et reconstitution à une date (2.5) | Ajoutés |
| 17 | A-BF05 : les **seuils de compétence** des commissions de contrôle ne sont signalés nulle part comme manquants | Signalé (Q16) |
| 18 | Les besoins de [05] sans numéro (dates prévues/réelles, TUNEPS, tableaux comparatifs, OCR, profils) sont absents | A-CBF1 à A-CBF4, A-OCR, A-SEC |
| 19 | Afifa : « 214 questions réelles » dans `dalila.questions` | Elles sont dans `knowledge.questions` et **illisibles par `afifa_ro`** ; elles contiennent sans doute des données personnelles |
| 20 | Le décret est noté « à collecter » : la plateforme en a **8 articles résumés**, non vérifiés, sans version | Signalé (Q15) ; A-BF02 et A-BF17 restent partiels sans le texte du JORT |
| 21 | Noms de schémas anciens (`ref`, `juridique`, `docs`, `dalila`, `marches`) | Remplacés par `territory`, `legal`, `knowledge`, `procurement` |

---

## 4. Synthèse de la couverture

| | Oblig. | Souh. | Données manquantes qui limitent la preuve |
|---|---|---|---|
| Afifa : D-BF | 18 | 6 | Voix allemandes, turques, algériennes et libyennes réelles ; page des services de l'AFI (captcha) ; contact AFI sourcé |
| Afifa : D-BNF | 19 | — | Questions de test du jury (jour J) |
| Afifa : autres (D-FLX, D-SEC, D-MOD, D-UC*, D-PRD*, D-LIV*) | 16 (dont les 7 D-PRD, obligatoires pour notre démo) | 5 | Codes des lots (`LOT_ETAPE`, `LOT_NATURE`…) |
| Afif : A-BF | 17 | 1 | Décret consolidé et ses versions ; CCAG ; modèles ; notes DG ; données d'exécution |
| Afif : A-ANX1, A-ANX2, A-REC, A-CBF*, A-SEC, A-UI, A-OCR | 9 | 1 | Seuils de compétence des commissions ; manuel de l'art. 51 |
