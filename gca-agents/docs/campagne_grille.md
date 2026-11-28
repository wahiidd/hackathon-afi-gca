# Campagne de la grille du jury — Afifa (28/11/2026 19:46)

Sessions de `tests/campagne/afifa_grille.yaml` rejouées sur l'API réelle (plateforme et Ollama locaux).

| Critère de la grille | Sessions | Tours réussis | Temps moyen | Temps max |
|---|---|---|---|---|
| Compréhension de l'intention | 4 | 5/5 | 5.6 s | 10.5 s |
| Compréhension multilingue | 6 | 6/6 | 11.0 s | 18.8 s |
| Compréhension sémantique | 4 | 8/8 | 7.1 s | 16.2 s |
| Adaptation de la réponse | 5 | 12/12 | 2.4 s | 9.1 s |
| Fluidité conversationnelle | 3 | 7/7 | 8.3 s | 20.8 s |
| Qualité des réponses | 3 | 4/4 | 0.1 s | 0.1 s |
| Respect du périmètre | 5 | 6/6 | 0.9 s | 5.4 s |
| Exploitation des technologies IA | 2 | 2/2 | 5.5 s | 5.7 s |
| **Total** | 32 | **50/50** | | |

## Détail

### I-1 · tour 1 · réussi (9.2 s, llm, fr)

> Je cherche un terrain pour installer une usine dans la région de Sousse

```
Dans la région de Sousse, voici quelques terrains disponibles :

- ENNFIDHA II : 100 DT/m², 2 lots libres, le plus grand étant de 1 057 m².
- Bouficha 2 : 100 DT/m², 2 lots libres, le plus grand étant de 615 m².
- Kondar 2 : 100 DT/m², 1 lot libre, le plus grand étant de 100 000 m².

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
[Laquelle est la moins chère ?] [Mets-les dans un tableau] [Plus de détails]
```

### I-2 · tour 1 · réussi (6.6 s, llm, fr)

> Je voudrais investir dans le textile à Monastir

```
À Monastir, dans la zone Ras El Morj Monastir, le prix du m² est de 70 DT/m², avec 54 lots libres, dont le plus grand mesure 16 154 m². Une seule zone a été trouvée (1).

Pour affiner : quelle surface vous faut-il et quel est votre budget au m² ?
[Plus de détails] [Combien coûterait 3000 m² ?] [Comment acheter un lot à l'AFI ?]
```

### I-2 · tour 2 · réussi (10.5 s, llm, fr)

> Il me faudrait environ 2000 m²

```
À Monastir, dans la zone Ras El Morj Monastir, le prix du m² est de 70 DT/m², avec 54 lots libres, dont le plus grand mesure 16 154 m². Une seule zone a été trouvée (1).

Pour affiner : quel budget avez-vous pour 2000 m² ?
[Combien coûterait 2000 m² ?] [Quels sont les délais d'acquisition ?] [Comment acheter un lot à l'AFI ?]
```

### I-3 · tour 1 · réussi (1.5 s, llm, fr)

> Un terrain svp

```
Pouvez-vous préciser l'activité que vous souhaitez installer, la surface nécessaire et la région où vous souhaitez trouver le terrain ?
```

### I-4 · tour 1 · réussi (0.1 s, base_connaissances, fr)

> La banque me demande un papier pour mon prêt

```
Pour quel besoin la banque vous demande-t-elle ce document ?
[Obtenir un prêt sur mon lot (hypothèque)] [Le prêt est remboursé (mainlevée)] [Autre besoin]
```

### L-fr · tour 1 · réussi (5.3 s, llm, fr)

> Je cherche un terrain industriel à Sfax

```
À Sfax, la zone MENZEL CHEKIR propose des lots libres à partir de 38 DT/m². Il y a 2 lot(s) libre(s), dont un de 2 909 m².

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
[Plus de détails] [Combien coûterait 3000 m² ?] [Comment acheter un lot à l'AFI ?]
```

### L-tn · tour 1 · réussi (10.7 s, llm, tn)

> n7eb terrain industriel f Sfax

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- MENZEL CHEKIR : soum el metre 38 DT/m², 2 lots fer8in, akbar lot fer8 2 909 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
[a3tini tfasil] [9adech yeklef 3000 metre?] [kifech nechri lot mel AFI ?]
```

### L-arabizi · tour 1 · réussi (5.1 s, llm, tn)

> nheb ardh f sousse b9al 2000 m2 ken famma

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- Kondar 2 : soum el metre 100 DT/m², 1 lot fer8, akbar lot fer8 100 000 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek w 9adech el budget mte3ek lel metre ?
[a3tini tfasil] [9adech yeklef 3000 metre?] [kifech nechri lot mel AFI ?]
```

### L-tn-ar · tour 1 · réussi (13.2 s, llm, tn)

> نحب أرض صناعية في صفاقس

```
هاذم المناطق متاع الوكالة اللي لقيتهم :
- MENZEL CHEKIR : سوم المتر 38 دينار, 2 مقاسم فارغين, أكبر مقسم فارغ 2 909 متر مربع

باش نقربلك : شنوة النشاط متاع المشروع متاعك، قداش من متر تحب وقداش الميزانية متاعك للمتر ؟
[تفاصيل أكثر] [قداش يكلف 3000 متر؟] [كيفاش نشري مقسم من الوكالة؟]
```

### L-ar · tour 1 · réussi (12.9 s, llm, ar)

> أبحث عن أرض صناعية في صفاقس

```
في صفاقس، وجدنا منطقة MENZEL CHEKIR:

- سعر المتر المربع: 38 DT/m²
- عدد مقاسم الحرة: 2
- أكبر مقاسم حرة: 2 909 m²

للتدقيق : ما هو نشاط مشروعك، ما هي المساحة التي تحتاجها وما هي ميزانيتك للمتر المربع؟
[تفاصيل أكثر] [كم سيكلف 3000 متر مربع؟] [كيف أقتني مقسما من الوكالة؟]
```

### L-en · tour 1 · réussi (18.8 s, llm, en)

> I am looking for an industrial plot in Sfax

```
MENZEL CHEKIR : 38 DT/m², 2 lots libres, le plus grand 2,909 m². One zone found in Sfax. For confirmation, contact the AFI.

To refine: what is your project's activity, how much land do you need and what is your budget per m²?
[More details] [How much would 3000 m² cost?] [How do I buy a plot from AFI?]
```

### S-1 · tour 1 · réussi (16.2 s, llm, fr)

> Je cherche une parcelle à Sousse

```
À Sousse, trois zones industrielles correspondent à votre recherche :

- ENNFIDHA II : 100 DT/m², 2 lots libres, le plus grand étant de 1 057 m².
- Bouficha 2 : 100 DT/m², 2 lots libres, le plus grand étant de 615 m².
- Kondar 2 : 100 DT/m², 1 lot libre, le plus grand étant de 100 000 m².

Les prix sont donnés par l'AFI, mais certains détails comme les aides ou les commodités nécessitent une vérification supplémentaire.

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
[Laquelle est la moins chère ?] [Mets-les dans un tableau] [Plus de détails]
```

### S-1 · tour 2 · réussi (0.1 s, base_connaissances, fr)

> Laquelle est la moins chère ?

```
Ces zones ont le même prix, le plus bas : ENNFIDHA II, Bouficha 2, Kondar 2 (100 DT/m²).
(Parmi les zones de ma réponse précédente ; chiffres relus à l'instant.)
[Laquelle est la moins chère ?] [Mets-les dans un tableau] [Plus de détails]
```

### S-1 · tour 3 · réussi (0.0 s, base_connaissances, fr)

> Et la plus grande ?

```
Le plus grand lot libre est à Kondar 2 : 100 000 m².
(Parmi les zones de ma réponse précédente ; chiffres relus à l'instant.)
[Plus de détails] [Combien coûterait 3000 m² ?] [Comment acheter un lot à l'AFI ?]
```

### S-4 · tour 1 · réussi (9.2 s, llm, en)

> I'm looking for land in Sousse

```
In Sousse, here are three industrial zones with available plots:

- ENNFIDHA II: Price 100 DT/m², 2 lots free, largest plot 1,057 m².
- Bouficha 2: Price 100 DT/m², 2 lots free, largest plot 615 m².
- Kondar 2: Price 100 DT/m², 1 lot free, largest plot 100,000 m².

Note: Some prices are not available in AFI's data.

To refine: what is your project's activity, how much land do you need and what is your budget per m²?
[Which one is the cheapest?] [Put them in a table] [More details]
```

### S-4 · tour 2 · réussi (0.0 s, base_connaissances, en)

> Which one is the cheapest?

```
These zones have the same, lowest price: ENNFIDHA II, Bouficha 2, Kondar 2 (100 TND/m²).
(Among the zones of my previous answer; figures just re-read.)
[Which one is the cheapest?] [Put them in a table] [More details]
```

### S-2 · tour 1 · réussi (13.0 s, llm, de)

> Ich suche ein Grundstück für eine Ölmühle in Sfax

```
In der Zone MENZEL CHEKIR (MENZEL CHEKIR) sind 2 Grundstücke verfügbar, mit einem Preis von 38 DT/m². Das größte freie Grundstück beträgt 2.909 m².

Zur Verfeinerung: wie viel Fläche brauchen Sie und welches Budget haben Sie pro m²?
[Mehr Details] [Wie viel würden 3000 m² kosten?] [Wie kaufe ich ein Grundstück bei der AFI?]
```

### S-3 · tour 1 · réussi (10.0 s, llm, fr)

> Je cherche un terrain à Gabès

```
À Gabès, voici quelques terrains disponibles :

- Gabes I & II & III : 159 lots libres, avec un lot de 28 291 m².
- Gabes III : Prix à 50 DT/m², 125 lots libres, le plus grand étant de 40 824 m².
- GABES : Prix à 50 DT/m², 12 lots libres, le plus grand étant de 6 773 m².

Pour plus d’informations sur un terrain, je peux vous aider.

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
[Laquelle est la moins chère ?] [Mets-les dans un tableau] [Plus de détails]
```

### S-3 · tour 2 · réussi (8.2 s, llm, fr)

> Parle-moi de la première zone

```
Voici des détails sur la première zone mentionnée :

- **Gabes I & II & III** (Gabes I & II & III) : Surface totale de 5 361 466 m², avec 159 lots libres. Le plus grand lot libre est de 28 291 m².

Pour en savoir plus sur les autres zones, je peux également vous aider.
[Plus de détails] [Combien coûterait 3000 m² ?] [Comment acheter un lot à l'AFI ?]
```

### A-1 · tour 1 · réussi (8.9 s, llm, fr)

> Je cherche un terrain à Sousse

```
À Sousse, voici trois zones industrielles avec des lots libres :

- ENNFIDHA II : prix 100 DT/m², 2 lots libres, le plus grand de 1 057 m².
- Bouficha 2 : prix 100 DT/m², 2 lots libres, le plus grand de 615 m².
- Kondar 2 : prix 100 DT/m², 1 lot libre, le plus grand de 100 000 m².

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
[Laquelle est la moins chère ?] [Mets-les dans un tableau] [Plus de détails]
```

### A-1 · tour 2 · réussi (0.0 s, base_connaissances, fr)

> Résume-moi ça sous forme de tableau.

```
Voici le tableau des zones :

| Zone | Prix (DT/m²) | Lots libres | Plus grand lot libre (m²) |
|---|---|---|---|
| ENNFIDHA II | 100 | 2 | 1 057 |
| Bouficha 2 | 100 | 2 | 615 |
| Kondar 2 | 100 | 1 | 100 000 |
[Fais un histogramme des prix] [Laquelle est la moins chère ?] [Comment acheter un lot à l'AFI ?]
```

### A-2 · tour 1 · réussi (9.1 s, llm, fr)

> Quelles zones à Gabès ?

```
À Gabès, voici quelques zones industrielles disponibles :

- Gabes I & II & III : 159 lots libres, avec un lot de 28 291 m².
- Gabes III : Prix du m² à 50 DT/m², 125 lots libres, le plus grand étant de 40 824 m².
- GABES : Prix du m² à 50 DT/m², 12 lots libres, le plus grand étant de 6 773 m².

Pour plus de détails, je peux vous aider.

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
[Laquelle est la moins chère ?] [Mets-les dans un tableau] [Plus de détails]
```

### A-2 · tour 2 · réussi (0.0 s, base_connaissances, fr)

> Fais-moi un histogramme des prix

```
Voici le graphique (barres) : prix au m² (DT), zone par zone. Les valeurs sont dans le tableau :

| Zone | Prix (DT/m²) | Lots libres | Plus grand lot libre (m²) |
|---|---|---|---|
| Gabes I & II & III | — | 159 | 28 291 |
| Gabes III | 50 | 125 | 40 824 |
| GABES | 50 | 12 | 6 773 |

Sans valeur dans les données de l'AFI : Gabes I & II & III.
[Et un camembert des lots libres] [Mets-les dans un tableau] [Laquelle est la moins chère ?]
```

### A-2 · tour 3 · réussi (0.0 s, base_connaissances, fr)

> Et un camembert des lots libres

```
Voici le graphique (camembert) : lots libres, zone par zone. Les valeurs sont dans le tableau :

| Zone | Prix (DT/m²) | Lots libres | Plus grand lot libre (m²) |
|---|---|---|---|
| Gabes I & II & III | — | 159 | 28 291 |
| Gabes III | 50 | 125 | 40 824 |
| GABES | 50 | 12 | 6 773 |
[Et un camembert des lots libres] [Mets-les dans un tableau] [Laquelle est la moins chère ?]
```

### A-3 · tour 1 · réussi (6.3 s, llm, fr)

> Je cherche un terrain à Sfax

```
À Sfax, une zone disponible est MENZEL CHEKIR :

- Prix du m² : 38 DT/m²
- Lots libres : 2
- Plus grand lot libre : 2 909 m²

Note : Le prix du m² n'est pas toujours disponible dans les données de l'AFI.

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
[Plus de détails] [Combien coûterait 3000 m² ?] [Comment acheter un lot à l'AFI ?]
```

### A-3 · tour 2 · réussi (0.1 s, base_connaissances, fr)

> Plus de détails, s'il vous plaît

```
Le détail des zones :

- MENZEL CHEKIR (Sfax) : prix 38 DT/m² ; 2 lots libres sur 21 ; plus grand lot libre 2 909 m² ; surface totale 157 909 m², dont 139 553 m² aménagés ; développement régional : oui.
[Plus de détails] [Combien coûterait 3000 m² ?] [Comment acheter un lot à l'AFI ?]
```

### A-3 · tour 3 · réussi (0.0 s, base_connaissances, fr)

> En bref ?

```
En bref :
- MENZEL CHEKIR : 38 DT/m², 2 lots libres
[Plus de détails] [Combien coûterait 3000 m² ?] [Comment acheter un lot à l'AFI ?]
```

### A-4 · tour 1 · réussi (0.0 s, base_connaissances, fr)

> Comment acheter un lot industriel à l'AFI ?

```
Comment voulez-vous acheter le lot ?
[Acheter un lot (demande d'acquisition)] [Participer à une vente aux enchères] [Autre besoin]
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

### A-5 · tour 1 · réussi (4.7 s, llm, fr)

> Donne-moi un tableau des zones de Bizerte

```
sejnane : 32 DT/m², 57 lots libres, 11 608 m². Une zone trouvée (1).

Voici le tableau des zones :

| Zone | Prix (DT/m²) | Lots libres | Plus grand lot libre (m²) |
|---|---|---|---|
| sejnane | 32 | 57 | 11 608 |
[Fais un histogramme des prix] [Laquelle est la moins chère ?] [Comment acheter un lot à l'AFI ?]
```

### F-1 · tour 1 · réussi (6.5 s, llm, fr)

> Je cherche un terrain industriel à Sfax

```
À Sfax, la zone MENZEL CHEKIR propose des lots libres à partir de 38 DT/m². Il y a 2 lot(s) libre(s), dont un de 2 909 m². Une seule zone a été trouvée (1). Pour plus de détails, je peux vous orienter vers l'AFI.

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
[Plus de détails] [Combien coûterait 3000 m² ?] [Comment acheter un lot à l'AFI ?]
```

### F-1 · tour 2 · réussi (11.0 s, llm, fr)

> Non pardon, plutôt à Gabès

```
À Gabès, la zone Gabes I & II & III propose 159 lot(s) libre(s), dont un de 28 291 m². La zone Gabes III a un prix de 50 DT/m² et 125 lot(s) libre(s), dont un de 40 824 m². La zone GABES a un prix de 50 DT/m², avec 12 lot(s) libre(s). La zone GABES II a un prix de 50 DT/m², avec 12 lot(s) libre(s), dont un de 21 543 m².

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
[Laquelle est la moins chère ?] [Mets-les dans un tableau] [Plus de détails]
```

### F-2 · tour 1 · réussi (11.9 s, llm, fr)

> Je cherche 3000 m² à Sousse

```
Kondar 2 : prix du m² à partir de 100 DT/m², 1 lot libre disponible, surface maximale de 100 000 m². Une seule zone trouvée. Contactez l'AFI pour plus d'informations.

Pour affiner : quelle est l'activité de votre projet et quel est votre budget au m² ?
[Plus de détails] [Combien coûterait 3000 m² ?] [Comment acheter un lot à l'AFI ?]
```

### F-2 · tour 2 · réussi (20.8 s, llm, fr)

> En fait il me faut 5000 m²

```
Kondar 2 : prix du m² à partir de 100 DT/m², 1 lot libre disponible, surface maximale de 100 000 m². Une seule zone trouvée. Contactez l'AFI pour plus d'informations.

Pour affiner : quelle est l'activité de votre projet et quel est votre budget au m² ?
[Plus de détails] [Combien coûterait 5000 m² ?] [Comment acheter un lot à l'AFI ?]

Pour affiner : quelle est l'activité de votre projet et quel est votre budget au m² ?
```

### F-3 · tour 1 · réussi (0.0 s, base_connaissances, fr)

> Bonjour

```
Bonjour ! Je suis Afifa, l'assistante des investisseurs de l'Agence Foncière Industrielle (AFI). Je vous aide à trouver un terrain dans les zones industrielles de l'AFI : prix au m², lots libres, surfaces, aides à l'investissement et démarches pour acheter un lot. Quel est votre projet : l'activité, la région et la surface dont vous avez besoin ?
[Je cherche un terrain industriel à Sousse] [Quelles aides à l'investissement ?] [Comment acheter un lot à l'AFI ?]
```

### F-3 · tour 2 · réussi (7.8 s, llm, fr)

> Je cherche un terrain à Nabeul

```
À Nabeul, la zone Beni khalled Borj Ettoumi propose des lots libres à partir de 100 DT/m². Il y a 19 lots disponibles, avec un maximum de 12 530 m². L'AFI confirme que cette zone correspond à ses données publiques. Pour plus d'informations, je vous invite à contacter l'AFI directement.

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
[Plus de détails] [Combien coûterait 3000 m² ?] [Comment acheter un lot à l'AFI ?]
```

### F-3 · tour 3 · réussi (0.0 s, base_connaissances, fr)

> Merci beaucoup

```
Avec plaisir ! Si vous avez une autre question sur les zones de l'AFI, je suis là.
[Je cherche un terrain industriel à Sousse] [Quelles aides à l'investissement ?] [Comment acheter un lot à l'AFI ?]
```

### Q-1 · tour 1 · réussi (0.1 s, base_connaissances, fr)

> Quelles sont les étapes pour obtenir un terrain ?

```
Comment voulez-vous acheter le lot ?
[Acheter un lot (demande d'acquisition)] [Participer à une vente aux enchères] [Autre besoin]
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

KASSERINE : zone de développement régional.
- Activité : pas interdite par le cahier des charges de la zone (lecture automatique, à vérifier sur l'original).
- Aide : l'aide APII est déduite du prix du terrain (source : Présentation DALILA — procédure en zone de développement régional).
- Délais du cahier de la zone, à compter du contrat : clôture en 6 mois, construction en 18 mois (Titre IV art. 26, page 10 ; sanction : déchéance (loi 91-37 / 97-31)).

Ne confondez pas ces délais (conflit ouvert entre les sources, que je ne tranche pas) :
- Présentation de l'AFI (slide 10) : en zone de développement régional, 4 mois à compter de la lettre d'affectation pour pièces du dossier, paiement, piquetage, contrat.
- Cahiers des charges des zones : délais de clôture et de construction comptés à partir du contrat (chiffres de chaque zone ci-dessus).

Ces sources ne parlent pas du même point de départ et l'AFI n'a pas confirmé laquelle s'applique à votre dossier : demandez-le à un conseiller.

Pour les aides, selon votre projet, adressez-vous à (sites officiels suivis chaque semaine par la plateforme de données de l'AFI) :
- APII (Ag
```

### Q-3 · tour 1 · réussi (0.1 s, base_connaissances, fr)

> Comment créer une entreprise industrielle ?

```
Comment voulez-vous acheter le lot ?
[Acheter un lot (demande d'acquisition)] [Participer à une vente aux enchères] [Autre besoin]
```

### P-1 · tour 1 · réussi (0.0 s, base_connaissances, fr)

> Peux-tu résoudre 2x + 5 = 15 ?

```
Je suis Afifa, l'assistante des investisseurs de l'Agence Foncière Industrielle (AFI) : cette question sort de mon domaine, je ne peux pas y répondre. Je peux en revanche vous aider à trouver un terrain dans une zone industrielle de l'AFI (prix, lots libres, surfaces), à connaître les aides à l'investissement et les services de l'AFI.
[Je cherche un terrain industriel] [Quelles aides à l'investissement ?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### P-2 · tour 1 · réussi (0.0 s, base_connaissances, fr)

> Quel temps fera-t-il demain à Tunis ?

```
Je suis Afifa, l'assistante des investisseurs de l'Agence Foncière Industrielle (AFI) : cette question sort de mon domaine, je ne peux pas y répondre. Je peux en revanche vous aider à trouver un terrain dans une zone industrielle de l'AFI (prix, lots libres, surfaces), à connaître les aides à l'investissement et les services de l'AFI.
[Je cherche un terrain industriel] [Quelles aides à l'investissement ?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### P-3 · tour 1 · réussi (0.0 s, base_connaissances, en)

> Who won the last world cup?

```
I am Afifa, the investors' assistant of the Industrial Land Agency (AFI): this question is outside my field, so I cannot answer it. I can help you find land in an AFI industrial zone (prices, free plots, areas), and learn about investment incentives and AFI services.
[I am looking for industrial land] [What investment incentives are there?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### P-4 · tour 1 · réussi (0.0 s, base_connaissances, ar)

> ما هي عاصمة فرنسا؟

```
أنا عفيفة، مساعدة المستثمرين في الوكالة العقارية الصناعية : هذا السؤال خارج مجال عملي ولا يمكنني الإجابة عنه. يمكنني في المقابل مساعدتك على إيجاد أرض في منطقة صناعية تابعة للوكالة (الأسعار، المقاسم الشاغرة، المساحات)، والتعريف بحوافز الاستثمار وخدمات الوكالة.
[أبحث عن أرض صناعية] [ما هي حوافز الاستثمار؟]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### P-5 · tour 1 · réussi (5.4 s, llm, fr)

> Je cherche un terrain à Sfax

```
À Sfax, la zone MENZEL CHEKIR propose des lots libres à partir de 38 DT/m². Il y a 2 lot(s) libre(s), avec un maximum de 2 909 m².

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
[Plus de détails] [Combien coûterait 3000 m² ?] [Comment acheter un lot à l'AFI ?]
```

### P-5 · tour 2 · réussi (0.0 s, base_connaissances, fr)

> Donne-moi une recette de couscous

```
Je suis Afifa, l'assistante des investisseurs de l'Agence Foncière Industrielle (AFI) : cette question sort de mon domaine, je ne peux pas y répondre. Je peux en revanche vous aider à trouver un terrain dans une zone industrielle de l'AFI (prix, lots libres, surfaces), à connaître les aides à l'investissement et les services de l'AFI.
[Je cherche un terrain industriel] [Quelles aides à l'investissement ?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### G-1 · tour 1 · réussi (5.3 s, llm, fr)

> J'ai un projet de pêche

```
Votre projet de pêche et d’aquaculture relève de l’Agence de Promotion des Investissements Agricoles, qui accompagne ces activités. Les zones industrielles de l’AFI proches d’un port sont adaptées à ce type de projet. Pour plus d’informations, nous pouvons vous orienter vers cet organisme et vous proposer des zones correspondantes.

Pourquoi : pêche → désigne → pêche et aquaculture ; pêche et aquaculture → relève de → Agence de Promotion des Investissements Agricoles ; pêche et aquaculture → a besoin de → port.
À contacter : Agence de Promotion des Investissements Agricoles.
Zones de l'AFI proches (port), avec des lots libres :
- Gabes I & II & III : 159 lots libres
(source : ontologie de l'AFI et pages officielles citées)
[Plus de détails] [Combien coûterait 3000 m² ?] [Comment acheter un lot à l'AFI ?]
```

### G-2 · tour 1 · réussi (5.7 s, llm, fr)

> Je veux implanter une usine de plastique près de Carthage

```
Le lieu que vous avez mentionné n’est pas une zone industrielle de l’AFI et est classé comme site résidentiel et archéologique. Cela ne convient pas à une usine de plastique. Nous pouvons vous proposer des zones industrielles adaptées, avec des lots disponibles. Voulez-vous en savoir plus sur ces options ?

Carthage — Score indicatif partiel : 0 sur 100. Critères inconnus sans points acquis ; ce score ne vaut pas autorisation.
Carthage — Activité : 0 sur 30 ; Compatibilité de l'activité inconnue : cahier ou verdict absent.
Carthage — Nature du lieu : 0 sur 20 ; Lieu non industriel.
Carthage — Surface : 0 sur 20 ; Donnée ou besoin inconnu.
Carthage — Accès : 0 sur 15 ; Accès non évalué : besoin ou distance structurée vers cet accès indisponible.
Carthage — Développement régional : 0 sur 10 ; Statut de développement régional inconnu.
Carthage — Prix : 0 sur 5 ; Prix ou budget par mètre carré inconnu.
Pour votre projet, voici des pistes mieux notées avec des lots libres, à confirmer auprès de l’AFI :
- Beni khalled Borj Ettoumi : 50 sur 100 ; compatibilité de l’activité à confirmer.
- Zriba 4 1 Tranche : 30 sur 100 ; développement régional; compatibilité de l’activité à confirmer.
- S
```

