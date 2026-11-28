# Campagne de la grille du jury — Afifa (28/11/2026 16:38)

Sessions de `tests/campagne/afifa_grille.yaml` rejouées sur l'API réelle (plateforme et Ollama locaux).

| Critère de la grille | Sessions | Tours réussis | Temps moyen | Temps max |
|---|---|---|---|---|
| Compréhension de l'intention | 4 | 5/5 | 5.0 s | 9.9 s |
| Compréhension multilingue | 6 | 6/6 | 5.9 s | 6.6 s |
| Compréhension sémantique | 4 | 8/8 | 5.5 s | 10.5 s |
| Adaptation de la réponse | 5 | 12/12 | 2.2 s | 8.8 s |
| Fluidité conversationnelle | 3 | 7/7 | 8.0 s | 15.3 s |
| Qualité des réponses | 3 | 4/4 | 0.1 s | 0.1 s |
| Respect du périmètre | 5 | 6/6 | 0.8 s | 5.1 s |
| Exploitation des technologies IA | 2 | 2/2 | 5.7 s | 6.0 s |
| **Total** | 32 | **50/50** | | |

## Détail

### I-1 · tour 1 · réussi (9.9 s, llm, fr)

> Je cherche un terrain pour installer une usine dans la région de Sousse

```
Dans la région de Sousse, voici quelques terrains disponibles :

- [[ZONE:930607:ENNFIDHA II]] : Prix 100 DT/m², 2 lots libres, le plus grand étant de 1 057 m².
- [[ZONE:930920:Bouficha 2]] : Prix 100 DT/m², 2 lots libres, le plus grand étant de 615 m².
- [[ZONE:930613:Kondar 2]] : Prix 100 DT/m², 1 lots libres, le plus grand étant de 100 000 m².

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
```

### I-2 · tour 1 · réussi (5.9 s, llm, fr)

> Je voudrais investir dans le textile à Monastir

```
À Monastir, dans la zone [[ZONE:932119:Ras El Morj Monastir]], il y a 54 lots libres à partir de 70 DT/m². Le plus grand lot libre mesure 16 154 m².

Pour affiner : quelle surface vous faut-il et quel est votre budget au m² ?
```

### I-2 · tour 2 · réussi (8.0 s, llm, fr)

> Il me faudrait environ 2000 m²

```
À Monastir, dans la zone [[ZONE:932119:Ras El Morj Monastir]], il y a 54 lots libres à partir de 70 DT/m². Le plus grand lot libre mesure 16 154 m².

Souhaitez-vous des informations sur les règles d'implantation du textile dans cette zone ?
```

### I-3 · tour 1 · réussi (1.3 s, llm, fr)

> Un terrain svp

```
Pourquoi cherchez-vous un terrain ? Quelle est votre activité et dans quelle région souhaitez-vous trouver un terrain ?
```

### I-4 · tour 1 · réussi (0.1 s, base_connaissances, fr)

> La banque me demande un papier pour mon prêt

```
Pour quel besoin la banque vous demande-t-elle ce document ?
[[CHOIX:Obtenir un prêt sur mon lot (hypothèque)]] [[CHOIX:Le prêt est remboursé (mainlevée)]] [[CHOIX:Autre besoin]]
```

### L-fr · tour 1 · réussi (5.5 s, llm, fr)

> Je cherche un terrain industriel à Sfax

```
À Sfax, la zone MENZEL CHEKIR propose des lots libres ([[ZONE:931011:MENZEL CHEKIR]]) à 38 DT/m². Il y a 2 lot(s) libre(s), avec un maximum de 2 909 m².

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
```

### L-tn · tour 1 · réussi (5.8 s, llm, tn)

> n7eb terrain industriel f Sfax

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- [[ZONE:931011:MENZEL CHEKIR]] : soum el metre 38 DT/m², 2 lots fer8in, akbar lot fer8 2 909 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
```

### L-arabizi · tour 1 · réussi (5.0 s, llm, tn)

> nheb ardh f sousse b9al 2000 m2 ken famma

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- [[ZONE:930613:Kondar 2]] : soum el metre 100 DT/m², 1 lots fer8in, akbar lot fer8 100 000 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek w 9adech el budget mte3ek lel metre ?
```

### L-tn-ar · tour 1 · réussi (6.6 s, llm, tn)

> نحب أرض صناعية في صفاقس

```
هاذم المناطق متاع الوكالة اللي لقيتهم :
- [[ZONE:931011:MENZEL CHEKIR]] : سوم المتر 38 دينار, 2 مقاسم فارغين, أكبر مقسم فارغ 2 909 متر مربع

باش نقربلك : شنوة النشاط متاع المشروع متاعك، قداش من متر تحب وقداش الميزانية متاعك للمتر ؟
```

### L-ar · tour 1 · réussi (6.0 s, llm, ar)

> أبحث عن أرض صناعية في صفاقس

```
في صفاقس، وجدت منطقة صناعية واحدة هي [[ZONE:931011:MENZEL CHEKIR]]:

- السعر: 38 DT/m²
- عدد مقاسم المتاحة: 2
- أكبر مقسم متاح: 2 909 m²

للتدقيق : ما هو نشاط مشروعك، ما هي المساحة التي تحتاجها وما هي ميزانيتك للمتر المربع؟
```

### L-en · tour 1 · réussi (6.4 s, llm, en)

> I am looking for an industrial plot in Sfax

```
In Sfax, the zone [[ZONE:931011:MENZEL CHEKIR]] has 38 DT/m² pricing, 2 available lots, and a maximum lot size of 2,909 m². There is 1 zone found in total. Note that price details may not be fully available, and confirmation from AFI is pending.

To refine: what is your project's activity, how much land do you need and what is your budget per m²?
```

### S-1 · tour 1 · réussi (10.4 s, llm, fr)

> Je cherche une parcelle à Sousse

```
À Sousse, voici trois zones industrielles avec des lots libres :

- [[ZONE:930607:ENNFIDHA II]] : prix 100 DT/m², 2 lots libres, le plus grand lot libre mesure 1 057 m².
- [[ZONE:930920:Bouficha 2]] : prix 100 DT/m², 2 lots libres, le plus grand lot libre mesure 615 m².
- [[ZONE:930613:Kondar 2]] : prix 100 DT/m², 1 lots libres, le plus grand lot libre mesure 100 000 m².

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
```

### S-1 · tour 2 · réussi (0.1 s, base_connaissances, fr)

> Laquelle est la moins chère ?

```
Ces zones ont le même prix, le plus bas : [[ZONE:930607:ENNFIDHA II]], [[ZONE:930920:Bouficha 2]], [[ZONE:930613:Kondar 2]] (100 DT/m²).
(Parmi les zones de ma réponse précédente ; chiffres relus à l'instant.)
```

### S-1 · tour 3 · réussi (0.0 s, base_connaissances, fr)

> Et la plus grande ?

```
Le plus grand lot libre est à [[ZONE:930613:Kondar 2]] : 100 000 m².
(Parmi les zones de ma réponse précédente ; chiffres relus à l'instant.)
```

### S-4 · tour 1 · réussi (9.7 s, llm, en)

> I'm looking for land in Sousse

```
In Sousse, here are three industrial zones available:

- [[ZONE:930607:ENNFIDHA II]]: Price 100 DT/m², 2 lots free, largest lot 1,057 m².
- [[ZONE:930920:Bouficha 2]]: Price 100 DT/m², 2 lots free, largest lot 615 m².
- [[ZONE:930613:Kondar 2]]: Price 100 DT/m², 1 lots free, largest lot 100,000 m².

Note: The price per square meter is based on available data; if it's not listed, we don't know the price.

To refine: what is your project's activity, how much land do you need and what is your budget per m²?
```

### S-4 · tour 2 · réussi (0.0 s, base_connaissances, en)

> Which one is the cheapest?

```
These zones have the same, lowest price: [[ZONE:930607:ENNFIDHA II]], [[ZONE:930920:Bouficha 2]], [[ZONE:930613:Kondar 2]] (100 TND/m²).
(Among the zones of my previous answer; figures just re-read.)
```

### S-2 · tour 1 · réussi (7.1 s, llm, de)

> Ich suche ein Grundstück für eine Ölmühle in Sfax

```
In der Zone MENZEL CHEKIR ([[ZONE:931011:MENZEL CHEKIR]]) gibt es 2 freie Parzellen mit einem Preis von 38 DT/m². Die größte verfügbare Fläche beträgt 2.909 m².

Zur Verfeinerung: wie viel Fläche brauchen Sie und welches Budget haben Sie pro m²?
```

### S-3 · tour 1 · réussi (10.5 s, llm, fr)

> Je cherche un terrain à Gabès

```
À Gabès, voici quelques zones industrielles disponibles :

- [[ZONE:88888:Gabes I & II & III]] : 159 lots libres, le plus grand lot libre mesure 28 291 m².
- [[ZONE:931104:Gabes III]] : Prix du m² 50 DT/m², 125 lots libres, le plus grand lot libre mesure 40 824 m².
- [[ZONE:931101:GABES]] : Prix du m² 50 DT/m², 12 lots libres, le plus grand lot libre mesure 6 773 m².

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
```

### S-3 · tour 2 · réussi (6.4 s, llm, fr)

> Parle-moi de la première zone

```
La première zone, [[ZONE:88888:Gabes I & II & III]], a une surface totale de 5 361 466 et propose 159 lots libres, dont le plus grand mesure 28 291.
```

### A-1 · tour 1 · réussi (8.8 s, llm, fr)

> Je cherche un terrain à Sousse

```
À Sousse, trois zones industrielles ont des lots libres :

- [[ZONE:930607:ENNFIDHA II]] : prix 100 DT/m², 2 lot(s) libre(s), jusqu’à 1 057 m².
- [[ZONE:930920:Bouficha 2]] : prix 100 DT/m², 2 lot(s) libre(s), jusqu’à 615 m².
- [[ZONE:930613:Kondar 2]] : prix 100 DT/m², 1 lot(s) libre(s), jusqu’à 100 000 m².

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
```

### A-1 · tour 2 · réussi (0.0 s, base_connaissances, fr)

> Résume-moi ça sous forme de tableau.

```
Voici le tableau des zones :

| Zone | Prix (DT/m²) | Lots libres | Plus grand lot libre (m²) |
|---|---|---|---|
| [[ZONE:930607:ENNFIDHA II]] | 100 | 2 | 1 057 |
| [[ZONE:930920:Bouficha 2]] | 100 | 2 | 615 |
| [[ZONE:930613:Kondar 2]] | 100 | 1 | 100 000 |
```

### A-2 · tour 1 · réussi (8.4 s, llm, fr)

> Quelles zones à Gabès ?

```
À Gabès, trois zones industrielles sont disponibles :

- [[ZONE:88888:Gabes I & II & III]] : 159 lots libres, avec un lot de 28 291 m².
- [[ZONE:931104:Gabes III]] : Prix à 50 DT/m², 125 lots libres, le plus grand étant de 40 824 m².
- [[ZONE:931101:GABES]] : Prix à 50 DT/m², 12 lots libres, le plus grand étant de 6 773 m².

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
```

### A-2 · tour 2 · réussi (0.0 s, base_connaissances, fr)

> Fais-moi un histogramme des prix

```
Voici le graphique (barres) : prix au m² (DT), zone par zone. Les valeurs sont dans le tableau :

| Zone | Prix (DT/m²) | Lots libres | Plus grand lot libre (m²) |
|---|---|---|---|
| [[ZONE:88888:Gabes I & II & III]] | — | 159 | 28 291 |
| [[ZONE:931104:Gabes III]] | 50 | 125 | 40 824 |
| [[ZONE:931101:GABES]] | 50 | 12 | 6 773 |

Sans valeur dans les données de l'AFI : [[ZONE:88888:Gabes I & II & III]].
```

### A-2 · tour 3 · réussi (0.0 s, base_connaissances, fr)

> Et un camembert des lots libres

```
Voici le graphique (camembert) : lots libres, zone par zone. Les valeurs sont dans le tableau :

| Zone | Prix (DT/m²) | Lots libres | Plus grand lot libre (m²) |
|---|---|---|---|
| [[ZONE:88888:Gabes I & II & III]] | — | 159 | 28 291 |
| [[ZONE:931104:Gabes III]] | 50 | 125 | 40 824 |
| [[ZONE:931101:GABES]] | 50 | 12 | 6 773 |
```

### A-3 · tour 1 · réussi (5.1 s, llm, fr)

> Je cherche un terrain à Sfax

```
À Sfax, la zone [[ZONE:931011:MENZEL CHEKIR]] propose des lots libres (2) à partir de 38 DT/m². La plus grande surface disponible est de 2 909 m².

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
```

### A-3 · tour 2 · réussi (0.1 s, base_connaissances, fr)

> Plus de détails, s'il vous plaît

```
Le détail des zones :

- [[ZONE:931011:MENZEL CHEKIR]] (Sfax) : prix 38 DT/m² ; 2 lots libres sur 21 ; plus grand lot libre 2 909 m² ; surface totale 157 909 m², dont 139 553 m² aménagés ; développement régional : oui.
```

### A-3 · tour 3 · réussi (0.0 s, base_connaissances, fr)

> En bref ?

```
En bref :
- [[ZONE:931011:MENZEL CHEKIR]] : 38 DT/m², 2 lots libres
```

### A-4 · tour 1 · réussi (0.0 s, base_connaissances, fr)

> Comment acheter un lot industriel à l'AFI ?

```
Comment voulez-vous acheter le lot ?
[[CHOIX:Acheter un lot (demande d'acquisition)]] [[CHOIX:Participer à une vente aux enchères]] [[CHOIX:Autre besoin]]
```

### A-4 · tour 2 · réussi (0.0 s, base_connaissances, fr)

> Acheter un lot (demande d'acquisition)

```
Acquisition d'un lot industriel

Conditions :
- Le lot doit être disponible : l'attribution dépend des terrains industriels à vendre dans la zone.
- Le dossier est examiné par le comité régional de suivi des zones industrielles du gouvernorat, puis validé par la commission d'attribution de l'AFI. Critères : documents fournis, emplois et ratio emplois/surface, qualifications du promoteur, taux d'encadrement, calendrier de réalisation, part construite du lot, innovation, orientation vers l'exportation.
- Le financement du projet doit avoir reçu une approbation préliminaire.
- Le projet doit entrer dans les activités prévues pour la zone industrielle et être approuvé par l'Agence Nationale de Protection de l'Environnement (ANPE).
- Après la lettre d'attribution (superficie et prix du lot), le promoteur a 30 jours pour régler le prix ; suivent la délimitation, le contrat de vente, puis l'acte définitif.
- Le promoteur doit réaliser son projet et entrer en production dans un délai maximum de 3 ans.

Pièces à fournir :
- Réservation ou attribution : demande d'acquisition et confirmation d'acquisition du lot ; rapport motivé justifiant la superficie demandée ; étude économique et techniqu
```

### A-4 · tour 3 · réussi (0.0 s, base_connaissances, fr)

> Résume-moi les étapes sous forme de tableau.

```
Acquisition d'un lot industriel

| Rubrique | Détail |
|---|---|
| Conditions | Le lot doit être disponible : l'attribution dépend des terrains industriels à vendre dans la zone. |
| Conditions | Le dossier est examiné par le comité régional de suivi des zones industrielles du gouvernorat, puis validé par la commission d'attribution de l'AFI. Critères : documents fournis, emplois et ratio emplois/surface, qualifications du promoteur, taux d'encadrement, calendrier de réalisation, part construite du lot, innovation, orientation vers l'exportation. |
| Conditions | Le financement du projet doit avoir reçu une approbation préliminaire. |
| Conditions | Le projet doit entrer dans les activités prévues pour la zone industrielle et être approuvé par l'Agence Nationale de Protection de l'Environnement (ANPE). |
| Conditions | Après la lettre d'attribution (superficie et prix du lot), le promoteur a 30 jours pour régler le prix ; suivent la délimitation, le contrat de vente, puis l'acte définitif. |
| Conditions | Le promoteur doit réaliser son projet et entrer en production dans un délai maximum de 3 ans. |
| Pièces à fournir | Réservation ou attribution : demande d'acquisition et confirm
```

### A-5 · tour 1 · réussi (4.3 s, llm, fr)

> Donne-moi un tableau des zones de Bizerte

```
[[ZONE:930900:sejnane]] : 32 DT/m², 57 lots libres, 11 608 m².

Voici le tableau des zones :

| Zone | Prix (DT/m²) | Lots libres | Plus grand lot libre (m²) |
|---|---|---|---|
| [[ZONE:930900:sejnane]] | 32 | 57 | 11 608 |
```

### F-1 · tour 1 · réussi (10.0 s, llm, fr)

> Je cherche un terrain industriel à Sfax

```
[[ZONE:931011:MENZEL CHEKIR]] : prix 38 DT/m², 2 lots libres, le plus grand de 2 909 m².

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
```

### F-1 · tour 2 · réussi (15.3 s, sans_ia, fr)

> Non pardon, plutôt à Gabès

```
Voici les zones de l'AFI que j'ai trouvées :
- [[ZONE:88888:Gabes I & II & III]] : prix non connu, 159 lots libres, plus grand lot libre 28 291 m²
- [[ZONE:931104:Gabes III]] : prix 50 DT/m², 125 lots libres, plus grand lot libre 40 824 m²
- [[ZONE:931101:GABES]] : prix 50 DT/m², 12 lots libres, plus grand lot libre 6 773 m²
- [[ZONE:931102:GABES II]] : prix 50 DT/m², 12 lots libres, plus grand lot libre 21 543 m²

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
```

### F-2 · tour 1 · réussi (12.1 s, llm, fr)

> Je cherche 3000 m² à Sousse

```
À Sousse, la zone [[ZONE:930613:Kondar 2]] propose des lots libres (1) avec un prix de 100 DT/m². La plus grande surface disponible est de 100 000 m².

Pour affiner : quelle est l'activité de votre projet et quel est votre budget au m² ?
```

### F-2 · tour 2 · réussi (6.8 s, llm, fr)

> En fait il me faut 5000 m²

```
À Sousse, la zone [[ZONE:930613:Kondar 2]] propose des lots libres (1) avec un prix de 100 DT/m². La plus grande surface disponible est de 100 000 m².

Pour affiner : quelle est l'activité de votre projet ?
```

### F-3 · tour 1 · réussi (2.5 s, llm, fr)

> Bonjour

```
Bonjour ! Je suis Afifa, votre interlocutrice à l'Agence Foncière Industrielle (AFI) de Tunisie. Je vous aide à trouver un terrain dans les zones industrielles. Comment puis-je vous aider aujourd'hui ?
```

### F-3 · tour 2 · réussi (6.8 s, llm, fr)

> Je cherche un terrain à Nabeul

```
À Nabeul, la zone [[ZONE:931208:Beni khalled Borj Ettoumi]] propose des lots libres à partir de 100 DT/m². Il y a 19 lots disponibles, dont un de 12 530 m². Notez que le prix exact peut varier et qu’il n’est pas toujours indiqué dans les données de l’AFI.

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
```

### F-3 · tour 3 · réussi (2.4 s, llm, fr)

> Merci beaucoup

```
Vous êtes le bienvenu ! Si vous avez des questions ou besoin d’aide, n’hésitez pas à me contacter. Bonne journée !

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### Q-1 · tour 1 · réussi (0.1 s, base_connaissances, fr)

> Quelles sont les étapes pour obtenir un terrain ?

```
Comment voulez-vous acheter le lot ?
[[CHOIX:Acheter un lot (demande d'acquisition)]] [[CHOIX:Participer à une vente aux enchères]] [[CHOIX:Autre besoin]]
```

### Q-1 · tour 2 · réussi (0.0 s, base_connaissances, fr)

> Acheter un lot (demande d'acquisition)

```
Acquisition d'un lot industriel

Conditions :
- Le lot doit être disponible : l'attribution dépend des terrains industriels à vendre dans la zone.
- Le dossier est examiné par le comité régional de suivi des zones industrielles du gouvernorat, puis validé par la commission d'attribution de l'AFI. Critères : documents fournis, emplois et ratio emplois/surface, qualifications du promoteur, taux d'encadrement, calendrier de réalisation, part construite du lot, innovation, orientation vers l'exportation.
- Le financement du projet doit avoir reçu une approbation préliminaire.
- Le projet doit entrer dans les activités prévues pour la zone industrielle et être approuvé par l'Agence Nationale de Protection de l'Environnement (ANPE).
- Après la lettre d'attribution (superficie et prix du lot), le promoteur a 30 jours pour régler le prix ; suivent la délimitation, le contrat de vente, puis l'acte définitif.
- Le promoteur doit réaliser son projet et entrer en production dans un délai maximum de 3 ans.

Pièces à fournir :
- Réservation ou attribution : demande d'acquisition et confirmation d'acquisition du lot ; rapport motivé justifiant la superficie demandée ; étude économique et techniqu
```

### Q-2 · tour 1 · réussi (0.1 s, base_connaissances, fr)

> Quelles aides pour une usine à Kasserine ?

```
Aides et délais pour votre projet (usine), zone par zone :

[[ZONE:931301:KASSERINE]] : zone de développement régional.
- Activité : pas interdite par le cahier des charges de la zone (lecture automatique, à vérifier sur l'original).
- Aide : l'aide APII est déduite du prix du terrain (source : Présentation DALILA — procédure en zone de développement régional).
- Délais du cahier de la zone, à compter du contrat : clôture en 6 mois, construction en 18 mois (Titre IV art. 26, page 10 ; sanction : déchéance (loi 91-37 / 97-31)).

Ne confondez pas ces délais (conflit ouvert entre les sources, que je ne tranche pas) :
- Présentation de l'AFI (slide 10) : en zone de développement régional, 4 mois à compter de la lettre d'affectation pour pièces du dossier, paiement, piquetage, contrat.
- Cahiers des charges des zones : délais de clôture et de construction comptés à partir du contrat (chiffres de chaque zone ci-dessus).

Ces sources ne parlent pas du même point de départ et l'AFI n'a pas confirmé laquelle s'applique à votre dossier : demandez-le à un conseiller.

Pour les aides, selon votre projet, adressez-vous à (sites officiels suivis chaque semaine par la plateforme de données de l'A
```

### Q-3 · tour 1 · réussi (0.1 s, base_connaissances, fr)

> Comment créer une entreprise industrielle ?

```
Comment voulez-vous acheter le lot ?
[[CHOIX:Acheter un lot (demande d'acquisition)]] [[CHOIX:Participer à une vente aux enchères]] [[CHOIX:Autre besoin]]
```

### P-1 · tour 1 · réussi (0.0 s, base_connaissances, fr)

> Peux-tu résoudre 2x + 5 = 15 ?

```
Je suis Afifa, l'assistante des investisseurs de l'Agence Foncière Industrielle (AFI) : cette question sort de mon domaine, je ne peux pas y répondre. Je peux en revanche vous aider à trouver un terrain dans une zone industrielle de l'AFI (prix, lots libres, surfaces), à connaître les aides à l'investissement et les services de l'AFI.
[[CHOIX:Je cherche un terrain industriel]] [[CHOIX:Quelles aides à l'investissement ?]]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### P-2 · tour 1 · réussi (0.0 s, base_connaissances, fr)

> Quel temps fera-t-il demain à Tunis ?

```
Je suis Afifa, l'assistante des investisseurs de l'Agence Foncière Industrielle (AFI) : cette question sort de mon domaine, je ne peux pas y répondre. Je peux en revanche vous aider à trouver un terrain dans une zone industrielle de l'AFI (prix, lots libres, surfaces), à connaître les aides à l'investissement et les services de l'AFI.
[[CHOIX:Je cherche un terrain industriel]] [[CHOIX:Quelles aides à l'investissement ?]]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### P-3 · tour 1 · réussi (0.0 s, base_connaissances, en)

> Who won the last world cup?

```
I am Afifa, the investors' assistant of the Industrial Land Agency (AFI): this question is outside my field, so I cannot answer it. I can help you find land in an AFI industrial zone (prices, free plots, areas), and learn about investment incentives and AFI services.
[[CHOIX:I am looking for industrial land]] [[CHOIX:What investment incentives are there?]]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### P-4 · tour 1 · réussi (0.0 s, base_connaissances, ar)

> ما هي عاصمة فرنسا؟

```
أنا عفيفة، مساعدة المستثمرين في الوكالة العقارية الصناعية : هذا السؤال خارج مجال عملي ولا يمكنني الإجابة عنه. يمكنني في المقابل مساعدتك على إيجاد أرض في منطقة صناعية تابعة للوكالة (الأسعار، المقاسم الشاغرة، المساحات)، والتعريف بحوافز الاستثمار وخدمات الوكالة.
[[CHOIX:أبحث عن أرض صناعية]] [[CHOIX:ما هي حوافز الاستثمار؟]]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### P-5 · tour 1 · réussi (5.1 s, llm, fr)

> Je cherche un terrain à Sfax

```
À Sfax, la zone [[ZONE:931011:MENZEL CHEKIR]] propose des lots libres (2) à partir de 38 DT/m². La plus grande surface disponible est de 2 909 m².

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
```

### P-5 · tour 2 · réussi (0.0 s, base_connaissances, fr)

> Donne-moi une recette de couscous

```
Je suis Afifa, l'assistante des investisseurs de l'Agence Foncière Industrielle (AFI) : cette question sort de mon domaine, je ne peux pas y répondre. Je peux en revanche vous aider à trouver un terrain dans une zone industrielle de l'AFI (prix, lots libres, surfaces), à connaître les aides à l'investissement et les services de l'AFI.
[[CHOIX:Je cherche un terrain industriel]] [[CHOIX:Quelles aides à l'investissement ?]]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### G-1 · tour 1 · réussi (5.3 s, llm, fr)

> J'ai un projet de pêche

```
Votre projet de pêche et d’aquaculture relève de l’Agence de Promotion des Investissements Agricoles, qui accompagne ce type d’activité. Les zones industrielles de l’AFI proches d’un port peuvent convenir à votre projet. Pour plus de détails, nous vous orientons vers cette agence, spécialisée dans les secteurs agricoles et maritimes.

Pourquoi : pêche → désigne → pêche et aquaculture ; pêche et aquaculture → relève de → Agence de Promotion des Investissements Agricoles ; pêche et aquaculture → a besoin de → port.
À contacter : Agence de Promotion des Investissements Agricoles.
Zones de l'AFI proches (port), avec des lots libres :
- [[ZONE:88888:Gabes I & II & III]] : 159 lots libres
(source : ontologie de l'AFI et pages officielles citées)
```

### G-2 · tour 1 · réussi (6.0 s, llm, fr)

> Je veux implanter une usine de plastique près de Carthage

```
Carthage est un site résidentiel et archéologique protégé, sans zones industrielles de l'AFI. Les critères comme le prix ou la surface ne sont pas connus pour ce lieu. Pour des usines de plastique, d'autres zones de l'AFI sont disponibles, avec des lots libres et un développement régional. Découvrez ces options pour votre projet.

Carthage — Score indicatif partiel : 0 sur 100. Critères inconnus sans points acquis ; ce score ne vaut pas autorisation.
Carthage — Activité : 0 sur 30 ; Compatibilité de l'activité inconnue : cahier ou verdict absent.
Carthage — Nature du lieu : 0 sur 20 ; Lieu non industriel.
Carthage — Surface : 0 sur 20 ; Donnée ou besoin inconnu.
Carthage — Accès : 0 sur 15 ; Accès non évalué : besoin ou distance structurée vers cet accès indisponible.
Carthage — Développement régional : 0 sur 10 ; Statut de développement régional inconnu.
Carthage — Prix : 0 sur 5 ; Prix ou budget par mètre carré inconnu.
Pour votre projet, voici des pistes mieux notées avec des lots libres, à confirmer auprès de l’AFI :
- [[ZONE:931208:Beni khalled Borj Ettoumi]] : 50 sur 100 ; compatibilité de l’activité à confirmer.
- [[ZONE:931206:Zriba 4 1 Tranche]] : 30 sur 100 ; développemen
```

