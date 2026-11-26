---
language: fr (extraction structurée ; les lignes de données restent dans leur langue d'origine)
document: Présentation DALILA — extraction
source: "Chatbot Dalila/Dalila use case 1/DALILA.pptx"
---

# Présentation DALILA — besoin fonctionnel, personas et scénarios de test

> **Nom de l'agent :** l'AFI l'appelle « Dalila » dans ses documents officiels (texte fidèle ci-dessous). Notre équipe l'appelle **Afifa** (cas d'usage 1) ; l'agent interne (cas d'usage 2) s'appelle **Afif**.

**Usage :** brief de l'AFI pour Dalila (13 diapositives + notes). Besoin N6. Contenu extrait diapo par diapo ; les citations des personas restent dans leur langue.

## Le défi (diapo 2)

Concevoir une assistante IA qui accompagne l'investisseur de la recherche du lot jusqu'au dépôt de sa demande, avec une information fiable, dans sa langue. Trois verbes : **choisir** le bon lot, **connaître** ses avantages, **réussir** ses démarches. 24 h/24 sur la carte interactive, en français, arabe et anglais.

## Contexte (diapos 3–4)

- Carte V1 bêta (afi.e-industrie.gov.tn) : un repère par zone, recherche texte, filtres surface/prix, 720 lots disponibles sur 47 zones, plans approximatifs.
- Nouvelle carte (carte.afi.local) : lots par zone avec légende, recherche par gouvernorat/zone, filtres avancés, enchères, connexion, favoris, langue ; Dalila déjà présente en bas à droite.
- Irritants : information dispersée ; avantages peu lisibles (dépendent de la zone et du projet) ; démarches complexes ; barrière de la langue. Conséquences : temps perdu, mauvais choix d'implantation, dossiers incomplets.

## Personas (diapo 5) — à utiliser comme scénarios de test

| Persona | Profil | Langues | Besoin | Question type |
|---|---|---|---|---|
| Sami | Industriel agroalimentaire | FR · AR | ~5 000 m² près d'un port pour exporter | « Où m'installer, à quel prix, et en combien de temps ? » |
| Laura | Investisseuse étrangère | EN | Comparer des régions, comprendre les incitations | « Which region gives me the best incentives? » |
| Hédi | Artisan, petits métiers | AR | Petit lot, budget limité, première démarche | « ما هي الوثائق المطلوبة لتقديم الطلب؟ » |

## Pilier 1 — Choix du lot (diapos 7–8)

- Décrire son projet en langage naturel → zones et lots adaptés.
- Comparer des zones : prix/m², surface disponible, accès (port, autoroute, gare).
- Savoir si un lot est disponible, réservé ou aux enchères ; comprendre pourquoi il est recommandé.
- Critères : localisation, surface, prix/m², infrastructures et commodités (port, aéroport, autoroute, gare, gaz, fibre, assainissement), disponibilité. Étapes d'un lot : disponible, réservé, attribué, mis aux enchères, non disponible.
- **Activités autorisées / interdites** selon le cahier des charges de la zone (rejets, nuisances, étude d'impact) ; alerter tôt et proposer une autre zone.
- **Voisinage** : secteur d'activité des lots voisins (jamais l'identité), compatibilité (nuisances, hygiène, risques), synergies (fournisseurs, clients, sous-traitants).

Réponse attendue (gabarit) : « Votre activité ‹activité› est autorisée dans la zone ‹zone› (cahier des charges, art. ‹n›). Le lot ‹n› voisine une activité ‹secteur› peu compatible avec l'agroalimentaire : je vous conseille plutôt le lot ‹n›. » Trois consignes possibles : confirmer, déconseiller en expliquant, proposer un autre lot/zone.

## Pilier 2 — Avantages (diapo 9)

- « Jusqu'à 85 % de subventions de l'État » (chiffre du visuel AFI — à vérifier dans les textes, ne pas inventer).
- Savoir si la zone est en développement régional et ce que cela change ; subventions éligibles ; effet de l'aide sur le prix du terrain ; orientation vers APII, APIA, TIA.
- **Règle vérifiée :** en zone de développement régional, le montant de la décision APII est pris en charge par l'État et **déduit du prix du terrain**.

## Pilier 3 — Démarches et échange attendu (diapo 10)

| Tour | Contenu |
|---|---|
| Investisseur | « Je veux créer une unité de transformation d'huile d'olive. J'ai besoin d'environ 3 000 m² près de Sfax. » |
| Dalila | 3 zones adaptées : ‹zone› — ‹prix› DT/m², ‹n› lots disponibles… Deux sont en développement régional : une aide de l'État réduit le prix du terrain. Voulez-vous la liste des pièces ? |
| Investisseur | « Oui. Et combien de temps faut-il ? » |
| Dalila | En développement régional : **4 mois après la lettre d'affectation** — pièces, paiement, piquetage, puis contrat. |

Une bonne réponse contient : des lots réels issus des données ; prix et disponibilité à jour ; les avantages applicables ; la prochaine étape proposée ; la source. Les éléments ‹ › viennent des données, jamais inventés.

## Données, exigences et périmètre (diapos 11–13)

- Données : zones & lots ; commodités & services ; indicateurs régionaux ; enchères (mise à prix, dates de dépôt) ; documents de zone ; sources réglementaires (AFI, APII, APIA, TIA, SICAD). La partie publique ne lit que des vues restreintes : pas de données personnelles, ni contrats, ni gagnants d'enchères.
- Non fonctionnel : multilingue (FR, AR RTL, EN) ; fiabilité (sources citées, rien d'inventé) ; confidentialité ; réponse en quelques secondes + mode dégradé sans IA ; mobile d'abord ; relais vers un conseiller AFI.
- Fait : informe, compare, explique avantages/démarches/délais, aide à préparer un dossier complet, oriente. Ne fait pas : décider l'affectation (commissions AFI), engager l'AFI ou garantir un prix, divulguer des données personnelles, remplacer les textes officiels.
