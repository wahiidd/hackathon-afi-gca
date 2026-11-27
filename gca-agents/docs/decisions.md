# Décisions

> Format de CLAUDE.md pour une décision prise : **date, décision, raison, alternatives écartées**.
> État au 27/11/2026. L'équipe a tranché les questions Q1 à Q27 le 27/11 (§5). Celles qui attendent encore une réponse extérieure sont au §1. Les numéros `Q…` sont ceux cités dans [architecture.md](architecture.md), [plan.md](plan.md) et [exigences.md](exigences.md).

## 1. Ce qui reste ouvert

| # | Sujet | Ce qu'on attend | De qui | Échéance | Si pas de réponse |
|---|---|---|---|---|---|
| Q21 | Heure de fin du hackathon | Confirmer **dimanche 29 à 14 h** (hypothèse retenue) | Organisateurs | Samedi 28, 14 h | On garde le gel à 10 h et les répétitions de 10 h à 12 h |
| Q5 | Outil `deadline` dans la plateforme (option a) | Accord d'Aziz pour PR-P5 | Aziz | **Vendredi 27, 12 h** | Option (b) : moteur dans `afif/regles/`, même enveloppe `{tool, data, sources, notes}` |
| Q13 | PR-P2 à PR-P6 | Lesquelles Aziz accepte, et quand. PR-P1 (embeddings) est proposée **aujourd'hui** en priorité | Aziz | Vendredi 27, soir | Chaque PR a son repli dans `gca-agents` (Q5, Q9, Q10) |
| Q14 | Contact de l'AFI | Trouver l'adresse, le téléphone et le courriel dans `official_pages` ou `kb_qa`, et noter la source | P2 | Samedi 28 | « Contactez l'AFI » avec le lien du site seulement |
| Q24 | Voix de test en algérien, libyen, allemand, turc | Volontaires, avec un consentement écrit | Toute l'équipe | Samedi 28 | Limite déclarée dans `limites.md` |
| Q18, Q19, Q22 | HT ou TTC ; 15 jours calendaires ou ouvrables ; codes des lots et règle « lot libre » | Réponses de l'AFI | AFI (question posée samedi 14 h) | Pendant le hackathon | Les deux résultats sont montrés ; la note de l'outil est transmise |

---

## 2. Conflits entre documents

Chacun devient un cas de test. Aucun n'est tranché en silence.

| # | Conflit | Documents | Traitement |
|---|---|---|---|
| C1 | « Voix tunisienne pour le tunisien » contre « en arabe, en le signalant » | [01] II contre [01] BF8 | Q8 : voix arabe, repli annoncé |
| C2 | 4 modules contre 3 assistants | [05] 2 contre [06] 1.1 | Q4 : un agent, 3 vues |
| C3 | Évaluation en 15 jours calendaires contre 15 jours ouvrables | Tableau de suivi [08] contre [06] annexe 2.3 | Q19 ; conflit `eval-15-days` |
| C4 | Coûts du plan sans HT ni TTC, contre seuils de l'art. 50 en TTC | [07] contre [06] IV | Q18 ; conflit `plan-cost-tax` |
| C5 | 4 mois après la lettre d'affectation, contre clôture en 6 ou 12 mois et construction en 18 ou 36 mois après le contrat | [11] contre cahiers de zone | Deux délais différents, montrés ensemble ; conflit `four-months-vs-zone-deadlines` |
| C6 | Huile d'olive près de Sfax (l'exemple de la présentation) contre huileries interdites dans 15 cahiers de zone | [11] contre [12] | Cas de test de Sami (B15) |
| C7 | Chiffres clés de l'AFI (115 zones, 100 aménagées, 3 067 ha, plus de 5 000 ou 6 000 entreprises) | Cérémonie, base de connaissances, site | Toujours citer une source, jamais un chiffre de mémoire |
| C8 | Langues d'Afifa : 8 dans [01], « FR, AR, EN et arabizi » dans AGENTS.md et dans la présentation | [01] contre AGENTS.md et [11] | Le cahier [01] prime : 8 langues |
| C9 | Langues d'Afif : arabe et français dans [05], plus le tunisien dans [06] | [05] 4 contre [06] I | Le plus exigeant : ar, fr, tn |
| C10 | Moteurs du cahier [01] (Gemini, API cloud de voix) contre la règle de l'équipe « tout local » | [01] III et annexe, contre CLAUDE.md | Le cahier accepte Ollama et un modèle « au choix » : tout local, justifié par D-BNF9 |
| C11 | Exemple `D-BNF03` contre identifiants `D-BNF3` | CLAUDE.md | Résolu (Q2) : CLAUDE.md corrigé le 27/11 |
| C12 | `Notes préparatives/exigences.md` contre les cahiers (21 écarts) | exigences.md | Liste dans [exigences.md](exigences.md) §3 ; le cahier prime |

---

## 3. Données manquantes

| Donnée | Pour quelles exigences | Que fait l'agent en attendant |
|---|---|---|
| Texte du décret 2014-1039 consolidé, versions, décret 2018-416 | A-BF02, A-BF17, A-REC | Il cite le résumé, avec la mention « non vérifié sur le JORT » |
| CCAG travaux et études, modèles de documents de l'AFI | A-BF06, A-BF07, A-BF14 | Liste de contrôle minimale, signalée incomplète |
| Notes de la DG (dont les 15 jours), manuel de l'art. 51 | A-ANX2, A-REC | Délai interne « à confirmer » |
| Seuils de compétence des commissions | A-BF05 | « Je ne sais pas », puis renvoi au service des marchés |
| Données d'exécution (contrats, ordres de service, décomptes, garanties) | A-BF11 à A-BF13, A-BF15 | Jeu fictif (Q17) |
| Codes des lots, règle de disponibilité | D-BF4, D-PRD1, D-PRD3 | La note de l'outil est transmise |
| Page des services de l'AFI (captcha) | D-BF23 | Les fiches `kb_qa` 12 à 25, et l'échec dans l'état des URL |
| Frais de certains services | D-BF23 | « Frais non indiqués dans la source » |
| 38 cahiers de zone sur 61 ; prix de 75 zones ; coordonnées de 37 zones ; 2 zones mal placées | D-BF4, D-PRD3 | « Je ne sais pas » ; pas de distance calculée |
| Synonymes en allemand, turc, algérien et libyen | D-BF1, D-BF16, D-BF22 | À écrire par l'équipe (`donnees/ontologie/synonymes/`) |
| Questions de test du jury | D-BNF1, D-BNF13 | Données le jour J ; `mesurer.py` les accepte |
| Sources « live » jamais chargées (12, dont `jort` et `onmp_watch`) | D-BF14, A-ANX1 | `cli run` vendredi sur chaque poste |
| Vecteurs (0 aujourd'hui) | D-BF17 | `cli embed` avec bge-m3, après PR-P1 |

---

## 4. Risques

| # | Risque | Probabilité | Impact | Parade |
|---|---|---|---|---|
| R1 | Le LLM local est trop lent (D-BNF2), d'autant que **le LLM choisit lui-même ses outils** : chaque tour d'appel d'outils est un appel au modèle de plus | Moyenne | Fort | 8B par défaut ; 3 tours d'outils au plus ; appels d'outils en parallèle dans un même tour ; consigne système en préfixe fixe (cache) ; réponse affichée au fil de l'eau ; secours 4B ; mesures dès vendredi |
| R2 | La mémoire est saturée sur le Mac (LLM, whisper, Docker, navigateur et 3D), surtout quand il sert aussi les PC de l'équipe (Q3) | Moyenne | Fort | Pas de 14B pour Afifa ; Docker limité à 3 Go ; `OLLAMA_MAX_LOADED_MODELS=1` (embeddings à part) ; pendant la démo, le Mac ne sert plus les autres postes |
| R3 | Le tunisien et l'arabizi sont mal compris ou mal rédigés | Forte | Fort | Translittération et lexique en code ; jeu de test tunisien dès vendredi ; comparaison avec ESPRIT-Derja |
| R4 | Le vérificateur rejette trop de réponses, et on reste souvent en mode « sans IA » | Moyenne | Moyen | Rédaction à gabarits ; mesure du taux de rejet ; gabarits « sans IA » soignés |
| R5 | Le périmètre est trop large pour le temps disponible | Forte | Fort | Niveaux N1, N2, N3 ; gel à 10 h dimanche ; démo réduite à 6 minutes, construite sur N1 |
| R6 | Les PC Windows ne font pas tourner les modèles | Forte | Moyen | LLM factice dans les tests ; Ollama du Mac partagé ; qwen3:4b seulement sur les PC d'au moins 16 Go (Q3) |
| R7 | Pas d'internet fiable à ESPRIT ; le partage de connexion de l'équipe peut couper ou isoler les postes | Moyenne | Fort | Tout télécharger vendredi : modèles, voix, PMTiles, bibliothèques dans `vendor/` ; démo hors ligne sur le Mac seul |
| R8 | Micro bloqué sur tablette ou téléphone (HTTPS) | Forte | Moyen | mkcert sur le Mac ; sinon, démo de la voix sur le Mac (`localhost`) |
| R9 | Les règles de zone viennent de l'OCR : 72 vérifiées sur 214 | Certaine | Moyen | Démo sur les 10 zones vérifiées ; « à vérifier sur l'original » ailleurs |
| R10 | Les réponses juridiques reposent sur des résumés et non sur le JORT | Certaine | Fort (Afif) | Q15 ; la limite est écrite dans chaque réponse et dans la note |
| R11 | Une PR de la plateforme n'est pas acceptée à temps | Moyenne | Moyen | Chaque PR a un repli dans `gca-agents` (Q5, Q9, Q10) |
| R12 | Licences : moteur Piper sous GPL-3.0, voix aux licences diverses, XTTS non commercial | Moyenne | Faible pour la démo, fort pour la production | `modeles_licences.md` complet ; signalé dans la note des limites |
| R13 | Données personnelles dans les 214 vraies questions ou dans les extraits du JORT | Moyenne | Fort | Anonymisation avant tout usage ; jamais dans le jeu de test brut ; pas d'extrait du JORT envoyé au LLM sans vérification (AGENTS.md §8) |
| R14 | Les questions du jury sortent de notre jeu de test | Forte | Moyen | Large couverture des 5 fonctions et des 8 services ; « je ne sais pas » propre plutôt qu'une invention |
| R15 | Les synonymes et les voix de l'algérien, du libyen, de l'allemand et du turc sont faibles | Forte | Moyen | Mesurer et déclarer ; démo dans ces langues à l'écrit d'abord |
| **R16** | **Mode réflexion de Qwen3 coupé** (Q20). (1) Sans réflexion, Qwen3 choisit moins bien ses outils et les enchaîne moins bien sur une demande à plusieurs critères (D-BF10), et il comprend peut-être moins bien le dialecte. (2) Selon la version d'Ollama et du gabarit, des balises `<think></think>` vides, ou même du raisonnement, peuvent rester dans la réponse. (3) Qwen déconseille le décodage glouton en mode sans réflexion (risque de répétitions) : nos températures basses prévues au départ (0,2 et 0,4) sont à revoir | Moyenne | Fort | Le banc mesure le choix des outils **avec et sans réflexion** sur les mêmes 30 questions. La passerelle retire les balises `<think>`, et le vérificateur rejette toute trace restante. Réglages recommandés par Qwen sans réflexion : température 0,7, top_p 0,8, top_k 20, min_p 0. Si le choix des outils est nettement moins bon sans réflexion : réflexion seulement au tour de choix des outils, avec un plafond de jetons, à condition que le p95 reste sous 35 s ; sinon, une variante « Instruct » sans réflexion de Qwen3, si elle existe dans une taille qui tient en mémoire (à vérifier) |

---

## 5. Décisions prises

| Date | # | Décision | Raison | Alternatives écartées |
|---|---|---|---|---|
| 26/11/2026 | — | Tout est local : LLM, embeddings, reconnaissance et synthèse vocales | Confidentialité ; D-BNF9 ; partie XI d'Afif (rappel de CLAUDE.md) | Gemini, API cloud de voix |
| 26/11/2026 | — | `afi-data-platform/` n'est pas modifié ; tout changement passe par une PR à Aziz | Règle de l'équipe (CLAUDE.md) | Modifier directement la plateforme |
| 27/11/2026 | Q21 | On code dès maintenant. Hypothèse : fin le dimanche 29 à 14 h, à confirmer | Gagner la journée de vendredi ; le calendrier du plan tient avec cette heure de fin | Ne préparer vendredi que l'installation et les documents |
| 27/11/2026 | Q2 | Identifiants ajoutés adoptés (D-PRD1 à D-PRD7, D-FLX, D-SEC, D-MOD, D-UC*, D-LIV1 à D-LIV5, D-OBJ-VOIX, A-CBF1 à A-CBF4, A-SEC, A-UI, A-OCR). Numéros sous la forme des cahiers : `D-BNF3`, `A-BF04`. CLAUDE.md corrigé | Tout ce que le jury peut cocher a un identifiant ; garder la forme des cahiers évite les confusions | Zéros ajoutés partout (`D-BNF03`) ; laisser ces exigences sans identifiant |
| 27/11/2026 | Q1 | Périmètre du plan (§5) accepté. **Démo réduite à environ 6 minutes, avec un seul scénario en langue étrangère.** Hors démo : comptes de promoteurs (D-UC10), tableaux comparatifs des offres (A-CBF4), intégration dans le Laravel de l'AFI. L'étude de projet (D-UC7) reste en N3 | Une démo courte, construite sur N1, a moins de risques de panne | Démo de 8 minutes avec deux langues étrangères |
| 27/11/2026 | Q3 | LLM factice pour les tests. L'Ollama du Mac est partagé sur le **partage de connexion de l'équipe** pour les essais réels. qwen3:4b en local sur les PC Windows qui ont **au moins 16 Go** | Les tests ne dépendent ni du réseau ni de la mémoire ; le partage de connexion évite l'isolement des postes sur le réseau de l'école ; un réseau privé reste local (D-BNF9) | Un modèle sur chaque PC, quelle que soit sa mémoire ; essais réels seulement sur le Mac |
| 27/11/2026 | Q4 | Afif est **un seul agent**, avec 3 vues : passation, exécution, Direction Générale | [05] demande un agent unique ; les vues reprennent les 3 assistants de [06] | Trois agents séparés |
| 27/11/2026 | Q5 | Demander à Aziz l'outil `deadline` dans la plateforme (option a, PR-P5). Sans réponse vendredi à midi : moteur dans `afif/regles/` (option b), qui rend la même enveloppe et lit les règles comme des données | La règle 1 de CLAUDE.md (les chiffres viennent de `/tools`) plaide pour (a) ; (b) évite d'attendre | Le moteur dans Afif d'emblée, sans proposition à Aziz |
| 27/11/2026 | Q6 | **MapLibre GL JS** ; fond de carte **PMTiles de la Tunisie hors ligne** (Protomaps, OpenStreetMap, ODbL), tuiles OpenStreetMap en ligne seulement en secours | MapLibre fait la 3D ; le fond hors ligne marche sans internet et ne révèle rien de la navigation | Leaflet (pas de 3D) ; tuiles en ligne par défaut |
| 27/11/2026 | Q7 | Reconnaissance du tunisien avec **whisper-tn-ct2** ; routage selon la langue du tour précédent ou celle choisie dans la bulle ; les deux modèles en parallèle quand la langue est inconnue | Licence Apache-2.0 et temps annoncé compatible avec D-BNF3 | linto-asr-ar-tn (gardé en alternative) ; Whisperv3-tunisian-codeswitch (licence non déclarée) |
| 27/11/2026 | Q8 | Voix arabe de Piper (`ar_JO`) pour le tunisien, l'algérien et le libyen, **avec le repli annoncé**. silma-tts-derja en N3 seulement | Satisfait D-BF8 ; la voix tunisienne de l'objectif II reste un plus | tunisian-xtts-v1 (licence Coqui CPML non éclaircie) ; voix tunisienne obligatoire |
| 27/11/2026 | Q9 | Ce qu'Afifa apprend est stocké dans **SQLite local** (`var/afifa.db`), avec une version Turtle par publication. Un rôle `afifa_learn` sera proposé à Aziz pour la suite | `afifa_ro` ne peut pas écrire dans `knowledge.learned_additions` ; pas de dépendance à une PR | Attendre la PR avant de construire l'apprentissage |
| 27/11/2026 | Q10 | D-BF14 démontrée par **une entrée ajoutée dans `sources.yaml`** de la plateforme (lecteur générique `web_pages`), proposée en PR. Pas de second lecteur dans `gca-agents` | La plateforme lit déjà une URL sans code ; un doublon serait du travail en plus | Notre propre lecteur d'URL |
| 27/11/2026 | Q11 | Balises de langue BCP 47 : `fr`, `en`, `ar`, `de`, `tr`, `aeb-Arab` et `aeb-Latn` (tunisien), `arq-…` (algérien), `ayl-…` (libyen). L'étiquette `arabizi` de la plateforme est convertie à la génération | Norme reconnue (D-BNF19) ; distingue les trois dialectes | Une étiquette maison `arabizi` |
| 27/11/2026 | Q12 | Raisonneur **owlrl**, plus des requêtes SPARQL de disjonction, dans les tests ; **HermiT** une fois sur le Mac pour la preuve « aucune incohérence » | owlrl marche sous Windows sans Java ; HermiT donne la preuve complète | HermiT partout (Java sur 6 postes) |
| 27/11/2026 | Q13 | **PR-P1 (embeddings bge-m3) proposée aujourd'hui, en priorité.** PR-P2 à PR-P6 ensuite, selon la réponse d'Aziz | D-BF17 en dépend, ainsi que le classement des services | Toutes les PR en même temps |
| 27/11/2026 | Q14 | Le contact de l'AFI vient d'une source (`official_pages` ou `kb_qa`), jamais de mémoire. Il est réglé dans `config/afifa.yaml` avec sa source | D-BF6, D-BF24 : ne rien inventer | Écrire le contact à la main dans le code |
| 27/11/2026 | Q15 | Tenter vendredi de collecter le décret consolidé en français et en arabe (PR-P4). Sinon, garder les résumés et le dire dans chaque réponse et dans la note des limites | Sans le texte, A-BF02 et le test de version temporelle restent partiels | Présenter les résumés comme le texte officiel |
| 27/11/2026 | Q16 | Commissions décrites dans `commissions.yaml`, tiré de [06] III. Quand un seuil de compétence manque, Afif le dit et renvoie au service des marchés | Aucun document ne donne ces seuils | Deviner les seuils |
| 27/11/2026 | Q17 | Données d'exécution **fictives** pour 3 marchés, sans nom réel, marquées « FICTIF » dans le fichier et à l'écran | Aucune donnée d'exécution fournie ; CONTEXT.md prévoyait une démo fictive | Laisser l'exécution hors démo |
| 27/11/2026 | Q18 | HT ou TTC : ne pas trancher. Afif calcule les deux procédures quand elles diffèrent et le signale | Conflit ouvert `plan-cost-tax` | Supposer TTC |
| 27/11/2026 | Q19 | 15 jours d'évaluation : montrer les deux échéances (calendaire et ouvrable). Le délai reste « interne, à confirmer » tant que la note DG n'est pas versée | Conflit ouvert `eval-15-days` ; A-REC | Choisir l'une des deux |
| 27/11/2026 | Q20 | Banc d'essai avec le **mode réflexion de Qwen3 désactivé**. **Qwen3 8B par défaut** ; le 14B est possible pour Afif s'il est nettement meilleur sur les citations. Réserve : voir R16 | Le temps de réponse (D-BNF2) ; la réflexion multiplie les jetons générés | 14B par défaut ; réflexion active |
| 27/11/2026 | Q22 | Règle « lot libre » et codes des lots : la note de l'outil est transmise à chaque réponse ; question posée à l'AFI samedi 14 h | Règle en attente de confirmation de l'AFI | Présenter la règle comme sûre |
| 27/11/2026 | Q23 | On ne touche pas au Laravel de l'AFI. On livre un service Python avec une route `POST /carte/chatbot` aux mêmes champs et aux mêmes balises | Le cahier l'accepte (VI.1) ; on n'a pas le code Laravel | Intégration dans Laravel |
| 27/11/2026 | Q24 | Voix de test : volontaires recherchés samedi, avec un consentement écrit et une suppression des fichiers après les mesures. Sinon, limite déclarée | La voix est une donnée personnelle | Voix de synthèse présentées comme de vrais locuteurs |
| 27/11/2026 | Q25 | Front en HTML et JavaScript en modules, sans étape de compilation ; bibliothèques copiées dans `vendor/` | Plus simple pour les débutants ; tourne hors ligne | React, Vite |
| 27/11/2026 | Q26 | **Graphe écrit à la main, mais le LLM choisit lui-même les outils** (appel d'outils d'Ollama) dans le nœud « agent à outils ». Le code garde les barrières : liste fermée d'outils par agent, arguments validés par Pydantic, 3 tours au plus, chiffres tirés seulement des résultats d'outils, vérificateur, garde A-BF18 | Rend D-BF10 possible (enchaîner plusieurs actions) et l'agent réellement agentique, sans perdre le contrôle des chiffres | LangGraph ; décision des outils par règles codées seulement |
| 27/11/2026 | Q27 | Formule du score de architecture.md §5 : 100 points, activité interdite éliminatoire, réorientation sous 50. Les poids sont dans `config/score.yaml` ; P2 en est responsable | Score explicable critère par critère, réglable sans code | Score calculé par le LLM |
| 27/11/2026 | Q28 | **Travail en solo pour l'instant ; priorité au cerveau d'Afifa** (ni front ni voix). Ordre : B04 fil complet, B07 banc (et Q20 : 8B ou 14B), B13 + B15 score et aides, B14 services, B10 + B11 langues, B16 + B17 ontologie et recherche par le sens, B19 apprentissage. Le front, la voix, la 3D et Afif viennent après (plan.md §0) | Une seule personne : finir un agent complet vaut mieux que deux moitiés | Garder la répartition à 6 personnes |
| 27/11/2026 | Q29 | **Rejet du vérificateur** : au plus 2 essais de rédaction en tout, le second avec les raisons du rejet, sans recommencer sur le modèle de secours ; puis réponse sans IA. **Une échéance unique pour tout le tour** (choix des outils, outils, rédaction), fixée à la réception du message. Modèle préchargé au démarrage | Tient dans les 25 s du budget LLM et sous les 35 s de D-BNF2 ; le préchargement évite les 3,1 s à froid au premier visiteur | Un nouveau budget de 25 s par appel ; aucun nouvel essai |
| 27/11/2026 | Q30 | **Faits déclarés automatiquement** depuis les enveloppes des outils (`TableFaits.depuis_enveloppe`), chacun rattaché à son entité (zone, lot). Les numéros d'article et les dates citées sont des faits, ou une liste autorisée. Rattachement accepté : même paragraphe que la balise de l'entité, ou même ligne d'un tableau. Les faits sans entité (taux de change, totaux) sont libres | Les agents n'ont plus à lister chaque chiffre à la main ; le prix d'une zone ne peut pas être écrit sous une autre | Déclaration à la main ; aucune règle de rattachement |
| 27/11/2026 | Q31 | **Garde des arguments** : les 3 règles ajoutées sont validées (lieu donné en activité → `near` s'il est vide ; « port de Sfax » ramené à « port » ; `regional_dev` seulement si demandé). **Une activité traduite n'est pas retirée** : on la cherche d'abord dans `territory.activities` et `territory.labels` (fr, ar, en, arabizi), lus avec le rôle `afifa_ro` (AGENTS.md §5). Si le visiteur a écrit un libellé de la même activité, elle est gardée ; sinon elle est retirée et l'agent demande une précision | Ne pas perdre « مصنع بلاستيك » ou « معصرة زيتون » ; rester sur les libellés de la plateforme plutôt qu'une liste à nous | Retirer toute activité traduite ; laisser le LLM traduire sans contrôle |
| 27/11/2026 | Q32 | **Seuils du banc B07** validés, fixés avant la mesure : ≤ 10 % de rejets au premier essai, ≤ 3 % de replis sans IA après le nouvel essai, ≤ 1 faux rejet sur 5 (docs/a_faire.md) | Ne pas ajuster la cible après avoir vu le résultat | Mesurer d'abord, fixer ensuite |
| 27/11/2026 | Q33 | **CI** : `windows-latest` à chaque PR et sur `main` ; `macos-latest` seulement en lancement manuel | Les minutes macOS comptent dix fois sur un dépôt privé ; le Mac fait déjà tourner la suite complète | Les deux systèmes à chaque PR |
| 27/11/2026 | Q34 | **Façon de travailler** : une branche et une PR par étape, tests d'abord ; fusion par l'agent de code quand tous les tests et la CI sont verts et que le critère « fini quand » est rempli. Arrêt pour validation après les étapes 2, 4 et 7, avant toute décision absente d'ici, ou si un test vert devient rouge sans explication. Une modification du dépôt d'Aziz reste une PR à part, jamais fusionnée par nous | Aller vite en gardant des points de contrôle | Validation à chaque PR |
| 27/11/2026 | Q20 (tranchée) | **Qwen3 14B devient le LLM principal d'Afifa**, réflexion coupée. Le 8B reste dans le banc et sert sur une machine de 16 Go ou moins (un seul réglage dans `config/moteurs.yaml`). Le secours reste `qwen3:4b` en attendant validation (il réfléchit toujours et ne sert à rien, R16 : proposition `qwen3:4b-instruct`) | Banc du 27/11 (docs/banc_llm.md, 30 questions) : fil complet réussi à 97 % contre 87 % pour le 8B ; bons critères 100 % contre 93 % ; p95 15,4 s, sous les 35 s de D-BNF2 ; 9,9 Go en mémoire sur 24 Go. Réglages du 14B : délai 20 s par appel et plafond 350 jetons (à 18 jetons/s, 12 s et 450 jetons coupaient le détail d’une zone) | Garder le 8B (plus rapide, p95 10,1 s, mais 4 échecs de plus sur 30) ; 8B avec réflexion (p95 34,9 s, 80 %) |
| 27/11/2026 | Q35 | **Dépôt unique** `wahiidd/hackathon-afi-gca` (privé) : `gca-agents/` et `afi-data-platform/` importés avec leur historique (`git subtree`), notes, prototypes `dev/` et logos ; `wahiidd/gca-agents` archivé, ses 5 tickets transférés. `Agentic hackathon/` reste hors de Git (à la racine du clone, ignoré) | Un seul endroit pour l'équipe et le jury ; `afi.sql` contient des données personnelles et dépasse 100 Mo | Sous-module Git ; pousser `Agentic hackathon/` |
| 27/11/2026 | Q36 | **Qui fusionne** : Wahid (et son agent de code) fusionne les PR d'Afifa et les siennes dans `commun/` quand tests et CI sont verts (Q34) ; Aziz fusionne les siennes (`afi-data-platform/`, `afif/`). L'agent de code ne fusionne **jamais** une PR d'Aziz : il la relit et la commente. `.github/CODEOWNERS` demande les relectures, **sans protection de branche** | Pas de blocage pendant le hackathon ; `commun/` est partagé, d'où une double relecture | Protection de branche avec relecture obligatoire |
| 27/11/2026 | Q37 | **Afif (plan d'Aziz)** : la garde A-BF18 d'abord (refus sans LLM) ; les demandes typées (plan 2026, délais, pénalités, tableau de bord, veille) par des règles fixes, sans LLM ; le texte libre et les questions juridiques par le LLM (même `qwen3:14b`) avec le même vérificateur | Moins d'une seconde et exact par construction pour les demandes typées ; moins de réglage de consignes | Tout par le LLM (8 à 15 s par réponse, risque d'erreur d'outil) |
| 27/11/2026 | Q38 | **Pas de serveur MCP** : liste fermée d'outils dans `commun/plateforme.py` ; un nouvel outil de la plateforme n'est utilisé par un agent qu'une fois ses paramètres déclarés dans `commun/parametres_outils.py` | Un intermédiaire de moins ; la plateforme peut ajouter des outils sans casser les agents | Serveur MCP au-dessus des outils |
| 27/11/2026 | Q39 | **Délais** : moteur de dates sur la plateforme (outil `deadline`, PR #6, réponse à Q5) ; les alertes d'Afif sont calculées à la lecture ; l'envoi aux sessions ouvertes quand une donnée change attend le niveau N3 | Un seul moteur, sourcé, avec les fériés ; une demi-journée gagnée | Moteur dans les agents ; webhook dès maintenant |
| 27/11/2026 | Q40 | **`etapes[]` construit par le code** à partir des faits (B08, Wahid) ; le front le joue (B06, B12). Aucune géométrie ni aucun code de zone ne vient du modèle. **Wahid ne travaille pas sur le front** : d'autres membres de l'équipe s'en chargent | Pas de tour de LLM de plus (5 à 8 s) ; le front a besoin du contrat tôt | Étapes écrites par le LLM |
| 27/11/2026 | Q41 | **B09** (validé le 27/11) : secours `qwen3:4b-instruct` ; second essai qui demande une réécriture « autrement » ; garde : une valeur de `governorate` qui n'est pas un gouvernorat va dans `near` ; après une recherche vide, si le LLM n'élargit pas, le code fait l'appel élargi (surface retirée, lieu gardé) | Mesure du 27/11 : repli sans IA à 3,3 % (Q32 non tenu), élargissement fait 3 fois sur 4 seulement, cas Menzel Chekir | Garder `qwen3:4b` ; laisser l'élargissement au seul LLM |
| 27/11/2026 | Q42 | **Suivi des exigences généré** (`outils/suivi_exigences.py`) depuis la matrice, l'historique Git et `docs/suivi.yaml` ; à relancer dans chaque PR qui touche la matrice, **sans test bloquant** | La page ne diverge plus de la matrice, sans ajouter de contrainte aux PR d'Aziz | Page tenue à la main ; test qui bloque une page en retard |
| 27/11/2026 | Q43 | **Ordre** : finir le cerveau d'Afifa (B09, B08, B13, B15, B14, puis B10, B11, B16, B17, B19) ; Afif commence quand Afifa est validée | Demande de Wahid du 27/11 au soir | Afif en parallèle |
