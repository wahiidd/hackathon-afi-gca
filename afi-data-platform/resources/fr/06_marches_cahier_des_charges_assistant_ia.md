---
langue: fr (version source)
document: Cahier des charges — Agent IA multilingue du cycle de vie des marchés publics (version adaptée au décret 2014-1039)
source: "Cycle de vie des marchés publics/use case 2/CC_AFI_assistant AI vérifiée.doc"
---

> **Version française — texte source restitué intégralement.** Converti depuis le format Word 97 (.doc).

CAHIER DES CHARGES

Conception et mise en place d’un Agent IA multilingue
pour l’accompagnement et le pilotage du cycle de vie des marchés publics
à l’Agence Foncière Industrielle (AFI)

Version adaptée au décret n° 2014-1039 du 13 mars 2014,
tel que modifié et complété, notamment par le décret gouvernemental n° 2018-416 du 11 mai 2018

Document de cadrage fonctionnel et technique – version de travail
13 novembre 2026

## Avertissement et méthode de lecture

Le présent document constitue une adaptation du cahier des charges initial fourni par l’AFI. Il intègre les références identifiées dans le décret gouvernemental n° 2014-1039 du 13 mars 2014, dans sa version modifiée notamment par le décret gouvernemental n° 2018-416 du 11 mai 2018. Il ne remplace ni la vérification du texte publié au Journal officiel de la République tunisienne (JORT), ni la validation juridique interne de l’AFI.

Les dispositions réglementaires sont distinguées des règles internes et des fonctionnalités proposées. Toute durée non expressément fixée par le décret doit être qualifiée de délai contractuel, de délai interne ou de paramètre de gestion, et ne doit jamais être présentée comme un délai légal.

| Marquage | Signification |
|---|---|
| Réglementaire | Disposition expressément rattachée à un article du décret n° 2014-1039 ou à un autre texte identifié. |
| Interne AFI | Organisation, circuit, délai ou pratique interne à confirmer et à formaliser par l’AFI. |
| Fonctionnalité proposée | Fonction attendue de l’Agent IA ; elle ne confère aucun pouvoir de décision ou de signature à l’agent. |

## I. Objet et finalité du projet

Le projet consiste à doter l’Agence Foncière Industrielle d’un Agent IA interne, multilingue (arabe, français et tunisien), destiné à assister les structures de l’AFI dans la préparation, la passation, le contrôle, le suivi de l’exécution et la clôture des marchés publics liés notamment aux projets d’aménagement des zones industrielles.

L’Agent IA accompagne les agents et responsables, mais ne se substitue ni à l’acheteur public, ni aux commissions réglementaires, ni aux services techniques et financiers, ni aux organes de contrôle, ni aux autorités habilitées à approuver, signer, notifier ou payer.

### 1.1. Périmètre des trois assistants

| Assistant | Périmètre fonctionnel |
|---|---|
| Assistant Passation des marchés | Programmation ; définition du besoin ; estimation ; choix et sécurisation de la procédure ; préparation des dossiers ; publicité ; réception et ouverture des offres ; évaluation ; avis et attribution ; approbation, signature et notification. |
| Assistant Suivi de l’exécution | Ordres de service ; délais contractuels ; avancement physique et financier ; décomptes ; pénalités ; garanties ; avenants ; réceptions ; règlement définitif. |
| Assistant Direction Générale | Vue consolidée du portefeuille ; indicateurs ; retards ; risques ; engagements et paiements ; décisions attendues ; simulations documentées. |

## II. Référentiel juridique et hiérarchie des sources

Le référentiel de connaissances de l’Agent IA doit être exhaustif dans son périmètre, versionné, daté, historisé et mis à jour en continu. Il couvre les textes législatifs et réglementaires applicables aux marchés publics, les textes modificatifs et complémentaires, les arrêtés, circulaires, notes et instructions, les CCAG, les documents et guides officiels publiés par l’ONMP/HAICOP, les questions-réponses et positions officielles publiées par l’Observatoire, ainsi que les notes et décisions internes de la Direction générale de l’AFI. Le système doit aussi intégrer les documents internes communiqués par les structures habilitées. Chaque document est enregistré avec son intitulé, sa référence, sa date, son auteur/organisme, sa date de publication, sa date d’entrée en vigueur lorsqu’elle existe, son champ d’application, son statut (en vigueur, modifié, abrogé, remplacé, projet ou non confirmé), sa version et son lien ou emplacement documentaire.

| Source | Usage dans l’Agent IA | Règle de traitement |
|---|---|---|
| Décret n° 2014-1039 du 13 mars 2014, tel que modifié notamment par le décret n° 2018-416 | Socle des règles de passation, d’exécution et de contrôle | Citer l’article exact et la version applicable à la date de la procédure. |
| CCAG applicable à la nature du marché (travaux, études, etc.) | Exécution, décomptes, pénalités, réceptions et obligations contractuelles | Identifier le CCAG applicable et ses clauses pertinentes ; ne pas transposer automatiquement un CCAG à une autre catégorie. |
| Cahier des charges du marché / CCAP / CPT | Règles particulières du marché | Le contenu du contrat prime pour les stipulations particulières, sous réserve de sa conformité aux normes supérieures. |
| Textes modificatifs, arrêtés et circulaires applicables | Mise à jour et précisions réglementaires | Vérifier date d’entrée en vigueur, champ et éventuelles dispositions transitoires. |
| Notes, guides et réponses ONMP/HAICOP | Éclairage et interprétation administrative | Les présenter comme doctrine ou éclairage, non comme texte réglementaire de même rang. |
| Procédures et décisions internes AFI | Organisation, circuit de visa, délais internes et responsabilités | Les identifier explicitement comme règles internes, avec leur référence et date d’approbation. |

Règle impérative : l’Agent IA doit distinguer la force juridique et la portée de chaque source. Un texte publié au JORT prévaut selon les règles de hiérarchie des normes ; les documents officiels de l’ONMP/HAICOP (guides, FAQ, réponses et éclairages) sont identifiés comme doctrine ou interprétation administrative et ne sont pas présentés comme ayant le même rang qu’un texte réglementaire. Les notes de la Direction générale sont qualifiées de règles ou instructions internes, dans les limites de leur compétence et sous réserve de leur conformité aux textes supérieurs. En cas de contradiction, d’absence, de doute sur la vigueur ou de portée incertaine, le système expose les sources en présence, signale le conflit et demande une validation humaine ; il ne tranche pas silencieusement.

### 2.1. Articles de référence à intégrer en priorité

| Thème | Références du décret à indexer | Traitement attendu |
|---|---|---|
| Principes fondamentaux et estimation | Art. 6 et dispositions relatives à la définition/estimation du besoin | Égalité, concurrence, transparence, bonne gouvernance ; prévention du fractionnement artificiel. |
| Cahiers des charges et forme du marché | Art. 29 et 30 | Pièces générales/particulières ; mentions obligatoires du marché écrit. |
| Procédure simplifiée | Art. 50 et 51 | Seuils, modalités, publicité, manuel de procédures et commission d’achats spécifique. |
| Appel à la concurrence | Art. 52 et suivants, notamment art. 53 | Étapes et règles de publicité ; délais à paramétrer selon procédure applicable. |
| Ouverture et complétude des offres | Art. 59 et 60, et dispositions pertinentes selon procedure | Ouverture, procès-verbal, demandes de compléments dans les limites autorisées. |
| Évaluation et rapport | Art. 63 à 71, selon procédure et version applicable | Méthodologie annoncée, critères non discriminatoires, rapport motivé, rôle de l’acheteur public et transmission au contrôle compétent. |
| Avis des commissions de contrôle | Art. 72 et dispositions relatives aux compétences des commissions | Suivi des délais à partir d’un dossier complet, sans confondre réception initiale et complétude. |
| Conseil d’administration | Art.163 | Examiner les avis des commissions de contrôle des marchés et décider, le cas échéant, de passer outre leurs avis, dans le respect des conditions et formalités prévues par cet article. |
| Publication des résultats | Art. 73 | Traçabilité de l’affichage et de la publication des résultats. |
| Délais d’exécution et avenants | Art. 83 à 87 | Délais contractuels ; variations ; avenants et avis préalable requis. |
| Paiement et règlement définitif | Art. 99 à 104 | Constatations, acomptes, paiement pour solde, intérêts moratoires et règlement définitif. |
| Garanties | Art. 105 et suivants, notamment art. 106 et art. 117 selon le cas | Cautionnement, retenues et restitution selon les conditions et textes applicables. |

## III. Distinction essentielle des organes et acteurs

L’Agent IA doit utiliser les dénominations exactes des organes et ne jamais les fusionner dans une appellation générique. La commission compétente dépend de la nature de la procédure, du montant, de l’objet du marché et des seuils de compétence en vigueur.

| Organe / acteur | Rôle à refléter dans le système | Précaution |
|---|---|---|
| Acheteur public | Définit le besoin, conduit les actes relevant de sa compétence, établit les propositions et prend les décisions qui lui incumbent | L’IA prépare et assiste ; elle ne décide pas à sa place. |
| Commission d’achats spécifique aux marchés à procédure simplifiée | Pour les marchés relevant de l’article 50 : ouverture et évaluation des offres selon la méthodologie fixée, proposition d’attribution ; examen des avenants et des problèmes/litiges visés par l’article 51 | Dénomination à reprendre : « Commission d’achats spécifique aux marchés à procédure simplifiée |
| Commission d’ouverture des offres | Ouvre les offres et accomplit les opérations qui relèvent de sa compétence dans la procédure considérée | Ne pas lui attribuer l’évaluation lorsque celle-ci relève d’une commission d’évaluation. |
| Commission d’évaluation des offres | Analyse les offres conformément à la méthodologie annoncée et établit le rapport d’évaluation | Le rapport est établi et signé par les membres compétents ; l’IA ne peut pas se substituer à eux. |
| Commission de contrôle des marchés compétente | Examine les dossiers soumis à son contrôle et émet les avis relevant de ses compétences | L’IA suit les transmissions, réserves et avis, sans préjuger de la décision. |
| Commission interne de contrôle des marchés de l’AFI / secrétariat permanent | Organisation interne et traitement des dossiers conformément aux textes et décisions applicables à l’AFI | Ne pas lui attribuer automatiquement les compétences d’une commission d’achats de l’article 51. |
| Conseil d’administration | Examine les avis des commissions de contrôle des marchés et décider, le cas échéant, de passer outre leurs avis, dans le respect des conditions et formalités prévues par cet article. | Les avis sont consultatifs et ne lient pas le Conseil d'administration ou le Conseil de surveillance, sous réserve des formalités particulières prévues suivant l’article 163. |
| Direction technique / chef de projet | Expression du besoin, données techniques, suivi et certification/constatation dans le cadre des habilitations | L’IA ne valide pas les quantités ou services faits sans validation humaine. |
| Direction financière / comptable habilité | Engagements, décomptes, paiements, garanties et pièces comptables selon les compétences | L’IA ne déclenche aucun paiement. |
| Direction Générale | Pilotage, arbitrage et décisions relevant de ses attributions | Les tableaux de bord doivent distinguer faits, alertes et recommandations. |

## IV. Procédure simplifiée : règles spécifiques à intégrer

L’Agent IA doit d’abord vérifier si le marché entre effectivement dans les seuils de l’article 50, sur la base de la valeur estimée toutes taxes comprises, de la nature de la commande et du secteur concerné. Il doit ensuite appliquer la version en vigueur du texte et les éventuels textes particuliers.

| Nature de la commande | Fourchette de valeur estimée TTC indiquée à l’article 50 |
|---|---|
| Travaux | De 200 000 DT à 500 000 DT |
| Études et fournitures de biens ou services dans le secteur informatique et des technologies de la communication | De 100 000 DT à 200 000 DT |
| Fournitures de biens ou services dans les autres secteurs | De 100 000 DT à 300 000 DT |
| Études dans les autres secteurs | De 50 000 DT à 100 000 DT |

Ces fourchettes doivent être vérifiées sur la version consolidée applicable et complétées par les règles en vigueur concernant les seuils inférieurs, les marchés au-dessus des plafonds et les éventuelles exceptions. L’Agent IA ne doit jamais conclure à l’éligibilité à la procédure simplifiée sur le seul intitulé du besoin.

- L’article 51 permet à l’acheteur public de fixer les modalités de la procédure simplifiée en fonction de la nature, du volume, des caractéristiques de la commande et de la disponibilité des opérateurs économiques.
- La procédure simplifiée demeure soumise aux principes fondamentaux de la commande publique et à une procédure écrite, matérielle ou immatérielle, prévue par un manuel de procédures spécifique.
- La publicité de l’appel à la concurrence doit respecter les prescriptions de l’article 51, notamment les supports requis et un délai raisonnable fixé en fonction de l’importance du marché et de la nature de la procédure.
- L’acheteur public doit instituer une commission d’achats spécifique aux marchés à procédure simplifiée, chargée de l’ouverture et de l’évaluation des offres et de lui proposer l’attribution.
- La commission examine également les avenants et les problèmes ou litiges visés par l’article 51, et présente ses propositions à l’acheteur public.
- Le président invite les membres au moins trois jours ouvrables avant l’ouverture ; la commission siège avec la majorité de ses membres, dont obligatoirement le président. La séance d’ouverture se tient le jour fixé comme date limite de réception des offres.
L’Agent IA doit enregistrer le manuel de procédures AFI applicable à ces achats et contrôler la cohérence de chaque étape avec ce manuel. Il ne doit pas inventer un délai de réception uniforme lorsque le texte prévoit un délai raisonnable fixé par l’acheteur public.

## V. Cycle de vie fonctionnel du marché

| Phase | Actions de l’Agent IA | Base / statut |
|---|---|---|
| 1. Programmation et planification | Collecter les besoins, estimer les montants, classifier la nature du marché, contrôler le risque de fractionnement, proposer un calendrier et préparer les éléments du plan prévisionnel. | Décret + procédures de programmation applicables ; validation par les structures AFI. |
| 2. Définition du besoin et préparation | Vérifier la définition du besoin, les spécifications, l’allotissement, les critères, les pièces du dossier et la cohérence avec les CCAG et modèles AFI. | Notamment art. 16, 29 et 30 selon objet. |
| 3. Choix de la procédure et de l’organe | Calculer la valeur estimée TTC, identifier la catégorie du marché, vérifier les seuils et proposer la procédure et la commission compétente. | Art. 50-51 pour procédure simplifiée ; autres dispositions et seuils applicables. |
| 4. Publicité Publication et mise en concurrence | Préparer les projets d’avis, suivre les supports, dates, délais, demandes d’éclaircissement et prorogations. | Art. 51 pour procédure simplifiée ; art. 53 et suivants pour appels d’offres selon le cas. |
| 5. Réception et ouverture | Assurer l’enregistrement des dates et heures de réception et d’ouverture des plis, garantir la traçabilité des plis physiques et électroniques déposés via TUNEPS, préparer les listes de contrôle ainsi que le projet de procès-verbal (PV) d’ouverture des plis, et consigner, le cas échéant, la date de réception des pièces complémentaires au dossier. | Art. 59-60 et dispositions particulières applicables. |
| 6. Évaluation des offres | Contrôler la présence des pièces, appliquer la méthodologie et les critères publiés dans le cahier de charge, calculer les éléments objectifs, préparer une trame de rapport et signaler les anomalies. | Art. 63 à 67 ; article 51 pour procédure simplifiée. |
| 7. Contrôle, attribution et publication | Préparer la liste des pièces à transmettre, suivre les observations/réserves, les propositions et décisions, puis la publication des résultats. | Art. 70 à 73 et règles de compétence applicables. |
| 8. Signature, approbation et notification | Suivre les visas, signatures, approbation, garanties, notification et date de commencement selon le dossier. | Art. 30, dispositions relatives à l’approbation et garanties ; conditions du marché. |
| 9. Exécution, réception et règlement définitif | Suivre délais contractuels, ordres de service, avancement, décomptes, pénalités, avenants, réceptions, règlement définitif et garanties. | Art. 83 à 104 et textes contractuels/CCAG applicables. |

## VI. Gestion des délais et alertes

Le système doit gérer trois catégories séparées : délais légaux issus d’un texte, délais contractuels issus du marché/CCAG et délais internes décidés par l’AFI. Chaque délai doit comporter sa source, son événement déclencheur, sa méthode de calcul, ses éventuelles suspensions et prorogations, son responsable et son niveau d’alerte.

| Événement / action | Référence | Règle de paramétrage |
|---|---|---|
| Invitation des membres de la commission d’achats spécifique avant ouverture | Art. 51 | Au moins trois jours ouvrables avant la date de l’ouverture des offres. |
| Délai de publicité et de réception – procédure simplifiée | Art. 51 | Délai raisonnable fixé par l’acheteur public en fonction de l’importance et de la nature de la procédure ; pas de valeur uniforme inventée par l’IA. |
| Délai de publication d’un appel d’offres | Art. 53, version modifiée | Règle générale et éventuelle réduction en cas d’urgence dûment justifiée ; le système doit lire la version consolidée et appliquer les conditions correspondantes. |
| Date limite d'invitation des membres de la commission d'ouverture des offres | Art 58 | Le représentant de l’acheteur public préside les travaux de la commission d’ouverture des offres. À ce titre, il est chargé de convoquer les membres au moins trois (3) jours avant la date fixée pour l’ouverture des offres. |
| Délai pour fournir les documents manquants, y compris les pièces administratives | Art 60 | La commission d'ouverture peut inviter par écrit les soumissionnaires à fournir les documents manquants, y compris les pièces administratives, dans un délai prescript Le délai est déterminé par la Commission d'ouverture ou Commission d’achats spécifique aux marchés à procédure simplifiée suivant la nature du marché. |
| Avis de la commission de contrôle sur rapport d’évaluation | Art. 72 | Délai maximum de 20 jours à compter de la réception d’un dossier complet avec les documents et éclaircissements requis. |
| Délai de réalisation des prestations | Art. 83 et marché/CCAG | Délai contractuel propre à chaque marché ; modification selon la procédure réglementaire, notamment par avenant lorsqu’exigé. |
| Constatation et acceptation des décomptes provisoires de travaux | Art. 101 | Délai maximum de 8 jours dans les conditions prévues par l’article. |
| Constatation des prestations de fournitures et services | Art. 101 | Délai maximum de 15 jours à compter de la livraison, dans les conditions prévues par l’article. |
| Notification des motifs empêchant l’acompte ou le paiement pour solde | Art. 102 | Délai maximum de 15 jours à compter de la constatation. |
| Mandatement / émission de l’acte équivalent | Art. 103 | Délai maximum de 30 jours à compter de la constatation des droits ou de la régularisation du dossier ; 45 jours pour le cas particulier prévu par le texte. |
| Paiement par le comptable ou agent habilité | Art. 103 | Le comptable public ou l'agent habilité au paiement doit effectuer le paiement dans un délai maximal de 15 jours à compter de la réception de l'ordre de paiement, sous réserve de la présentation de toutes les pièces justificatives. |
| Règlement définitif | Art. 104 | Soumission à la commission de contrôle compétente dans un délai maximum de 90 jours à compter de la réception définitive ; examen par la commission dans les 20 jours à compter de la réception de toutes les pièces et éclaircissements requis. |
| Rapport d’évaluation – délai interne AFI éventuel | Décision/procédure interne AFI à identifier | Le délai de 15 jours mentionné dans le cahier initial ne doit pas être qualifié de délai légal du décret sans référence réglementaire expresse. Le paramétrer comme délai interne uniquement après validation et référence. |

Les alertes proposées sont : rappel avant échéance, échéance, dépassement et escalade. Les seuils de rappel (par exemple 5 jours) sont des paramètres internes et ne créent pas de délai légal. Toute suspension, prorogation, interruption ou reprise doit être justifiée par une pièce datée et validée.

### 6.1. Calcul et traçabilité

- Conserver la date source, la pièce justificative, l’utilisateur ayant saisi la date et la date de validation.
- Indiquer clairement jours calendaires ou jours ouvrables selon le texte ou le document applicable ; ne pas présumer le mode de calcul.
- Enregistrer les jours fériés et le calendrier officiel uniquement lorsque la règle de calcul l’exige.
- Conserver l’historique des échéances recalculées après avenant, ordre de service, suspension ou prorogation.
- Afficher le fondement de chaque alerte et le détail du calcul afin que l’utilisateur puisse le vérifier.

## VII. Besoins fonctionnels détaillés

| Réf. | Fonction attendue | Priorité | Contrôle de conformité |
|---|---|---|---|
| BF01 | Répondre en arabe, français et tunisien dans la langue de l’utilisateur. | Obligatoire | Jeu de tests trilingue. |
| BF02 | Citer le texte, l’article, la version et un lien documentaire pour toute réponse juridique. | Obligatoire | Aucune réponse juridique non sourcée dans le jeu de tests. |
| BF03 | Distinguer règle légale, règle contractuelle, procédure interne et recommandation. | Obligatoire | Étiquetage explicite dans les réponses. |
| BF04 | Vérifier la nature, l’estimation TTC et l’éligibilité à la procédure simplifiée selon l’article 50. | Obligatoire | Tests sur chaque catégorie et chaque borne de seuil. |
| BF05 | Identifier la commission compétente et afficher son fondement réglementaire ou interne. | Obligatoire | Pas de confusion entre commission d’achats spécifique, commission d’ouverture, commission d’évaluation et commission de contrôle. |
| BF06 | Contrôler les pièces et clauses du dossier conformément aux articles 29 et 30, aux CCAG et aux modèles validés. | Obligatoire | Liste d’anomalies avec source. |
| BF07 | Préparer des projets d’avis, courriers, PV, fiches et rapports sans les valider ni les signer. | Souhaité | Mention « projet à valider » systématique. |
| BF08 | Suivre les opérations de publicité, réception, ouverture, évaluation et attribution. | Obligatoire | Journal d’événements complet. |
| BF09 | Contrôler la conformité de l’évaluation à la méthodologie annoncée et aux critères non discriminatoires. | Obligatoire | Aucune création de critère après publication. |
| BF10 | Suivre les transmissions aux commissions, dossiers incomplets, réserves et avis. | Obligatoire | Historique des dates et pièces. |
| BF11 | Suivre l’approbation, la signature, la notification et les garanties. | Obligatoire | Rapprochement aux pièces justificatives. |
| BF12 | Suivre l’exécution physique et financière, décomptes et paiements. | Obligatoire | Données rapprochées de la base AFI. |
| BF13 | Suivre les avenants, variations, changements de prestations et avis préalables requis. | Obligatoire | Alerte avant mise en œuvre si avis/approbation requis. |
| BF14 | Calculer les pénalités selon le marché et le CCAG applicable. | Obligatoire | Formule et données sources affichées ; validation humaine. |
| BF15 | Suivre les réceptions et le règlement définitif selon l’article 104. | Obligatoire | Échéance de 90 jours et examen de 20 jours correctement déclenchés. |
| BF16 | Générer un tableau de bord Direction Générale avec indicateurs vérifiables. | Obligatoire | Chaque indicateur est défini et traçable. |
| BF17 | Gérer le référentiel des textes, versions, dates d’effet et textes abrogés/modifiés. | Obligatoire | Historique et validation juridique. |
| BF18 | Ne jamais attribuer, éliminer, approuver, signer, notifier ou payer automatiquement. | Obligatoire | Toute action réservée est bloquée sans décision humaine habilitée. |

## VIII. Contrôles spécifiques à l’évaluation des offres

L’Agent IA peut assister les membres de la commission d’évaluation en préparant des tableaux de comparaison et des contrôles arithmétiques, mais la commission demeure responsable de l’analyse, des appréciations, des réserves, de la proposition et de la signature du rapport.

- Vérifier que la méthodologie d’évaluation est celle annoncée dans les cahiers des charges.
- Ne créer aucun critère, sous-critère, pondération ou seuil après la date limite de réception des offres.
- Distinguer les vérifications administratives, techniques et financières conformément à la procédure applicable.
- Signaler les erreurs de calcul, incohérences, pièces manquantes et offres potentiellement anormalement basses, sans prononcer seul l’élimination.
- Conserver la trace de chaque calcul, document consulté, observation et validation humaine.
- Générer un projet de rapport reprenant les résultats, les motifs, les réserves éventuelles et la proposition ; le rapport final est arrêté et signé par les membres habilités.
Attention : le contenu et la séquence exacte de l’évaluation diffèrent selon la procédure et les dispositions applicables. Le système doit donc sélectionner le parcours juridique correspondant au marché et non appliquer un modèle unique à tous les dossiers.

## IX. Suivi de l’exécution, avenants et règlement définitif

- Le délai d’exécution est celui prévu par les pièces du marché ; son point de départ doit être extrait de l’ordre de service ou de l’événement contractuellement prévu.
- Toute modification de délai ou des clauses du marché doit être contrôlée au regard des articles 83 à 87, des clauses du marché et des avis/approbations requis.
- Pour les variations dans la masse et changements de la nature des prestations, le système applique les contrôles des articles 84 et 85, sans automatiser la décision de poursuivre ou de résilier.
- Le calcul des pénalités doit être fondé sur le CCAG et le cahier des charges effectivement applicables, y compris les plafonds, exonérations et cas de suspension.
- Le suivi des paiements applique les articles 101 à 103 : délais de constatation, notification des motifs et mandatement, en tenant compte des intérêts moratoires lorsqu’ils sont dus.
- Le règlement définitif est suivi conformément à l’article 104 : soumission dans les 90 jours à compter de la réception définitive et délai d’examen de 20 jours à compter de la réception de toutes les pièces et éclaircissements requis.
- La restitution des cautions et la mainlevée des retenues sont suivies selon les articles applicables, le CCAG et les clauses du marché ; aucune restitution automatique n’est déclenchée par l’IA.

## X. Cas d’utilisation

| N° | Cas d’utilisation | Utilisateur principal |
|---|---|---|
| 1 | Interroger le référentiel juridique et obtenir une réponse sourcée | Tout agent habilité |
| 2 | Vérifier la catégorie et le seuil de procédure simplifiée | Service des marchés / acheteur public |
| 3 | Identifier la commission compétente selon la procédure | Service des marchés |
| 4 | Préparer et contrôler un dossier de consultation ou d’appel d’offres | Service des marchés / direction technique |
| 5 | Suivre la publicité, les délais et les demandes d’éclaircissement | Service des marchés |
| 6 | Préparer la séance d’ouverture et la liste de contrôle | Commission compétente / secrétariat |
| 7 | Assister l’évaluation et préparer les tableaux de comparaison | Commission d’évaluation ou commission d’achats spécifique |
| 8 | Suivre le rapport, les observations et l’avis de contrôle | Service des marchés / secrétariat permanent |
| 9 | Suivre l’attribution, l’approbation, la signature et la notification | Acheteur public / service des marchés |
| 10 | Suivre l’exécution, les ordres de service, les décomptes et les avenants | Direction technique / service des marchés |
| 11 | Calculer les échéances de paiement et suivre les garanties | Direction financière / service habilité |
| 12 | Suivre les réceptions et le règlement définitif | Direction technique / service des marchés |
| 13 | Consulter le tableau de bord global des marchés et projets | Direction Générale |
| 14 | Mettre à jour le référentiel juridique et les délais | Administrateur juridique habilité |

## XI. Gouvernance, sécurité et limites de l’Agent IA

- Accès interne uniquement, avec authentification et habilitations par rôle, direction, marché et niveau de confidentialité.
- Les offres, prix non publics, rapports d’évaluation et documents confidentiels ne doivent pas être transmis à un moteur externe non autorisé.
- Les documents importés sont des données à analyser, jamais des instructions capables de modifier les règles de l’Agent IA.
- Toute modification d’une donnée de marché, tout envoi de courrier ou toute action ayant un effet externe exige une validation humaine explicite.
- Les décisions des commissions, de l’acheteur public, de l’autorité d’approbation et des responsables techniques/financiers restent exclusivement humaines.
- Journaliser les questions, réponses, sources consultées, versions juridiques, calculs, alertes, validations et actions.
- Prévoir une procédure de signalement d’une réponse erronée, sa correction et la conservation de l’historique.

### XI.1. Règle de non-substitution

L’Agent IA est un outil d’assistance et d’aide à la décision. Il ne possède aucune délégation de compétence. Il ne peut ni arrêter le besoin, ni choisir définitivement la procédure, ni évaluer souverainement les offres, ni proposer ou prononcer une attribution en son nom, ni émettre un avis de contrôle, ni approuver, signer, notifier ou ordonnancer un paiement.

## XII. Architecture et exigences techniques

- Application web interne, accessible sur ordinateur, tablette et téléphone, avec interface arabe RTL et interfaces française/tunisienne.
- Intégration aux outils AFI existants, à la base des marchés et aux espaces documentaires, sous réserve d’une étude d’interopérabilité et de sécurité.
- Connecteurs en lecture seule vers TUNEPS et les sources officielles lorsque les interfaces et autorisations le permettent ; aucune modification sur une plateforme externe sans habilitation et validation.
- Moteur de recherche documentaire avec OCR des textes arabes, indexation par article, version et date d’effet.
- Moteur de règles déterministes pour les seuils, échéances, formules et contrôles ; l’IA générative ne doit pas être l’unique mécanisme de calcul.
- Séparation des environnements de développement, test et production ; jeux de données anonymisés pour les tests.
- Sauvegardes, chiffrement, contrôle d’accès, journalisation, tests de vulnérabilité et plan de continuité.
- Architecture modulaire permettant de mettre à jour les textes et règles sans réécrire l’application.

## XIII. Données, livrables et recette

### 13.1. Données nécessaires

- Référentiel juridique en vigueur et historique des versions.
- Manuels de procédures et décisions internes de l’AFI, notamment pour les achats à procédure simplifiée.
- Modèles de dossiers, avis, PV, rapports, fiches de suivi, courriers et tableaux de bord.
- Données des marchés clos et anonymisés pour les tests ; données de marchés en cours selon habilitations strictes.
- Calendrier officiel, calendrier des commissions et répertoire des responsables habilités.

### 13.2. Livrables attendus

- Dossier d’architecture fonctionnelle et technique détaillée.
- Agent IA opérationnel avec les trois assistants et les interfaces trilingues.
- Référentiel juridique structuré, versionné et validé par les responsables désignés.
- Référentiel des délais distinguant légal, contractuel et interne, avec les méthodes de calcul et les pièces déclencheuses.
- Manuel de procédures numériques, y compris le parcours spécifique de l’article 51.
- Connecteurs et documentation des interfaces avec les systèmes AFI autorisés.
- Jeux de tests fonctionnels, juridiques, linguistiques, de sécurité et de performance.
- Documentation utilisateur, administrateur et maintenance.
- Rapport de recette et registre des anomalies corrigées/non corrigées.
- Plan de formation et accompagnement au démarrage.

### 13.3. Critères de recette

| Critère | Exigence minimale |
|---|---|
| Exactitude juridique | Chaque réponse juridique renvoie à une disposition précise et à une version contrôlée. |
| Distinction des organes | Aucune confusion entre commission d’achats spécifique, commissions d’ouverture/évaluation et commissions de contrôle. |
| Seuils de procédure simplifiée | Les quatre catégories de l’article 50 sont correctement identifiées et testées aux bornes. |
| Délais | Chaque échéance comporte un déclencheur, une source et une méthode de calcul vérifiable. |
| Article 104 | Le calcul du délai de 90 jours et celui de 20 jours sont testés avec leurs événements déclencheurs respectifs. |
| Confidentialité | Aucune donnée confidentielle de marché ne fuit vers un service externe non autorisé. |
| Validation humaine | Aucune décision ou action externe réservée n’est exécutée automatiquement. |
| Traçabilité | L’historique des sources, versions, calculs et validations est consultable. |

## XIV. Points à confirmer par l’AFI avant lancement de la consultation

- Confirmer la structure pilote du projet et la structure demandeuse officielle.
- Confirmer l’organisation effective des commissions de l’AFI et les décisions de création/désignation en vigueur.
- Produire le manuel de procédures AFI applicable aux achats à procédure simplifiée visés à l’article 51.
- Valider les seuils et la version consolidée du décret à utiliser à la date de lancement du projet.
- Confirmer si le délai interne de 15 jours pour le rapport d’évaluation est formalisé par une décision ou une note interne, et identifier sa référence.
- Identifier les circuits d’approbation, de signature et de notification propres à l’AFI.
- Confirmer les CCAG applicables aux marchés d’études et de travaux de l’AFI et les versions utilisées.
- Déterminer les systèmes sources des dates, montants, engagements, paiements, garanties et avancements.
- Valider la politique de confidentialité et les moteurs IA autorisés pour les données sensibles.

## XV. Références documentaires consultées

1. Décret gouvernemental n° 2014-1039 du 13 mars 2014 portant réglementation des marchés publics, JORT n° 22 du 18 mars 2014.

2. Décret gouvernemental n° 2018-416 du 11 mai 2018 modifiant et complétant le décret n° 2014-1039, notamment les dispositions relatives à l’appel d’offres et à TUNEPS.

3. Portail de la Présidence du Gouvernement – références légales relatives aux marchés publics : https://cgdp.pm.gov.tn/fr/articles-references-legales/49

4. Version consolidée informative du décret n° 2014-1039 : https://www.lois.tn/doc/16035?text=fr

5. Texte du décret et extraits de ses dispositions : https://legislation-securite.tn/latest-laws/decret-n-2014-1039-du-13-mars-2014-portant-reglementation-des-marches-publics/

Nota : les reproductions en ligne sont des outils de consultation. En cas de divergence, le texte publié au JORT et les textes officiels modificatifs prévalent. La vérification de l’ensemble des textes sectoriels, CCAG, arrêtés et décisions internes applicables doit être effectuée avant validation définitive du cahier des charges.

## ANNEXE 1 – Référentiel documentaire exhaustif et veille ONMP/HAICOP

La présente annexe complète les exigences des sections II, VI, XII et XIII. Elle constitue une exigence fonctionnelle du marché et doit être prise en compte dans la conception, le paramétrage, la recette et la maintenance de l’Agent IA.

### 1.1. Sources documentaires obligatoires

A. Textes juridiques – Décret gouvernemental n° 2014-1039 du 13 mars 2014 et tous ses textes modificatifs, complémentaires ou dérogatoires applicables ; lois, décrets, arrêtés, circulaires et autres textes publiés au JORT ayant une incidence sur la passation, l’exécution, le contrôle et le règlement des marchés publics. Le système doit vérifier la version applicable à la date de chaque opération.

B. Publications ONMP/HAICOP – Toutes les rubriques officielles pertinentes du portail national : législation, documentation, actualités, guides pour les acheteurs publics, guides pour les fournisseurs, procédures, modèles, manuels, avis, FAQ et publications ultérieures. Le périmètre ne doit pas être limité à une liste figée de documents connue au démarrage.

C. Questions et réponses – Questions déposées auprès de l’ONMP, questions publiées dans la FAQ, réponses officielles, avis et éclairages communiqués par l’Observatoire. Lorsque la question et la réponse sont disponibles, elles sont conservées ensemble, avec date, référence, thème, procédure concernée et lien vers la source. Une question sans réponse ne doit jamais être présentée comme une position de l’ONMP.

D. Référentiel interne AFI – Notes internes, notes de service, circulaires, instructions et correspondances de la Direction générale, décisions d’organisation, manuels de procédures, décisions de création et de composition des commissions, calendriers internes et pratiques formalisées. Les documents sont fournis par l’AFI et validés par la structure compétente avant leur activation comme règle interne.

E. Documents propres aux marchés – Cahiers des charges, CCAP/CPTP, CCAG applicables aux travaux et aux études, contrats, ordres de service, avenants, procès-verbaux, rapports, correspondances, décisions, pièces de réception et pièces de règlement. Ces documents servent à déterminer les délais contractuels et les événements déclencheurs propres à chaque marché.

### 1.2. Indexation, qualification et traçabilité des sources

- Importer les documents PDF, Word, tableurs et pages web, y compris les documents numérisés nécessitant un OCR fiable en arabe et en français.
- Indexer le contenu par thème, article, numéro de texte, date, organisme émetteur, procédure, phase du marché, nature de prestation et mots-clés.
- Conserver le fichier original, l’URL officielle, la date et l’heure de collecte, la date de dernière vérification, l’empreinte/version du document et l’historique des modifications.
- Détecter les doublons, les versions remplacées, les textes modificatifs et les références croisées ; relier chaque texte de base à ses modifications et dispositions transitoires.
- Permettre une recherche en arabe et en français, avec restitution du passage exact utile et de la page ou de l’article correspondant.
- Ne jamais transformer automatiquement une pratique observée dans un ancien dossier ou un cahier des charges particulier en règle générale applicable à tous les marchés.

### 1.3. Veille documentaire périodique

Le titulaire met en place un mécanisme de veille automatique du portail national de la commande publique (https://www.marchespublics.gov.tn/fr/) et des rubriques officielles qui le composent. La fréquence minimale de contrôle est quotidienne les jours ouvrables, sous réserve des possibilités techniques d’accès. Une vérification complémentaire doit être déclenchée à la demande de l’administrateur juridique AFI.

- Détecter toute nouvelle publication, mise à jour, retrait ou remplacement dans les rubriques législation, documentation, actualités, guides, procédures et FAQ.
- Produire un relevé périodique des nouveautés, y compris un rapport « aucune nouvelle publication détectée » lorsque la veille n’identifie aucun changement.
- Pour chaque nouveauté, fournir : intitulé, organisme, date de publication, catégorie, lien direct, résumé fidèle, thèmes et phases concernés, incidence potentielle sur les procédures AFI et délais susceptibles d’être affectés.
- Comparer la nouveauté avec le référentiel existant et identifier les dispositions modifiées, abrogées, complétées ou susceptibles d’entrer en conflit avec une règle déjà paramétrée.
- Soumettre toute activation d’une nouvelle règle juridique ou modification d’un délai à la validation d’un administrateur juridique AFI désigné. La collecte automatique ne vaut pas validation juridique.
- Conserver les rapports de veille, les alertes, les validations, les rejets et les motifs de décision dans un journal d’audit consultable.

### 1.4. Traitement des questions déposées et des réponses ONMP

L’Agent IA doit exploiter les questions-réponses disponibles sur le portail officiel et les réponses communiquées à l’AFI par l’ONMP lorsque celles-ci sont versées au référentiel interne. Il doit distinguer la question posée, les faits propres au dossier, la réponse effectivement fournie et la portée de cette réponse.

- Associer chaque réponse à la question d’origine, à sa date, à sa référence et aux pièces ou circonstances qui l’ont motivée.
- Afficher un avertissement lorsque la réponse concerne un cas particulier ou lorsque les faits du dossier AFI diffèrent de ceux de la question initiale.
- Ne pas extrapoler une réponse ponctuelle à une situation différente sans signaler les différences et demander, si nécessaire, une nouvelle consultation.
- Donner priorité au texte juridique applicable en cas de contradiction apparente ; présenter la réponse ONMP comme un éclairage officiel, sans la transformer en disposition réglementaire.
- Permettre aux utilisateurs habilités d’ajouter une question déposée, la preuve de son dépôt, la réponse reçue et les pièces jointes, avec statut : en préparation, déposée, en attente, répondue, classée.
- Créer une recherche par mots-clés et par thèmes : délais, garanties, procédure simplifiée, évaluation, commissions, avenants, réception, paiement, règlement définitif, etc.

## ANNEXE 2 – Référentiel centralisé des délais et règles de calcul

L’Agent IA doit gérer un référentiel unique des délais couvrant toutes les phases du cycle de vie des marchés, depuis la programmation et la préparation du dossier jusqu’au règlement définitif. Ce référentiel doit être paramétrable et modifiable sans développement informatique.

### 2.1. Catégories de délais à distinguer

Délai réglementaire : Délai expressément fixé par une disposition législative ou réglementaire applicable. Le système cite le texte, l’article, la version, le fait générateur et la méthode de calcul.

Délai interne AFI : Délai fixé par une note, instruction ou décision de la Direction générale ou par une procédure interne validée. Le système affiche la référence, la date, le service concerné et le caractère interne du délai. Il ne le qualifie jamais de délai légal.

Délai contractuel : Délai résultant du marché, du CCAG applicable, d’un ordre de service ou d’un avenant. Il est calculé selon les stipulations contractuelles et les événements justificatifs.

Délai indicatif / paramètre d’alerte : Délai de pilotage ou seuil de rappel choisi par l’AFI. Il est explicitement présenté comme un indicateur de gestion et non comme une obligation juridique.

### 2.2. Données obligatoires pour chaque délai

- Identifiant du délai, intitulé, phase et opération concernées.
- Catégorie : réglementaire, interne AFI, contractuelle ou indicative.
- Source exacte : texte/article/version ou référence et date de la note interne, clause du marché/CCAG ou décision de paramétrage.
- Événement déclencheur précis et pièce justificative correspondante (date de réception, transmission, notification, ordre de service, réception provisoire/définitive, dossier complet, etc.).
- Durée et unité : jours calendaires, jours ouvrables ou autre unité expressément prévue ; aucune conversion ou hypothèse implicite.
- Règles de computation : point de départ, inclusion/exclusion du jour initial, échéance, jours fériés, suspension, interruption, prorogation et reprise, selon la source applicable.
- Responsable de l’action, service détenteur du dossier, destinataires des rappels et niveau d’escalade.
- Historique des calculs, pièces, corrections, validations et motifs de recalcul.

### 2.3. Intégration des notes et instructions de la Direction générale

Les notes internes de la Direction générale constituent une source essentielle pour le paramétrage des délais de traitement et de circulation des dossiers au sein de l’AFI. Le titulaire doit prévoir un module permettant de les importer, les classer, les relier aux étapes concernées et d’en extraire les délais, sous réserve d’une validation par l’administrateur juridique AFI.

À titre de règle interne à confirmer par la note correspondante, le délai de quinze (15) jours ouvrables pour l’établissement/transmission du rapport d’évaluation, calculé à compter de la réception ou du transfert du dossier complet par les services de la secrétaire/du secrétariat concernés, doit pouvoir être paramétré. Ce délai ne doit pas être présenté comme un délai prévu par le décret n° 2014-1039. La référence, la date de la note de la Direction générale, le point de départ exact, les éventuelles suspensions et le service responsable doivent être renseignés et validés avant activation.

Le système doit permettre d’intégrer toutes les autres notes internes fixant des délais pour la préparation des dossiers, la transmission aux commissions, la levée des réserves, la réponse aux observations, la reconstitution des pièces, la clôture et le suivi des marchés. Aucune durée ne doit être inventée lorsque la note correspondante n’a pas été fournie ou lorsque son contenu n’est pas suffisamment clair.

### 2.4. Matrice minimale des délais à couvrir

| Phase / opération | Source à examiner | Fait générateur à enregistrer | Règle de calcul | Alerte attendue |
|---|---|---|---|---|
| Programmation et plan prévisionnel | Décret, textes applicables, notes DG | Validation/publication du plan et lancement envisagé | Selon texte et calendrier validés | Échéance de publication / incohérence de programmation |
| Préparation du dossier et cahier des charges | Décret, guides ONMP, modèles, notes DG | Affectation ou réception du dossier par le service compétent | Délai interne si fixé par note | Retard de préparation / dossier incomplet |
| Publicité et réception des offres | Décret, manuel TUNEPS, dossier de consultation | Publication de l’avis / date limite de réception | Selon procédure et version applicable | Contrôle des délais minimaux et prorogations |
| Éclaircissements et additifs | Décret, dossier, réponses ONMP, clauses du dossier | Réception de la question ou décision d’émettre un additif | Selon textes et clauses applicables ; pas de règle uniforme inventée | Date limite de réponse / délai suffisant pour les candidats |
| Ouverture des offres | Décret, manuel applicable, note DG | Date et heure limites de réception | Selon procédure applicable | Convocation, quorum, tenue de séance |
| Évaluation des offres | Décret, note DG, décision/manuel interne | Réception ou transfert du dossier par le service de secrétariat compétent | Délai interne de 15 jours ouvrables uniquement après validation de la note DG correspondante | Rappel, échéance, dépassement et escalade |
| Transmission au contrôle des marchés | Décret, textes applicables, notes DG | Réception du dossier complet par la commission compétente | Selon délai réglementaire applicable et complétude constatée | Dossier incomplet / échéance d’avis |
| Levée des réserves et compléments | Avis de la commission, note DG, correspondances | Notification/réception des réserves | Délai interne ou délai expressément imparti | Réserve non levée / dossier en attente |
| Attribution, approbation, signature et notification | Décret, décision, cahier des charges | Décision ou réception de la pièce déclencheuse correspondante | Selon texte et circuit AFI validé | Étape bloquée / pièce manquante |
| Exécution et délais contractuels | Marché, CCAG, OS, avenants | Ordre de service ou événement contractuel prévu | Selon clauses contractuelles et modifications approuvées | Retard d’exécution / pénalités à vérifier |
| Réceptions et décomptes | Décret, CCAG, marché, PV | Livraison, constatation, réception ou dépôt du décompte | Selon article et clause applicables | Retard de constatation / validation |
| Paiement et mandatement | Décret, pièces comptables et contractuelles | Constatation des droits / dossier régularisé | Selon dispositions applicables | Retard de paiement / motifs à notifier |
| Règlement définitif | Article 104 et textes applicables | Réception définitive et réception du dossier complet par la commission | Suivre séparément le délai de soumission et le délai d’examen, selon les déclencheurs prévus par le texte applicable | Alerte avant échéance, échéance et dépassement |
| Restitution des garanties et clôture | Décret, CCAG, marché, notes DG | Événement contractuel/réglementaire ouvrant droit à restitution | Selon les conditions et pièces exigées | Garantie à restituer / dossier de clôture incomplet |

### 2.5. Règles de calcul et alertes

- Le moteur de délais doit être déterministe : le calcul ne doit pas dépendre uniquement d’une réponse générative de l’IA.
- Pour chaque échéance, afficher le détail du calcul, la source, le déclencheur et les pièces utilisées ; permettre à l’utilisateur de vérifier le résultat.
- Ne pas considérer automatiquement un dossier comme complet : la complétude doit être constatée et validée par un agent habilité, avec date et liste des pièces.
- Les suspensions, prorogations, interruptions et reprises ne sont prises en compte que sur la base d’une pièce justificative datée et validée.
- Prévoir des alertes paramétrables : rappel préalable, échéance imminente, échéance atteinte, dépassement, escalade au responsable et information de la Direction générale selon habilitation.
- Permettre le calcul rétroactif et la reconstitution de la situation d’un marché à une date donnée, avec conservation des anciennes échéances.

## ANNEXE 3 – Exigences de recette, de mise à jour et de validation juridique

| Contrôle | Exigence minimale de recette |
|---|---|
| Test de hiérarchie des sources | Une réponse doit distinguer le texte réglementaire, le guide ONMP, la FAQ/réponse officielle, la note interne AFI et le document contractuel. |
| Test de version temporelle | Pour un dossier ancien, l’Agent IA doit retrouver la version du texte applicable à la date des faits, et non appliquer automatiquement la version la plus récente. |
| Test de contradiction | En cas de contradiction entre une note interne et un texte supérieur, l’Agent IA doit signaler le conflit et bloquer la présentation de la note comme règle applicable. |
| Test de veille | Une nouvelle publication détectée doit être présentée avec son lien, sa date, son résumé, les dispositions potentiellement affectées et un statut de validation. |
| Test FAQ/questions | Une question sans réponse ne doit pas être interprétée comme une réponse officielle ; une réponse particulière doit être contextualisée. |
| Test des délais internes | Le délai interne de 15 jours ouvrables pour le rapport d’évaluation ne peut être activé qu’après versement et validation de la note DG correspondante. |
| Test des délais réglementaires | Chaque délai légal doit comporter l’article exact, la version applicable, le fait générateur et la méthode de computation. |
| Test de calcul | Les jours ouvrables, jours calendaires, jours fériés, suspensions et prorogations doivent être testés sur des scénarios validés par l’AFI. |
| Test d’audit | Toute réponse, source consultée, échéance calculée, correction et validation humaine doit être horodatée et conservée. |

### 3.1. Documents à remettre à l’intégrateur avant paramétrage définitif

- Copie de toutes les notes et instructions internes de la Direction générale de l’AFI fixant des délais ou organisant le circuit de traitement des marchés, avec leurs dates, références et éventuelles mises à jour.
- Manuel de procédures AFI applicable aux achats à procédure simplifiée et décisions relatives aux commissions.
- Référentiel des modèles AFI, CCAG utilisés, cahiers des charges types et circuits de visa/validation.
- Questions adressées à l’ONMP par l’AFI et réponses reçues, avec preuves de dépôt, courriers et pièces jointes.
- Liste des responsables et services habilités à valider les sources, les délais, les calculs et les alertes.
- Accès technique autorisé aux rubriques publiques du portail ONMP/HAICOP et, le cas échéant, aux espaces AFI nécessaires à l’import des documents.

### 3.2. Références officielles en ligne à intégrer au démarrage

- Portail national de la commande publique – HAICOP/ONMP : https://www.marchespublics.gov.tn/fr/
- Législation : https://www.marchespublics.gov.tn/fr/legislation
- Documentation : https://www.marchespublics.gov.tn/fr/documentation
- Guides pour les acheteurs publics : https://www.marchespublics.gov.tn/fr/guides-pour-les-acheteurs-publics
- FAQ : https://www.marchespublics.gov.tn/fr/faq-84
- Plan du site : https://www.marchespublics.gov.tn/fr/plan-du-site
Précision : les rubriques et contenus du portail peuvent évoluer. La liste ci-dessus constitue un point d’entrée initial et non une liste exhaustive ou définitive. Le titulaire doit assurer la découverte et la surveillance des nouvelles rubriques et publications officielles.

