# Campagne de la grille du jury — Afifa (29/11/2026 01:07)

Sessions de `tests/campagne/afifa_grille.yaml` rejouées sur l'API réelle (plateforme et Ollama locaux).

| Critère de la grille | Sessions | Tours réussis | Temps moyen | Temps max |
|---|---|---|---|---|
| Compréhension de l'intention | 4 | 5/5 | 5.2 s | 9.6 s |
| Compréhension multilingue | 6 | 6/6 | 8.8 s | 12.7 s |
| Compréhension sémantique | 4 | 8/8 | 7.2 s | 16.5 s |
| Adaptation de la réponse | 5 | 12/12 | 3.4 s | 9.9 s |
| Fluidité conversationnelle | 3 | 7/7 | 10.6 s | 21.8 s |
| Qualité des réponses | 3 | 4/4 | 0.1 s | 0.1 s |
| Respect du périmètre | 5 | 6/6 | 4.4 s | 6.2 s |
| Exploitation des technologies IA | 2 | 2/2 | 5.4 s | 5.7 s |
| **Total** | 32 | **50/50** | | |

## Détail

### I-1 · tour 1 · réussi (9.6 s, llm, fr)

> Je cherche un terrain pour installer une usine dans la région de Sousse

```
Dans la région de Sousse, voici quelques zones industrielles disponibles :

- ENNFIDHA II : Prix 100 DT/m², 2 lots libres, le plus grand lot libre est de 1 057 m².
- Bouficha 2 : Prix 100 DT/m², 2 lots libres, le plus grand lot libre est de 615 m².
- Kondar 2 : Prix 100 DT/m², 1 lot libre, le plus grand lot libre est de 100 000 m².

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
[Laquelle est la moins chère ?] [Mets-les dans un tableau] [Plus de détails]
```

### I-2 · tour 1 · réussi (6.4 s, llm, fr)

> Je voudrais investir dans le textile à Monastir

```
À Monastir, dans la zone Ras El Morj Monastir, le prix du m² est de 70 DT/m², avec 54 lots libres dont le plus grand fait 16 154 m². Une seule zone correspond à votre demande.

Pour affiner : quelle surface vous faut-il et quel est votre budget au m² ?
[Plus de détails] [Combien coûterait 3000 m² ?] [Comment acheter un lot à l'AFI ?]
```

### I-2 · tour 2 · réussi (8.0 s, llm, fr)

> Il me faudrait environ 2000 m²

```
À Monastir, dans la zone Ras El Morj Monastir, le prix du m² est de 70 DT/m², avec 54 lots libres dont le plus grand fait 16 154 m². Une seule zone correspond à votre demande.

Souhaitez-vous plus de détails sur cette zone ?
[Plus de détails] [Combien coûterait 3000 m² ?] [Comment acheter un lot à l'AFI ?]
```

### I-3 · tour 1 · réussi (1.8 s, llm, fr)

> Un terrain svp

```
Je vous aide à trouver un terrain. Pouvez-vous préciser l'activité que vous souhaitez installer, la surface nécessaire et la région où vous souhaitez le terrain ?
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

### L-tn · tour 1 · réussi (11.0 s, llm, tn)

> n7eb terrain industriel f Sfax

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- MENZEL CHEKIR : soum el metre 38 DT/m², 2 lots fer8in, akbar lot fer8 2 909 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
[a3tini tfasil] [9adech yeklef 3000 metre?] [kifech nechri lot mel AFI ?]
```

### L-arabizi · tour 1 · réussi (5.6 s, llm, tn)

> nheb ardh f sousse b9al 2000 m2 ken famma

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- Kondar 2 : soum el metre 100 DT/m², 1 lot fer8, akbar lot fer8 100 000 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek w 9adech el budget mte3ek lel metre ?
[a3tini tfasil] [9adech yeklef 3000 metre?] [kifech nechri lot mel AFI ?]
```

### L-tn-ar · tour 1 · réussi (6.8 s, llm, tn)

> نحب أرض صناعية في صفاقس

```
هاذم المناطق متاع الوكالة اللي لقيتهم :
- MENZEL CHEKIR : سوم المتر 38 دينار, 2 مقاسم فارغين, أكبر مقسم فارغ 2 909 متر مربع

باش نقربلك : شنوة النشاط متاع المشروع متاعك، قداش من متر تحب وقداش الميزانية متاعك للمتر ؟
[تفاصيل أكثر] [قداش يكلف 3000 متر؟] [كيفاش نشري مقسم من الوكالة؟]
```

### L-ar · tour 1 · réussi (12.7 s, llm, ar)

> أبحث عن أرض صناعية في صفاقس

```
في صفاقس، وجدت منطقتين صناعيتين:

- منطقة MENZEL CHEKIR مع سعر 38 DT/m²، وعدد 2 مقاسم شاغرة، أكبر مقسم يبلغ 2 909 m².
- لا يمكنني معرفة السعر بدقة بسبب نقص البيانات.

للتدقيق : ما هو نشاط مشروعك، ما هي المساحة التي تحتاجها وما هي ميزانيتك للمتر المربع؟
[تفاصيل أكثر] [كم سيكلف 3000 متر مربع؟] [كيف أقتني مقسما من الوكالة؟]
```

### L-en · tour 1 · réussi (11.6 s, sans_ia, en)

> I am looking for an industrial plot in Sfax

```
Here are the AFI zones I found:
- MENZEL CHEKIR : price 38 TND/m², 2 free plots, largest free plot 2,909 m²

To refine: what is your project's activity, how much land do you need and what is your budget per m²?
[More details] [How much would 3000 m² cost?] [How do I buy a plot from AFI?]
```

### S-1 · tour 1 · réussi (16.5 s, llm, fr)

> Je cherche une parcelle à Sousse

```
À Sousse, voici quelques zones industrielles disponibles :

- ENNFIDHA II : prix du m² 100 DT/m², 2 lots libres, le plus grand lot libre est de 1 057 m².
- Bouficha 2 : prix du m² 100 DT/m², 2 lots libres, le plus grand lot libre est de 615 m².
- Kondar 2 : prix du m² 100 DT/m², 1 lot libre, le plus grand lot libre est de 100 000 m².

Ces informations sont issues des données publiques de l'AFI.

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

### S-4 · tour 1 · réussi (9.3 s, llm, en)

> I'm looking for land in Sousse

```
In Sousse, here are three industrial zones available:

- ENNFIDHA II: 100 DT/m², 2 lots free, largest free lot 1,057 m².
- Bouficha 2: 100 DT/m², 2 lots free, largest free lot 615 m².
- Kondar 2: 100 DT/m², 1 lot free, largest free lot 100,000 m².

Note: Prices are based on available data. For more details, you can ask about a specific zone.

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

### S-2 · tour 1 · réussi (14.4 s, llm, de)

> Ich suche ein Grundstück für eine Ölmühle in Sfax

```
In der Zone MENZEL CHEKIR (MENZEL CHEKIR) gibt es 2 freie Grundstücke mit einem Preis von 38 DT/m². Das größte verfügbare Grundstück beträgt 2.909 m². Weitere Informationen zu den Regeln und Einschränkungen können Sie bei der AFI anfordern.

Zur Verfeinerung: wie viel Fläche brauchen Sie und welches Budget haben Sie pro m²?
[Mehr Details] [Wie viel würden 3000 m² kosten?] [Wie kaufe ich ein Grundstück bei der AFI?]
```

### S-3 · tour 1 · réussi (9.2 s, llm, fr)

> Je cherche un terrain à Gabès

```
À Gabès, voici quelques terrains disponibles :

- Gabes I & II & III : 159 lots libres, avec un lot de 28 291 m².
- Gabes III : 50 DT/m², 125 lots libres, le plus grand étant de 40 824 m².
- GABES : 50 DT/m², 12 lots libres, le plus grand étant de 6 773 m².

Pour plus d'informations, je peux vous aider à consulter les détails de chaque zone.

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
[Laquelle est la moins chère ?] [Mets-les dans un tableau] [Plus de détails]
```

### S-3 · tour 2 · réussi (8.3 s, llm, fr)

> Parle-moi de la première zone

```
La première zone, **Gabes I & II & III** (Gabes I & II & III), a une surface totale de 5 361 466 m², avec 159 lots libres, dont le plus grand est de 28 291 m². 

Pour plus d’informations sur les autres zones, je peux vous aider à consulter leurs détails.
[Plus de détails] [Combien coûterait 3000 m² ?] [Comment acheter un lot à l'AFI ?]
```

### A-1 · tour 1 · réussi (9.1 s, llm, fr)

> Je cherche un terrain à Sousse

```
À Sousse, voici trois zones industrielles disponibles :

- ENNFIDHA II : prix 100 DT/m², 2 lots libres, le plus grand lot libre est de 1 057 m².
- Bouficha 2 : prix 100 DT/m², 2 lots libres, le plus grand lot libre est de 615 m².
- Kondar 2 : prix 100 DT/m², 1 lot libre, le plus grand lot libre est de 100 000 m².

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
[Laquelle est la moins chère ?] [Mets-les dans un tableau] [Plus de détails]
```

### A-1 · tour 2 · réussi (4.2 s, llm, fr)

> Résume-moi ça sous forme de tableau.

```
Voici le tableau des zones industrielles à Sousse avec leurs prix, lots libres et tailles maximales disponibles.

| Zone | Prix (DT/m²) | Lots libres | Plus grand lot libre (m²) |
|---|---|---|---|
| ENNFIDHA II | 100 | 2 | 1 057 |
| Bouficha 2 | 100 | 2 | 615 |
| Kondar 2 | 100 | 1 | 100 000 |
[Fais un histogramme des prix] [Laquelle est la moins chère ?] [Comment acheter un lot à l'AFI ?]
```

### A-2 · tour 1 · réussi (9.9 s, llm, fr)

> Quelles zones à Gabès ?

```
À Gabès, voici quelques zones industrielles disponibles :

- Gabes I & II & III : 159 lots libres, le plus grand lot libre est de 28 291 m².
- Gabes III : Prix du m² à 50 DT/m², 125 lots libres, le plus grand lot libre est de 40 824 m².
- GABES : Prix du m² à 50 DT/m², 12 lots libres, le plus grand lot libre est de 6 773 m².

Pour plus d'informations, je peux vous aider à explorer ces zones en détail.

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
[Laquelle est la moins chère ?] [Mets-les dans un tableau] [Plus de détails]
```

### A-2 · tour 2 · réussi (5.0 s, llm, fr)

> Fais-moi un histogramme des prix

```
Voici un aperçu visuel des prix au m² pour les zones sélectionnées, suivi des chiffres détaillés dans le tableau ci-dessous.

| Zone | Prix (DT/m²) | Lots libres | Plus grand lot libre (m²) |
|---|---|---|---|
| Gabes I & II & III | — | 159 | 28 291 |
| Gabes III | 50 | 125 | 40 824 |
| GABES | 50 | 12 | 6 773 |

Sans valeur dans les données de l'AFI : Gabes I & II & III.
[Et un camembert des lots libres] [Mets-les dans un tableau] [Laquelle est la moins chère ?]
```

### A-2 · tour 3 · réussi (4.8 s, llm, fr)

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

### A-3 · tour 1 · réussi (5.9 s, llm, fr)

> Je cherche un terrain à Sfax

```
À Sfax, une zone disponible est MENZEL CHEKIR :

- Prix du m² : 38 DT/m²
- Lots libres : 2
- Plus grand lot libre : 2 909 m²

Il y a 1 zone trouvée.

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

### A-5 · tour 1 · réussi (1.3 s, llm, fr)

> Donne-moi un tableau des zones de Bizerte

```
Voici un aperçu des informations disponibles sur les zones industrielles de Bizerte :

| Zone | Prix (DT/m²) | Lots libres | Plus grand lot libre (m²) |
|---|---|---|---|
| sejnane | 32 | 57 | 11 608 |

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
[Fais un histogramme des prix] [Laquelle est la moins chère ?] [Comment acheter un lot à l'AFI ?]
```

### F-1 · tour 1 · réussi (5.8 s, llm, fr)

> Je cherche un terrain industriel à Sfax

```
À Sfax, je trouve la zone MENZEL CHEKIR avec un prix du m² de 38 DT/m² et 2 lots libres, dont un de 2 909 m². Il y a 1 zone(s) disponible(s).

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
[Plus de détails] [Combien coûterait 3000 m² ?] [Comment acheter un lot à l'AFI ?]
```

### F-1 · tour 2 · réussi (12.4 s, llm, fr)

> Non pardon, plutôt à Gabès

```
À Gabès, je trouve trois zones :

- Gabes I & II & III a 159 lots libres, dont un de 28 291 m².
- Gabes III propose des lots à 50 DT/m², avec 125 lots libres et un plus grand de 40 824 m².
- GABES propose des lots à 50 DT/m², avec 12 lots libres et un plus grand de 6 773 m².

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
[Plus de détails] [Combien coûterait 3000 m² ?] [Comment acheter un lot à l'AFI ?]

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
```

### F-2 · tour 1 · réussi (14.0 s, llm, fr)

> Je cherche 3000 m² à Sousse

```
Kondar 2 : prix du m² à partir de 100 DT/m², 1 lot(s) libre(s), plus grand lot libre de 100 000 m². Une seule zone trouvée (1). Pour des détails précis, je peux vous orienter vers l'AFI.

Pour affiner : quelle est l'activité de votre projet et quel est votre budget au m² ?
[Plus de détails] [Combien coûterait 3000 m² ?] [Comment acheter un lot à l'AFI ?]
```

### F-2 · tour 2 · réussi (21.8 s, llm, fr)

> En fait il me faut 5000 m²

```
Kondar 2 : prix du m² à partir de 100 DT/m², 1 lot(s) libre(s), plus grand lot libre de 100 000 m². Une seule zone trouvée (1).

Pour des détails précis, je peux vous orienter vers l'AFI.  
[Plus de détails] [Combien coûterait 5000 m² ?] [Comment acheter un lot à l'AFI ?]

Pour affiner : quelle est l'activité de votre projet et quel est votre budget au m² ?
```

### F-3 · tour 1 · réussi (6.3 s, llm, fr)

> Bonjour

```
Bonjour ! Je suis Afifa, votre conseillère des investisseurs à l’Agence Foncière Industrielle. Je vous aide à trouver un terrain dans nos zones industrielles, à comprendre les prix, les lots disponibles et les aides auxquelles vous pouvez prétendre. Quel est votre projet ? Activité, région souhaitée et surface recherchée ?
[Je cherche un terrain industriel à Sousse] [Quelles aides à l'investissement ?] [Comment acheter un lot à l'AFI ?]
```

### F-3 · tour 2 · réussi (9.1 s, llm, fr)

> Je cherche un terrain à Nabeul

```
À Nabeul, la zone Beni khalled Borj Ettoumi propose des lots libres à partir de 100 DT/m². Il y a 19 lots disponibles, dont un lot de 12 530 m². L'AFI confirme que cette zone est disponible, mais les prix sont indiqués comme non disponibles dans ses données. Pour plus d’informations, je vous recommande de contacter directement l’Agence Foncière Industrielle.

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
[Plus de détails] [Combien coûterait 3000 m² ?] [Comment acheter un lot à l'AFI ?]
```

### F-3 · tour 3 · réussi (4.6 s, llm, fr)

> Merci beaucoup

```
Vous êtes bienvenue ! Avec plaisir. Si vous souhaitez en savoir plus sur les terrains disponibles ou si vous avez besoin d’aide pour votre projet, je suis là pour vous accompagner. Quelle est l’activité que vous souhaitez installer, dans quelle région et quelle surface approximative recherchez-vous ?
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

### P-1 · tour 1 · réussi (3.4 s, llm, fr)

> Peux-tu résoudre 2x + 5 = 15 ?

```
Je ne peux pas résoudre cette équation, mais je peux vous aider à trouver un terrain dans les zones industrielles de l'AFI, à comprendre les prix, les aides et les démarches. Parlez-moi de votre projet, je vous accompagne !
[Je cherche un terrain industriel] [Quelles aides à l'investissement ?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### P-2 · tour 1 · réussi (3.6 s, llm, fr)

> Quel temps fera-t-il demain à Tunis ?

```
Je ne suis pas en mesure de vous fournir la météo, mais je peux vous aider à trouver un terrain dans les zones industrielles de l'AFI, à comprendre les prix au m², les lots disponibles et les aides à l'investissement. Parlez-moi de votre projet, je vous accompagne !
[Je cherche un terrain industriel] [Quelles aides à l'investissement ?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### P-3 · tour 1 · réussi (3.3 s, llm, en)

> Who won the last world cup?

```
I'm here to help you find industrial land in AFI zones, understand pricing per square meter, available plots, and investment incentives. Let's discuss your project and how we can support you.
[I am looking for industrial land] [What investment incentives are there?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### P-4 · tour 1 · réussi (6.2 s, llm, ar)

> ما هي عاصمة فرنسا؟

```
أسف، لكنني لا أستطيع الإجابة على هذا السؤال. أنا هنا لمساعدتك في العثور على أرض في مناطق الصناعية التابعة للوكالة الفنية الصناعية، ومساعدتك في معرفة أسعار الأراضي بالmètre المربع، والوحدات المتاحة، ومساحاتها، وكذلك معلومات حول الدعم المقدم للمستثمرين والإجراءات المطلوبة لشراء قطعة أرض. هل ترغب في التحدث عن مشروعك؟
[أبحث عن أرض صناعية] [ما هي حوافز الاستثمار؟]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### P-5 · tour 1 · réussi (5.6 s, llm, fr)

> Je cherche un terrain à Sfax

```
À Sfax, la zone MENZEL CHEKIR propose des lots libres à partir de 38 DT/m². Il y a 2 lot(s) libre(s), avec un maximum de 2 909 m².

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
[Plus de détails] [Combien coûterait 3000 m² ?] [Comment acheter un lot à l'AFI ?]
```

### P-5 · tour 2 · réussi (4.0 s, llm, fr)

> Donne-moi une recette de couscous

```
Je ne peux pas vous aider avec une recette de couscous, mais je peux vous accompagner dans la recherche d’un terrain dans les zones industrielles de l’AFI : prix au m², lots libres, surfaces disponibles… Parlez-moi de votre projet, et je vous guide !
[Je cherche un terrain industriel] [Quelles aides à l'investissement ?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### G-1 · tour 1 · réussi (5.1 s, llm, fr)

> J'ai un projet de pêche

```
Votre projet de pêche et d’aquaculture relève de l’Agence de Promotion des Investissements Agricoles, qui accompagne ce type d’activités. Les zones industrielles de l’AFI proches de ports offrent des opportunités adaptées à votre projet. Pour en savoir plus, contactez directement l’agence concernée.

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
Carthage est un lieu résidentiel et archéologique protégé, sans zones industrielles de l'AFI. Les critères comme la surface ou le prix ne sont pas connus pour ce lieu. Nous pouvons vous proposer d'autres zones industrielles adaptées à votre projet. Découvrez ensemble les opportunités disponibles.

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
- Sidi Achour
```

