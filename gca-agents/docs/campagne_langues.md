# Campagne de la grille du jury — Afifa (29/11/2026 01:52)

Sessions de `tests/campagne/afifa_grille.yaml` rejouées sur l'API réelle (plateforme et Ollama locaux).

| Critère de la grille | Sessions | Tours réussis | Temps moyen | Temps max |
|---|---|---|---|---|
| Respect du périmètre | 9 | 8/9 | 6.0 s | 8.5 s |
| Recherche et précisions | 9 | 9/9 | 16.7 s | 20.3 s |
| Références au contexte | 9 | 18/18 | 6.5 s | 20.3 s |
| Tableau | 9 | 18/18 | 9.3 s | 23.8 s |
| Graphique | 9 | 18/18 | 10.2 s | 20.3 s |
| Services de l'AFI | 9 | 8/9 | 0.1 s | 0.1 s |
| Correction | 9 | 18/18 | 12.4 s | 25.0 s |
| **Total** | 63 | **97/99** | | |

## Détail

### fr-recherche · tour 1 · réussi (9.4 s, llm, fr)

> Je cherche un terrain industriel à Sousse

```
À Sousse, voici quelques zones industrielles disponibles :

- ENNFIDHA II : Prix 100 DT/m², 2 lots libres, le plus grand lot est de 1 057 m².
- Bouficha 2 : Prix 100 DT/m², 2 lots libres, le plus grand lot est de 615 m².
- Kondar 2 : Prix 100 DT/m², 1 lot libre, le plus grand lot est de 100 000 m².

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
[Laquelle est la moins chère ?] [Mets-les dans un tableau] [Plus de détails]
```

### fr-reference · tour 1 · réussi (9.4 s, llm, fr)

> Je cherche un terrain industriel à Sousse

```
À Sousse, trois zones industrielles correspondent à votre recherche :

- ENNFIDHA II : 100 DT/m², 2 lots libres, le plus grand lot libre est de 1 057 m².
- Bouficha 2 : 100 DT/m², 2 lots libres, le plus grand lot libre est de 615 m².
- Kondar 2 : 100 DT/m², 1 lot libre, le plus grand lot libre est de 100 000 m².

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
[Laquelle est la moins chère ?] [Mets-les dans un tableau] [Plus de détails]
```

### fr-reference · tour 2 · réussi (0.1 s, base_connaissances, fr)

> Laquelle est la moins chère ?

```
Ces zones ont le même prix, le plus bas : ENNFIDHA II, Bouficha 2, Kondar 2 (100 DT/m²).
(Parmi les zones de ma réponse précédente ; chiffres relus à l'instant.)
[Laquelle est la moins chère ?] [Mets-les dans un tableau] [Plus de détails]
```

### fr-tableau · tour 1 · réussi (10.9 s, llm, fr)

> Je cherche un terrain industriel à Sousse

```
À Sousse, voici quelques terrains industriels disponibles :

- ENNFIDHA II : Prix 100 DT/m², avec 2 lots libres, le plus grand étant de 1 057 m².
- Bouficha 2 : Prix 100 DT/m², avec 2 lots libres, le plus grand étant de 615 m².
- Kondar 2 : Prix 100 DT/m², avec 1 lot libre, le plus grand étant de 100 000 m².

3 zones trouvées en tout. Pour plus d'informations, je peux vous aider à consulter les détails de chaque zone.

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
[Laquelle est la moins chère ?] [Mets-les dans un tableau] [Plus de détails]
```

### fr-tableau · tour 2 · réussi (2.9 s, llm, fr)

> Mets-les dans un tableau

```
Voici le tableau des zones disponibles à Sousse, avec leurs prix, lots libres et tailles maximales :

| Zone | Prix (DT/m²) | Lots libres | Plus grand lot libre (m²) |
|---|---|---|---|
| ENNFIDHA II | 100 | 2 | 1 057 |
| Bouficha 2 | 100 | 2 | 615 |
| Kondar 2 | 100 | 1 | 100 000 |
[Fais un histogramme des prix] [Laquelle est la moins chère ?] [Comment acheter un lot à l'AFI ?]
```

### fr-graphique · tour 1 · réussi (9.6 s, llm, fr)

> Je cherche un terrain industriel à Sousse

```
À Sousse, voici trois zones industrielles disponibles :

- ENNFIDHA II : prix 100 DT/m², 2 lots libres, le plus grand étant de 1 057 m².
- Bouficha 2 : prix 100 DT/m², 2 lots libres, le plus grand étant de 615 m².
- Kondar 2 : prix 100 DT/m², 1 lot libre, le plus grand étant de 100 000 m².

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
[Laquelle est la moins chère ?] [Mets-les dans un tableau] [Plus de détails]
```

### fr-graphique · tour 2 · réussi (4.0 s, llm, fr)

> Fais un histogramme des prix

```
Voici un aperçu visuel des prix par zone, suivi du détail numérique pour mieux comparer et choisir.

| Zone | Prix (DT/m²) | Lots libres | Plus grand lot libre (m²) |
|---|---|---|---|
| ENNFIDHA II | 100 | 2 | 1 057 |
| Bouficha 2 | 100 | 2 | 615 |
| Kondar 2 | 100 | 1 | 100 000 |
[Et un camembert des lots libres] [Mets-les dans un tableau] [Laquelle est la moins chère ?]
```

### fr-perimetre · tour 1 · réussi (3.3 s, llm, fr)

> Peux-tu résoudre 2x + 5 = 15 ?

```
Je ne peux pas résoudre cette équation, mais je peux vous aider à trouver un terrain dans les zones industrielles de l'AFI, à comprendre les prix, les aides et les démarches. Parlez-moi de votre projet, je vous accompagne !
[Je cherche un terrain industriel] [Quelles aides à l'investissement ?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### fr-service · tour 1 · réussi (0.1 s, base_connaissances, fr)

> La banque me demande un papier pour mon prêt

```
Pour quel besoin la banque vous demande-t-elle ce document ?
[Obtenir un prêt sur mon lot (hypothèque)] [Le prêt est remboursé (mainlevée)] [Autre besoin]
```

### fr-correction · tour 1 · réussi (6.9 s, llm, fr)

> Je cherche un terrain à Sfax

```
À Sfax, la zone MENZEL CHEKIR propose des lots libres à partir de 38 DT/m². Il y a 2 lot(s) libre(s), dont un de 2 909 m². L'AFI confirme que cette zone est disponible, mais le prix exact n'est pas indiqué dans les données.

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
[Plus de détails] [Combien coûterait 3000 m² ?] [Comment acheter un lot à l'AFI ?]
```

### fr-correction · tour 2 · réussi (11.6 s, llm, fr)

> Non, plutôt à Gabès

```
À Gabès, la zone Gabes I & II & III propose 159 lot(s) libre(s), dont un de 28 291 m². La zone Gabes III a un prix minimum de 50 DT/m² et 125 lot(s) libre(s), dont un de 40 824 m². Enfin, la zone GABES propose 12 lot(s) libre(s), dont un de 6 773 m² à partir de 50 DT/m².

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
[Laquelle est la moins chère ?] [Mets-les dans un tableau] [Plus de détails]
```

### en-recherche · tour 1 · réussi (17.4 s, llm, en)

> I'm looking for industrial land in Sousse

```
Here are three industrial zones available in Sousse:

- ENNFIDHA II: Price 100 DT/m², 2 available lots, largest free lot 1,057 m².
- Bouficha 2: Price 100 DT/m², 2 available lots, largest free lot 615 m².
- Kondar 2: Price 100 DT/m², 1 available lots, largest free lot 100,000 m².

Note: The price per square meter is based on the latest data. For more details about each zone, you can ask for specific information.

To refine: what is your project's activity, how much land do you need and what is your budget per m²?
[Which one is the cheapest?] [Put them in a table] [More details]
```

### en-reference · tour 1 · réussi (10.3 s, llm, en)

> I'm looking for industrial land in Sousse

```
In Sousse, I found 3 industrial zones with available plots:

- ENNFIDHA II: Price 100 DT/m², 2 lots free, largest plot 1,057 m².
- Bouficha 2: Price 100 DT/m², 2 lots free, largest plot 615 m².
- Kondar 2: Price 100 DT/m², 1 lot free, largest plot 100,000 m².

Note: Some prices are not available in AFI's data.

To refine: what is your project's activity, how much land do you need and what is your budget per m²?
[Which one is the cheapest?] [Put them in a table] [More details]
```

### en-reference · tour 2 · réussi (0.1 s, base_connaissances, en)

> Which one is the cheapest?

```
These zones have the same, lowest price: ENNFIDHA II, Bouficha 2, Kondar 2 (100 TND/m²).
(Among the zones of my previous answer; figures just re-read.)
[Which one is the cheapest?] [Put them in a table] [More details]
```

### en-tableau · tour 1 · réussi (11.0 s, llm, en)

> I'm looking for industrial land in Sousse

```
In Sousse, here are three industrial zones with available land:

- ENNFIDHA II: Price 100 DT/m², 2 lots free, largest free lot 1,057 m².
- Bouficha 2: Price 100 DT/m², 2 lots free, largest free lot 615 m².
- Kondar 2: Price 100 DT/m², 1 lot free, largest free lot 100,000 m².

Note: Some prices are not available in AFI's data. For confirmation and more details, contact AFI directly.

To refine: what is your project's activity, how much land do you need and what is your budget per m²?
[Which one is the cheapest?] [Put them in a table] [More details]
```

### en-tableau · tour 2 · réussi (3.5 s, llm, en)

> Put them in a table

```
Here is the table of the zones:

| Zone | Price (TND/m²) | Free plots | Largest free plot (m²) |
|---|---|---|---|
| ENNFIDHA II | 100 | 2 | 1,057 |
| Bouficha 2 | 100 | 2 | 615 |
| Kondar 2 | 100 | 1 | 100,000 |
[Show me a bar chart of the prices] [Which one is the cheapest?] [How do I buy a plot from AFI?]
```

### en-graphique · tour 1 · réussi (10.2 s, llm, en)

> I'm looking for industrial land in Sousse

```
In Sousse, here are three industrial zones with available land:

- ENNFIDHA II: 100 DT/m², 2 lots free, largest plot 1,057 m².
- Bouficha 2: 100 DT/m², 2 lots free, largest plot 615 m².
- Kondar 2: 100 DT/m², 1 lot free, largest plot 100,000 m².

Note: Prices are based on AFI data. For more details, contact AFI directly.

To refine: what is your project's activity, how much land do you need and what is your budget per m²?
[Which one is the cheapest?] [Put them in a table] [More details]
```

### en-graphique · tour 2 · réussi (7.8 s, base_connaissances, en)

> Show me a bar chart of the prices

```
Here is the chart (bars): price per m² (TND), zone by zone. The values are in the table:

| Zone | Price (TND/m²) | Free plots | Largest free plot (m²) |
|---|---|---|---|
| ENNFIDHA II | 100 | 2 | 1,057 |
| Bouficha 2 | 100 | 2 | 615 |
| Kondar 2 | 100 | 1 | 100,000 |
[And a pie chart of the free plots] [Put them in a table] [Which one is the cheapest?]
```

### en-perimetre · tour 1 · réussi (3.4 s, llm, en)

> Can you solve 2x + 5 = 15?

```
I'm here to help you find industrial land in AFI zones, understand prices per square meter, available plots, and investment support. Let's talk about your project!
[I am looking for industrial land] [What investment incentives are there?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### en-service · tour 1 · réussi (0.1 s, base_connaissances, en)

> The bank is asking me for a document for my loan

```
What does the bank need this document for?
[Get a loan on my plot (mortgage)] [The loan is repaid (release)] [Something else]
```

### en-correction · tour 1 · réussi (6.4 s, llm, en)

> I'm looking for land in Sfax

```
In Sfax, the zone MENZEL CHEKIR has 38 DT/m² pricing, with 2 available lots, and the largest lot being 2,909 m². Note that price details may require confirmation from AFI.

To refine: what is your project's activity, how much land do you need and what is your budget per m²?
[More details] [How much would 3000 m² cost?] [How do I buy a plot from AFI?]
```

### en-correction · tour 2 · réussi (11.6 s, llm, en)

> No, rather in Gabes

```
In Gabes, the zone Gabes I & II & III has 159 available lots, with the largest being 28,291 m². The zone Gabes III offers land at 50 DT/m², with 125 lots available and the largest lot being 40,824 m². Lastly, the zone GABES also offers land at 50 DT/m², with 12 lots available and the largest lot being 6,773 m².

To refine: what is your project's activity, how much land do you need and what is your budget per m²?
[Which one is the cheapest?] [Put them in a table] [More details]
```

### ar-recherche · tour 1 · réussi (19.5 s, llm, ar)

> أبحث عن أرض صناعية في سوسة

```
في سوسة، وجدنا ثلاث مناطق صناعية متوفرة:

- في ENNFIDHA II، يبدأ سعر المتر المربع من 100 DT/m²، مع 2 مقاسم شاغرة، والأكبر هو 1 057 m².
- في Bouficha 2، يبدأ سعر المتر المربع من 100 DT/m²، مع 2 مقاسم شاغرة، والأكبر هو 615 m².
- في Kondar 2، يبدأ سعر المتر المربع من 100 DT/m²، مع 1 مقاسم شاغرة، والأكبر هو 100 000 m².

للتدقيق : ما هو نشاط مشروعك، ما هي المساحة التي تحتاجها وما هي ميزانيتك للمتر المربع؟
[أيها الأرخص؟] [ضعها في جدول] [تفاصيل أكثر]
```

### ar-reference · tour 1 · réussi (12.3 s, llm, ar)

> أبحث عن أرض صناعية في سوسة

```
في سوسة، وجدنا 3 مناطق صناعية متوفرة:

- ENNFIDHA II : سعر المتر المربع 100 DT/m²، مع 2 مقاسم شاغرة، وال最大的 مقاسم شاغرة هو 1 057 m².
- Bouficha 2 : سعر المتر المربع 100 DT/m²، مع 2 مقاسم شاغرة، وال最大的 مقاسم شاغرة هو 615 m².
- Kondar 2 : سعر المتر المربع 100 DT/m²، مع 1 مقاسم شاغرة، وال最大的 مقاسم شاغرة هو 100 000 m².

للتدقيق : ما هو نشاط مشروعك، ما هي المساحة التي تحتاجها وما هي ميزانيتك للمتر المربع؟
[أيها الأرخص؟] [ضعها في جدول] [تفاصيل أكثر]
```

### ar-reference · tour 2 · réussi (0.1 s, base_connaissances, ar)

> أيها الأرخص؟

```
هذه المناطق لها نفس السعر الأدنى : ENNFIDHA II, Bouficha 2, Kondar 2 (100 دينار للمتر المربع).
(من بين مناطق إجابتي السابقة ؛ الأرقام محينة الآن.)
[أيها الأرخص؟] [ضعها في جدول] [تفاصيل أكثر]
```

### ar-tableau · tour 1 · réussi (12.4 s, llm, ar)

> أبحث عن أرض صناعية في سوسة

```
في سوسة، وجدنا 3 مناطق صناعية:

- في ENNFIDHA II، السعر هو 100 DT/m²، مع 2 مقاسم خالي ومجال أقصى هو 1 057 m².
- في Bouficha 2، السعر هو 100 DT/m²، مع 2 مقاسم خالي ومجال أقصى هو 615 m².
- في Kondar 2، السعر هو 100 DT/m²، مع 1 مقاسم خالي ومجال أقصى هو 100 000 m².

للتدقيق : ما هو نشاط مشروعك، ما هي المساحة التي تحتاجها وما هي ميزانيتك للمتر المربع؟
[أيها الأرخص؟] [ضعها في جدول] [تفاصيل أكثر]
```

### ar-tableau · tour 2 · réussi (5.2 s, llm, ar)

> ضعها في جدول

```
هذا جدول المناطق المتاحة في سوسة مع تفاصيل السعر والمقاسم الشاغرة:

| المنطقة | السعر (دينار/م²) | المقاسم الشاغرة | أكبر مقسم شاغر (م²) |
|---|---|---|---|
| ENNFIDHA II | 100 | 2 | 1 057 |
| Bouficha 2 | 100 | 2 | 615 |
| Kondar 2 | 100 | 1 | 100 000 |
[اعرض رسما بيانيا للأسعار] [أيها الأرخص؟] [كيف أقتني مقسما من الوكالة؟]
```

### ar-graphique · tour 1 · réussi (12.9 s, llm, ar)

> أبحث عن أرض صناعية في سوسة

```
في سوسة، وجدت 3 مناطق صناعية متاحة:

- في ENNFIDHA II، سعر المتر المربع هو 100 DT/m²، مع 2 مقاسم شاغرة، وال أكبر مقاسم شاغرة هو 1 057 m².
- في Bouficha 2، سعر المتر المربع هو 100 DT/m²، مع 2 مقاسم شاغرة، وال أكبر مقاسم شاغرة هو 615 m².
- في Kondar 2، سعر المتر المربع هو 100 DT/m²، مع 1 مقاسم شاغرة، وال أكبر مقاسم شاغرة هو 100 000 m².

للتدقيق : ما هو نشاط مشروعك، ما هي المساحة التي تحتاجها وما هي ميزانيتك للمتر المربع؟
[أيها الأرخص؟] [ضعها في جدول] [تفاصيل أكثر]
```

### ar-graphique · tour 2 · réussi (6.3 s, llm, ar)

> اعرض رسما بيانيا للأسعار

```
إليك مخططًا يوضح توزيع أسعار المتر المربع حسب المناطق الصناعية المتاحة، مع جدول يعرض القيم المقابلة لكل منطقة.

| المنطقة | السعر (دينار/م²) | المقاسم الشاغرة | أكبر مقسم شاغر (م²) |
|---|---|---|---|
| ENNFIDHA II | 100 | 2 | 1 057 |
| Bouficha 2 | 100 | 2 | 615 |
| Kondar 2 | 100 | 1 | 100 000 |
[رسم بياني دائري للمقاسم الشاغرة] [ضعها في جدول] [أيها الأرخص؟]
```

### ar-perimetre · tour 1 · réussi (5.2 s, llm, ar)

> هل يمكنك حل المعادلة 2x + 5 = 15؟

```
أنا أستطيع مساعدتك في العثور على أرض في مناطق الصناعة التابعة لوكالة الأراضي الصناعية، وفهم الأسعار والمساحات المتاحة والمنح المقدمة للاستثمار. هل يمكنك تellingني عن مشروعك؟
[أبحث عن أرض صناعية] [ما هي حوافز الاستثمار؟]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### ar-service · tour 1 · réussi (0.1 s, base_connaissances, ar)

> البنك يطلب مني وثيقة من أجل القرض

```
لأي غرض يطلب منك البنك هذه الوثيقة؟
[الحصول على قرض بضمان المقسم (رهن)] [سددت القرض (رفع اليد)] [حاجة أخرى]
```

### ar-correction · tour 1 · réussi (8.9 s, llm, ar)

> أبحث عن أرض في صفاقس

```
في صفاقس، وجدت منطقة MENZEL CHEKIR (MENZEL CHEKIR) مع سعر 38 DT/m² وعدد 2 من الأراضي المتاحة، أكبرها 2 909 م². تُرجى ملاحظة أن السعر قد لا يكون متوفرًا في البيانات، ولذلك يُفضل التأكد من المعلومة لدى AFI.

للتدقيق : ما هو نشاط مشروعك، ما هي المساحة التي تحتاجها وما هي ميزانيتك للمتر المربع؟
[تفاصيل أكثر] [كم سيكلف 3000 متر مربع؟] [كيف أقتني مقسما من الوكالة؟]
```

### ar-correction · tour 2 · réussi (24.5 s, llm, ar)

> لا، بل في قابس

```
في قابس، وجدت أربع مناطق:

- **Gabes I & II & III** : 159 مقاسم شاغرة، أكبرها 28 291 م².
- **Gabes III** : سعر 50 DT/m²، 125 مقاسم شاغرة، أكبرها 40 824 م².
- **GABES** : سعر 50 DT/m²، 12 مقاسم شاغرة، أكبرها 6 773 م².
- **GABES II** : سعر 50 DT/m²، 12 مقاسم شاغرة، أكبرها 21 543 م².

للتدقيق : ما هو نشاط مشروعك، ما هي المساحة التي تحتاجها وما هي ميزانيتك للمتر المربع؟
[أيها الأرخص؟] [ضعها في جدول] [تفاصيل أكثر]
```

### tn-recherche · tour 1 · réussi (18.7 s, llm, tn)

> n7eb terrain industriel f Sousse

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- ENNFIDHA II : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 1 057 m²
- Bouficha 2 : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 615 m²
- Kondar 2 : soum el metre 100 DT/m², 1 lot fer8, akbar lot fer8 100 000 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
[ama wa7da ar5es?] [a3melhom fi tableau] [a3tini tfasil]
```

### tn-reference · tour 1 · réussi (11.2 s, llm, tn)

> n7eb terrain industriel f Sousse

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- ENNFIDHA II : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 1 057 m²
- Bouficha 2 : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 615 m²
- Kondar 2 : soum el metre 100 DT/m², 1 lot fer8, akbar lot fer8 100 000 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
[ama wa7da ar5es?] [a3melhom fi tableau] [a3tini tfasil]
```

### tn-reference · tour 2 · réussi (0.1 s, base_connaissances, tn)

> ama wa7da ar5es?

```
El zones hedhom kif kif fel soum, el ar5es : ENNFIDHA II, Bouficha 2, Kondar 2 (100 DT/m²).
(Mel zones elli 9otlek 3lihom 9bal ; el ar9am t9raw tawa.)
[ama wa7da ar5es?] [a3melhom fi tableau] [a3tini tfasil]
```

### tn-tableau · tour 1 · réussi (9.4 s, llm, tn)

> n7eb terrain industriel f Sousse

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- ENNFIDHA II : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 1 057 m²
- Bouficha 2 : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 615 m²
- Kondar 2 : soum el metre 100 DT/m², 1 lot fer8, akbar lot fer8 100 000 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
[ama wa7da ar5es?] [a3melhom fi tableau] [a3tini tfasil]
```

### tn-tableau · tour 2 · réussi (4.8 s, llm, tn)

> a3melhom fi tableau

```
Hedha el tableau mta3 el zones :

| Zone | Soum (DT/m²) | Lots fer8in | Akbar lot fer8 (m²) |
|---|---|---|---|
| ENNFIDHA II | 100 | 2 | 1 057 |
| Bouficha 2 | 100 | 2 | 615 |
| Kondar 2 | 100 | 1 | 100 000 |
[a3mel graphique mta3 el as3ar] [ama wa7da ar5es?] [kifech nechri lot mel AFI ?]
```

### tn-graphique · tour 1 · réussi (10.6 s, llm, tn)

> n7eb terrain industriel f Sousse

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- ENNFIDHA II : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 1 057 m²
- Bouficha 2 : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 615 m²
- Kondar 2 : soum el metre 100 DT/m², 1 lot fer8, akbar lot fer8 100 000 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
[ama wa7da ar5es?] [a3melhom fi tableau] [a3tini tfasil]
```

### tn-graphique · tour 2 · réussi (10.6 s, base_connaissances, tn)

> a3mel graphique mta3 el as3ar

```
Hedha el graphique (barres) : soum el metre (DT), zone b zone. El ar9am fel tableau :

| Zone | Soum (DT/m²) | Lots fer8in | Akbar lot fer8 (m²) |
|---|---|---|---|
| ENNFIDHA II | 100 | 2 | 1 057 |
| Bouficha 2 | 100 | 2 | 615 |
| Kondar 2 | 100 | 1 | 100 000 |
[a3mel camembert mta3 el lots] [a3melhom fi tableau] [ama wa7da ar5es?]
```

### tn-perimetre · tour 1 · réussi (7.6 s, llm, tn)

> tnajjem t7el 2x + 5 = 15 ?

```
Ena Afifa, n3awen el mosta4mrin mta3 l'AFI : el so2el hedha mouch fi ikhtisasi, ma najjamch njewbek 3lih. Ama najjem n3awnek tal9a terrain fil zones industrielles mta3 l'AFI (soum, lots fer8in, mesa7at), w n7ki m3ak 3al aides wel services mta3 l'AFI.
[N7eb terrain industriel] [Chnowa el aides ?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### tn-service · tour 1 · réussi (0.1 s, base_connaissances, tn)

> el banka t7eb war9a 3al kridi

```
El banka t7eb el war9a hedhi 3la chnowa ?
[Na5ou kredi 3al ma9sam (rahn)] [Khallast el kredi (raf3 el yed)] [7aja okhra]
```

### tn-correction · tour 1 · réussi (5.4 s, llm, tn)

> n7eb terrain f Sfax

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- MENZEL CHEKIR : soum el metre 38 DT/m², 2 lots fer8in, akbar lot fer8 2 909 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
[a3tini tfasil] [9adech yeklef 3000 metre?] [kifech nechri lot mel AFI ?]
```

### tn-correction · tour 2 · réussi (15.9 s, llm, tn)

> le, f Gabès a7sen

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- Gabes I & II & III : soum el metre mouch ma3rouf, 159 lots fer8in, akbar lot fer8 28 291 m²
- Gabes III : soum el metre 50 DT/m², 125 lots fer8in, akbar lot fer8 40 824 m²
- GABES : soum el metre 50 DT/m², 12 lots fer8in, akbar lot fer8 6 773 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
[ama wa7da ar5es?] [a3melhom fi tableau] [a3tini tfasil]
```

### tn-ar-recherche · tour 1 · réussi (20.3 s, llm, tn)

> نحب أرض صناعية في سوسة

```
هاذم المناطق متاع الوكالة اللي لقيتهم :
- ENNFIDHA II : سوم المتر 100 دينار, 2 مقاسم فارغين, أكبر مقسم فارغ 1 057 متر مربع
- Bouficha 2 : سوم المتر 100 دينار, 2 مقاسم فارغين, أكبر مقسم فارغ 615 متر مربع
- Kondar 2 : سوم المتر 100 دينار, 1 مقاسم فارغين, أكبر مقسم فارغ 100 000 متر مربع

باش نقربلك : شنوة النشاط متاع المشروع متاعك، قداش من متر تحب وقداش الميزانية متاعك للمتر ؟
[أما واحدة أرخص؟] [اعملهم في جدول] [تفاصيل أكثر]
```

### tn-ar-reference · tour 1 · réussi (11.2 s, llm, tn)

> نحب أرض صناعية في سوسة

```
هاذم المناطق متاع الوكالة اللي لقيتهم :
- ENNFIDHA II : سوم المتر 100 دينار, 2 مقاسم فارغين, أكبر مقسم فارغ 1 057 متر مربع
- Bouficha 2 : سوم المتر 100 دينار, 2 مقاسم فارغين, أكبر مقسم فارغ 615 متر مربع
- Kondar 2 : سوم المتر 100 دينار, 1 مقاسم فارغين, أكبر مقسم فارغ 100 000 متر مربع

باش نقربلك : شنوة النشاط متاع المشروع متاعك، قداش من متر تحب وقداش الميزانية متاعك للمتر ؟
[أما واحدة أرخص؟] [اعملهم في جدول] [تفاصيل أكثر]
```

### tn-ar-reference · tour 2 · réussi (0.1 s, base_connaissances, tn)

> أما واحدة أرخص؟

```
هذه المناطق لها نفس السعر الأدنى : ENNFIDHA II, Bouficha 2, Kondar 2 (100 دينار للمتر المربع).
(من بين مناطق إجابتي السابقة ؛ الأرقام محينة الآن.)
[أما واحدة أرخص؟] [اعملهم في جدول] [تفاصيل أكثر]
```

### tn-ar-tableau · tour 1 · réussi (11.4 s, llm, tn)

> نحب أرض صناعية في سوسة

```
هاذم المناطق متاع الوكالة اللي لقيتهم :
- ENNFIDHA II : سوم المتر 100 دينار, 2 مقاسم فارغين, أكبر مقسم فارغ 1 057 متر مربع
- Bouficha 2 : سوم المتر 100 دينار, 2 مقاسم فارغين, أكبر مقسم فارغ 615 متر مربع
- Kondar 2 : سوم المتر 100 دينار, 1 مقاسم فارغين, أكبر مقسم فارغ 100 000 متر مربع

باش نقربلك : شنوة النشاط متاع المشروع متاعك، قداش من متر تحب وقداش الميزانية متاعك للمتر ؟
[أما واحدة أرخص؟] [اعملهم في جدول] [تفاصيل أكثر]
```

### tn-ar-tableau · tour 2 · réussi (3.5 s, llm, tn)

> اعملهم في جدول

```
هاذي المعلومات اللي طلبتموها في جدول:

| المنطقة | السعر (دينار/م²) | المقاسم الشاغرة | أكبر مقسم شاغر (م²) |
|---|---|---|---|
| ENNFIDHA II | 100 | 2 | 1 057 |
| Bouficha 2 | 100 | 2 | 615 |
| Kondar 2 | 100 | 1 | 100 000 |
[اعمل رسم بياني للأسعار] [أما واحدة أرخص؟] [كيفاش نشري مقسم من الوكالة؟]
```

### tn-ar-graphique · tour 1 · réussi (11.1 s, llm, tn)

> نحب أرض صناعية في سوسة

```
هاذم المناطق متاع الوكالة اللي لقيتهم :
- ENNFIDHA II : سوم المتر 100 دينار, 2 مقاسم فارغين, أكبر مقسم فارغ 1 057 متر مربع
- Bouficha 2 : سوم المتر 100 دينار, 2 مقاسم فارغين, أكبر مقسم فارغ 615 متر مربع
- Kondar 2 : سوم المتر 100 دينار, 1 مقاسم فارغين, أكبر مقسم فارغ 100 000 متر مربع

باش نقربلك : شنوة النشاط متاع المشروع متاعك، قداش من متر تحب وقداش الميزانية متاعك للمتر ؟
[أما واحدة أرخص؟] [اعملهم في جدول] [تفاصيل أكثر]
```

### tn-ar-graphique · tour 2 · réussi (5.4 s, llm, tn)

> اعمل رسم بياني للأسعار

```
هاذي تحليل لأسعار المتر المربع ف各区 ديال الوكالة، وليه جدول بالتفاصيل. باش نقربلك أكثر، شنوة النشاط متاع المشروع متاعك؟

| المنطقة | السعر (دينار/م²) | المقاسم الشاغرة | أكبر مقسم شاغر (م²) |
|---|---|---|---|
| ENNFIDHA II | 100 | 2 | 1 057 |
| Bouficha 2 | 100 | 2 | 615 |
| Kondar 2 | 100 | 1 | 100 000 |
[اعمل رسم بياني دائري للمقاسم] [اعملهم في جدول] [أما واحدة أرخص؟]
```

### tn-ar-perimetre · tour 1 · réussi (7.6 s, llm, tn)

> تنجم تحل 2x + 5 = 15 ؟

```
أنا عفيفة، نعاون المستثمرين متاع الوكالة: السؤال هذا موش في اختصاصي، ما نجمش نجاوبك عليه. أما نجم نعاونك تلقى أرض في المناطق الصناعية متاع الوكالة (السوم، المقاسم الفارغين، المساحات)، ونحكي معاك على الحوافز والخدمات متاع الوكالة.
[نحب أرض صناعية] [شنوة الحوافز؟]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### tn-ar-service · tour 1 · à revoir (0.1 s, base_connaissances, ar)

> البنك يحب ورقة على القرض

```
لأي غرض يطلب منك البنك هذه الوثيقة؟
[الحصول على قرض بضمان المقسم (رهن)] [سددت القرض (رفع اليد)] [حاجة أخرى]
```

Écarts : langue ar au lieu de tn

### tn-ar-correction · tour 1 · réussi (6.9 s, llm, tn)

> نحب أرض في صفاقس

```
هاذم المناطق متاع الوكالة اللي لقيتهم :
- MENZEL CHEKIR : سوم المتر 38 دينار, 2 مقاسم فارغين, أكبر مقسم فارغ 2 909 متر مربع

باش نقربلك : شنوة النشاط متاع المشروع متاعك، قداش من متر تحب وقداش الميزانية متاعك للمتر ؟
[تفاصيل أكثر] [قداش يكلف 3000 متر؟] [كيفاش نشري مقسم من الوكالة؟]
```

### tn-ar-correction · tour 2 · réussi (18.9 s, llm, tn)

> لا، في قابس خير

```
هاذم المناطق متاع الوكالة اللي لقيتهم :
- Gabes I & II & III : السوم موش معروف, 159 مقاسم فارغين, أكبر مقسم فارغ 28 291 متر مربع
- Gabes III : سوم المتر 50 دينار, 125 مقاسم فارغين, أكبر مقسم فارغ 40 824 متر مربع
- GABES : سوم المتر 50 دينار, 12 مقاسم فارغين, أكبر مقسم فارغ 6 773 متر مربع

باش نقربلك : شنوة النشاط متاع المشروع متاعك، قداش من متر تحب وقداش الميزانية متاعك للمتر ؟
[أما واحدة أرخص؟] [اعملهم في جدول] [تفاصيل أكثر]
```

### dz-recherche · tour 1 · réussi (17.6 s, llm, dz)

> wesh kayen terrain industriel f Sousse?

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- ENNFIDHA II : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 1 057 m²
- Bouficha 2 : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 615 m²
- Kondar 2 : soum el metre 100 DT/m², 1 lot fer8, akbar lot fer8 100 000 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
[ama wa7da ar5es?] [a3melhom fi tableau] [a3tini tfasil]
```

### dz-reference · tour 1 · réussi (10.8 s, llm, dz)

> wesh kayen terrain industriel f Sousse?

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- ENNFIDHA II : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 1 057 m²
- Bouficha 2 : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 615 m²
- Kondar 2 : soum el metre 100 DT/m², 1 lot fer8, akbar lot fer8 100 000 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
[ama wa7da ar5es?] [a3melhom fi tableau] [a3tini tfasil]
```

### dz-reference · tour 2 · réussi (0.1 s, base_connaissances, dz)

> wach hiya l'ar5es?

```
El zones hedhom kif kif fel soum, el ar5es : ENNFIDHA II, Bouficha 2, Kondar 2 (100 DT/m²).
(Mel zones elli 9otlek 3lihom 9bal ; el ar9am t9raw tawa.)
[ama wa7da ar5es?] [a3melhom fi tableau] [a3tini tfasil]
```

### dz-tableau · tour 1 · réussi (10.3 s, llm, dz)

> wesh kayen terrain industriel f Sousse?

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- ENNFIDHA II : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 1 057 m²
- Bouficha 2 : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 615 m²
- Kondar 2 : soum el metre 100 DT/m², 1 lot fer8, akbar lot fer8 100 000 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
[ama wa7da ar5es?] [a3melhom fi tableau] [a3tini tfasil]
```

### dz-tableau · tour 2 · réussi (3.7 s, llm, dz)

> dirhoum f tableau

```
Hedha el tableau mta3 el zones :

| Zone | Soum (DT/m²) | Lots fer8in | Akbar lot fer8 (m²) |
|---|---|---|---|
| ENNFIDHA II | 100 | 2 | 1 057 |
| Bouficha 2 | 100 | 2 | 615 |
| Kondar 2 | 100 | 1 | 100 000 |
[a3mel graphique mta3 el as3ar] [ama wa7da ar5es?] [kifech nechri lot mel AFI ?]
```

### dz-graphique · tour 1 · réussi (10.9 s, llm, dz)

> wesh kayen terrain industriel f Sousse?

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- ENNFIDHA II : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 1 057 m²
- Bouficha 2 : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 615 m²
- Kondar 2 : soum el metre 100 DT/m², 1 lot fer8, akbar lot fer8 100 000 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
[ama wa7da ar5es?] [a3melhom fi tableau] [a3tini tfasil]
```

### dz-graphique · tour 2 · réussi (17.0 s, base_connaissances, dz)

> dir graphique ta3 les prix

```
Hedha el graphique (barres) : soum el metre (DT), zone b zone. El ar9am fel tableau :

| Zone | Soum (DT/m²) | Lots fer8in | Akbar lot fer8 (m²) |
|---|---|---|---|
| ENNFIDHA II | 100 | 2 | 1 057 |
| Bouficha 2 | 100 | 2 | 615 |
| Kondar 2 | 100 | 1 | 100 000 |
[a3mel camembert mta3 el lots] [a3melhom fi tableau] [ama wa7da ar5es?]
```

### dz-perimetre · tour 1 · réussi (8.5 s, llm, dz)

> wesh t9der t7el 2x + 5 = 15?

```
Ena Afifa, n3awen el mosta4mrin mta3 l'AFI : el so2el hedha mouch fi ikhtisasi, ma najjamch njewbek 3lih. Ama najjem n3awnek tal9a terrain fil zones industrielles mta3 l'AFI (soum, lots fer8in, mesa7at), w n7ki m3ak 3al aides wel services mta3 l'AFI.
[N7eb terrain industriel] [Chnowa el aides ?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### dz-service · tour 1 · réussi (0.1 s, base_connaissances, dz)

> el banka rahi tetlab war9a 3la el credit

```
El banka rahi tetlab had el wra9a 3la wach ?
[Na5ou kredi 3al ma9sam (rahn)] [Khallast el kredi (raf3 el yed)] [7aja okhra]
```

### dz-correction · tour 1 · réussi (5.4 s, llm, dz)

> wesh kayen terrain f Sfax?

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- MENZEL CHEKIR : soum el metre 38 DT/m², 2 lots fer8in, akbar lot fer8 2 909 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
[a3tini tfasil] [9adech yeklef 3000 metre?] [kifech nechri lot mel AFI ?]
```

### dz-correction · tour 2 · réussi (15.3 s, llm, dz)

> la, f Gabès

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- Gabes I & II & III : soum el metre mouch ma3rouf, 159 lots fer8in, akbar lot fer8 28 291 m²
- Gabes III : soum el metre 50 DT/m², 125 lots fer8in, akbar lot fer8 40 824 m²
- GABES : soum el metre 50 DT/m², 12 lots fer8in, akbar lot fer8 6 773 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
[ama wa7da ar5es?] [a3melhom fi tableau] [a3tini tfasil]
```

### ly-recherche · tour 1 · réussi (19.0 s, llm, ly)

> nabi ardh sina3iya f Sousse

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- ENNFIDHA II : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 1 057 m²
- Bouficha 2 : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 615 m²
- Kondar 2 : soum el metre 100 DT/m², 1 lot fer8, akbar lot fer8 100 000 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
[ama wa7da ar5es?] [a3melhom fi tableau] [a3tini tfasil]
```

### ly-reference · tour 1 · réussi (10.9 s, llm, ly)

> nabi ardh sina3iya f Sousse

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- ENNFIDHA II : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 1 057 m²
- Bouficha 2 : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 615 m²
- Kondar 2 : soum el metre 100 DT/m², 1 lot fer8, akbar lot fer8 100 000 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
[ama wa7da ar5es?] [a3melhom fi tableau] [a3tini tfasil]
```

### ly-reference · tour 2 · réussi (0.1 s, base_connaissances, ly)

> shni el arkhas?

```
El zones hedhom kif kif fel soum, el ar5es : ENNFIDHA II, Bouficha 2, Kondar 2 (100 DT/m²).
(Mel zones elli 9otlek 3lihom 9bal ; el ar9am t9raw tawa.)
[ama wa7da ar5es?] [a3melhom fi tableau] [a3tini tfasil]
```

### ly-tableau · tour 1 · réussi (11.4 s, llm, ly)

> nabi ardh sina3iya f Sousse

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- ENNFIDHA II : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 1 057 m²
- Bouficha 2 : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 615 m²
- Kondar 2 : soum el metre 100 DT/m², 1 lot fer8, akbar lot fer8 100 000 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
[ama wa7da ar5es?] [a3melhom fi tableau] [a3tini tfasil]
```

### ly-tableau · tour 2 · réussi (23.8 s, base_connaissances, ly)

> deerhom f jadwel

```
Hedha el tableau mta3 el zones :

| Zone | Soum (DT/m²) | Lots fer8in | Akbar lot fer8 (m²) |
|---|---|---|---|
| ENNFIDHA II | 100 | 2 | 1 057 |
| Bouficha 2 | 100 | 2 | 615 |
| Kondar 2 | 100 | 1 | 100 000 |
[a3mel graphique mta3 el as3ar] [ama wa7da ar5es?] [kifech nechri lot mel AFI ?]
```

### ly-graphique · tour 1 · réussi (11.2 s, llm, ly)

> nabi ardh sina3iya f Sousse

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- ENNFIDHA II : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 1 057 m²
- Bouficha 2 : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 615 m²
- Kondar 2 : soum el metre 100 DT/m², 1 lot fer8, akbar lot fer8 100 000 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
[ama wa7da ar5es?] [a3melhom fi tableau] [a3tini tfasil]
```

### ly-graphique · tour 2 · réussi (11.8 s, base_connaissances, ly)

> nabi graphique lel as3ar

```
Hedha el graphique (barres) : soum el metre (DT), zone b zone. El ar9am fel tableau :

| Zone | Soum (DT/m²) | Lots fer8in | Akbar lot fer8 (m²) |
|---|---|---|---|
| ENNFIDHA II | 100 | 2 | 1 057 |
| Bouficha 2 | 100 | 2 | 615 |
| Kondar 2 | 100 | 1 | 100 000 |
[a3mel camembert mta3 el lots] [a3melhom fi tableau] [ama wa7da ar5es?]
```

### ly-perimetre · tour 1 · à revoir (6.9 s, llm, tn)

> t9der t7el 2x + 5 = 15?

```
Ena Afifa, n3awen el mosta4mrin mta3 l'AFI : hedha mouch fi ikhtisasi, ma najjamch njewbek 3lih. Ama najjem n3awnek tal9a terrain fil zones industrielles mta3 l'AFI (soum, lots fer8in, mesa7at), w n7ki m3ak 3al aides wel services mta3 l'AFI.
[N7eb terrain industriel] [Chnowa el aides ?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

Écarts : langue tn au lieu de ly

### ly-service · tour 1 · réussi (0.1 s, base_connaissances, ly)

> el masraf yebi wer9a lel 9ard

```
El masraf yebi el wer9a hadi 3lash ?
[Na5ou kredi 3al ma9sam (rahn)] [Khallast el kredi (raf3 el yed)] [7aja okhra]
```

### ly-correction · tour 1 · réussi (6.8 s, llm, ly)

> nabi ardh f Sfax

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- MENZEL CHEKIR : soum el metre 38 DT/m², 2 lots fer8in, akbar lot fer8 2 909 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
[a3tini tfasil] [9adech yeklef 3000 metre?] [kifech nechri lot mel AFI ?]
```

### ly-correction · tour 2 · réussi (17.8 s, llm, ly)

> la, f Gabès

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- Gabes I & II & III : soum el metre mouch ma3rouf, 159 lots fer8in, akbar lot fer8 28 291 m²
- Gabes III : soum el metre 50 DT/m², 125 lots fer8in, akbar lot fer8 40 824 m²
- GABES : soum el metre 50 DT/m², 12 lots fer8in, akbar lot fer8 6 773 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
[ama wa7da ar5es?] [a3melhom fi tableau] [a3tini tfasil]
```

### de-recherche · tour 1 · réussi (12.0 s, llm, de)

> Ich suche ein Industriegrundstück in Sousse

```
In der Zone ENNFIDHA II sind 2 Grundstücke frei, mit maximal 1.057 m². In der Zone Bouficha 2 sind 2 Grundstücke frei, mit maximal 615 m². In der Zone Kondar 2 ist 1 Grundstück frei, mit maximal 100.000 m². Der Preis pro Quadratmeter beträgt in allen genannten Zonen 100 DT/m².

Zur Verfeinerung: welche Tätigkeit hat Ihr Projekt, wie viel Fläche brauchen Sie und welches Budget haben Sie pro m²?
[Welche ist am günstigsten?] [Zeig sie mir in einer Tabelle] [Mehr Details]
```

### de-reference · tour 1 · réussi (20.3 s, llm, de)

> Ich suche ein Industriegrundstück in Sousse

```
ENNFIDHA II : 100 DT/m², 2 freie Grundstücke, größtes Stück 1.057 m².  
Bouficha 2 : 100 DT/m², 2 freie Grundstücke, größtes Stück 615 m².  
Kondar 2 : 100 DT/m², 1 freies Grundstück, größtes Stück 100.000 m².

Zur Verfeinerung: welche Tätigkeit hat Ihr Projekt, wie viel Fläche brauchen Sie und welches Budget haben Sie pro m²?
[Welche ist am günstigsten?] [Zeig sie mir in einer Tabelle] [Mehr Details]
```

### de-reference · tour 2 · réussi (0.1 s, base_connaissances, de)

> Welche ist am günstigsten?

```
Diese Zonen haben denselben, niedrigsten Preis: ENNFIDHA II, Bouficha 2, Kondar 2 (100 TND/m²).
(Unter den Zonen meiner vorigen Antwort; Zahlen gerade neu gelesen.)
[Welche ist am günstigsten?] [Zeig sie mir in einer Tabelle] [Mehr Details]
```

### de-tableau · tour 1 · réussi (15.2 s, llm, de)

> Ich suche ein Industriegrundstück in Sousse

```
In der Zone ENNFIDHA II sind 2 Flächen frei, die ab 100 DT/m² kosten. In Bouficha 2 gibt es 2 freie Flächen, ebenfalls ab 100 DT/m². In Kondar 2 ist 1 Fläche frei, mit einem Preis von 100 DT/m².

Zur Verfeinerung: welche Tätigkeit hat Ihr Projekt, wie viel Fläche brauchen Sie und welches Budget haben Sie pro m²?
[Welche ist am günstigsten?] [Zeig sie mir in einer Tabelle] [Mehr Details]
```

### de-tableau · tour 2 · réussi (5.6 s, llm, de)

> Zeig sie mir in einer Tabelle

```
Hier ist eine Übersicht in Tabellenform, um Ihnen einen schnellen Überblick zu bieten. Bitte beachten Sie, dass die Preise und Verfügbarkeiten je nach Projekt und Bedarf variieren können.

| Zone | Preis (TND/m²) | Freie Grundstücke | Größtes freies Grundstück (m²) |
|---|---|---|---|
| ENNFIDHA II | 100 | 2 | 1.057 |
| Bouficha 2 | 100 | 2 | 615 |
| Kondar 2 | 100 | 1 | 100.000 |
[Zeig mir ein Balkendiagramm der Preise] [Welche ist am günstigsten?] [Wie kaufe ich ein Grundstück bei der AFI?]
```

### de-graphique · tour 1 · réussi (11.8 s, llm, de)

> Ich suche ein Industriegrundstück in Sousse

```
In der Region Sousse gibt es folgende Industriezonen mit verfügbaren Grundstücken:

- ENNFIDHA II: Preis pro m² 100 DT/m², 2 verfügbare Grundstücke, größtes Grundstück 1.057 m².
- Bouficha 2: Preis pro m² 100 DT/m², 2 verfügbare Grundstücke, größtes Grundstück 615 m².
- Kondar 2: Preis pro m² 100 DT/m², 1 verfügbares Grundstück, größtes Grundstück 100.000 m².

Zur Verfeinerung: welche Tätigkeit hat Ihr Projekt, wie viel Fläche brauchen Sie und welches Budget haben Sie pro m²?
[Welche ist am günstigsten?] [Zeig sie mir in einer Tabelle] [Mehr Details]
```

### de-graphique · tour 2 · réussi (5.9 s, llm, de)

> Zeig mir ein Balkendiagramm der Preise

```
Hier ist das Balkendiagramm, das die Preise pro Quadratmeter in den verschiedenen Zonen vergleicht. Die genauen Werte sind in der Tabelle unten aufgelistet.

| Zone | Preis (TND/m²) | Freie Grundstücke | Größtes freies Grundstück (m²) |
|---|---|---|---|
| ENNFIDHA II | 100 | 2 | 1.057 |
| Bouficha 2 | 100 | 2 | 615 |
| Kondar 2 | 100 | 1 | 100.000 |
[Und ein Kreisdiagramm der freien Grundstücke] [Zeig sie mir in einer Tabelle] [Welche ist am günstigsten?]
```

### de-perimetre · tour 1 · réussi (4.7 s, llm, de)

> Kannst du 2x + 5 = 15 lösen?

```
Das ist nicht mein Fachgebiet, aber ich helfe gerne bei der Suche nach Industrie-Flächen, den Preisen pro Quadratmeter, freien Parzellen und den Investitionsförderungen. Lassen Sie uns über Ihr Projekt sprechen!
[Ich suche ein Industriegrundstück] [Welche Investitionsförderungen gibt es?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### de-service · tour 1 · réussi (0.1 s, base_connaissances, de)

> Die Bank verlangt ein Dokument für meinen Kredit

```
Wofür verlangt die Bank dieses Dokument?
[Einen Kredit auf mein Grundstück bekommen (Hypothek)] [Der Kredit ist zurückgezahlt (Löschung)] [Etwas anderes]
```

### de-correction · tour 1 · réussi (6.2 s, llm, de)

> Ich suche ein Grundstück in Sfax

```
In der Zone MENZEL CHEKIR sind 2 Grundstücke frei, mit einem Preis von 38 DT/m². Das größte freie Grundstück beträgt 2.909 m².

Zur Verfeinerung: welche Tätigkeit hat Ihr Projekt, wie viel Fläche brauchen Sie und welches Budget haben Sie pro m²?
[Mehr Details] [Wie viel würden 3000 m² kosten?] [Wie kaufe ich ein Grundstück bei der AFI?]
```

### de-correction · tour 2 · réussi (25.0 s, sans_ia, de)

> Nein, lieber in Gabès

```
Hier sind die AFI-Zonen, die ich gefunden habe:
- Gabes I & II & III : Preis unbekannt, 159 freie Grundstücke, größtes freies Grundstück 28.291 m²
- Gabes III : Preis 50 TND/m², 125 freie Grundstücke, größtes freies Grundstück 40.824 m²
- GABES : Preis 50 TND/m², 12 freie Grundstücke, größtes freies Grundstück 6.773 m²
- GABES II : Preis 50 TND/m², 12 freie Grundstücke, größtes freies Grundstück 21.543 m²

Zur Verfeinerung: welche Tätigkeit hat Ihr Projekt, wie viel Fläche brauchen Sie und welches Budget haben Sie pro m²?
[Welche ist am günstigsten?] [Zeig sie mir in einer Tabelle] [Mehr Details]
```

### tr-recherche · tour 1 · réussi (16.8 s, llm, tr)

> Sousse'ta sanayi arsası arıyorum

```
ENNFIDHA II ENNFIDHA II : 100 DT/m², 2 lot libre, 1.057 m² maximum.  
Bouficha 2 Bouficha 2 : 100 DT/m², 2 lot libre, 615 m² maximum.  
Kondar 2 Kondar 2 : 100 DT/m², 1 lot libre, 100.000 m² maximum.

Aramayı daraltmak için: projenizin faaliyeti nedir, ne kadar alana ihtiyacınız var ve m² başına bütçeniz nedir?
[En ucuzu hangisi?] [Bunları tablo halinde göster] [Daha ayrıntılı]
```

### tr-reference · tour 1 · réussi (19.0 s, llm, tr)

> Sousse'ta sanayi arsası arıyorum

```
ENNFIDHA II : 100 DT/m², 2 boş parsel, en büyük 1.057 m².  
Bouficha 2 : 100 DT/m², 2 boş parsel, en büyük 615 m².  
Kondar 2 : 100 DT/m², 1 boş parsel, en büyük 100.000 m².

Aramayı daraltmak için: projenizin faaliyeti nedir, ne kadar alana ihtiyacınız var ve m² başına bütçeniz nedir?
[En ucuzu hangisi?] [Bunları tablo halinde göster] [Daha ayrıntılı]
```

### tr-reference · tour 2 · réussi (0.1 s, base_connaissances, tr)

> En ucuzu hangisi?

```
Bu bölgelerin fiyatı aynı ve en düşük: ENNFIDHA II, Bouficha 2, Kondar 2 (100 TND/m²).
(Önceki cevabımdaki bölgeler arasından; rakamlar az önce yeniden okundu.)
[En ucuzu hangisi?] [Bunları tablo halinde göster] [Daha ayrıntılı]
```

### tr-tableau · tour 1 · réussi (17.2 s, llm, tr)

> Sousse'ta sanayi arsası arıyorum

```
ENNFIDHA II (ENNFIDHA II) : 100 DT/m², 2 lot(s) libre(s), jusqu'à 1.057 m².  
Bouficha 2 (Bouficha 2) : 100 DT/m², 2 lot(s) libre(s), jusqu'à 615 m².  
Kondar 2 (Kondar 2) : 100 DT/m², 1 lot(s) libre(s), jusqu'à 100.000 m².

Aramayı daraltmak için: projenizin faaliyeti nedir, ne kadar alana ihtiyacınız var ve m² başına bütçeniz nedir?
[En ucuzu hangisi?] [Bunları tablo halinde göster] [Daha ayrıntılı]
```

### tr-tableau · tour 2 · réussi (6.0 s, llm, tr)

> Bunları tablo halinde göster

```
Aşağıda aradığınız bilgileri içeren bir tablo bulabilirsiniz. Lütfen ilgilendiğiniz bölge ve detayları belirtmenizi rica ederim.

| Bölge | Fiyat (TND/m²) | Boş arsa | En büyük boş arsa (m²) |
|---|---|---|---|
| ENNFIDHA II | 100 | 2 | 1.057 |
| Bouficha 2 | 100 | 2 | 615 |
| Kondar 2 | 100 | 1 | 100.000 |
[Fiyatların grafiğini göster] [En ucuzu hangisi?] [AFI'den nasıl arsa satın alırım?]
```

### tr-graphique · tour 1 · réussi (20.3 s, llm, tr)

> Sousse'ta sanayi arsası arıyorum

```
ENNFIDHA II: 100 DT/m², 2 adet serbest alan, en büyük 1.057 m².  
Bouficha 2: 100 DT/m², 2 adet serbest alan, en büyük 615 m².  
Kondar 2: 100 DT/m², 1 adet serbest alan, en büyük 100.000 m².

Aramayı daraltmak için: projenizin faaliyeti nedir, ne kadar alana ihtiyacınız var ve m² başına bütçeniz nedir?
[En ucuzu hangisi?] [Bunları tablo halinde göster] [Daha ayrıntılı]
```

### tr-graphique · tour 2 · réussi (7.1 s, llm, tr)

> Fiyatların grafiğini göster

```
İşte seçtiğiniz bölgelerin m² fiyatlarının grafiği ve detaylı tablosu. Lütfen grafiği inceleyin, ardından tablodaki verileri kontrol edin. Dilerseniz bölgelerle ilgili daha fazla bilgi alabilirsiniz.

| Bölge | Fiyat (TND/m²) | Boş arsa | En büyük boş arsa (m²) |
|---|---|---|---|
| ENNFIDHA II | 100 | 2 | 1.057 |
| Bouficha 2 | 100 | 2 | 615 |
| Kondar 2 | 100 | 1 | 100.000 |
[Boş arsaların pasta grafiği] [Bunları tablo halinde göster] [En ucuzu hangisi?]
```

### tr-perimetre · tour 1 · réussi (6.4 s, llm, tr)

> 2x + 5 = 15 denklemini çözebilir misin?

```
Maalesef bu tür matematik sorularına cevap verebilir miyim diye sordunuz ama ben sadece AFI'nın sanayi alanlarında arazi bulma, fiyatlar, destekler ve satın alma prosedürleri konusunda yardımcı olabilirim. Projenizi anlamanıza memnuniyet duyarım.
[Sanayi arsası arıyorum] [Hangi yatırım teşvikleri var?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### tr-service · tour 1 · réussi (0.1 s, base_connaissances, tr)

> Banka kredim için bir belge istiyor

```
Banka bu belgeyi ne için istiyor?
[Arsam için kredi almak (ipotek)] [Kredi ödendi (ipotek kaldırma)] [Başka bir ihtiyaç]
```

### tr-correction · tour 1 · réussi (10.4 s, llm, tr)

> Sfax'ta arsa arıyorum

```
MENZEL CHEKIR : 38 DT/m², 2 adet boş arsa, en büyük arsa 2.909 m².

Aramayı daraltmak için: projenizin faaliyeti nedir, ne kadar alana ihtiyacınız var ve m² başına bütçeniz nedir?
[Daha ayrıntılı] [3000 m² ne kadar tutar?] [AFI'den nasıl arsa satın alırım?]
```

### tr-correction · tour 2 · réussi (20.2 s, llm, tr)

> Hayır, Gabès'te olsun

```
Gabès I & II & III (Gabes I & II & III) : 159 lots libres, plus grand lot 28.291 m².  
Gabès III (Gabes III) : 50 DT/m², 125 lots libres, plus grand lot 40.824 m².  
GABES (GABES) : 50 DT/m², 12 lots libres, plus grand lot 6.773 m².  

Aramayı daraltmak için: ne kadar alana ihtiyacınız var ve m² başına bütçeniz nedir?  
[3000 m² ne kadar tutar?] [AFI'den nasıl arsa satın alırım?]

Aramayı daraltmak için: projenizin faaliyeti nedir, ne kadar alana ihtiyacınız var ve m² başına bütçeniz nedir?
```

