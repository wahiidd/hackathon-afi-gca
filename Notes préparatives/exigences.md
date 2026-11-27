# Exigences des deux projets et leur besoin en données

Ce fichier dit, pour chaque exigence, **quelle donnée elle demande** et **où cette donnée vit dans l'architecture**. On le tient à jour : quand une exigence est couverte, on note le test qui le prouve dans la colonne Statut.

Les deux cahiers des charges numérotent leurs besoins de la même façon (BF1, BF01…). Pour éviter les confusions, on préfixe :
- **D-** pour Dalila (cahier « Agent IA AFI (Dalila) ») ;
- **A-** pour AFIf (« CC_AFI_assistant AI vérifiée.doc » et « Cahier des besoins fonctionnels »).

Les noms de schémas et de tables renvoient à `CLAUDE.md`.

## Projet 1 · Dalila 2.0 (investisseurs)

| ID | Exigence (résumé) | Priorité | Données nécessaires | Où | Statut |
|---|---|---|---|---|---|
| D-BF1 | Détecter les 8 langues et distinguer tunisien, algérien, libyen et arabe standard | Oblig. | Exemples réels par langue | `dalila.questions` (214 questions réelles), `commun/texte/` | |
| D-BF2 | Comprendre le tunisien mêlé de français, sans orthographe fixe | Oblig. | Lexique derja, table arabizi, synonymes | `donnees/ontologie/synonymes/*.yaml`, `commun/texte/arabizi.py` | |
| D-BF3 | Répondre dans la langue et l'écriture du visiteur | Oblig. | Rien de stocké (rédaction) | Agent | |
| D-BF4 | Toutes les fonctions accessibles dans les 8 langues | Oblig. | Jeu de test dans les 8 langues | `tests/jeu_test/` | |
| D-BF5 | Zones cliquables et boutons de choix dans toutes les langues | Oblig. | Noms de zones dans chaque langue | `ref.libelles` | |
| D-BF6 | Dire quand l'information manque et orienter vers l'AFI | Oblig. | Contacts de l'AFI | `docs.passages` (page contact) | |
| D-BF7–9, 13 | Voix : dictée, lecture, interrupteur, conversation continue | Oblig. / Souh. | Langue → moteur de reconnaissance et voix | `config/langues.yaml` | |
| D-BF10 | Enchaîner plusieurs outils pour une même demande | Souh. | Vues de recherche | `public.*` | |
| D-BF11 | Demande d'acquisition préremplie, jamais envoyée sans confirmation | Souh. | Modèle de demande, pièces | `docs.passages` (fiches 12–17) | |
| D-BF12 | Lister les questions en dialecte mal comprises | Souh. | Questions et résultat de compréhension | `dalila.questions`, `dalila.avis` | |
| **D-BF14** | Lire les URL **données dans la configuration**, sans modifier le code | Oblig. | Registre des URL, contenu lu, date de lecture | `docs.sources` (rempli depuis `donnees/sources.yaml`), `docs.documents` | |
| D-BF15 | État de chaque URL (dernière lecture, échec, relance) ; lire aussi les PDF | Souh. | Statut de collecte | `docs.sources`, `meta.chargements` | |
| **D-BF16** | Ontologie OWL/RDF : **9 familles**, synonymes dans les 8 langues, reliée aux données | **Oblig.** | Concepts et synonymes, individus tirés de la base | `donnees/ontologie/` (Turtle), généré depuis `ref` + YAML | |
| **D-BF17** | Comprendre par le sens : « terrain », « plot », « أرض » et « 9at3a » mènent au même concept | **Oblig.** | Synonymes + vecteurs | Ontologie + `docs.passages.embedding` | |
| **D-BF18** | Apprendre des questions (synonymes, concepts, connaissances) | **Oblig.** | Questions, avis, candidats à l'apprentissage | `dalila.apprentissage_*` | |
| **D-BF19** | Contrôler automatiquement puis publier, sans agent de l'AFI | **Oblig.** | Résultat des contrôles, jeu de test | `dalila.apprentissage_journal` | |
| D-BF20 | Raisonner sur le graphe (ex. pêche → APIA + port) | Souh. | Relations secteur → organisme → commodité | Ontologie | |
| **D-BF21** | Journal de ce qui est appris, annulation a posteriori | **Oblig.** | Versions | `dalila.apprentissage_journal`, versions de l'ontologie | |
| **D-BF22–24** | Guider vers les **8 services** : conditions, pièces, frais, lieu, lien ; contact AFI si service hors liste | **Oblig.** | Fiches 12 à 25 de la FAQ, page des services de l'AFI | `docs.passages` (type `faq_afi`), `dalila.besoins` | |
| D-BNF1, 13 | Exactitude 100 % ; mêmes zones et mêmes chiffres dans les 8 langues | Oblig. | Chiffres uniquement depuis SQL | `public.*` + vérificateur | |
| D-BNF2–3 | Réponse écrite ≤ 35 s ; reconnaissance vocale ≤ 4 s | Oblig. | — | Mesures | |
| D-BNF4 | Panne d'un moteur : réponse en texte quand même | Oblig. | FAQ pour le mode dégradé | `docs.passages` | |
| D-BNF8–9 | Consentement micro, audio non conservé ; aucune donnée personnelle vers l'extérieur | Oblig. | — | `commun/anonymiser.py` | |
| D-BNF14 | Seules les URL configurées sont lues ; une page est une donnée, jamais une instruction ; dernière version gardée si échec ; lecture au moins hebdomadaire | Oblig. | Versions des pages | `docs.documents` (versions) | |
| D-BNF15 | Chaque ajout appris garde origine, date, contrôle ; tout est versionné | Oblig. | — | `dalila.apprentissage_journal` | |
| D-BNF16 | Questions anonymisées avant apprentissage | Oblig. | — | `commun/anonymiser.py` | |
| D-BNF17 | Gain mesuré avant et après, par langue | Oblig. | Jeu de test figé | `tests/evaluer.py` | |
| D-BNF18 | N'apprend jamais un prix, un statut ou une disponibilité ; ignore la tentative d'un seul visiteur | Oblig. | — | Contrôles de l'apprentissage | |
| **D-BNF19** | OWL 2, RDF, **SPARQL 1.1**, synonymes avec balise de langue, export Turtle, **raisonneur sans incohérence** | **Oblig.** | — | rdflib + owlrl (voir décisions) | |

## Projet 2 · AFIf (marchés publics, interne)

Langues demandées : **arabe, français et tunisien** (pas 8), interface de droite à gauche.

| ID | Exigence (résumé) | Priorité | Données nécessaires | Où | Statut |
|---|---|---|---|---|---|
| A-BF01 | Répondre en arabe, français et tunisien | Oblig. | Jeu de test trilingue | `tests/jeu_test/afif/` | |
| **A-BF02** | Toute réponse juridique cite le texte, l'article, **la version** et un lien | **Oblig.** | **Décret 2014-1039 consolidé (FR + AR)**, découpé par article, avec ses versions | `juridique.textes`, `juridique.articles`, `docs.passages` | |
| **A-BF03** | Distinguer règle légale, contractuelle, procédure interne et recommandation | **Oblig.** | **Rang** de chaque source | `juridique.textes.rang` | |
| **A-BF04** | Éligibilité à la procédure simplifiée (art. 50), testée **aux bornes** | **Oblig.** | Seuils TTC par catégorie, avec leur source | `marches.regles_seuils` (donnée paramétrable) | |
| A-BF05 | Identifier la **commission compétente**, avec son fondement | Oblig. | Liste exacte des commissions et de leurs compétences | `marches.commissions` | |
| A-BF06 | Contrôler les pièces du dossier (art. 29–30, CCAG) | Oblig. | Listes de pièces obligatoires, **CCAG** | `juridique.*` (**CCAG absent du Drive**) | |
| A-BF07 | Projets d'avis, de PV et de rapports, marqués « projet à valider » | Souh. | Modèles de documents AFI | **Absents du Drive** | |
| **A-BF08** | Suivre publicité, réception, ouverture, évaluation, attribution | **Oblig.** | **Journal d'événements daté** | `marches.evenements` | |
| A-BF09 | Évaluation conforme à la méthodologie annoncée ; aucun critère créé après publication | Oblig. | Critères publiés, horodatés | `marches.criteres` | |
| A-BF10 | Suivre les transmissions aux commissions, dossiers incomplets, réserves et avis | Oblig. | Événements + pièces | `marches.evenements` | |
| A-BF11 | Suivre approbation, signature, notification, garanties | Oblig. | — | `marches.evenements`, `marches.garanties` | |
| A-BF12 | Suivi physique et financier, décomptes, paiements | Oblig. | Décomptes | `marches.decomptes` (**aucune donnée dans le Drive**) | |
| A-BF13 | Avenants et avis préalables requis | Oblig. | — | `marches.avenants` | |
| **A-BF14** | Pénalités selon le marché et le CCAG, **formule affichée** | **Oblig.** | Taux du marché (1/400, 1/600, 1/1000…), plafond 5 % HT | `marches.regles_delais` + `marches.contrats` | |
| A-BF15 | Règlement définitif, art. 104 : 90 jours puis 20 jours | Oblig. | Événements déclencheurs | `marches.regles_delais` | |
| **A-BF16** | Tableau de bord de la Direction Générale, avec des **indicateurs définis et traçables** | **Oblig.** | Définition de chaque indicateur | `marches.indicateurs` (vues SQL) | |
| **A-BF17** | **Référentiel des textes** : versions, dates d'effet, textes abrogés ou modifiés | **Oblig.** | Textes + relations modifie / abroge / complète | `juridique.*` | |
| **A-BF18** | Ne jamais attribuer, éliminer, approuver, signer, notifier ou payer | **Oblig.** | — | Pas d'outil d'écriture externe ; validation humaine | |
| A-Annexe 1 | **Veille quotidienne** de marchespublics.gov.tn (jours ouvrables) ; questions-réponses de l'ONMP ; collecte ≠ validation juridique | Oblig. | Registre des sources, versions, rapport de veille | `docs.sources`, `juridique.veille` | |
| **A-Annexe 2** | **Référentiel des délais paramétrable sans développement** : légal / contractuel / interne, déclencheur, jours calendaires ou ouvrables, source | **Oblig.** | Règles de délai en **données**, pas en code | `marches.regles_delais`, `ref.calendrier` (jours fériés) | |
| A-§4 | Importer les fichiers Excel actuels en gardant l'historique | Oblig. | Plan annuel 2026, suivi des appels d'offres | `marches.plan_annuel`, `marches.procedures` | |
| A-§4 / XI | Profils et droits ; offres et prix non publics jamais envoyés à un moteur externe non autorisé ; **journal de tout** | Oblig. | Utilisateurs, niveau de confidentialité | `meta.audit`, `meta.utilisateurs`, colonne `confidentialite` | |
| A-recette | 15 jours d'évaluation = **délai interne**, pas légal ; calendaire ou ouvrable à confirmer | Oblig. | Source de la note de la Direction Générale | `marches.regles_delais` (statut `a_confirmer`) | |

## Ce que le Drive contient vraiment pour AFIf

| Fichier | Contenu réel | Remarque |
|---|---|---|
| `المخطط التقديري … 2026.xlsx` | Onglets « طلبات العروض » (appels d'offres) et « الإستشارات » (consultations) ; dates prévues par étape, mois par mois | Les dates sont en texte arabe (« فيفري 2026 ») : il faut un convertisseur |
| `use case 2/- version 1.1.xlsx` | Suivi des appels d'offres : 76 colonnes, 39 appels d'offres suivis (le titre du tableau l'indique ; et non 1 372 lignes), plus un onglet tableau de bord | Contient les **titulaires et les montants** : donnée **confidentielle interne**, modèle local uniquement |
| `use case 2/as .xlsx` | **Identique octet pour octet** à `- version 1.1.xlsx` | À dédoublonner par sha256 |
| `غرامات التأخير.docx` | La règle des pénalités (taux journalier fixé par le marché, plafond 5 % HT, sans mise en demeure) | Devient une règle de `marches.regles_delais` et un passage cité |
| Les 2 cahiers des charges d'AFIf | Les exigences ci-dessus, plus les URL du décret | Ce sont des **exigences**, pas des sources juridiques à citer |

**Ce qui manque pour AFIf, et qu'il faut collecter nous-mêmes avant le hackathon :**
1. **Le décret 2014-1039 consolidé**, en français et en arabe. Les URL données par le cahier des charges :
   - `lois.tn/doc/16035` ;
   - `legislation-securite.tn` ;
   - `cgdp.pm.gov.tn/fr/articles-references-legales/49`.
   C'est la source n° 1 d'AFIf : sans elle, A-BF02, A-BF03 et A-BF17 sont impossibles.
2. **Le décret 2018-416** modificatif.
3. **Le CCAG travaux et le CCAG études**.
4. **Le portail ONMP** (marchespublics.gov.tn) : guides et FAQ.
5. **Les notes internes de l'AFI** (dont la note des 15 jours) et le manuel de la procédure simplifiée. On ne les a pas : on les marque `manquant`, et l'agent doit le dire.

## Ce qui est commun aux deux projets

Les deux agents partagent :
- PostgreSQL et le journal d'audit ;
- la chaîne documents → passages → vecteurs ;
- la normalisation arabe et arabizi ;
- le moteur de collecte et de veille ;
- la passerelle LLM, avec un **routage selon la confidentialité** ;
- l'anonymisation.

Ce qui est propre à chacun :
- **Dalila :** référentiel foncier, ontologie, apprentissage, carte.
- **AFIf :** référentiel juridique versionné, référentiel des délais, journal d'événements des marchés, alertes.
