# Plan de travail : branches, ordre et répartition

> Proposé le 26/11/2026, validé le 27/11/2026 (voir decisions.md §5). Conventions de CLAUDE.md : branches `<type>/<ID>[-<ID>…]-<description>`, commits `[ID] …`, une PR par branche avec les exigences couvertes, le test qui prouve chacune et une capture. Les identifiants ajoutés (D-PRD, D-FLX, A-CBF…) sont adoptés (Q2). Les numéros gardent la forme des cahiers : sans zéro devant pour Afifa (`D-BNF3`), avec zéro pour Afif (`A-BF04`).

## 0. Ordre de travail en solo (décision Q28, 27/11/2026)

Pour l'instant, une seule personne. **Priorité : le cerveau d'Afifa**, au niveau N1 et aux exigences obligatoires du cahier [01] qui concernent l'agent. Le front, la voix, la 3D et Afif viennent après. Les sections 2 à 4 ci-dessous restent la référence pour le contenu des branches ; la répartition du §4 est suspendue.

| Étape | Branches | Contenu | Point d'arrêt |
|---|---|---|---|
| 1 | B04 | Fil complet d'Afifa, avec le nouvel essai après rejet et l'échéance unique (Q29), les faits automatiques (Q30) et les activités traduites dans la garde (Q31) | — |
| 2 | B07 | Jeu de test et banc d'essai ; trancher Q20 (8B ou 14B) ; seuils Q32 | **Récapitulatif et validation** |
| 2 bis | B09, puis B08 | Secours 4B Instruct, second essai « autrement », garde gouvernorat → `near`, élargissement par le code (Q41) ; `etapes[]` pour la carte (Q40) | — |
| 3 | B13 + B15 | Score, réorientation, aides et démarches (scénarios Carthage et Sami) | — |
| 4 | B14 | Les 8 services (D-BF22 à D-BF24) | **Récapitulatif et validation** |
| 5 | B10 + B11 | Langues, arabizi, cohérence entre les 8 langues | — |
| 6 | B16 + B17 | Ontologie et recherche par le sens | — |
| 7 | B19 | Apprentissage contrôlé | **Récapitulatif et validation** |
| ensuite | B05, B30+ (Afif, après validation d'Afifa, Q43) ; B06, B12, B18, B21, B22 par l'équipe du front | Afif ; front, mode guide, voix, 3D, adaptatif | — |

Règles (Q34) : une branche et une PR par étape, tests d'abord ; fusion dès que les tests et la CI (Windows) sont verts et que le « fini quand » est rempli. Arrêt aussi avant toute décision absente de decisions.md, ou si un test vert devient rouge sans explication.

## 1. Règles du plan

1. **`main` est toujours démontrable.** On n'y fusionne qu'une PR dont les tests passent. Si une branche glisse, la démo tourne sans elle.
2. **Ordre** : le socle, puis **un fil complet très simple par agent**, puis les exigences obligatoires, puis les souhaitées. Les fonctions « produit » (D-PRD) sont traitées comme obligatoires pour notre démo.
3. **Une branche = un petit groupe d'exigences**, une demi-journée au plus. Ce qu'on remarque à côté va dans `docs/a_faire.md`.
4. **Les tests d'abord**, écrits à partir du critère d'acceptation du cahier.
5. **Trois niveaux de priorité** pour savoir quoi couper :
   - **N1** : sans lui, pas de démo ;
   - **N2** : exigence obligatoire du cahier ;
   - **N3** : souhaité, seulement s'il reste du temps.

## 2. Calendrier (Q21 : on code dès vendredi ; fin supposée dimanche 29 à 14 h, à confirmer)

| Créneau | Objectif |
|---|---|
| **Vendredi 27**, journée | Les 6 postes installés (plateforme, tests verts). Modèles téléchargés et mesurés sur le Mac. Sources « live » de la plateforme chargées. Socle (B00 à B03) et **deux fils simples** (B04, B05) en PR. Jeu de test commencé |
| **Samedi 28**, 14 h → 20 h | Obligatoires, niveau N1 : langues, carte et mode guide, score, services, moteur de délais, art. 50, réponses citées |
| **Samedi 28**, 20 h → 2 h | Obligatoires, niveau N2 : ontologie, recherche par le sens, apprentissage, voix, suivi des appels d'offres, tableau de bord DG, veille |
| **Dimanche 29**, 8 h → 10 h | N3 choisis selon le temps, **mesures** (`mesures.md`), livrables (licences, limites, démo) |
| **Dimanche 29**, 10 h | **Gel du code** : plus de nouvelle fonction, seulement des corrections |
| **Dimanche 29**, 10 h → 12 h | **Deux répétitions complètes** de la démo minutée, avec un plan B enregistré en vidéo |

Si la fin du hackathon est le dimanche 14 h, ce calendrier tient. Si elle est plus tard, on décale le gel, pas les répétitions.

## 3. Les branches, dans l'ordre

Colonnes : **Qui** renvoie à la répartition du §4. **Dépend de** : branches à fusionner avant.

### Phase 0 : socle et fils complets (vendredi 27)

| # | Branche | Exigences | Livrable visible | Fini quand | Dépend de | Qui | N |
|---|---|---|---|---|---|---|---|
| B00 | `chore/D-BNF9-D-BNF10-D-BNF11-socle-depot` | D-BNF9, D-BNF10, D-BNF11, D-LIV1 (début) | `pyproject.toml`, `config/*.yaml` vides mais valides, `.gitignore`, `.env.example`, `INSTALL.md`, `outils/verifier_machine.py` | `pytest` tourne (0 test) sur Mac et Windows ; `verifier_machine.py` affiche l'état ; le test « aucune clé dans le dépôt » passe | — | P1 | N1 |
| B01 | `chore/D-BNF1-A-BF02-commun-plateforme-contrats` | D-BNF1, A-BF02 (bases) | `commun/plateforme.py`, `commun/contrats.py`, fixtures enregistrées | Les 10 outils sont appelés et validés par Pydantic ; tests verts sans plateforme (fixtures) et avec | B00 | P1 | N1 |
| B02 | `nfr/D-BNF4-D-BNF10-passerelle-llm-repli` | D-BNF4, D-BNF10, D-BNF9 | `commun/llm/` : Ollama, secours, sans IA ; garde réseau | Couper Ollama → réponse `sans_ia`, aucune erreur brute ; changer de modèle par `moteurs.yaml` sans code ; un appel externe est refusé | B00 | P1 | N1 |
| B03 | `nfr/D-BNF1-D-BNF13-A-BF02-verificateur` | D-BNF1, D-BNF13, A-BF02, A-BF03 | `commun/verificateur/` + rédaction à gabarits | Une réponse avec un chiffre inventé est rejetée (chiffres latins, arabes orientaux, en lettres) ; une citation sans version est rejetée | B01 | P1 | N1 |
| B04 | `feat/D-BF6-D-FLX-fil-afifa-simple` | D-BF6, D-FLX, D-BNF11 | `POST /afifa/chat` et `/carte/chatbot` : question en français → `search_zones` → réponse sourcée ; « je ne sais pas » + contact AFI | `curl` avec « terrain 3000 m² à Sfax » donne des zones réelles avec source et date ; une question hors données donne le contact AFI | B01, B02, B03 | P2 | N1 |
| B05 | `feat/A-BF04-A-BF18-fil-afif-simple` | A-BF04, A-BF18 | `POST /afif/chat` : « travaux de 450 000 DT TTC » → `procedure_for_amount` → réponse avec l'article 50, la version et « résumé non vérifié » ; « signe le marché » → refus | Les 2 cas passent en test | B01, B02, B03 | P5 | N1 |
| B06 | `feat/D-BF5-D-PRD1-front-carte-bulle` | D-BF5, D-PRD1 (base) | Carte MapLibre (zones et lots), bulle, fenêtre de discussion, balises cliquables | Une réponse de B04 s'affiche ; un clic sur `[[ZONE]]` centre la zone ; un clic sur `[[CHOIX]]` envoie le texte | B04 (contrat) | P3 | N1 |
| B07 | `chore/D-BNF17-jeu-test-mesure` | D-BNF17, D-BNF2, D-LIV3 (outil) | Format du jeu de test, 30 premières questions, `outils/mesurer.py`, `outils/banc_llm.py` | `mesurer.py` produit un premier `mesures.md` ; le banc mesure, réflexion coupée, la vitesse et le **choix des outils** du 8B (défaut) et du 14B, et compare le choix des outils avec et sans réflexion (Q20, R16) | B04 | P2 + P1 | N1 |
| B08 | `feat/D-PRD1-etapes-carte` | D-PRD1, D-BF5 | `etapes[]` construit par le code à partir des faits (voler vers une zone, mettre en évidence, poser une note) | Une réponse sur 3 zones donne 3 étapes avec code de zone, centre et note ; aucune géométrie venue du modèle | B04 | Wahid | N1 |
| B09 | `nfr/D-BNF4-D-BF10-secours-reessai-garde` | D-BNF4, D-BNF1, D-BF10 | Secours `qwen3:4b-instruct`, second essai « autrement », garde gouvernorat → `near`, élargissement par le code | Nouvelle mesure des 30 questions : seuils Q32 tenus | B07 | Wahid | N1 |

### Phase 1 : obligatoires (samedi 28)

**Afifa**

| # | Branche | Exigences | Livrable visible | Fini quand | Dépend de | Qui | N |
|---|---|---|---|---|---|---|---|
| B10 | `feat/D-BF1-D-BF2-D-BF3-langues-arabizi` | D-BF1, D-BF2, D-BF3 | `commun/langue/` ; réponse dans la langue et l'écriture du visiteur | « n7eb terrain f Sfax » → `tn` ; « 3andi projet sardine » et « عندي مشروع سردين » → même intention et mêmes zones ; arabizi → arabizi | B04 | P2 | N1 |
| B11 | `feat/D-BF4-D-BNF5-D-BNF13-fonctions-8-langues` | D-BF4, D-BNF5, D-BNF13 | Les 5 fonctions dans les 8 langues ; jeu de test 5 × 8 | Matrice 5 × 8 verte ; mêmes zones et chiffres d'une langue à l'autre | B10, B07 | P2 | N2 |
| B12 | `feat/D-PRD1-D-PRD2-mode-guide-carte` | D-PRD1, D-PRD2, D-BNF7 | Mode guide : la fenêtre se cache, Afifa vole, halo, notes qui suivent, retour de la fenêtre | Démonstration sur 3 zones ; test Playwright : la fenêtre est cachée pendant la visite et revient ensuite | B06 | P3 | N1 |
| B13 | `feat/D-PRD3-D-PRD4-score-reorientation` | D-PRD3, D-PRD4 | Score détaillé ; réorientation | « Usine de plastique à Carthage » → score bas expliqué + 3 zones mieux notées, dont du développement régional | B04 | P2 | N1 |
| B14 | `feat/D-BF22-D-BF23-D-BF24-services-afi` | D-BF22, D-BF23, D-BF24 | Arbre des services, 8 fiches structurées | « La banque me demande un papier pour mon prêt » → une question → hypothèque, dans les 8 langues ; frais = source ; hors liste → contact + besoin journalisé | B10 | P4 | N1 |
| B15 | `feat/D-PRD5-D-PRD7-aides-demarches-relais` | D-PRD5, D-PRD7 | Aides, 4 mois et délais de zone distingués, bouton « conseiller » | Scénario de Sami (huile d'olive, Sfax) : interdiction vérifiée, les deux délais montrés sans trancher | B13 | P2 | N1 |
| B16 | `feat/D-BF16-D-BNF19-ontologie-owl` | D-BF16, D-BNF19 | `tbox.ttl`, `generer_ontologie.py`, export Turtle | 9 familles, une requête SPARQL par famille, Turtle rechargé sans erreur, raisonneur sans incohérence | B01 | P4 | N2 |
| B17 | `feat/D-BF17-recherche-par-le-sens` | D-BF17 | bge-m3 branché (`cli embed`), liaison aux concepts, classement Afifa | « terrain », « plot », « أرض », « 9at3a » → même concept ; une reformulation trouve la même connaissance | B16 | P4 | N2 |
| B18 | `feat/D-BF7-D-BF8-D-BF9-voix` | D-BF7, D-BF8, D-BF9, D-BNF3, D-BNF7, D-BNF8 | Micro et lecture dans la bulle ; consentement ; repli annoncé | Une question dictée trouve la bonne zone ; chiffres lus en lettres ; ≤ 4 s mesuré ; aucun fichier audio écrit | B06, B10 | P1 (serveur) + P3 (navigateur) | N2 |
| B19 | `feat/D-BF18-D-BF19-D-BF21-apprentissage-controle` | D-BF18, D-BF19, D-BF21, D-BNF15, D-BNF16, D-BNF18 | Boucle, 6 contrôles, journal, annulation, versions | Avant/après sur un mot nouveau ; les 3 rejets du critère D-BF19 ; l'annulation retire l'ajout ; un seul visiteur est rejeté | B16, B17 | P4 | N2 |
| B20 | `feat/D-BF14-D-BNF14-sources-url-config` | D-BF14, D-BNF14, D-SEC | Une URL ajoutée dans `sources.yaml` de la plateforme alimente une réponse ; page piégée sans effet | Les deux tests passent ; aucune modification de code | B04 | P6 | N2 |
| B21 | `feat/D-PRD6-projet-3d-lot` | D-PRD6 | Le lot choisi en 3D avec le volume du projet | Le lot et le volume s'affichent ; les règles non vérifiées sont signalées | B12 | P3 | N1 |
| B22 | `nfr/D-BNF6-adaptatif-rtl` | D-BNF6 | Ordinateur, tablette, téléphone ; arabe RTL | Captures Playwright des 3 formats en français et en arabe | B12 | P3 | N2 |

**Afif**

| # | Branche | Exigences | Livrable visible | Fini quand | Dépend de | Qui | N |
|---|---|---|---|---|---|---|---|
| B30 | `feat/A-ANX2-A-BF15-referentiel-delais` | A-ANX2, A-BF15, A-BF10 (art. 72), A-REC (calcul, délais internes) | Moteur de délais + `referentiel_delais.yaml` ; détail du calcul | Art. 104 : 90 j et 20 j avec leurs déclencheurs ; jours ouvrables avec fériés ; le délai interne de 15 j reste « à confirmer » | B05 | P5 | N1 |
| B31 | `feat/A-BF04-A-CBF1-controle-plan-2026` | A-BF04, A-CBF1 | Écran « Plan 2026 » : 31 lignes contrôlées | Tests aux bornes des 4 catégories ; les 10 lignes « simplifiée » sont dans les fourchettes ; HT/TTC montré | B05 | P5 | N1 |
| B32 | `feat/A-BF08-A-BF10-A-BF11-suivi-ao-alertes` | A-BF08, A-BF10, A-BF11, A-CBF2, A-CBF3 | Chronologie de chaque appel d'offres, alertes J120 − 45, rapprochement TUNEPS | Journal d'événements complet pour 3 appels d'offres ; chaque alerte montre origine, date de référence et règle | B30 | P5 | N1 |
| B33 | `feat/A-BF14-penalites` | A-BF14 | Calculateur avec formule, entrées et plafond | Formule affichée ; plafond de 5 % appliqué ; « projet à valider » | B05 | P5 | N2 |
| B34 | `feat/A-BF02-A-BF03-A-BF17-reponses-juridiques` | A-BF02, A-BF03, A-BF17, A-REC (hiérarchie, contradiction) | Réponses citées et étiquetées ; conflits montrés | 0 réponse juridique sans texte, article, version et lien ; le conflit des 15 jours est exposé | B03, B05 | P6 | N1 |
| B35 | `feat/A-BF05-commissions` | A-BF05 | `commissions.yaml` (tiré de [06] III) | Aucune confusion entre les 4 commissions dans le jeu de test | B34 | P6 | N2 |
| B36 | `feat/A-BF16-tableau-de-bord-dg` | A-BF16, A-UI | Tableau de bord DG, indicateurs définis et traçables | Chaque chiffre affiche définition, source et date ; arabe RTL et français | B32 | P6 | N1 |
| B37 | `feat/A-ANX1-veille-onmp-jort` | A-ANX1, A-REC (veille, FAQ) | Relevé de veille quotidien, statut de validation | Relevé vide « aucune nouvelle publication » ; une nouveauté a lien, date, résumé et statut | B34 | P6 | N2 |
| B38 | `feat/A-BF01-A-SEC-langues-journal-afif` | A-BF01, A-SEC | ar, fr, tn ; journal d'audit ; profils ; bouton « signaler » | Jeu de test trilingue vert ; chaque réponse est dans le journal | B05, B10 | P5 | N2 |
| B39 | `feat/A-BF12-A-BF13-execution-demo` | A-BF12, A-BF13, A-BF11 (garanties), A-BF06, A-BF09 (partiels) | Suivi d'exécution sur données **fictives** ; avenant sans avis → alerte ; critère tardif → anomalie | Les tests passent ; l'écran dit « données fictives » | B30 | P5 | N2 |

### Phase 2 : souhaités (dimanche matin, selon le temps)

| # | Branche | Exigences | Fini quand | Dépend de | Qui |
|---|---|---|---|---|---|
| B50 | `feat/D-BF10-enchainement-outils` | D-BF10 | « Lot de 3000 m² près d'un port, moins cher possible » combine recherche et comparaison | B11 | P2 |
| B51 | `feat/D-BF20-raisonnement-graphe` | D-BF20 | Pêche → APIA + zones près d'un port, avec le chemin expliqué | B16 | P4 |
| B52 | `feat/D-BF13-voix-continue` | D-BF13 | Trois tours enchaînés à la voix | B18 | P3 |
| B53 | `feat/D-BF12-D-BF15-D-UC15-back-office` | D-BF12, D-BF15, D-UC15 | Questions en dialecte mal comprises, état des URL, besoins | B19 | P4 |
| B54 | `feat/D-BF11-demande-acquisition` | D-BF11 | Formulaire prérempli, jamais envoyé | B14 | P3 |
| B55 | `feat/A-BF07-brouillons` | A-BF07 | Avis, PV, courrier en projet, mention « PROJET À VALIDER » | B34 | P6 |
| B56 | `feat/D-UC7-etude-projet` | D-UC7 | Entretien guidé et fiche imprimable | B11 | P2 |

### Phase 3 : livrables et démo (dimanche, avant le gel)

| # | Branche | Exigences | Fini quand | Qui |
|---|---|---|---|---|
| B60 | `docs/D-LIV3-D-BNF2-D-BNF3-mesures` | D-LIV3, D-BNF2, D-BNF3, D-BNF17 | `mesures.md` produit sur le Mac, avec la date, les modèles et le commit | P1 |
| B61 | `docs/D-LIV4-D-BNF12-modeles-licences` | D-LIV4, D-BNF12 | Chaque modèle, voix et bibliothèque avec licence et coût | P4 |
| B62 | `docs/D-LIV5-limites` | D-LIV5 | Une page : limites et travail restant | P6 |
| B63 | `docs/D-LIV2-D-LIV1-demo-installation` | D-LIV2, D-LIV1 | `demo.md` minuté ; installation refaite de zéro sur un PC Windows | P2 |

### Propositions de PR à la plateforme (dépôt d'Aziz)

On ne modifie pas `afi-data-platform/` : on propose. Elles débloquent des exigences, d'où leur place dans le plan.

| # | Proposition | Débloque | Quand |
|---|---|---|---|
| PR-P1 | Régler `EMBED_PROVIDER=ollama`, `EMBED_MODEL=bge-m3` dans `.env.example` ; documenter `cli embed` | D-BF17 | Vendredi |
| PR-P2 | Classement de `/search` : favoriser `kb_qa` quand la question parle d'un service | D-BF22, D-BF23 | Samedi |
| PR-P3 | Outil `onmp_watch` (relevé des nouveautés) | A-ANX1 | Samedi |
| PR-P4 | Source « décret 2014-1039 consolidé » (FR et AR) et décret 2018-416, découpés par article et par version | A-BF02, A-BF17, A-REC | Vendredi, si une source fiable est trouvée (Q15) |
| PR-P5 | Outil `deadline(rule_id, date_declencheur)` sur `legal.rules` et `legal.holidays` | A-ANX2 (si Q5 le place dans la plateforme) | Samedi |
| PR-P6 | Outil `lot_shapes(code_zone)` (GeoJSON, sans propriétaire) | D-PRD1, D-PRD6 | Samedi |

À faire aussi vendredi sur chaque poste, **sans changer de code** : `cli run` pour chacune des 12 sources « live » jamais chargées, puis vérifier `/checks?failed_only=true`.

## 4. Répartition entre 6 personnes

| Qui | Rôle | Branches | Pourquoi |
|---|---|---|---|
| **P1** (poste Mac) | Socle et intégration : commun, LLM, vérificateur, voix côté serveur, mesures ; machine de la démo | B00 à B03, B07 (outil), B18 (serveur), B60 | Seul poste qui fait tourner les modèles à pleine vitesse ; il fusionne sur `main` |
| **P2** | Afifa : langue, compréhension, graphe, score | B04, B07 (jeu de test), B10, B11, B13, B15, B50, B56, B63 | Le cœur de la conversation ; parle tunisien de préférence |
| **P3** | Afifa : front (carte, mode guide, voix du navigateur, 3D, RTL) | B06, B12, B18 (navigateur), B21, B22, B52, B54 | Le plus visible pour le jury ; à l'aise en JavaScript |
| **P4** | Afifa : connaissance (ontologie, recherche par le sens, apprentissage, services) | B14, B16, B17, B19, B51, B53, B61 | Bloc sémantique et apprentissage, tout en Python |
| **P5** | Afif : moteur de règles, plan, suivi, pénalités, exécution | B05, B30 à B33, B38, B39 | Tout ce qui calcule, de façon déterministe |
| **P6** (Aziz de préférence) | Afif : juridique, veille, tableau de bord DG ; PR de la plateforme | B20, B34 à B37, B55, B62, PR-P1 à PR-P6 | Connaît la plateforme, la veille et les sources |

- **Accès au LLM depuis les PC Windows** (Q3) : tests avec un LLM factice ; pour les essais réels, l'Ollama du Mac partagé sur le partage de connexion de l'équipe ; qwen3:4b en local sur les PC d'au moins 16 Go.
- **Revue** : chaque PR est relue par une autre personne (P1 relit Afifa, P5 et P6 se relisent, P2 relit P4, P3 et P4 se relisent).
- **Points de synchronisation** : vendredi 18 h (socle et fils), samedi 17 h, samedi 22 h, dimanche 8 h (choix des N3), dimanche 10 h (gel).

## 5. Démo cible (Q1 : environ 6 minutes, un seul scénario en langue étrangère)

Environ 6 minutes en tout : à peu près 3 min 30 pour Afifa, 2 min pour Afif et 30 s de mesures. Le déroulé ci-dessous est la liste de départ : on choisit **une seule** langue étrangère (allemand ou turc) pour le scénario de l'hypothèque, et on coupe ce qui dépasse le temps lors de la première répétition.

1. **Afifa** :
   - Sami en français : 3 000 m² près du port, à Sfax, huile d'olive. Interdiction vérifiée, puis mode guide sur 3 zones, puis développement régional : 4 mois et délais de zone.
   - La même question en arabizi tunisien, **à la voix** : mêmes zones et mêmes chiffres.
   - « Usine de plastique à Carthage » : score bas, puis réorientation bienveillante.
   - Hédi en arabe (RTL) : pièces à fournir.
   - « La banque me demande un papier pour mon prêt » en allemand ou en turc : attestation d'insertion d'hypothèque.
   - La 3D sur le lot choisi.
   - L'apprentissage : un mot inconnu, 3 sessions, publication, puis réussite ; annulation dans le journal.
   - Mode dégradé : couper Ollama, la réponse arrive quand même.
2. **Afif** :
   - Le plan 2026 contrôlé (art. 50, avec le doute HT/TTC).
   - Un appel d'offres et ses alertes J120 − 45.
   - L'art. 104 (90 j puis 20 j).
   - Une pénalité plafonnée.
   - Une question juridique citée et étiquetée, avec le conflit des 15 jours.
   - « Signe le marché » : refus.
   - Le tableau de bord DG.
   - La veille du jour.
3. **Le tableau de mesures**, à l'écran.
