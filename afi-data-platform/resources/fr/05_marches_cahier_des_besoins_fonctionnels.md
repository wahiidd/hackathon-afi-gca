---
langue: fr (version source)
document: Cahier des besoins fonctionnels — Agent IA du cycle de vie des marchés publics
source: "Cycle de vie des marchés publics/CAHIER DES BESOINS FONCTIONNEL1  final.docx"
---

> **Version française — texte source restitué intégralement.** 

CAHIER DES BESOINS FONCTIONNELS

Développement d'un Agent IA d'assistance et de suivi du cycle de vie des marchés publics de l'AFI

Version : Novembre 2026

1. CONTEXTE ET OBJECTIFS DU PROJET

Dans le cadre de l'amélioration de la gestion des marchés publics et de la modernisation des procédures administratives, l'Agence Foncière Industrielle (AFI) envisage le développement d'un Agent d'Intelligence Artificielle (IA) destiné à accompagner ses structures dans les différentes étapes du cycle de vie des marchés publics.

La solution devra prendre la forme d'un Agent IA unique et centralisé, accessible à travers une interface commune et organisé en plusieurs modules fonctionnels spécialisés.

L'objectif principal est de faciliter le travail des agents, d'améliorer le respect des dispositions réglementaires et contractuelles, de renforcer le suivi des délais et d'assurer une meilleure traçabilité des opérations.

L'Agent IA devra notamment permettre de :

- Faciliter la préparation et la gestion des procédures de passation des marchés.
- Assister les utilisateurs dans la recherche et l'interprétation des textes réglementaires.
- Assurer le suivi administratif, financier et technique de l'exécution des marchés.
- Automatiser le calcul et le suivi des échéances et des alertes.
- Mettre à disposition des responsables des tableaux de bord et des indicateurs de pilotage.
- Centraliser les informations et les documents relatifs aux marchés publics.
2. ARCHITECTURE FONCTIONNELLE DE LA SOLUTION

La solution sera constituée d'un Agent IA principal unique, reposant sur une base de données et un référentiel documentaire communs.

Cet agent intégrera quatre modules fonctionnels complémentaires :

Module 1 : Assistance à la passation des marchés

Accompagnement des utilisateurs depuis la programmation annuelle jusqu'à la signature et à la notification du marché.

Module 2 : Suivi de l'exécution des marchés

Suivi de l'exécution administrative, technique et financière des contrats, depuis leur notification jusqu'à leur clôture.

Module 3 : Assistance juridique et réglementaire

Accès intelligent aux textes réglementaires, aux cahiers des clauses administratives générales et particulières, aux circulaires, aux guides officiels et aux procédures internes de l'AFI.

Module 4 : Pilotage, reporting et alertes

Production de tableaux de bord, suivi des indicateurs, identification des retards et génération d'alertes destinées aux utilisateurs et aux responsables.

Ces modules ne constituent pas des agents indépendants : ils représentent les différentes capacités fonctionnelles d'un même Agent IA et partagent les mêmes données, documents et historiques.

3. DESCRIPTION DES BESOINS FONCTIONNELS

3.1. Gestion de la programmation et de la passation des marchés

L'Agent IA devra permettre :

- L'enregistrement et le suivi du plan prévisionnel annuel des marchés.
- Le suivi des consultations et appels d'offres programmés, réalisés ou non programmés.
- La comparaison entre les dates prévisionnelles et les dates réelles.
- L'identification des besoins et des estimations financières.
- La proposition de la procédure applicable selon la nature et le montant du marché, conformément aux seuils réglementaires.
- La vérification des pièces constitutives des dossiers de consultation.
- La préparation de projets de documents : avis, lettres, procès-verbaux et rapports.
- Le suivi de la publication sur TUNEPS, des délais de remise des offres et des questions des soumissionnaires.
- L'assistance aux opérations d'ouverture et d'évaluation des offres.
- La préparation des tableaux comparatifs et la vérification des calculs.
- Le suivi des observations des commissions et des dossiers transmis aux commissions de contrôle.
- Le suivi de la validité des offres, de la signature et de l'enregistrement des marchés.
Les documents générés par l'Agent IA devront être considérés comme des projets soumis à la validation des responsables compétents.

3.2. Suivi de l'exécution des marchés

Après la signature et la notification du marché, l'Agent IA devra assurer le suivi des principales opérations d'exécution, notamment :

- La création d'une fiche de suivi pour chaque marché : référence, objet, titulaire, montant, durée et dates contractuelles.
- Le suivi des ordres de service de commencement, d'arrêt et de reprise.
- Le suivi des délais contractuels et de l'avancement des prestations ou des travaux.
- L'enregistrement et le suivi des décomptes, situations et paiements.
- Le calcul indicatif des pénalités de retard conformément aux clauses contractuelles, avec présentation de la formule utilisée.
- Le suivi des avenants et des modifications contractuelles.
- Le suivi des garanties provisoires, définitives et autres garanties prévues au marché.
- Le suivi des réceptions provisoires et définitives.
- Le suivi du règlement définitif et de la clôture administrative et financière du marché.
3.3. Assistance juridique et réglementaire

L'Agent IA devra intégrer un référentiel documentaire permettant de consulter et d'exploiter les principales sources applicables aux marchés publics, notamment :

- Le décret n° 2014-1039 et ses textes modificatifs.
- Les textes réglementaires et circulaires applicables.
- Les cahiers des clauses administratives générales.
- Les cahiers des clauses administratives et techniques des marchés.
- Les guides et documents officiels de l'ONMP/HAICOP.
- Les procédures, notes et documents internes de l'AFI.
Pour chaque réponse juridique, l'Agent IA devra, dans la mesure des informations disponibles :

- Présenter la référence du texte et l'article concerné.
- Fournir un lien ou une référence permettant de consulter la source.
- Distinguer les obligations réglementaires, contractuelles et les règles internes.
- Signaler les éventuelles ambiguïtés ou contradictions entre les sources.
- Recommander une validation humaine lorsque la situation nécessite une interprétation ou un arbitrage.
L'Agent IA devra également permettre la génération de projets de correspondances, notes, rapports et autres documents administratifs.

Une fonction de veille réglementaire devra permettre de vérifier les nouvelles publications des sources officielles chaque jour ouvrable.

3.4. Pilotage, reporting et gestion des alertes

L'Agent IA devra intégrer un espace de pilotage permettant aux responsables de consulter :

- Le nombre de marchés et consultations programmés, réalisés, infructueux ou non programmés.
- L'état d'avancement des différentes procédures.
- Les marchés en cours d'exécution et leur situation.
- Les montants des marchés et les principaux indicateurs financiers.
- Les retards constatés dans les procédures et l'exécution.
- Les échéances des commissions, du Conseil d'Administration et des autres instances concernées.
Il devra également générer des alertes automatiques relatives notamment :

- Aux retards de publication et de traitement des dossiers.
- Aux échéances des rapports d'évaluation.
- À l'expiration de la validité des offres, notamment les échéances J60, J90 et J120.
- Aux délais de traitement des commissions de contrôle.
- Aux retards d'exécution et de paiement.
- Aux échéances des garanties et des réceptions.
- Aux délais de règlement définitif.
Les délais devront être calculés par un moteur de règles paramétrable et vérifiable, indépendamment de la génération de réponses par l'IA. Chaque alerte devra présenter son origine, sa date de référence et la règle de calcul utilisée.

Les délais légaux devront être distingués des délais contractuels et des délais internes à l'AFI. À titre d'exemple, le délai de 15 jours prévu pour l'établissement du rapport d'évaluation dans la note interne de la Direction Générale devra être identifié comme un délai interne.

4. DONNÉES, INTERFACES ET EXIGENCES TECHNIQUES

La solution devra disposer d'une base de données centralisée regroupant notamment :

- Les plans annuels et les consultations.
- Les fournisseurs et les soumissionnaires.
- Les commissions et leurs procès-verbaux.
- Les marchés et les contrats.
- Les ordres de service et les décomptes.
- Les avenants, garanties et réceptions.
- Les documents administratifs et réglementaires.
- Les échéances, alertes et historiques des opérations.
Elle devra également permettre l'importation et l'exploitation des fichiers Excel actuellement utilisés par les services de l'AFI, en conservant autant que possible les données historiques.

Les principales exigences techniques sont les suivantes :

- Application web accessible depuis un ordinateur, une tablette ou un téléphone.
- Interface en arabe et en français, avec prise en charge de l'écriture arabe de droite à gauche.
- Importation et lecture des fichiers PDF, Word et Excel.
- Reconnaissance optique des caractères (OCR), y compris pour les documents en arabe.
- Recherche documentaire par mot-clé, thème ou référence réglementaire.
- Intégration avec TUNEPS en consultation seule, sous réserve des possibilités techniques et des autorisations d'accès.
- Gestion des utilisateurs selon leurs profils et leurs droits d'accès.
- Protection des données confidentielles, notamment les offres financières et les documents des soumissionnaires.
- Historique et traçabilité des consultations, modifications et opérations effectuées.
5. RÈGLES DE GESTION, LIVRABLES ET RÉSULTATS ATTENDUS

5.1. Règles de gestion

L'Agent IA constitue un outil d'assistance à la décision et ne se substitue pas aux responsables, commissions et organes compétents de l'AFI.

Il ne devra en aucun cas procéder automatiquement :

- À l'élimination ou à la sélection définitive d'un soumissionnaire.
- À l'attribution d'un marché.
- À la signature ou à la notification d'un marché.
- À la validation définitive d'un décompte ou d'un paiement.
Toute proposition, analyse, calcul ou document généré devra rester soumis à la vérification et à la validation de l'utilisateur habilité.

5.2. Livrables attendus

Le projet devra aboutir à la réalisation des livrables suivants :

- Analyse des besoins et conception fonctionnelle et technique de l'Agent IA.
- Constitution du référentiel documentaire et réglementaire.
- Développement de l'Agent IA centralisé et de ses quatre modules fonctionnels.
- Mise en place de la base de données et des mécanismes d'importation des fichiers existants.
- Développement du système de calcul des délais, des alertes et des tableaux de bord.
- Réalisation des tests, de la documentation utilisateur et d'une démonstration fonctionnelle.
5.3. Résultats attendus

La solution devra permettre à l'AFI de disposer d'un outil unique et intégré pour accompagner les agents tout au long du cycle de vie des marchés publics, améliorer la maîtrise des procédures, réduire les risques d'oubli et de retard, renforcer la traçabilité et faciliter le pilotage par les responsables.

CONCLUSION

Le projet vise la mise en place d'un Agent IA unique, centralisé et évolutif, capable d'accompagner les structures de l'AFI depuis la programmation et la passation des marchés jusqu'à leur exécution et leur clôture.

Son organisation en modules fonctionnels spécialisés permettra de répondre aux besoins des différents services tout en garantissant une gestion intégrée, cohérente et sécurisée des informations relatives aux marchés publics.

