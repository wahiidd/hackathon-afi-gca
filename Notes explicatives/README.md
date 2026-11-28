# Notes explicatives

Un petit rapport par branche (quelques pages, avec des schémas) pour expliquer ce qui a été fait, pourquoi, et ce
que les mesures en disent. Les fichiers sont en HTML autonome : ouvrir dans un navigateur, puis Imprimer →
Enregistrer en PDF (les PDF restent hors de Git).

| Fichier | Branche | Sujet |
|---|---|---|
| `B08_etapes_carte.html` | B08 | Étapes de visite sourcées, coordonnées fiables, mémoire et secours ; démonstration réelle à Sousse |
| `B09_secours_reessai_garde.html` | B09, PR #15 | Secours, second essai, élargissement par le code, noms de zone, contrôle des unités ; données de chaque agent |
| `Etude_comportement_afifa.html` | étude, 27/11 | 90 messages variés : ce qu'Afifa fait bien, les 8 cas graves et leurs corrections |
| `B09b_cas_graves_etude.html` | B09b | Les 8 cas graves corrigés : lieux, interdictions, change, garanties ; mesures avant et après |

Le rapport général sur Afifa est `gca-agents/docs/rapport_afifa.html`.
| `B11a_memoire_conversation.html` | B11a | La mémoire entre les tours d'une conversation : relances, critères nouveaux, politesse ; 46 tours avant et après |
| `B10_tunisien.html` | B10-tn | Afifa parle tunisien : détection, lexique vérifié sur corpus, réponses écrites par le code ; **lexique à relire** |
| `B14_services_afi.html` | B14 | Les 8 services de l'AFI : guide par une question, fiches relues aux frais de la source, hors liste vers le contact et le journal des besoins ; exemples réels |
| `B61_modeles_licences.html` | B61 | Licences et coûts : 54 éléments, 0 € de licence, 4 points à régler avant la production ; liste tenue à jour par un test |
| `B16_ontologie.html` | B16 | Ontologie OWL/RDF : 9 familles reliées aux données, 8 langues, Turtle, owlrl et HermiT ; un mot → un concept |
| `B13_score_reorientation.html` | B13 | Score de compatibilité expliqué critère par critère et réorientation vers 3 zones mieux notées ; Carthage en réel ; reprise du travail de Codex |
| `Point_avancement_28-11.html` | campagne, 28/11 | Où en est le cerveau d'Afifa : 59 tours dans les 8 langues (vitesse, langue, qualité), score, services, ontologie et apprentissage ; avancement et plan |
| `B17_sens_ontologie.html` | B17 | L'ontologie branchée sur la compréhension : Ölmühle → huilerie, Karthago → Carthage, terrain/plot/أرض/9at3a → Lot ; avant / après sur la campagne |
| `B11_langues_campagne.html` | B11 (langues) | Turc, algérien, libyen : détection, contrôle de la langue de la réponse, repli sans IA en de et tr ; turc 1/6 → 6/6 |
| `B15_aides_delais_conseiller.html` | B15 | Aides (APII, APIA, TIA), verdict du cahier zone par zone, 4 mois et délais de la zone côte à côte sans trancher, bouton « parler à un conseiller » ; scénario de Sami en réel |
| `B19_apprentissage.html` | B19 | L'apprentissage contrôlé : questions mal comprises, 6 contrôles, publication, journal, annulation, versions ; « jkendouba » appris puis annulé en réel |
| `B53_back_office.html` | B53a, B53b | Back-office de l'agent de l'AFI : état des sources et relance, questions mal comprises (CSV), ce qui est appris et annulation ; architecture en couches |
| `B20_raisonnement_graphe.html` | B20 | Raisonner sur le graphe : projet de pêche → APIA, port, zones proches avec lots libres, chemin expliqué ; champ `raisonnement` et routes `/afifa/graphe/*` pour le front |
| `Etat_backend_28-11.html` | état, 28/11 | Ce qui marche côté back (routes vérifiées en réel), état du dépôt, grille du jury : tests par critère, exemples rejoués en réel, ce qui manque |
| `Guide_Walid_backend.html` | guide front | Brancher le front sur Afifa : lancement, 13 routes, JSON réels, dessin du raisonnement, back-office, exemple de code, schémas |
| `Afifa_configuration.html` | récapitulatif | Toute la configuration d'Afifa : parcours d'une question, fichiers, modèle et hyperparamètres, langues, score, apprentissage, ontologie, sources de données, seuils du code ; avec la justification de chaque choix |
| `Guide_lancer_Afifa.html` | guide | Lancer Afifa (plateforme, Ollama, ontologie, API), la page de test `/afifa/demo`, brancher le front, dépannage (dont « exit code 143 ») |
| `Recap_reponses_Afifa.html` | campagne, 28/11 | Réponses d'Afifa en chiffres : 9 variantes de langue × 2 essais, grille du jury, corrections, limites, exemples réels |
