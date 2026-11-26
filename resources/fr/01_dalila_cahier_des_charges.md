---
langue: fr (version source)
document: Cahier des charges — Hackathon AGENTIC : Agent IA AFI (Dalila)
source: "Hackathon Agentic/Cahier des charges — Hackathon AGENTIC Agent IA AFI (Dalila) (2).docx"
---

> **Version française — texte source restitué intégralement.** Les 6 figures du document sont transcrites en texte à leur emplacement.


### I. Contexte général

> **Nom de l'agent :** l'AFI l'appelle « Dalila » dans ses documents officiels (texte fidèle ci-dessous). Notre équipe l'appelle **Afifa** (cas d'usage 1) ; l'agent interne (cas d'usage 2) s'appelle **Afif**.

L'objet global du projet est de faire évoluer Dalila, l'assistante de l'Agence Foncière Industrielle (AFI), en un Agent IA qui comprend et parle le tunisien et les autres langues de ses visiteurs, à l'écrit comme à la voix.

### II. Présentation du projet

L'objet du projet est la mise en place d'un Agent IA au service des investisseurs, des promoteurs et des agents de l'AFI.

L'objectif du projet est alors de :

- Guider l'investisseur vers le service de l'AFI dont il a besoin ;
- Comprendre un investisseur qui écrit ou parle en tunisien, français, anglais, arabe standard, algérien, libyen, allemand ou turc ;
- Répondre dans sa langue, sans perdre la précision des chiffres ;
- Ajouter la voix : écouter une question et lire la réponse, avec une voix tunisienne pour le tunisien ;
- Passer d'un chatbot à un agent, qui enchaîne des actions réelles : trouver un lot, comparer, préparer un dossier ;
- Apprendre automatiquement des questions des investisseurs, sur la base d'une ontologie et d'une analyse sémantique, sans intervention d'un agent de l'AFI ;
- Ne rien inventer : tout chiffre, prix ou disponibilité vient des données de l'AFI.
La mise en place de l'agent va permettre de :

- Ouvrir Dalila aux visiteurs qui ne sont pas à l'aise en français ou à l'écrit ;
- Remplacer la recherche par mots-clés par une compréhension du sens de la question ;
- Réduire la saisie manuelle des connaissances, grâce à l'apprentissage automatique ;
- Ajouter une source d'information par simple URL dans la configuration ;
- Donner à l'AFI une vue claire des besoins exprimés et des questions sans réponse.

### III. Contexte, organisation et acteurs

#### 1. Contexte

L'agent fait le lien entre les visiteurs, les données de l'AFI, les sources officielles et les moteurs d'IA et de voix.

> **Figure 1 — L'agent relie les visiteurs et l'AFI aux données, aux sources et aux moteurs** (transcription du schéma)
> - Au centre : **Agent IA Dalila** — comprend, décide, répond et apprend.
> - **Visiteur** : écrit ou parle dans une des 8 langues (échange dans les deux sens avec l'agent).
> - **Promoteur connecté** : suit ses demandes, reprend son projet.
> - **Agent de l'AFI** : supervise l'apprentissage, suit les besoins.
> - **Administrateur** : paramètre moteurs, langues et droits.
> - **Données de l'AFI** : zones, lots, prix, vues `carte_v_*`.
> - **Sources officielles** : AFI, INS, TIA, SICAD, FIPA, APII, APIA, ministères.
> - **Moteurs IA et voix** : Gemini, Ollama, API de voix.

#### 2. Organisation et acteurs

##### (i) Présentation du processus de traitement d'une question

| Rubrique | Contenu |
|---|---|
| Objet | Répondre aux questions des investisseurs et les orienter vers une zone, un lot ou une demarche |
| Domaine d'application | Toute question posée à Dalila sur la carte publique, à l'écrit ou à la voix, dans les 8 langues |
| Pilote du processus | L'AFI |
| Ressources humaines | Agents de l'AFI (supervision de l'apprentissage, suivi des besoins), administrateur |
| Ressources matérielles | Application Laravel de la carte publique, base MariaDB, moteurs d'IA, API de voix, sources officielles |
| Objectif du processus | Donner une réponse exacte, tirée des données de l'AFI, dans la langue du visiteur |
| Début | Réception d'une question écrite ou dictée |
| Fin | Réponse transmise au visiteur, puis apprentissage automatique si besoin |

##### (ii) Diagramme du processus

> **Figure 2 — Chaque question suit le même chemin, et l'agent apprend seul après contrôle** (transcription du diagramme en couloirs : Visiteur / Agent IA / Données et sources / Agent de l'AFI)
> 1. **Question** (Visiteur) — écrite ou dictée → 2. **Transcription** (Agent IA) — si question vocale → 3. **Compréhension** — langue, sens, ontologie → 4. **Décision** (losange).
> - Branche « faits » : 4 → 5. **Recherche** (Données et sources) — lots, prix, sources → 6.
> - Branche « sans recherche » : 4 → 6. **Rédaction** — langue du visiteur → 7. **Réponse** — texte, boutons, voix → 8. **Avis** (Visiteur) — utile ou pas utile.
> - Branche « avis » : 8 → 9. **Préparation** — synonymes, connaissances → 10. **Contrôle** — source, chiffres, tests → 11. **Supervision** (Agent de l'AFI) — journal, annulation ; et retour « enrichit l'ontologie » vers 3.
> - Légende : en couleur = à construire ou à étendre (étapes 2, 3, 4, 6, 9, 10, 11).

##### (iii) Description du processus

| N° | Étape | Acteur | Description | Moyen de traitement |
|---|---|---|---|---|
| 1 | Soumission de la question | Visiteur ou promoteur | Écrit un message ou dicte sa question | Fenêtre de Dalila |
| 2 | Transcription | Agent IA | Transforme la voix en texte et l'affiche | Reconnaissance vocale (à construire) |
| 3 | Compréhension | Agent IA | Détecte la langue, rend l'arabizi lisible, relie la question aux concepts de l'ontologie | Module sémantique (à construire) |
| 4 | Décision | Agent IA | Décide de poser une question à choix, de chercher une zone ou un lot, de consulter les connaissances ou les sources, ou d'orienter vers l'AFI | Agent à outils (à construire) |
| 5 | Recherche des faits | Modules existants | Calcule les lots, les prix et les proximités, et lit les connaissances et les sources | Modules Dalila, vues carte_v_* |
| 6 | Rédaction | Agent IA | Rédige dans la langue du visiteur sans changer les chiffres ni les liens | Moteur d'IA |
| 7 | Réponse | Agent IA | Transmet le texte et les boutons, et lit la réponse si la voix est active | Fenêtre de Dalila, synthèse vocale |
| 8 | Avis | Visiteur ou promoteur | Juge la réponse utile ou pas utile | Fenêtre de Dalila |
| 9 | Préparation | Agent IA | Repère les questions mal comprises, fréquentes ou mal notées, puis prépare synonymes et connaissances | Module d'apprentissage (à construire) |
| 10 | Contrôle et publication | Agent IA | Vérifie la source, les chiffres et le jeu de test, puis publie ou rejette sans intervention humaine | Module d'apprentissage (à construire) |
| 11 | Supervision | Agent de l'AFI | Consulte le journal et annule un ajout si besoin, a posteriori ; aucune action n'est exigée pour publier | Back-office Paramètres carte |

### IV. Périmètre fonctionnel

L'agent doit prendre en charge la conversation dans les 8 langues, les échanges avec les données et les moteurs, et la boucle d'apprentissage.

#### 1) Liste des flux à prendre en charge

| Domaine | Flux | Description | Activité |
|---|---|---|---|
| Conversation | F01 - Question du visiteur | Texte de 500 caractères au plus, ou voix | Reçu par l'agent |
| Conversation | F02 - Question transcrite | Texte issu de la reconnaissance vocale | Reçu par l'agent |
| Conversation | F03 - Contexte du visiteur | Page, zone et lot affichés, favoris ; demandes et mémoire si le promoteur est connecté | Reçu par l'agent |
| Conversation | F04 - Réponse | Texte, zones cliquables et boutons de choix, dans la langue du visiteur | Envoyé par l'agent |
| Conversation | F05 - Réponse vocale | Lecture de la réponse | Envoyé par l'agent |
| Conversation | F06 - Avis | Utile ou pas utile, avec commentaire facultatif | Reçu par l'agent |
| Données | F07 - Recherche sur les données de l'AFI | Zones, lots, prix et proximités demandés | Envoyé par l'agent |
| Données | F08 - Résultat de la recherche | Faits calculés en base | Reçu par l'agent |
| Données | F09 - Extrait de source | Texte lu depuis une URL de la configuration, avec son lien | Reçu par l'agent |
| Moteurs | F10 - Demande au moteur d'IA | Question, faits et consignes, sans donnée personnelle | Envoyé par l'agent |
| Moteurs | F11 - Rédaction du moteur d'IA | Texte à contrôler avant envoi au visiteur | Reçu par l'agent |
| Apprentissage | F12 - Ajout candidat | Synonyme, concept ou connaissance à contrôler | Envoyé au contrôle automatique |
| Apprentissage | F13 - Résultat du contrôle | Publication ou rejet, inscrits au journal | Reçu par l'agent |
| Données | F14 - Fiche de service | Conditions, pièces, frais, lieu de dépôt et lien du service demandé | Reçu par l'agent |

#### 2) Données du flux de conversation : POST /carte/chatbot

| Sens | Champ | Contenu |
|---|---|---|
| Entrée | message | Texte du visiteur, 500 caractères au plus |
| Entrée | history | 20 messages au plus, rôle et contenu |
| Entrée | lang | fr, en ou ar aujourd'hui : tn, dz, ly, de et tr sont à ajouter |
| Entrée | contexte | Page, zone et lot affichés, favoris |
| Sortie | message | Réponse, avec les balises [[ZONE:id:nom]], [[LOT:id:nom]], [[CHOIX:texte]], [[PDF:url:libellé]] |
| Sortie | log_id, source, action | Journal, origine de la réponse, ouverture d'une zone |

#### 3) Langues à couvrir

| Langue | Code pour lang | Voix (code régional) | Écriture et attention |
|---|---|---|---|
| Tunisien | tn (à créer) | ar-TN | Lettres arabes ou arabizi, souvent mêlé au français ; langue prioritaire |
| Français | fr (existe) | fr-FR | Noms de zones gardés tels quels |
| Anglais | en (existe) | en-US | Noms de zones gardés tels quels |
| Arabe standard | ar (existe) | ar-SA aujourd'hui | Droite à gauche |
| Algérien | dz (à créer) | ar-DZ | Lettres arabes ou latines, mêlé au français ; à ne pas confondre avec le tunisien |
| Libyen | ly (à créer) | ar-LY | Lettres arabes ou latines ; à ne pas confondre avec le tunisien |
| Allemand | de (à créer) | de-DE | Gauche à droite |
| Turc | tr (à créer) | tr-TR | Gauche à droite, caractères ç, ğ, ı, ş |

#### 4) Besoins fonctionnels

Les besoins fonctionnels disent ce que Dalila doit faire ; ceux marqués « Obligatoire » forment le socle attendu de chaque équipe.

| Réf. | Besoin | Priorité | Comment le vérifier |
|---|---|---|---|
| BF1 | Détecter la langue du message parmi les 8 langues , et distinguer le tunisien, l'algérien, le libyen et l'arabe standard | Obligatoire | « n7eb terrain f Sfax » est reconnu comme du tunisien |
| BF2 | Comprendre le tunisien, même mêlé de français et sans orthographe fixe | Obligatoire | « 3andi projet sardine » et « عندي مشروع سردين » donnent le même résultat |
| BF3 | Répondre dans la langue et l'écriture du visiteur | Obligatoire | Question en arabizi : réponse en arabizi |
| BF4 | Rendre les fonctions existantes accessibles dans les 8 langues : recherche de terrain, proximité, qualification du projet, procédure, étude de projet | Obligatoire | Chaque fonction se déclenche depuis une question dans chaque langue |
| BF5 | Garder les zones cliquables et les boutons de choix dans les réponses de toutes les langues | Obligatoire | Liens et boutons fonctionnent après la reformulation |
| BF6 | Dire clairement quand l'information manque, et orienter vers l'AFI | Obligatoire | Question hors données : aucune invention, contact AFI donné |
| BF7 | Poser une question à la voix dans les 8 langues, avec affichage du texte reconnu | Obligatoire | Une question dictée obtient la bonne zone |
| BF8 | Lire la réponse à voix haute dans la langue du visiteur ; pour un dialecte sans voix adaptée, en arabe, en le signalant | Obligatoire | Chiffres et noms de zones prononcés correctement |
| BF9 | Activer ou couper le micro et la lecture vocale à tout moment | Obligatoire | Bouton visible, choix respecté |
| BF10 | Enchaîner plusieurs actions pour une même demande (agent à outils) | Souhaité | « Lot de 3000 m² près d'un port, moins cher possible » combine recherche et comparaison |
| BF11 | Préparer une demande d'acquisition depuis la conversation, sans la déposer sans confirmation | Souhaité | Formulaire prérempli, confirmé par le promoteur |
| BF12 | Lister pour l'AFI les questions en dialecte mal comprises | Souhaité | Liste exploitable pour enrichir la base de connaissances |
| BF13 | Conversation vocale continue, sans bouton à chaque tour | Souhaité | Trois tours enchaînés à la voix |
| BF14 | Lire les informations des URL données dans la configuration et s'en servir pour répondre, dans la langue du visiteur et avec le lien de la source | Obligatoire | Une URL ajoutée dans la configuration alimente une réponse après lecture, sans modifier le code ; sur les zones, lots et prix, les données de l'AFI restent prioritaires |
| BF15 | Donner à l'agent de l'AFI l'état de chaque URL : dernière lecture, échec, relance de la lecture ; lire aussi les documents PDF | Souhaité | Une URL en panne est visible et sa relance fonctionne |
| BF16 | Construire une ontologie du domaine en OWL/RDF, stockée dans un graphe de connaissances : concepts, relations et synonymes dans les 8 langues | Obligatoire | Les 9 familles de concepts de la section IV.5 sont présentes, reliées aux données de l'AFI |
| BF17 | Comprendre une question par son sens : la relier aux concepts de l'ontologie et chercher par similarité sémantique, pas seulement par mots-clés | Obligatoire | « terrain », « plot », « أرض » et « 9at3a » mènent au même concept ; une question reformulée trouve la même connaissance |
| BF18 | Apprendre des questions : repérer les questions mal comprises, fréquentes ou mal notées, puis apprendre de nouveaux synonymes, concepts et connaissances | Obligatoire | Une question d'abord mal comprise est bien traitée une fois l'apprentissage publié |
| BF19 | Contrôler automatiquement ce qui est appris, puis le publier sans intervention d'un agent de l'AFI | Obligatoire | Un ajout sans source vérifiable, qui rend l'ontologie incohérente ou qui dégrade le jeu de test, est rejeté et inscrit au journal |
| BF20 | Raisonner sur les relations du graphe, avec un raisonneur OWL ou des requêtes SPARQL, pour conseiller, par exemple relier un secteur à ses organisms et aux commodités utiles | Souhaité | Un projet de pêche oriente vers l'APIA et des zones proches d'un port, avec l'explication du lien |
| BF21 | Permettre à l'agent de l'AFI de consulter le journal de ce qui est appris et d'annuler un ajout, a posteriori | Obligatoire | Un ajout annulé n'est plus utilisé dans les réponses suivantes |
| BF22 | Guider l'investisseur vers le service de l'AFI dont il a besoin, par des questions à choix, même s'il ne connaît pas le nom du service | Obligatoire | « La banque me demande un papier pour mon prêt » mène, après une question, à l'attestation d'insertion d'hypothèque, dans chacune des 8 langues |
| BF23 | Donner pour chaque service les conditions, les pièces, les frais, le lieu de dépôt et le lien vers la source | Obligatoire | Les 8 services de la section IV.6 sont couverts ; les frais annoncés sont ceux de la source, jamais une estimation |
| BF24 | Orienter vers le contact de l'AFI quand le service demandé n'est pas couvert, sans inventer de démarche | Obligatoire | Une demande hors liste obtient le contact de l'AFI, et la question est ajoutée à l'analyse des besoins |

#### 5) Ontologie et apprentissage

L'ontologie part des données déjà présentes dans l'application ; elle est écrite en OWL/RDF et stockée dans un graphe de connaissances interrogé en SPARQL. Les prix, statuts et disponibilités restent lus dans la base de l'AFI : le graphe garde seulement le lien vers le lot.

| Famille de concepts | Exemples | Point de départ dans l'existant |
|---|---|---|
| Lieu | Gouvernorat, zone industrielle | 24 gouvernorats, 50 zones visibles |
| Lot | Superficie, statut, prix | Vues carte_v_lots, carte_v_zones |
| Secteur d'activité | Agroalimentaire, textile, pêche | 437 activités par_activite_nat, ChatbotBesoins::SECTEURS |
| Commodité et proximité | Électricité, gaz, port, gare | 15 commodités, zone_services |
| Démarche | Acquisition, enchère, pièces demandées | Base de connaissances, fiches SICAD |
| Incitation | Subvention de développement régional | Données des zones, sources officielles |
| Organisme | AFI, INS, TIA, APII, APIA, FIPA | Sources de la configuration |
| Projet | Nature, emplois, investissement | QualificationProjet, ConseilProjet::NATURES |
| Service de l'AFI | Mainlevée, attestation de situation foncière, copie conforme | Base de connaissances, page des services de l'AFI |

> **Figure 3 — Dalila apprend seule des questions, après des contrôles automatiques** (transcription)
> **Question** (écrite ou dictée, dans une des 8 langues) → **Analyse sémantique** (concepts et intention reliés à l'ontologie) → **Réponse de Dalila** (à partir des données de l'AFI et des sources) → *questions mal comprises, avis négatifs* → **Ajouts candidats** (synonymes, connaissances, questions fréquentes) → **Contrôle automatique** (source, chiffres, tests, puis publication ou rejet) → **Ontologie enrichie** (graphe OWL/RDF et base de connaissances, versionnés) → *améliore la prochaine réponse* → retour à l'Analyse sémantique.
> Légende : en couleur = à construire (Analyse sémantique, Ajouts candidats, Contrôle automatique, Ontologie enrichie).

Dalila apprend seule à partir des questions, sans attendre un agent de l'AFI : des contrôles automatiques remplacent la validation, car une erreur apprise serait sinon répétée à tous les investisseurs.

Remarque : l'agent doit rester extensible, pour ajouter une langue, une source ou un outil sans réécrire le reste.

#### 6) Services de l'AFI à couvrir

L'agent guide l'investisseur vers le service dont il a besoin. Cette liste part de la base de connaissances actuelle ; les équipes la complètent avec la page officielle des services de l'AFI.

| Service | Besoin de l'investisseur | Fiches existantes |
|---|---|---|
| Acquisition d'un lot | Acheter un lot industriel | 12 à 17 |
| Vente aux enchères | Participer à une vente publique | 24 et 25 |
| Attestation de situation foncière | Connaître la situation d'un lot | 18 |
| Attestation d'insertion d'hypothèque | Obtenir un prêt bancaire | 19 |
| Attestation de mainlevée | Obtenir la mainlevée sur son terrain | 23 |
| Acte de précision ou contrat final | Isoler le lot comme propriété distincte | 20 |
| Autorisation de vente | Vente d'un lot par une société de leasing | 21 |
| Copie conforme | Obtenir une copie du contrat ou de l'acte | 22 |

La page des services a répondu par un captcha lors d'une lecture automatique depuis le serveur de l'application. Si elle ne peut pas être lue, l'agent répond depuis la base de connaissances et l'échec apparaît dans l'état des URL (BF15).

### V. Description globale des cas d'utilisation

Le diagramme définit le contexte de l'agent et ses fonctions principales, réparties entre quatre catégories d'acteurs.

> **Figure 4 — Diagramme des cas d'utilisation « Système : Agent IA AFI – Dalila »** (transcription)
> - **Visiteur** : Poser une question ; Parler à Dalila ; Écouter la réponse ; Obtenir des réponses guidées ; Choisir une zone ou un lot ; Découvrir un projet ; Télécharger une étude ; Donner son avis ; Trouver un service AFI. Tous « include » → **Examiner le besoin**.
> - **Promoteur connecté** (hérite du Visiteur) : Suivre sa demande avec identifiant ; Préparer une demande. « include » → **Examiner le besoin**.
> - **Examiner le besoin** → **Analyser les besoins exprimés** → **Produire une recommandation intelligente** → **Exécuter automatiquement l'outil de pilotage** (« extend » ; note : *mise à jour automatique de l'outillage à partir des besoins exprimés par la solution*).
> - **Agent de l'AFI** : Superviser l'apprentissage ; Consulter les besoins exprimés ; Suivre l'amélioration de l'ontologie ; Gérer les sources → **Suivre et contrôler le processus d'apprentissage** (relié à Analyser les besoins exprimés et à Produire une recommandation intelligente).
> - **Administrateur** : Paramétrer l'agent.

Le visiteur peut poser ses questions, écouter les réponses, chercher une zone ou un lot, préparer une étude de projet Chercher les procédures de d’elle service de l'AFI et donner son avis.

Le promoteur connecté peut faire la même chose, et aussi suivre ses demandes, reprendre son projet et préparer une demande d'acquisition.

L'agent de l'AFI supervise ce qui est appris, gère les connaissances, les sources et consulte les besoins exprimés.

L'administrateur paramètre les moteurs, les langues et les droits d'accès.

#### 1. Cas d'utilisation « Poser une question »

Le visiteur écrit dans l'une des 8 langues, en lettres arabes, en arabizi ou en lettres latines. L'agent détecte la langue et répond dans la même.

#### 2. Cas d'utilisation « Parler à Dalila »

Le visiteur active le micro et dicte sa question. Le texte reconnu s'affiche avant le traitement.

#### 3. Cas d'utilisation « Écouter la réponse »

Le visiteur active ou coupe la lecture vocale à tout moment. La réponse reste toujours disponible en texte.

#### 4. Cas d'utilisation « Répondre aux questions guidées »

Face à une demande large, l'agent pose une question à la fois avec des boutons de choix. Le visiteur clique, ou écrit sa réponse.

#### 5. Cas d'utilisation « Chercher une zone ou un lot »

Le visiteur indique un lieu, une superficie, un budget ou une proximité. L'agent propose les zones et les lots adaptés, cliquables sur la carte.

#### 6. Cas d'utilisation « Décrire son projet »

Le visiteur décrit son projet. L'agent demande la région, les emplois, l'investissement et la superficie, puis donne un guide : organismes, démarches, incitations, zones.

#### 7. Cas d'utilisation « Préparer une étude de projet »

L'agent mène un entretien de 10 questions et remet l'étude en PDF.

#### 8. Cas d'utilisation « Donner son avis »

Le visiteur juge une réponse utile ou pas utile, avec un commentaire facultatif. Un avis négatif alimente l'apprentissage.

#### 9. Cas d'utilisation « poser question pour avoir  un service de l'AFI »

Le visiteur décrit son besoin, même sans connaître le nom du service. L'agent pose une ou deux questions à choix, identifie le service, puis donne les conditions, les pièces, les frais, le lieu de dépôt et le lien. Si le service n'est pas couvert, il oriente vers le contact de l'AFI.

#### 10. Cas d'utilisation « Suivre ses demandes et reprendre son projet »

Le promoteur connecté demande où en est son dossier. L'agent s'appuie sur ses demandes, ses favoris et ses conversations précédentes.

#### 11. Cas d'utilisation « Préparer une demande d'acquisition »

L'agent préremplit le formulaire à partir de la conversation. Le promoteur vérifie et confirme lui-même le dépôt.

#### 12. Cas d'utilisation « Superviser l'apprentissage »

L'apprentissage se fait sans lui. L'agent de l'AFI peut consulter le journal de ce qui a été appris ou rejeté, et annuler un ajout après coup.

#### 13. Cas d'utilisation « Gérer les connaissances et l'ontologie »

L'agent de l'AFI ajoute, modifie ou désactive une connaissance, un concept ou un synonyme, et peut revenir à une version précédente.

#### 14. Cas d'utilisation « Gérer les sources »

L'agent de l'AFI ajoute ou retire une URL, relance sa lecture et voit les échecs.

#### 15. Cas d'utilisation « Consulter les besoins »

L'agent de l'AFI consulte les conversations analysées : profil, intention, stade du projet, sentiment, questions sans réponse.

#### 16. Cas d'utilisation « Paramétrer l'agent »

L'administrateur choisit les moteurs d'IA et de voix, les langues actives et les droits d'accès, sans modifier le code.

### VI. Description des contraintes techniques

#### 1. Technologies

- L'application existante tourne sous Laravel 8, PHP 8.3 et MariaDB 10.11.
- Le moteur d'IA actuel est Gemini ; Ollama sert de modèle local.
- Un service à part, en Python par exemple, est accepté s'il expose une API HTTP.
- L'interface doit fonctionner sur les navigateurs récents, sur ordinateur, tablette et téléphone.
- Le micro du navigateur exige une connexion HTTPS.
- La documentation est rédigée en français.
- L'ontologie est écrite en OWL/RDF

#### 2. Maintenabilité et robustesse du code

Le développement doit s'inscrire dans un cadre de sécurité, de modularité et d'évolutivité. Le code est commenté, les réglages sont dans la configuration, et une panne d'une API ne doit jamais bloquer une réponse en texte.

#### 3. Modularité

L'architecture logicielle de l'agent doit être modulaire :

- Module communication : reçoit les questions et transmet les réponses, les liens et les boutons.
- Module langue : détecte la langue, traite l'arabizi et le mélange de langues, rédige la réponse.
- Module voix : transforme la voix en texte et le texte en voix.
- Module sémantique : relie la question aux concepts de l'ontologie, interroge le graphe en SPARQL et cherche par le sens.
- Module traitement : réutilise la recherche de terrain, la proximité, la qualification et l'étude de projet.
- Module sources : lit les URL de la configuration et garde les extraits avec leur lien.
- Module apprentissage : repère les questions à traiter, contrôle les ajouts et les publie dans le graphe.
- Module administration : gère la supervision, les connaissances, les sources, les moteurs et les droits.
Les équipes ajoutent le dialecte et la voix autour de Dalila, sans réécrire ses modules de recherche ni ses règles sur les données.

> **Figure 5 — Le dialecte et la voix se branchent autour de Dalila** (transcription)
> - Entrées : **Question dictée** (micro du navigateur ou de l'application) → **Reconnaissance vocale** (8 langues, mots mêlés ; API ou modèle au choix) → **Détection de la langue** (dialectes et arabizi rendus lisibles par Dalila). **Message écrit** (lettres arabes, arabizi ou lettres latines) → **Détection de la langue**.
> - **Ontologie OWL/RDF** (graphe de connaissances interrogé en SPARQL) ↔ Dalila existante.
> - **Dalila existante : POST /carte/chatbot** — recherche de terrain et de proximité, qualification, base de connaissances, sources officielles ; moteur Gemini ou Ollama, avec une réponse de secours sans IA. **Chiffres, prix et disponibilités restent tirés des données de l'AFI.**
> - Sorties : **Réponse dans la langue** (reformule sans changer ni les chiffres ni les liens) → **Synthèse vocale** (voix de la langue, sinon repli annoncé) → **Réponse au visiteur** (texte, boutons de choix et lecture vocale).
> - Légende : en couleur = à construire pendant le hackathon (reconnaissance vocale, détection de la langue, ontologie, réponse dans la langue, synthèse vocale).

Le message est d'abord ramené à une forme que Dalila comprend ; la réponse calculée est ensuite reformulée dans la langue du visiteur, puis lue à voix haute.

#### 4. Sécurité

La sécurité est prise en compte dès le début du projet, avec les menaces courantes : authentification, contrôle d'accès, injection de code et fuites de données. S'y ajoute un risque propre à l'IA : une page web ou une question ne doit jamais pouvoir modifier les consignes de l'agent.

#### 5. Qualité : besoins non fonctionnels

Les besoins non fonctionnels disent comment Dalila doit se comporter ; les cibles ci-dessous sont celles à mesurer et à déclarer.

| Réf. | Domaine | Besoin | Cible |
|---|---|---|---|
| BNF1 | Exactitude | Tout chiffre, prix ou disponibilité vient des données de l'AFI ; la reformulation ne les modifie pas | 100 % sur le jeu de test |
| BNF2 | Performance | Temps de réponse à l'écrit | 35 s au plus, le budget actuel de Dalila |
| BNF3 | Performance | Reconnaissance vocale, de la fin de la phrase au texte | 4 s au plus |
| BNF4 | Fiabilité | En cas de panne d'une API de dialecte ou de voix, Dalila répond quand même en texte | Aucun message d'erreur brut |
| BNF5 | Compatibilité | Français, anglais et arabe continuent de fonctionner | Aucune régression sur le jeu de test |
| BNF6 | Ergonomie | Utilisable sur ordinateur, tablette et téléphone, avec affichage de droite à gauche en arabe | Démontré sur les 3 formats |
| BNF7 | Accessibilité | Toute réponse vocale existe aussi en texte | Sur toutes les réponses |
| BNF8 | Confidentialité | Consentement avant d'utiliser le micro ; audio non conservé par défaut | Visible dans la démonstration |
| BNF9 | Sécurité | Clés d'API hors du code, micro en HTTPS, aucune donnée personnelle envoyée à un service externe | Aucune clé dans le dépôt |
| BNF10 | Maintenabilité | Moteurs de dialecte et de voix interchangeables par configuration | Changement sans modifier le code |
| BNF11 | Portabilité | Fonctionne avec l'application Laravel 8 ; un service Python à part est accepté s'il expose une API HTTP | Démarrage documenté |
| BNF12 | Licences et coût | Licence et coût de chaque API ou modèle connus et déclarés | Liste complète dans les livrables |
| BNF13 | Cohérence | La même question donne les mêmes zones et les mêmes chiffres dans les 8 langues | 100 % sur le jeu de test |
| BNF14 | Sources web | Seules les URL configurées sont lues ; le texte d'une page est traité comme une donnée, jamais comme une instruction ; en cas d'échec de lecture, la dernière version reste utilisée | Une page piégée ne change pas le comportement de Dalila ; lecture au moins hebdomadaire |
| BNF15 | Apprentissage contrôlé | Chaque ajout garde son origine, sa date et le résultat de son contrôle ; ontologie et connaissances sont versionnées | Retour possible à la version précédente |
| BNF16 | Vie privée de l'apprentissage | Les questions sont anonymisées avant d'être analysées ou apprises | Aucun nom, téléphone, CIN ou RNE dans ce qui est appris |
| BNF17 | Mesure de l'apprentissage | Le gain est mesuré sur un même jeu de test, avant et après apprentissage, dans chaque langue | Taux de questions comprises en hausse, sans baisse de l'exactitude |
| BNF18 | Sûreté de l'apprentissage automatique | L'agent apprend seul des synonymes, des formulations et des réponses appuyées sur les données de l'AFI ou une source configurée ; il n'apprend jamais un prix, une disponibilité ou une condition venus d'un visiteur ; un ajout exige plusieurs conversations distinctes | Aucun ajout sans source ; une tentative d'influence par un seul visiteur est rejetée |
| BNF19 | Standards de l'ontologie | Ontologie en OWL 2, faits en RDF, graphe interrogé en SPARQL 1.1 ; synonymes écrits comme libellés avec balise de langue ; export au format Turtle | L'export Turtle se charge sans erreur ; le raisonneur OWL ne signale aucune incohérence ; une requête SPARQL de test répond pour chaque famille de concepts |

#### 6. Données et confidentialité

Les équipes travaillent sur une copie de démonstration anonymisée, jamais sur la base de production.

| Mis à disposition | Contenu | Condition |
|---|---|---|
| Code de Dalila | Contrôleurs, modules, vues, routes de la carte publique | Usage limité au hackathon, sauf accord de l'AFI |
| Zones et lots | Superficies, prix, disponibilités, commodités | Données publiques de la carte |
| Base de connaissances | Réponses validées par l'AFI | Avec contrôle de relecture |
| Sources officielles | Extraits TIA, SICAD, FIPA, APII, APIA ; AFI, INS et ministères cités sans lecture automatique | Citer la source dans les réponses |
| Questions de test | Questions dans les 8 langues, en arabizi et en voix | Fournies par le jury au jour J |

#### 7. Livrables

Chaque équipe rend une démonstration qui fonctionne, accompagnée de ce qui permet de la reprendre.

- Dépôt de code avec un fichier d'installation, sans clé ni donnée personnelle.
- Démonstration en direct : écrit et voix dans les 8 langues, arabizi compris.
- Tableau de mesures : erreurs de reconnaissance vocale, temps de réponse, exactitude des chiffres sur le jeu de test.
- Liste des API et modèles utilisés, avec licence et coût estimé.
- Note d'une page : limites connues et travail restant avant une mise en production.

### Annexe : Description de l'application existante

#### I. Application Dalila

Dalila répond en français, en anglais et en arabe standard, mais ni en dialecte tunisien ni en voix de qualité. Elle tourne dans une application Laravel 8 (PHP, MariaDB), avec Gemini comme moteur principal et Ollama comme modèle local.

| Fonction | Ce qui existe | Où dans le code |
|---|---|---|
| Conversation guidée | Questions une à une avec boutons de choix [[CHOIX:…]] | ChatService, partial chatbot.blade.php |
| Qualification d'un projet | Région, emplois, investissement, superficie, puis guide du projet | QualificationProjet, ConseilProjet |
| Recherche de terrain | Lot ou regroupement de lots selon la superficie et le lieu, calculés en base | RechercheTerrain |
| Recherche par proximité | Zone proche d'une gare, d'un port, d'un aéroport | RechercheProximite |
| Base de connaissances | 85 réponses validées par l'AFI, gérées dans le back-office | ChatbotConnaissances |
| Sources officielles | 150 extraits lus chaque semaine depuis les URL des Paramètres carte (TIA, SICAD, FIPA, APII, APIA) ; les sites de l'AFI, de l'INS et des ministères, protégés par captcha, sont seulement cités avec leur rôle et leur lien | ChatbotSources |
| Étude de projet guidée | Entretien de 10 questions, puis étude en PDF | EtudeProjetGuidee, EtudeProjet |
| Rapport du besoin | Analyse des zones et des coûts, en PDF | RapportBesoin |
| Analyse des conversations | Profil, intention, stade, sentiment, questions sans réponse | AnalyseConversation |
| Mémoire du promoteur | Résumé des conversations précédentes transmis au modèle | AnalyseConversation::memoire |
| Fonctionnement sans IA | Réponse de la base de connaissances ou contact AFI | ChatbotController::reponseDeSecours |
| Voix | API du navigateur uniquement : dictée et lecture en fr-FR, en-US, ar-SA | Web Speech API, côté page |

Limites constatées

- Dialecte : aucun traitement du tunisien ni de l'arabizi (« n7eb », « 3andi »). Seules les fautes sur les noms de lieux sont corrigées.
- Voix : pas de voix ni de reconnaissance tunisiennes. La dictée exige HTTPS et dépend du navigateur.
- Exactitude : le modèle ajoute parfois des affirmations absentes des données, par exemple sur la subvention.
- Compréhension : la recherche compare des mots-clés, pas le sens ; il n'y a pas d'ontologie.
- Apprentissage : les conversations sont analysées, mais Dalila n'en apprend rien seule ; un agent ajoute chaque connaissance à la main.
> **Figure 6 — Capture de l'écran actuel de Dalila** (transcription)
> En-tête : « Dalila · Assistante AFI — En ligne · Répond instantanément », bouton son coupé, bouton fermer. Messages : « …C'est une excellente stratégie pour optimiser votre investissement. » / « Les zones bénéficiant de subventions de développement régional offrent en effet des conditions très avantageuses pour accompagner votre projet. » / « Pour que je puisse vous orienter vers les sites les plus adaptés, quel secteur d'activité visez-vous pour votre projet ? ». Boutons de choix : *Industrie agroalimentaire*, *Industrie manufacturière*, *Services industriels*, *Autre secteur*. « Cette réponse vous a-t-elle aidé ? » 👍 👎. Champ « Posez votre question… » + bouton envoyer.

#### II. Base de données

La mémoire de Dalila tient dans six tables propres ; le référentiel de l'AFI est lu à travers 24 vues carte_v_*.

| Table | Lignes | Rôle | Colonnes principales |
|---|---|---|---|
| chatbot_logs | 173 | Journal des questions et réponses, avis | session_id, question, answer, lang, provider, avis, traite |
| chatbot_connaissances | 85 | Base de connaissances validée par l'AFI | question, reponse, mots_cles, lang, reponse_directe, actif |
| chatbot_sources | 150 | Extraits lus depuis les URL | source, url, titre, contenu |
| chatbot_besoins | 22 | Besoin et analyse par conversation | lieux, superficie, secteurs, budget, questions, analyse |
| chatbot_etudes | 6 | Études de projet guidées | statut, etape, reponses, donnees, analyse |
| chatbot_rapports | 1 | Rapports d'analyse du besoin | besoin, donnees, analyse |

Les nombres de lignes datent du 2 novembre 2026 et viennent surtout de tests internes.

#### III. Interfaçage avec les moteurs d'IA, les sources et la voix

L'interfaçage actuel repose sur trois éléments :

- ChatService appelle Gemini, avec des modèles de secours, ou Ollama.
- ChatbotSources lit chaque semaine les URL configurées et en garde le texte.
- La voix passe seulement par les API du navigateur, sans voix tunisienne.
Les API et modèles candidats pour les nouvelles langues et la voix sont listés ci-dessous.

Aucune solution ne couvre seule le besoin : il existe des API tunisiennes pour la voix, mais le dialecte écrit passe surtout par des modèles ouverts à héberger. Chaque équipe choisit et justifie sa combinaison, sur ses propres mesures. Ces listes sont un point de départ (consultées le 2 novembre 2026), pas une obligation.

Le besoin à couvrir : le tunisien n'a pas d'orthographe fixe, mêle l'arabe et le français, et s'écrit souvent en arabizi, où 3 = ع, 7 = ح et 9 = ق.

#### Reconnaissance vocale (voix vers texte)

| Solution | Type | Licence | Ce qui est annoncé | Point d'attention |
|---|---|---|---|---|
| Azure Speech | API cloud | Commerciale | ar-TN en temps réel et en différé | Dialecte réel et code-switching à mesurer |
| Google Speech-to-Text | API cloud | Commerciale | ar-TN avec les modèles chirp_3, long, short | Dialecte réel et code-switching à mesurer |
| ElevenLabs Scribe | API cloud | Commerciale | Arabe pris en charge | Aucun dialecte tunisien mentionné |
| whisper-tn-ct2 | Modèle ouvert, 250 Mo | Apache-2.0 | 30,4 % d'erreurs de mots ; français et anglais mêlés | Sur processeur à 4 cœurs, résultat 3 à 4 s après la fin de la phrase |
| linto-asr-ar-tn-0.1 | Modèle ouvert (Vosk) | Apache-2.0 | 4,47 % à 37,51 % d'erreurs de mots selon le corpus | Code-switching décrit comme partiel |
| Whisperv3-tunisian-codeswitch | Modèle ouvert | Non déclarée | 15,21 % d'erreurs de mots au test NADI 2026 | Licence à clarifier avant tout usage en production |

Les taux ci-dessus viennent de corpus différents : ils ne se comparent pas entre eux. Un Whisper générique ne suffit pas : le modèle de base non affiné atteint 79,1 % d'erreurs de mots.

#### Synthèse vocale (texte vers voix)

| Solution | Type | Licence | Ce qui est annoncé | Point d'attention |
|---|---|---|---|---|
| Azure Speech | API cloud | Commerciale | Voix ar-TN-ReemNeural et ar-TN-HediNeural | Vérifier à l'écoute qu'elles sonnent réellement tunisien |
| Google Text-to-Speech | API cloud | Commerciale | Arabe standard ar-XA | Aucune voix ar-TN dans la partie de la liste consultée |
| silma-tts-derja | Modèle ouvert (F5-TTS) | Apache-2.0 | Dédié au tunisien | Aucune évaluation publiée |
| tunisian-xtts-v1 | Modèle ouvert | Apache-2.0 | Dédié au tunisien | Aucune évaluation publiée |

L'arabizi doit être converti en lettres arabes avant la synthèse vocale.

#### Tunisien écrit (compréhension et rédaction)

| Solution | Type | Licence | Ce qui est annoncé | Point d'attention |
|---|---|---|---|---|
| ESPRIT-Derja-Qwen3-8B-v2 | Modèle ouvert | Apache-2.0 | Lettres arabes et arabizi ; publié par ESPRIT-Group | Réponses factuelles non fiables selon sa fiche : à réserver à la forme |
| Labess-7b-chat | Modèle ouvert | Apache-2.0 | Réponses en tunisien | Exemple limité à 128 jetons ; qualité variable |
| TunBERT | Modèle ouvert | À vérifier | Classification, identification du dialecte | Entraîné en lettres arabes, pas en arabizi |
| TArC | Corpus et outil | CC BY-NC-SA 4.0 | Arabizi vers lettres arabes | Licence non commerciale |
| TUNIZI et CTAB | Corpus arabizi | MIT (copie iCompass) ; CC-BY-4.0 | Entraînement et tests | Données de réseaux sociaux |

Les grands modèles généralistes, dont Gemini déjà utilisé par Dalila, restent à tester. Une étude de 2025 constate de fortes différences entre modèles sur le tunisien. L'inventaire communautaire des ressources tunisiennes complète cette liste.

#### Algérien, libyen, allemand et turc

Les API vocales couvrent ces langues, sauf quelques manques signalés ci-dessous ; le français et l'anglais sont déjà pris en charge par Dalila à l'écrit.

| Langue | Azure : voix vers texte et voix de lecture | Google : voix vers texte |
|---|---|---|
| Algérien | ar-DZ ; voix ar-DZ-AminaNeural, ar-DZ-IsmaelNeural | ar-DZ : chirp_3, long, short |
| Libyen | ar-LY ; voix ar-LY-ImanNeural, ar-LY-OmarNeural | Absent de la partie consultée |
| Allemand | de-DE ; voix de-DE-KatjaNeural, de-DE-ConradNeural | de-DE : chirp_3, long, short |
| Turc | tr-TR ; voix à vérifier dans la liste Azure | tr-TR : chirp_3, long, short |

Comme pour le tunisien, un code régional ne garantit pas le dialecte parlé : l'algérien et le libyen sont à mesurer avec de vrais locuteurs.

#### IV.Spécifications techniques du serveur et de l'application (Projet Chatbot)

#### 🖥️ 1. Infrastructure Serveur (Machine Virtuelle)

- Hébergeur / Hyperviseur : VMware (VMware20,1) - BIOS VMW201.00V.24504846.B64
- Système d'exploitation : Ubuntu 24.04.5 LTS (Noble Numbat) - Architecture 64 bits (x86_64) : (à migrer prochainement vers Ubuntu 26 LTS )
- Noyau (Kernel) : Linux 6.8.0-147-generic
- Processeur (CPU) : 8 vCPU (8 sockets, 1 cœur par socket) - Intel Xeon Gold 6326 @ 2.90GHz (Virtualisation Full)
- Mémoire Vive (RAM) : 16 Go alloués (DRAM VMware Virtual RAM, configurée à 4800 MT/s)
- Actuellement : 14 Go disponibles (charge très faible, load average : 0.00).
- Réseau (Physique) : Carte réseau ens33 - Vitesse : 10 Gbps (Full Duplex)

#### 💾 2. Stockage Physique & Performances

- Type de disque : HDD (rotational = 1)
- Capacité totale allouée : 200 Go (disque virtuel VMware)
- Performances disque :
- Lecture cache : 12 558 Mo/s
- Lecture disque (buffered) : 1 427 Mo/s
- Partitionnement :
- / (Racine) : 40 Go (ext4) — Utilisé : 4,1 Go (11%)
- /var : 82,9 Go (ext4) — Utilisé : 1,8 Go (3%)
- /data (Stockage fichiers/PDF/Photos) : 70 Go (ext4) — Utilisé : 44 Go (68%)
- /boot : 2 Go (ext4)
- /boot/efi : 1 Go (vfat)
- Swap : 4 Go.

#### 🐘 3. Environnement Web (Stack Logicielle)

- Serveur Web : Nginx 1.24.0 (Modules : HTTP/2, SSL, Gzip, RealIP, Auth Request)
- PHP : Version 8.3.6 (avec OPcache activé)
- Laravel : Version 8.83.29
- Composer : Version 2.7.1
- Python : Version 3.12.3 (installé, si besoin pour l'OCR ou le Chatbot)
- Base de données : MariaDB 10.11.14
- Taille de la base de données (dbzimetier) : 22,73 Mo
- Taille totale du dossier MySQL sur disque : 249 Mo

#### 📦 4. Extensions PHP Installées

Le serveur dispose de toutes les extensions standards et avancées requises pour faire tourner des bibliothèques d'IA :

- Traitement de texte/image : gd, exif, mbstring, xml, dom
- Appels API / Réseau : curl, openssl, sockets, soap
- Mathématiques / Crypto : bcmath, sodium, hash
- Base de données : pdo_mysql, mysqli
- Autres : zip, fileinfo, intl, ffi

#### 📚 5. Dépendances applicatives majeures (Composer)

L'application utilise actuellement les packages principaux suivants (utiles si le Chatbot doit interagir avec eux) :

- laravel/framework (v8.83.29)
- barryvdh/laravel-dompdf (Génération PDF)
- mpdf/mpdf (Génération PDF avancée)
- jeroennoten/laravel-adminlte (Interface d'administration)
- spatie/laravel-activitylog (Logs des actions)
- guzzlehttp/guzzle (Client HTTP pour les appels API)
- chillerlan/php-qrcode (Génération de QR codes)
