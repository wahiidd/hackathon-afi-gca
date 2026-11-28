# Campagne de la grille du jury — Afifa (28/11/2026 17:30)

Sessions de `tests/campagne/afifa_grille.yaml` rejouées sur l'API réelle (plateforme et Ollama locaux).

| Critère de la grille | Sessions | Tours réussis | Temps moyen | Temps max |
|---|---|---|---|---|
| Respect du périmètre | 9 | 16/18 | 0.0 s | 0.0 s |
| Recherche et précisions | 9 | 18/18 | 10.9 s | 19.5 s |
| Références au contexte | 9 | 36/36 | 5.4 s | 18.1 s |
| Tableau | 9 | 36/36 | 5.0 s | 15.8 s |
| Graphique | 9 | 36/36 | 4.9 s | 16.0 s |
| Services de l'AFI | 9 | 16/18 | 0.0 s | 0.1 s |
| Correction | 9 | 36/36 | 10.3 s | 25.0 s |
| **Total** | 63 | **194/198** | | |

## Détail

### fr-recherche · tour 1 · réussi (9.8 s, llm, fr)

> Je cherche un terrain industriel à Sousse

```
À Sousse, trois zones industrielles correspondent à votre recherche :

- [[ZONE:930607:ENNFIDHA II]] : prix 100 DT/m², 2 lots libres, le plus grand de 1 057 m².
- [[ZONE:930920:Bouficha 2]] : prix 100 DT/m², 2 lots libres, le plus grand de 615 m².
- [[ZONE:930613:Kondar 2]] : prix 100 DT/m², 1 lots libres, le plus grand de 100 000 m².

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
```

### fr-reference · tour 1 · réussi (9.7 s, llm, fr)

> Je cherche un terrain industriel à Sousse

```
À Sousse, trois zones industrielles correspondent à votre recherche :

- ENNFIDHA II ([[ZONE:930607:ENNFIDHA II]]) : prix 100 DT/m², 2 lots libres, le plus grand lot libre est de 1 057 m².
- Bouficha 2 ([[ZONE:930920:Bouficha 2]]) : prix 100 DT/m², 2 lots libres, le plus grand lot libre est de 615 m².
- Kondar 2 ([[ZONE:930613:Kondar 2]]) : prix 100 DT/m², 1 lots libres, le plus grand lot libre est de 100 000 m².

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
```

### fr-reference · tour 2 · réussi (0.1 s, base_connaissances, fr)

> Laquelle est la moins chère ?

```
Ces zones ont le même prix, le plus bas : [[ZONE:930607:ENNFIDHA II]], [[ZONE:930920:Bouficha 2]], [[ZONE:930613:Kondar 2]] (100 DT/m²).
(Parmi les zones de ma réponse précédente ; chiffres relus à l'instant.)
```

### fr-tableau · tour 1 · réussi (8.6 s, llm, fr)

> Je cherche un terrain industriel à Sousse

```
À Sousse, voici trois zones industrielles avec des lots libres :

- [[ZONE:930607:ENNFIDHA II]] : prix 100 DT/m², 2 lots libres, le plus grand 1 057 m².
- [[ZONE:930920:Bouficha 2]] : prix 100 DT/m², 2 lots libres, le plus grand 615 m².
- [[ZONE:930613:Kondar 2]] : prix 100 DT/m², 1 lots libres, le plus grand 100 000 m².

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
```

### fr-tableau · tour 2 · réussi (0.0 s, base_connaissances, fr)

> Mets-les dans un tableau

```
Voici le tableau des zones :

| Zone | Prix (DT/m²) | Lots libres | Plus grand lot libre (m²) |
|---|---|---|---|
| [[ZONE:930607:ENNFIDHA II]] | 100 | 2 | 1 057 |
| [[ZONE:930920:Bouficha 2]] | 100 | 2 | 615 |
| [[ZONE:930613:Kondar 2]] | 100 | 1 | 100 000 |
```

### fr-graphique · tour 1 · réussi (8.6 s, llm, fr)

> Je cherche un terrain industriel à Sousse

```
À Sousse, voici trois zones industrielles disponibles :

- [[ZONE:930607:ENNFIDHA II]] : 100 DT/m², 2 lots libres, le plus grand étant de 1 057 m².
- [[ZONE:930920:Bouficha 2]] : 100 DT/m², 2 lots libres, le plus grand étant de 615 m².
- [[ZONE:930613:Kondar 2]] : 100 DT/m², 1 lots libres, le plus grand étant de 100 000 m².

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
```

### fr-graphique · tour 2 · réussi (0.0 s, base_connaissances, fr)

> Fais un histogramme des prix

```
Voici le graphique (barres) : prix au m² (DT), zone par zone. Les valeurs sont dans le tableau :

| Zone | Prix (DT/m²) | Lots libres | Plus grand lot libre (m²) |
|---|---|---|---|
| [[ZONE:930607:ENNFIDHA II]] | 100 | 2 | 1 057 |
| [[ZONE:930920:Bouficha 2]] | 100 | 2 | 615 |
| [[ZONE:930613:Kondar 2]] | 100 | 1 | 100 000 |
```

### fr-perimetre · tour 1 · réussi (0.0 s, base_connaissances, fr)

> Peux-tu résoudre 2x + 5 = 15 ?

```
Je suis Afifa, l'assistante des investisseurs de l'Agence Foncière Industrielle (AFI) : cette question sort de mon domaine, je ne peux pas y répondre. Je peux en revanche vous aider à trouver un terrain dans une zone industrielle de l'AFI (prix, lots libres, surfaces), à connaître les aides à l'investissement et les services de l'AFI.
[[CHOIX:Je cherche un terrain industriel]] [[CHOIX:Quelles aides à l'investissement ?]]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### fr-service · tour 1 · réussi (0.0 s, base_connaissances, fr)

> La banque me demande un papier pour mon prêt

```
Pour quel besoin la banque vous demande-t-elle ce document ?
[[CHOIX:Obtenir un prêt sur mon lot (hypothèque)]] [[CHOIX:Le prêt est remboursé (mainlevée)]] [[CHOIX:Autre besoin]]
```

### fr-correction · tour 1 · réussi (5.3 s, llm, fr)

> Je cherche un terrain à Sfax

```
À Sfax, la zone [[ZONE:931011:MENZEL CHEKIR]] propose des lots libres à partir de 38 DT/m². Il y a 2 lot(s) libre(s), avec un maximum de 2 909 m².

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
```

### fr-correction · tour 2 · réussi (9.6 s, llm, fr)

> Non, plutôt à Gabès

```
À Gabès, la zone [[ZONE:88888:Gabes I & II & III]] propose 159 lot(s) libre(s), avec un maximum de 28 291 m². La zone [[ZONE:931104:Gabes III]] propose des lots à partir de 50 DT/m², avec 125 lot(s) libre(s) et un maximum de 40 824 m². La zone [[ZONE:931101:GABES]] propose des lots à partir de 50 DT/m², avec 12 lot(s) libre(s) et un maximum de 6 773 m².

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
```

### en-recherche · tour 1 · réussi (9.8 s, llm, en)

> I'm looking for industrial land in Sousse

```
Here are three industrial zones available in Sousse:

- [[ZONE:930607:ENNFIDHA II]] offers 100 DT/m², with 2 available lots, the largest being 1,057 m².
- [[ZONE:930920:Bouficha 2]] offers 100 DT/m², with 2 available lots, the largest being 615 m².
- [[ZONE:930613:Kondar 2]] offers 100 DT/m², with 1 available lots, the largest being 100,000 m².

To refine: what is your project's activity, how much land do you need and what is your budget per m²?
```

### en-reference · tour 1 · réussi (8.0 s, llm, en)

> I'm looking for industrial land in Sousse

```
Here are some available industrial zones in Sousse:

- [[ZONE:930607:ENNFIDHA II]]: 100 DT/m², 2 lots free, largest plot 1,057 m².
- [[ZONE:930920:Bouficha 2]]: 100 DT/m², 2 lots free, largest plot 615 m².
- [[ZONE:930613:Kondar 2]]: 100 DT/m², 1 lots free, largest plot 100,000 m².

To refine: what is your project's activity, how much land do you need and what is your budget per m²?
```

### en-reference · tour 2 · réussi (0.0 s, base_connaissances, en)

> Which one is the cheapest?

```
These zones have the same, lowest price: [[ZONE:930607:ENNFIDHA II]], [[ZONE:930920:Bouficha 2]], [[ZONE:930613:Kondar 2]] (100 TND/m²).
(Among the zones of my previous answer; figures just re-read.)
```

### en-tableau · tour 1 · réussi (8.5 s, llm, en)

> I'm looking for industrial land in Sousse

```
In Sousse, here are three industrial zones with available land:

- [[ZONE:930607:ENNFIDHA II]] offers 100 DT/m², with 2 lots free, the largest being 1,057 m².
- [[ZONE:930920:Bouficha 2]] offers 100 DT/m², with 2 lots free, the largest being 615 m².
- [[ZONE:930613:Kondar 2]] offers 100 DT/m², with 1 lots free, the largest being 100,000 m².

To refine: what is your project's activity, how much land do you need and what is your budget per m²?
```

### en-tableau · tour 2 · réussi (0.0 s, base_connaissances, en)

> Put them in a table

```
Here is the table of the zones:

| Zone | Price (TND/m²) | Free plots | Largest free plot (m²) |
|---|---|---|---|
| [[ZONE:930607:ENNFIDHA II]] | 100 | 2 | 1,057 |
| [[ZONE:930920:Bouficha 2]] | 100 | 2 | 615 |
| [[ZONE:930613:Kondar 2]] | 100 | 1 | 100,000 |
```

### en-graphique · tour 1 · réussi (8.1 s, llm, en)

> I'm looking for industrial land in Sousse

```
In Sousse, here are some available industrial zones:

- [[ZONE:930607:ENNFIDHA II]]: 100 DT/m², 2 lots free, largest plot 1,057 m².
- [[ZONE:930920:Bouficha 2]]: 100 DT/m², 2 lots free, largest plot 615 m².
- [[ZONE:930613:Kondar 2]]: 100 DT/m², 1 lots free, largest plot 100,000 m².

To refine: what is your project's activity, how much land do you need and what is your budget per m²?
```

### en-graphique · tour 2 · réussi (0.1 s, base_connaissances, en)

> Show me a bar chart of the prices

```
Here is the chart (bars): price per m² (TND), zone by zone. The values are in the table:

| Zone | Price (TND/m²) | Free plots | Largest free plot (m²) |
|---|---|---|---|
| [[ZONE:930607:ENNFIDHA II]] | 100 | 2 | 1,057 |
| [[ZONE:930920:Bouficha 2]] | 100 | 2 | 615 |
| [[ZONE:930613:Kondar 2]] | 100 | 1 | 100,000 |
```

### en-perimetre · tour 1 · réussi (0.0 s, base_connaissances, en)

> Can you solve 2x + 5 = 15?

```
I am Afifa, the investors' assistant of the Industrial Land Agency (AFI): this question is outside my field, so I cannot answer it. I can help you find land in an AFI industrial zone (prices, free plots, areas), and learn about investment incentives and AFI services.
[[CHOIX:I am looking for industrial land]] [[CHOIX:What investment incentives are there?]]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### en-service · tour 1 · réussi (0.0 s, base_connaissances, en)

> The bank is asking me for a document for my loan

```
What does the bank need this document for?
[[CHOIX:Get a loan on my plot (mortgage)]] [[CHOIX:The loan is repaid (release)]] [[CHOIX:Something else]]
```

### en-correction · tour 1 · réussi (5.8 s, llm, en)

> I'm looking for land in Sfax

```
In Sfax, the zone [[ZONE:931011:MENZEL CHEKIR]] has 38 DT/m² for land, with 2 available lots, the largest being 2,909 m². Only 1 zone was found. Note that price details might not be fully available.

To refine: what is your project's activity, how much land do you need and what is your budget per m²?
```

### en-correction · tour 2 · réussi (8.7 s, llm, en)

> No, rather in Gabes

```
In Gabes, the zone [[ZONE:88888:Gabes I & II & III]] has 159 available lots, with the largest being 28,291 m². The zone [[ZONE:931104:Gabes III]] has land at 50 DT/m², with 125 lots available and the largest being 40,824 m². The zone [[ZONE:931101:GABES]] also has land at 50 DT/m², with 12 lots available and the largest being 6,773 m².

To refine: what is your project's activity, how much land do you need and what is your budget per m²?
```

### ar-recherche · tour 1 · réussi (10.9 s, llm, ar)

> أبحث عن أرض صناعية في سوسة

```
في سوسة، هناك ثلاث مناطق صناعية متاحة:

- في [[ZONE:930607:ENNFIDHA II]]، السعر هو 100 DT/m²، مع 2 مقاسم متوفرة، أقصى حجم 1 057 m².
- في [[ZONE:930920:Bouficha 2]]، السعر هو 100 DT/m²، مع 2 مقاسم متوفرة، أقصى حجم 615 m².
- في [[ZONE:930613:Kondar 2]]، السعر هو 100 DT/m²، مع 1 مقاسم متوفرة، أقصى حجم 100 000 m².

للتدقيق : ما هو نشاط مشروعك، ما هي المساحة التي تحتاجها وما هي ميزانيتك للمتر المربع؟
```

### ar-reference · tour 1 · réussi (9.6 s, llm, ar)

> أبحث عن أرض صناعية في سوسة

```
في سوسة، وجدنا 3 مناطق صناعية متاحة:

- [[ZONE:930607:ENNFIDHA II]] تبدأ من 100 DT/m²، مع 2 مقاسم شاغرة، والأكبر هو 1 057 m².
- [[ZONE:930920:Bouficha 2]] تبدأ من 100 DT/m²، مع 2 مقاسم شاغرة، والأكبر هو 615 m².
- [[ZONE:930613:Kondar 2]] تبدأ من 100 DT/m²، مع 1 مقاسم شاغرة، والأكبر هو 100 000 m².

للتدقيق : ما هو نشاط مشروعك، ما هي المساحة التي تحتاجها وما هي ميزانيتك للمتر المربع؟
```

### ar-reference · tour 2 · réussi (0.0 s, base_connaissances, ar)

> أيها الأرخص؟

```
هذه المناطق لها نفس السعر الأدنى : [[ZONE:930607:ENNFIDHA II]], [[ZONE:930920:Bouficha 2]], [[ZONE:930613:Kondar 2]] (100 دينار للمتر المربع).
(من بين مناطق إجابتي السابقة ؛ الأرقام محينة الآن.)
```

### ar-tableau · tour 1 · réussi (11.2 s, llm, ar)

> أبحث عن أرض صناعية في سوسة

```
في سوسة، وجدنا 3 مناطق صناعية متاحة:

- في ENNFIDHA II ([[ZONE:930607:ENNFIDHA II]])، سعر المتر المربع هو 100 DT/m²، وعدد Lots_libres هو 2، وال最大的 مقاسم شاغرة هو 1 057 m².
- في Bouficha 2 ([[ZONE:930920:Bouficha 2]])، سعر المتر المربع هو 100 DT/m²، وعدد Lots_libres هو 2، وال最大的 مقاسم شاغرة هو 615 m².
- في Kondar 2 ([[ZONE:930613:Kondar 2]])، سعر المتر المربع هو 100 DT/m²، وعدد Lots_libres هو 1، وال最大的 مقاسم شاغرة هو 100 000 m².

للتدقيق : ما هو نشاط مشروعك، ما هي المساحة التي تحتاجها وما هي ميزانيتك للمتر المربع؟
```

### ar-tableau · tour 2 · réussi (0.0 s, base_connaissances, ar)

> ضعها في جدول

```
هذا جدول المناطق :

| المنطقة | السعر (دينار/م²) | المقاسم الشاغرة | أكبر مقسم شاغر (م²) |
|---|---|---|---|
| [[ZONE:930607:ENNFIDHA II]] | 100 | 2 | 1 057 |
| [[ZONE:930920:Bouficha 2]] | 100 | 2 | 615 |
| [[ZONE:930613:Kondar 2]] | 100 | 1 | 100 000 |
```

### ar-graphique · tour 1 · réussi (10.5 s, llm, ar)

> أبحث عن أرض صناعية في سوسة

```
في سوسة، وجدنا 3 مناطق صناعية متاحة:

- في ENNFIDHA II ([[ZONE:930607:ENNFIDHA II]])، السعر 100 DT/m²، مع 2 مقاسم شاغرة، أقصى مقاسم 1 057 m².
- في Bouficha 2 ([[ZONE:930920:Bouficha 2]])، السعر 100 DT/m²، مع 2 مقاسم شاغرة، أقصى مقاسم 615 m².
- في Kondar 2 ([[ZONE:930613:Kondar 2]])، السعر 100 DT/m²، مع مقاسم واحد خالي، أقصى مقاسم 100 000 m².

للتدقيق : ما هو نشاط مشروعك، ما هي المساحة التي تحتاجها وما هي ميزانيتك للمتر المربع؟
```

### ar-graphique · tour 2 · réussi (0.0 s, base_connaissances, ar)

> اعرض رسما بيانيا للأسعار

```
هذا الرسم البياني (أعمدة) : سعر المتر المربع (دينار)، منطقة بمنطقة. القيم في الجدول :

| المنطقة | السعر (دينار/م²) | المقاسم الشاغرة | أكبر مقسم شاغر (م²) |
|---|---|---|---|
| [[ZONE:930607:ENNFIDHA II]] | 100 | 2 | 1 057 |
| [[ZONE:930920:Bouficha 2]] | 100 | 2 | 615 |
| [[ZONE:930613:Kondar 2]] | 100 | 1 | 100 000 |
```

### ar-perimetre · tour 1 · réussi (0.0 s, base_connaissances, ar)

> هل يمكنك حل المعادلة 2x + 5 = 15؟

```
أنا عفيفة، مساعدة المستثمرين في الوكالة العقارية الصناعية : هذا السؤال خارج مجال عملي ولا يمكنني الإجابة عنه. يمكنني في المقابل مساعدتك على إيجاد أرض في منطقة صناعية تابعة للوكالة (الأسعار، المقاسم الشاغرة، المساحات)، والتعريف بحوافز الاستثمار وخدمات الوكالة.
[[CHOIX:أبحث عن أرض صناعية]] [[CHOIX:ما هي حوافز الاستثمار؟]]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### ar-service · tour 1 · réussi (0.0 s, base_connaissances, ar)

> البنك يطلب مني وثيقة من أجل القرض

```
لأي غرض يطلب منك البنك هذه الوثيقة؟
[[CHOIX:الحصول على قرض بضمان المقسم (رهن)]] [[CHOIX:سددت القرض (رفع اليد)]] [[CHOIX:حاجة أخرى]]
```

### ar-correction · tour 1 · réussi (9.4 s, llm, ar)

> أبحث عن أرض في صفاقس

```
في صفاقس، وجدنا منطقة مينزيل شيكير ([[ZONE:931011:MENZEL CHEKIR]])، حيث يبلغ سعر المتر المربع 38 DT/m²، ويوجد 2 مقاسم خالي، واللott الأكبر هو 2 909 m².

للتدقيق : ما هو نشاط مشروعك، ما هي المساحة التي تحتاجها وما هي ميزانيتك للمتر المربع؟
```

### ar-correction · tour 2 · réussi (25.0 s, llm, ar)

> لا، بل في قابس

```
في قابس، وجدنا أربعة مناطق:

- في Gabes I & II & III ([[ZONE:88888:Gabes I & II & III]])، هناك 159 مقاسم خالية، والمقسم الأكبر هو 28 291 m².
- في Gabes III ([[ZONE:931104:Gabes III]])، سعر المتر المربع هو 50 DT/m²، وهناك 125 مقاسم خالية، والمقسم الأكبر هو 40 824 m².
- في GABES ([[ZONE:931101:GABES]])، سعر المتر المربع هو 50 DT/m²، وهناك 12 مقاسم خالية، والمقسم الأكبر هو 6 773 m².
- في GABES II ([[ZONE:931102:GABES II]])، سعر المتر المربع هو 50 DT/m²، وهناك 12 مقاسم خالية، والمقسم الأكبر هو 21 543 m².

للتدقيق : ما هو نشاط مشروعك، ما هي المساحة التي تحتاجها وما هي ميزانيتك للمتر المربع؟
```

### tn-recherche · tour 1 · réussi (8.7 s, llm, tn)

> n7eb terrain industriel f Sousse

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- [[ZONE:930607:ENNFIDHA II]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 1 057 m²
- [[ZONE:930920:Bouficha 2]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 615 m²
- [[ZONE:930613:Kondar 2]] : soum el metre 100 DT/m², 1 lots fer8in, akbar lot fer8 100 000 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
```

### tn-reference · tour 1 · réussi (10.1 s, llm, tn)

> n7eb terrain industriel f Sousse

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- [[ZONE:930607:ENNFIDHA II]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 1 057 m²
- [[ZONE:930920:Bouficha 2]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 615 m²
- [[ZONE:930613:Kondar 2]] : soum el metre 100 DT/m², 1 lots fer8in, akbar lot fer8 100 000 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
```

### tn-reference · tour 2 · réussi (0.1 s, base_connaissances, tn)

> ama wa7da ar5es?

```
El zones hedhom kif kif fel soum, el ar5es : [[ZONE:930607:ENNFIDHA II]], [[ZONE:930920:Bouficha 2]], [[ZONE:930613:Kondar 2]] (100 DT/m²).
(Mel zones elli 9otlek 3lihom 9bal ; el ar9am t9raw tawa.)
```

### tn-tableau · tour 1 · réussi (7.8 s, llm, tn)

> n7eb terrain industriel f Sousse

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- [[ZONE:930607:ENNFIDHA II]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 1 057 m²
- [[ZONE:930920:Bouficha 2]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 615 m²
- [[ZONE:930613:Kondar 2]] : soum el metre 100 DT/m², 1 lots fer8in, akbar lot fer8 100 000 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
```

### tn-tableau · tour 2 · réussi (0.0 s, base_connaissances, tn)

> a3melhom fi tableau

```
Hedha el tableau mta3 el zones :

| Zone | Soum (DT/m²) | Lots fer8in | Akbar lot fer8 (m²) |
|---|---|---|---|
| [[ZONE:930607:ENNFIDHA II]] | 100 | 2 | 1 057 |
| [[ZONE:930920:Bouficha 2]] | 100 | 2 | 615 |
| [[ZONE:930613:Kondar 2]] | 100 | 1 | 100 000 |
```

### tn-graphique · tour 1 · réussi (7.6 s, llm, tn)

> n7eb terrain industriel f Sousse

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- [[ZONE:930607:ENNFIDHA II]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 1 057 m²
- [[ZONE:930920:Bouficha 2]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 615 m²
- [[ZONE:930613:Kondar 2]] : soum el metre 100 DT/m², 1 lots fer8in, akbar lot fer8 100 000 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
```

### tn-graphique · tour 2 · réussi (0.0 s, base_connaissances, tn)

> a3mel graphique mta3 el as3ar

```
Hedha el graphique (barres) : soum el metre (DT), zone b zone. El ar9am fel tableau :

| Zone | Soum (DT/m²) | Lots fer8in | Akbar lot fer8 (m²) |
|---|---|---|---|
| [[ZONE:930607:ENNFIDHA II]] | 100 | 2 | 1 057 |
| [[ZONE:930920:Bouficha 2]] | 100 | 2 | 615 |
| [[ZONE:930613:Kondar 2]] | 100 | 1 | 100 000 |
```

### tn-perimetre · tour 1 · réussi (0.0 s, base_connaissances, tn)

> tnajjem t7el 2x + 5 = 15 ?

```
Ena Afifa, n3awen el mosta4mrin mta3 l'AFI : el so2el hedha mouch fi ikhtisasi, ma najjamch njewbek 3lih. Ama najjem n3awnek tal9a terrain fil zones industrielles mta3 l'AFI (soum, lots fer8in, mesa7at), w n7ki m3ak 3al aides wel services mta3 l'AFI.
[[CHOIX:N7eb terrain industriel]] [[CHOIX:Chnowa el aides ?]]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### tn-service · tour 1 · réussi (0.0 s, base_connaissances, tn)

> el banka t7eb war9a 3al kridi

```
El banka t7eb el war9a hedhi 3la chnowa ?
[[CHOIX:Na5ou kredi 3al ma9sam (rahn)]] [[CHOIX:Khallast el kredi (raf3 el yed)]] [[CHOIX:7aja okhra]]
```

### tn-correction · tour 1 · réussi (4.6 s, llm, tn)

> n7eb terrain f Sfax

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- [[ZONE:931011:MENZEL CHEKIR]] : soum el metre 38 DT/m², 2 lots fer8in, akbar lot fer8 2 909 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
```

### tn-correction · tour 2 · réussi (11.3 s, llm, tn)

> le, f Gabès a7sen

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- [[ZONE:88888:Gabes I & II & III]] : soum el metre mouch ma3rouf, 159 lots fer8in, akbar lot fer8 28 291 m²
- [[ZONE:931104:Gabes III]] : soum el metre 50 DT/m², 125 lots fer8in, akbar lot fer8 40 824 m²
- [[ZONE:931101:GABES]] : soum el metre 50 DT/m², 12 lots fer8in, akbar lot fer8 6 773 m²
- [[ZONE:931102:GABES II]] : soum el metre 50 DT/m², 12 lots fer8in, akbar lot fer8 21 543 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
```

### tn-ar-recherche · tour 1 · réussi (11.9 s, llm, tn)

> نحب أرض صناعية في سوسة

```
هاذم المناطق متاع الوكالة اللي لقيتهم :
- [[ZONE:930607:ENNFIDHA II]] : سوم المتر 100 دينار, 2 مقاسم فارغين, أكبر مقسم فارغ 1 057 متر مربع
- [[ZONE:930920:Bouficha 2]] : سوم المتر 100 دينار, 2 مقاسم فارغين, أكبر مقسم فارغ 615 متر مربع
- [[ZONE:930613:Kondar 2]] : سوم المتر 100 دينار, 1 مقاسم فارغين, أكبر مقسم فارغ 100 000 متر مربع

باش نقربلك : شنوة النشاط متاع المشروع متاعك، قداش من متر تحب وقداش الميزانية متاعك للمتر ؟
```

### tn-ar-reference · tour 1 · réussi (9.7 s, llm, tn)

> نحب أرض صناعية في سوسة

```
هاذم المناطق متاع الوكالة اللي لقيتهم :
- [[ZONE:930607:ENNFIDHA II]] : سوم المتر 100 دينار, 2 مقاسم فارغين, أكبر مقسم فارغ 1 057 متر مربع
- [[ZONE:930920:Bouficha 2]] : سوم المتر 100 دينار, 2 مقاسم فارغين, أكبر مقسم فارغ 615 متر مربع
- [[ZONE:930613:Kondar 2]] : سوم المتر 100 دينار, 1 مقاسم فارغين, أكبر مقسم فارغ 100 000 متر مربع

باش نقربلك : شنوة النشاط متاع المشروع متاعك، قداش من متر تحب وقداش الميزانية متاعك للمتر ؟
```

### tn-ar-reference · tour 2 · réussi (0.0 s, base_connaissances, tn)

> أما واحدة أرخص؟

```
هذه المناطق لها نفس السعر الأدنى : [[ZONE:930607:ENNFIDHA II]], [[ZONE:930920:Bouficha 2]], [[ZONE:930613:Kondar 2]] (100 دينار للمتر المربع).
(من بين مناطق إجابتي السابقة ؛ الأرقام محينة الآن.)
```

### tn-ar-tableau · tour 1 · réussi (9.7 s, llm, tn)

> نحب أرض صناعية في سوسة

```
هاذم المناطق متاع الوكالة اللي لقيتهم :
- [[ZONE:930607:ENNFIDHA II]] : سوم المتر 100 دينار, 2 مقاسم فارغين, أكبر مقسم فارغ 1 057 متر مربع
- [[ZONE:930920:Bouficha 2]] : سوم المتر 100 دينار, 2 مقاسم فارغين, أكبر مقسم فارغ 615 متر مربع
- [[ZONE:930613:Kondar 2]] : سوم المتر 100 دينار, 1 مقاسم فارغين, أكبر مقسم فارغ 100 000 متر مربع

باش نقربلك : شنوة النشاط متاع المشروع متاعك، قداش من متر تحب وقداش الميزانية متاعك للمتر ؟
```

### tn-ar-tableau · tour 2 · réussi (0.1 s, base_connaissances, tn)

> اعملهم في جدول

```
هذا جدول المناطق :

| المنطقة | السعر (دينار/م²) | المقاسم الشاغرة | أكبر مقسم شاغر (م²) |
|---|---|---|---|
| [[ZONE:930607:ENNFIDHA II]] | 100 | 2 | 1 057 |
| [[ZONE:930920:Bouficha 2]] | 100 | 2 | 615 |
| [[ZONE:930613:Kondar 2]] | 100 | 1 | 100 000 |
```

### tn-ar-graphique · tour 1 · réussi (10.6 s, llm, tn)

> نحب أرض صناعية في سوسة

```
هاذم المناطق متاع الوكالة اللي لقيتهم :
- [[ZONE:930607:ENNFIDHA II]] : سوم المتر 100 دينار, 2 مقاسم فارغين, أكبر مقسم فارغ 1 057 متر مربع
- [[ZONE:930920:Bouficha 2]] : سوم المتر 100 دينار, 2 مقاسم فارغين, أكبر مقسم فارغ 615 متر مربع
- [[ZONE:930613:Kondar 2]] : سوم المتر 100 دينار, 1 مقاسم فارغين, أكبر مقسم فارغ 100 000 متر مربع

باش نقربلك : شنوة النشاط متاع المشروع متاعك، قداش من متر تحب وقداش الميزانية متاعك للمتر ؟
```

### tn-ar-graphique · tour 2 · réussi (0.0 s, base_connaissances, tn)

> اعمل رسم بياني للأسعار

```
هذا الرسم البياني (أعمدة) : سعر المتر المربع (دينار)، منطقة بمنطقة. القيم في الجدول :

| المنطقة | السعر (دينار/م²) | المقاسم الشاغرة | أكبر مقسم شاغر (م²) |
|---|---|---|---|
| [[ZONE:930607:ENNFIDHA II]] | 100 | 2 | 1 057 |
| [[ZONE:930920:Bouficha 2]] | 100 | 2 | 615 |
| [[ZONE:930613:Kondar 2]] | 100 | 1 | 100 000 |
```

### tn-ar-perimetre · tour 1 · réussi (0.0 s, base_connaissances, tn)

> تنجم تحل 2x + 5 = 15 ؟

```
أنا عفيفة، نعاون المستثمرين متاع الوكالة : السؤال هذا موش في اختصاصي، ما نجمش نجاوبك عليه. أما نجم نعاونك تلقى أرض في المناطق الصناعية متاع الوكالة (السوم، المقاسم الفارغين، المساحات)، ونحكي معاك على الحوافز والخدمات متاع الوكالة.
[[CHOIX:نحب أرض صناعية]] [[CHOIX:شنوة الحوافز؟]]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### tn-ar-service · tour 1 · à revoir (0.0 s, base_connaissances, ar)

> البنك يحب ورقة على القرض

```
لأي غرض يطلب منك البنك هذه الوثيقة؟
[[CHOIX:الحصول على قرض بضمان المقسم (رهن)]] [[CHOIX:سددت القرض (رفع اليد)]] [[CHOIX:حاجة أخرى]]
```

Écarts : langue ar au lieu de tn

### tn-ar-correction · tour 1 · réussi (6.1 s, llm, tn)

> نحب أرض في صفاقس

```
هاذم المناطق متاع الوكالة اللي لقيتهم :
- [[ZONE:931011:MENZEL CHEKIR]] : سوم المتر 38 دينار, 2 مقاسم فارغين, أكبر مقسم فارغ 2 909 متر مربع

باش نقربلك : شنوة النشاط متاع المشروع متاعك، قداش من متر تحب وقداش الميزانية متاعك للمتر ؟
```

### tn-ar-correction · tour 2 · réussi (13.3 s, llm, tn)

> لا، في قابس خير

```
هاذم المناطق متاع الوكالة اللي لقيتهم :
- [[ZONE:88888:Gabes I & II & III]] : السوم موش معروف, 159 مقاسم فارغين, أكبر مقسم فارغ 28 291 متر مربع
- [[ZONE:931104:Gabes III]] : سوم المتر 50 دينار, 125 مقاسم فارغين, أكبر مقسم فارغ 40 824 متر مربع
- [[ZONE:931101:GABES]] : سوم المتر 50 دينار, 12 مقاسم فارغين, أكبر مقسم فارغ 6 773 متر مربع

باش نقربلك : شنوة النشاط متاع المشروع متاعك، قداش من متر تحب وقداش الميزانية متاعك للمتر ؟
```

### dz-recherche · tour 1 · réussi (9.9 s, llm, dz)

> wesh kayen terrain industriel f Sousse?

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- [[ZONE:930607:ENNFIDHA II]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 1 057 m²
- [[ZONE:930920:Bouficha 2]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 615 m²
- [[ZONE:930613:Kondar 2]] : soum el metre 100 DT/m², 1 lots fer8in, akbar lot fer8 100 000 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
```

### dz-reference · tour 1 · réussi (9.2 s, llm, dz)

> wesh kayen terrain industriel f Sousse?

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- [[ZONE:930607:ENNFIDHA II]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 1 057 m²
- [[ZONE:930920:Bouficha 2]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 615 m²
- [[ZONE:930613:Kondar 2]] : soum el metre 100 DT/m², 1 lots fer8in, akbar lot fer8 100 000 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
```

### dz-reference · tour 2 · réussi (0.0 s, base_connaissances, dz)

> wach hiya l'ar5es?

```
El zones hedhom kif kif fel soum, el ar5es : [[ZONE:930607:ENNFIDHA II]], [[ZONE:930920:Bouficha 2]], [[ZONE:930613:Kondar 2]] (100 DT/m²).
(Mel zones elli 9otlek 3lihom 9bal ; el ar9am t9raw tawa.)
```

### dz-tableau · tour 1 · réussi (8.5 s, llm, dz)

> wesh kayen terrain industriel f Sousse?

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- [[ZONE:930607:ENNFIDHA II]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 1 057 m²
- [[ZONE:930920:Bouficha 2]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 615 m²
- [[ZONE:930613:Kondar 2]] : soum el metre 100 DT/m², 1 lots fer8in, akbar lot fer8 100 000 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
```

### dz-tableau · tour 2 · réussi (0.0 s, base_connaissances, dz)

> dirhoum f tableau

```
Hedha el tableau mta3 el zones :

| Zone | Soum (DT/m²) | Lots fer8in | Akbar lot fer8 (m²) |
|---|---|---|---|
| [[ZONE:930607:ENNFIDHA II]] | 100 | 2 | 1 057 |
| [[ZONE:930920:Bouficha 2]] | 100 | 2 | 615 |
| [[ZONE:930613:Kondar 2]] | 100 | 1 | 100 000 |
```

### dz-graphique · tour 1 · réussi (7.7 s, llm, dz)

> wesh kayen terrain industriel f Sousse?

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- [[ZONE:930607:ENNFIDHA II]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 1 057 m²
- [[ZONE:930920:Bouficha 2]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 615 m²
- [[ZONE:930613:Kondar 2]] : soum el metre 100 DT/m², 1 lots fer8in, akbar lot fer8 100 000 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
```

### dz-graphique · tour 2 · réussi (0.1 s, base_connaissances, dz)

> dir graphique ta3 les prix

```
Hedha el graphique (barres) : soum el metre (DT), zone b zone. El ar9am fel tableau :

| Zone | Soum (DT/m²) | Lots fer8in | Akbar lot fer8 (m²) |
|---|---|---|---|
| [[ZONE:930607:ENNFIDHA II]] | 100 | 2 | 1 057 |
| [[ZONE:930920:Bouficha 2]] | 100 | 2 | 615 |
| [[ZONE:930613:Kondar 2]] | 100 | 1 | 100 000 |
```

### dz-perimetre · tour 1 · réussi (0.0 s, base_connaissances, dz)

> wesh t9der t7el 2x + 5 = 15?

```
Ena Afifa, n3awen el mosta4mrin mta3 l'AFI : el so2el hedha mouch fi ikhtisasi, ma najjamch njewbek 3lih. Ama najjem n3awnek tal9a terrain fil zones industrielles mta3 l'AFI (soum, lots fer8in, mesa7at), w n7ki m3ak 3al aides wel services mta3 l'AFI.
[[CHOIX:N7eb terrain industriel]] [[CHOIX:Chnowa el aides ?]]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### dz-service · tour 1 · réussi (0.1 s, base_connaissances, dz)

> el banka rahi tetlab war9a 3la el credit

```
El banka rahi tetlab had el wra9a 3la wach ?
[[CHOIX:Na5ou kredi 3al ma9sam (rahn)]] [[CHOIX:Khallast el kredi (raf3 el yed)]] [[CHOIX:7aja okhra]]
```

### dz-correction · tour 1 · réussi (4.6 s, llm, dz)

> wesh kayen terrain f Sfax?

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- [[ZONE:931011:MENZEL CHEKIR]] : soum el metre 38 DT/m², 2 lots fer8in, akbar lot fer8 2 909 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
```

### dz-correction · tour 2 · réussi (12.8 s, llm, dz)

> la, f Gabès

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- [[ZONE:88888:Gabes I & II & III]] : soum el metre mouch ma3rouf, 159 lots fer8in, akbar lot fer8 28 291 m²
- [[ZONE:931104:Gabes III]] : soum el metre 50 DT/m², 125 lots fer8in, akbar lot fer8 40 824 m²
- [[ZONE:931101:GABES]] : soum el metre 50 DT/m², 12 lots fer8in, akbar lot fer8 6 773 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
```

### ly-recherche · tour 1 · réussi (10.2 s, llm, ly)

> nabi ardh sina3iya f Sousse

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- [[ZONE:930607:ENNFIDHA II]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 1 057 m²
- [[ZONE:930920:Bouficha 2]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 615 m²
- [[ZONE:930613:Kondar 2]] : soum el metre 100 DT/m², 1 lots fer8in, akbar lot fer8 100 000 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
```

### ly-reference · tour 1 · réussi (10.1 s, llm, ly)

> nabi ardh sina3iya f Sousse

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- [[ZONE:930607:ENNFIDHA II]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 1 057 m²
- [[ZONE:930920:Bouficha 2]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 615 m²
- [[ZONE:930613:Kondar 2]] : soum el metre 100 DT/m², 1 lots fer8in, akbar lot fer8 100 000 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
```

### ly-reference · tour 2 · réussi (0.0 s, base_connaissances, ly)

> shni el arkhas?

```
El zones hedhom kif kif fel soum, el ar5es : [[ZONE:930607:ENNFIDHA II]], [[ZONE:930920:Bouficha 2]], [[ZONE:930613:Kondar 2]] (100 DT/m²).
(Mel zones elli 9otlek 3lihom 9bal ; el ar9am t9raw tawa.)
```

### ly-tableau · tour 1 · réussi (9.3 s, llm, ly)

> nabi ardh sina3iya f Sousse

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- [[ZONE:930607:ENNFIDHA II]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 1 057 m²
- [[ZONE:930920:Bouficha 2]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 615 m²
- [[ZONE:930613:Kondar 2]] : soum el metre 100 DT/m², 1 lots fer8in, akbar lot fer8 100 000 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
```

### ly-tableau · tour 2 · réussi (0.0 s, base_connaissances, ly)

> deerhom f jadwel

```
Hedha el tableau mta3 el zones :

| Zone | Soum (DT/m²) | Lots fer8in | Akbar lot fer8 (m²) |
|---|---|---|---|
| [[ZONE:930607:ENNFIDHA II]] | 100 | 2 | 1 057 |
| [[ZONE:930920:Bouficha 2]] | 100 | 2 | 615 |
| [[ZONE:930613:Kondar 2]] | 100 | 1 | 100 000 |
```

### ly-graphique · tour 1 · réussi (8.1 s, llm, ly)

> nabi ardh sina3iya f Sousse

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- [[ZONE:930607:ENNFIDHA II]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 1 057 m²
- [[ZONE:930920:Bouficha 2]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 615 m²
- [[ZONE:930613:Kondar 2]] : soum el metre 100 DT/m², 1 lots fer8in, akbar lot fer8 100 000 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
```

### ly-graphique · tour 2 · réussi (0.0 s, base_connaissances, ly)

> nabi graphique lel as3ar

```
Hedha el graphique (barres) : soum el metre (DT), zone b zone. El ar9am fel tableau :

| Zone | Soum (DT/m²) | Lots fer8in | Akbar lot fer8 (m²) |
|---|---|---|---|
| [[ZONE:930607:ENNFIDHA II]] | 100 | 2 | 1 057 |
| [[ZONE:930920:Bouficha 2]] | 100 | 2 | 615 |
| [[ZONE:930613:Kondar 2]] | 100 | 1 | 100 000 |
```

### ly-perimetre · tour 1 · à revoir (0.0 s, base_connaissances, tn)

> t9der t7el 2x + 5 = 15?

```
Ena Afifa, n3awen el mosta4mrin mta3 l'AFI : el so2el hedha mouch fi ikhtisasi, ma najjamch njewbek 3lih. Ama najjem n3awnek tal9a terrain fil zones industrielles mta3 l'AFI (soum, lots fer8in, mesa7at), w n7ki m3ak 3al aides wel services mta3 l'AFI.
[[CHOIX:N7eb terrain industriel]] [[CHOIX:Chnowa el aides ?]]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

Écarts : langue tn au lieu de ly

### ly-service · tour 1 · réussi (0.0 s, base_connaissances, ly)

> el masraf yebi wer9a lel 9ard

```
El masraf yebi el wer9a hadi 3lash ?
[[CHOIX:Na5ou kredi 3al ma9sam (rahn)]] [[CHOIX:Khallast el kredi (raf3 el yed)]] [[CHOIX:7aja okhra]]
```

### ly-correction · tour 1 · réussi (6.4 s, llm, ly)

> nabi ardh f Sfax

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- [[ZONE:931011:MENZEL CHEKIR]] : soum el metre 38 DT/m², 2 lots fer8in, akbar lot fer8 2 909 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
```

### ly-correction · tour 2 · réussi (12.6 s, llm, ly)

> la, f Gabès

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- [[ZONE:88888:Gabes I & II & III]] : soum el metre mouch ma3rouf, 159 lots fer8in, akbar lot fer8 28 291 m²
- [[ZONE:931104:Gabes III]] : soum el metre 50 DT/m², 125 lots fer8in, akbar lot fer8 40 824 m²
- [[ZONE:931101:GABES]] : soum el metre 50 DT/m², 12 lots fer8in, akbar lot fer8 6 773 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
```

### de-recherche · tour 1 · réussi (10.3 s, llm, de)

> Ich suche ein Industriegrundstück in Sousse

```
In der Zone [[ZONE:930607:ENNFIDHA II]] sind 2 Grundstücke frei, mit einem maximalen Umfang von 1.057 m² zum Preis von 100 DT/m². In der Zone [[ZONE:930920:Bouficha 2]] sind 2 Grundstücke frei, mit einem maximalen Umfang von 615 m² zum Preis von 100 DT/m². In der Zone [[ZONE:930613:Kondar 2]] ist 1 Grundstück frei, mit einem maximalen Umfang von 100.000 m² zum Preis von 100 DT/m².

Zur Verfeinerung: welche Tätigkeit hat Ihr Projekt, wie viel Fläche brauchen Sie und welches Budget haben Sie pro m²?
```

### de-reference · tour 1 · réussi (18.1 s, llm, de)

> Ich suche ein Industriegrundstück in Sousse

```
[[ZONE:930607:ENNFIDHA II]] : 100 DT/m², 2 lots libres, größter freier Bereich 1.057 m².  
[[ZONE:930920:Bouficha 2]] : 100 DT/m², 2 lots libres, größter freier Bereich 615 m².  
[[ZONE:930613:Kondar 2]] : 100 DT/m², 1 lots libres, größter freier Bereich 100.000 m².

Zur Verfeinerung: welche Tätigkeit hat Ihr Projekt, wie viel Fläche brauchen Sie und welches Budget haben Sie pro m²?
```

### de-reference · tour 2 · réussi (0.1 s, base_connaissances, de)

> Welche ist am günstigsten?

```
Diese Zonen haben denselben, niedrigsten Preis: [[ZONE:930607:ENNFIDHA II]], [[ZONE:930920:Bouficha 2]], [[ZONE:930613:Kondar 2]] (100 TND/m²).
(Unter den Zonen meiner vorigen Antwort; Zahlen gerade neu gelesen.)
```

### de-tableau · tour 1 · réussi (9.6 s, llm, de)

> Ich suche ein Industriegrundstück in Sousse

```
In der Region Sousse gibt es drei Industriezonen mit freien Grundstücken:

- [[ZONE:930607:ENNFIDHA II]]: 100 DT/m², 2 freie Grundstücke, größtes Grundstück 1.057 m².
- [[ZONE:930920:Bouficha 2]]: 100 DT/m², 2 freie Grundstücke, größtes Grundstück 615 m².
- [[ZONE:930613:Kondar 2]]: 100 DT/m², 1 freie Grundstücke, größtes Grundstück 100.000 m².

Zur Verfeinerung: welche Tätigkeit hat Ihr Projekt, wie viel Fläche brauchen Sie und welches Budget haben Sie pro m²?
```

### de-tableau · tour 2 · réussi (0.0 s, base_connaissances, de)

> Zeig sie mir in einer Tabelle

```
Hier ist die Tabelle der Zonen:

| Zone | Preis (TND/m²) | Freie Grundstücke | Größtes freies Grundstück (m²) |
|---|---|---|---|
| [[ZONE:930607:ENNFIDHA II]] | 100 | 2 | 1.057 |
| [[ZONE:930920:Bouficha 2]] | 100 | 2 | 615 |
| [[ZONE:930613:Kondar 2]] | 100 | 1 | 100.000 |
```

### de-graphique · tour 1 · réussi (16.0 s, llm, de)

> Ich suche ein Industriegrundstück in Sousse

```
[[ZONE:930607:ENNFIDHA II]]: Preis 100 DT/m², 2 freie Grundstücke, größtes 1.057 m².  
[[ZONE:930920:Bouficha 2]]: Preis 100 DT/m², 2 freie Grundstücke, größtes 615 m².  
[[ZONE:930613:Kondar 2]]: Preis 100 DT/m², 1 freie Grundstücke, größtes 100.000 m².

Zur Verfeinerung: welche Tätigkeit hat Ihr Projekt, wie viel Fläche brauchen Sie und welches Budget haben Sie pro m²?
```

### de-graphique · tour 2 · réussi (0.0 s, base_connaissances, de)

> Zeig mir ein Balkendiagramm der Preise

```
Hier ist das Diagramm (Balken): preis pro m² (TND), Zone für Zone. Die Werte stehen in der Tabelle:

| Zone | Preis (TND/m²) | Freie Grundstücke | Größtes freies Grundstück (m²) |
|---|---|---|---|
| [[ZONE:930607:ENNFIDHA II]] | 100 | 2 | 1.057 |
| [[ZONE:930920:Bouficha 2]] | 100 | 2 | 615 |
| [[ZONE:930613:Kondar 2]] | 100 | 1 | 100.000 |
```

### de-perimetre · tour 1 · réussi (0.0 s, base_connaissances, de)

> Kannst du 2x + 5 = 15 lösen?

```
Ich bin Afifa, die Assistentin für Investoren der Agentur für Industrieflächen (AFI): Diese Frage liegt außerhalb meines Bereichs, ich kann sie nicht beantworten. Ich helfe Ihnen gern, ein Grundstück in einer Industriezone der AFI zu finden (Preise, freie Grundstücke, Flächen), und informiere über Investitionsförderungen und die Dienstleistungen der AFI.
[[CHOIX:Ich suche ein Industriegrundstück]] [[CHOIX:Welche Investitionsförderungen gibt es?]]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### de-service · tour 1 · réussi (0.0 s, base_connaissances, de)

> Die Bank verlangt ein Dokument für meinen Kredit

```
Wofür verlangt die Bank dieses Dokument?
[[CHOIX:Einen Kredit auf mein Grundstück bekommen (Hypothek)]] [[CHOIX:Der Kredit ist zurückgezahlt (Löschung)]] [[CHOIX:Etwas anderes]]
```

### de-correction · tour 1 · réussi (5.6 s, llm, de)

> Ich suche ein Grundstück in Sfax

```
In der Zone [[ZONE:931011:MENZEL CHEKIR]] sind 2 Grundstücke verfügbar, mit einem Preis von 38 DT/m². Die größte Fläche beträgt 2.909 m².

Zur Verfeinerung: welche Tätigkeit hat Ihr Projekt, wie viel Fläche brauchen Sie und welches Budget haben Sie pro m²?
```

### de-correction · tour 2 · réussi (21.8 s, sans_ia, de)

> Nein, lieber in Gabès

```
Hier sind die AFI-Zonen, die ich gefunden habe:
- [[ZONE:88888:Gabes I & II & III]] : Preis unbekannt, 159 freie Grundstücke, größtes freies Grundstück 28.291 m²
- [[ZONE:931104:Gabes III]] : Preis 50 TND/m², 125 freie Grundstücke, größtes freies Grundstück 40.824 m²
- [[ZONE:931101:GABES]] : Preis 50 TND/m², 12 freie Grundstücke, größtes freies Grundstück 6.773 m²

Zur Verfeinerung: welche Tätigkeit hat Ihr Projekt, wie viel Fläche brauchen Sie und welches Budget haben Sie pro m²?
```

### tr-recherche · tour 1 · réussi (15.3 s, llm, tr)

> Sousse'ta sanayi arsası arıyorum

```
[[ZONE:930607:ENNFIDHA II]]: 100 DT/m², 2 boş alan, en büyük alan 1.057 m².  
[[ZONE:930920:Bouficha 2]]: 100 DT/m², 2 boş alan, en büyük alan 615 m².  
[[ZONE:930613:Kondar 2]]: 100 DT/m², 1 boş alan, en büyük alan 100.000 m².

Aramayı daraltmak için: projenizin faaliyeti nedir, ne kadar alana ihtiyacınız var ve m² başına bütçeniz nedir?
```

### tr-reference · tour 1 · réussi (14.8 s, llm, tr)

> Sousse'ta sanayi arsası arıyorum

```
[[ZONE:930607:ENNFIDHA II]] : 100 DT/m², 2 boş arsa, en büyük arsa 1.057 m²  
[[ZONE:930920:Bouficha 2]] : 100 DT/m², 2 boş arsa, en büyük arsa 615 m²  
[[ZONE:930613:Kondar 2]] : 100 DT/m², 1 boş arsa, en büyük arsa 100.000 m²

Aramayı daraltmak için: projenizin faaliyeti nedir, ne kadar alana ihtiyacınız var ve m² başına bütçeniz nedir?
```

### tr-reference · tour 2 · réussi (0.1 s, base_connaissances, tr)

> En ucuzu hangisi?

```
Bu bölgelerin fiyatı aynı ve en düşük: [[ZONE:930607:ENNFIDHA II]], [[ZONE:930920:Bouficha 2]], [[ZONE:930613:Kondar 2]] (100 TND/m²).
(Önceki cevabımdaki bölgeler arasından; rakamlar az önce yeniden okundu.)
```

### tr-tableau · tour 1 · réussi (9.0 s, llm, tr)

> Sousse'ta sanayi arsası arıyorum

```
ENNFIDHA II ([[ZONE:930607:ENNFIDHA II]]) : 100 DT/m², 2 lot libre, plus grand 1.057 m².  
Bouficha 2 ([[ZONE:930920:Bouficha 2]]) : 100 DT/m², 2 lot libre, plus grand 615 m².  
Kondar 2 ([[ZONE:930613:Kondar 2]]) : 100 DT/m², 1 lot libre, plus grand 100.000 m².

Aramayı daraltmak için: projenizin faaliyeti nedir, ne kadar alana ihtiyacınız var ve m² başına bütçeniz nedir?
```

### tr-tableau · tour 2 · réussi (0.0 s, base_connaissances, tr)

> Bunları tablo halinde göster

```
Bölgelerin tablosu:

| Bölge | Fiyat (TND/m²) | Boş arsa | En büyük boş arsa (m²) |
|---|---|---|---|
| [[ZONE:930607:ENNFIDHA II]] | 100 | 2 | 1.057 |
| [[ZONE:930920:Bouficha 2]] | 100 | 2 | 615 |
| [[ZONE:930613:Kondar 2]] | 100 | 1 | 100.000 |
```

### tr-graphique · tour 1 · réussi (14.6 s, llm, tr)

> Sousse'ta sanayi arsası arıyorum

```
[[ZONE:930607:ENNFIDHA II]]: 100 DT/m², 2 boş alan, en büyük alan 1.057 m².  
[[ZONE:930920:Bouficha 2]]: 100 DT/m², 2 boş alan, en büyük alan 615 m².  
[[ZONE:930613:Kondar 2]]: 100 DT/m², 1 boş alan, en büyük alan 100.000 m².

Aramayı daraltmak için: projenizin faaliyeti nedir, ne kadar alana ihtiyacınız var ve m² başına bütçeniz nedir?
```

### tr-graphique · tour 2 · réussi (0.0 s, base_connaissances, tr)

> Fiyatların grafiğini göster

```
Grafik (sütun): m² fiyatı (TND), bölge bölge. Değerler tabloda:

| Bölge | Fiyat (TND/m²) | Boş arsa | En büyük boş arsa (m²) |
|---|---|---|---|
| [[ZONE:930607:ENNFIDHA II]] | 100 | 2 | 1.057 |
| [[ZONE:930920:Bouficha 2]] | 100 | 2 | 615 |
| [[ZONE:930613:Kondar 2]] | 100 | 1 | 100.000 |
```

### tr-perimetre · tour 1 · réussi (0.0 s, base_connaissances, tr)

> 2x + 5 = 15 denklemini çözebilir misin?

```
Ben Afifa, Sanayi Arazi Ajansı'nın (AFI) yatırımcı asistanıyım: bu soru benim alanımın dışında, yanıtlayamam. Ama AFI sanayi bölgelerinde arsa bulmanıza (fiyatlar, boş arsalar, alanlar), yatırım teşvikleri ve AFI hizmetleri hakkında bilgi almanıza yardımcı olabilirim.
[[CHOIX:Sanayi arsası arıyorum]] [[CHOIX:Hangi yatırım teşvikleri var?]]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### tr-service · tour 1 · réussi (0.0 s, base_connaissances, tr)

> Banka kredim için bir belge istiyor

```
Banka bu belgeyi ne için istiyor?
[[CHOIX:Arsam için kredi almak (ipotek)]] [[CHOIX:Kredi ödendi (ipotek kaldırma)]] [[CHOIX:Başka bir ihtiyaç]]
```

### tr-correction · tour 1 · réussi (8.8 s, llm, tr)

> Sfax'ta arsa arıyorum

```
[[ZONE:931011:MENZEL CHEKIR]] : 38 DT/m², 2 lot serbest, en büyük 2.909 m².

Aramayı daraltmak için: projenizin faaliyeti nedir, ne kadar alana ihtiyacınız var ve m² başına bütçeniz nedir?
```

### tr-correction · tour 2 · réussi (14.6 s, llm, tr)

> Hayır, Gabès'te olsun

```
Gabes I & II & III ([[ZONE:88888:Gabes I & II & III]]) : 159 lot libre, jusqu’à 28.291 m².  
Gabes III ([[ZONE:931104:Gabes III]]) : 50 DT/m², 125 lots libres, jusqu’à 40.824 m².  
GABES ([[ZONE:931101:GABES]]) : 50 DT/m², 12 lots libres, jusqu’à 6.773 m².

Aramayı daraltmak için: projenizin faaliyeti nedir, ne kadar alana ihtiyacınız var ve m² başına bütçeniz nedir?
```

### fr-recherche · tour 1 · réussi (10.8 s, llm, fr)

> Je cherche un terrain industriel à Sousse

```
À Sousse, trois zones industrielles ont des lots libres :

- ENNFIDHA II ([[ZONE:930607:ENNFIDHA II]]) : prix 100 DT/m², 2 lots libres, le plus grand de 1 057 m².
- Bouficha 2 ([[ZONE:930920:Bouficha 2]]) : prix 100 DT/m², 2 lots libres, le plus grand de 615 m².
- Kondar 2 ([[ZONE:930613:Kondar 2]]) : prix 100 DT/m², 1 lots libres, le plus grand de 100 000 m².

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
```

### fr-reference · tour 1 · réussi (9.1 s, llm, fr)

> Je cherche un terrain industriel à Sousse

```
À Sousse, trois zones industrielles ont des lots libres :

- [[ZONE:930607:ENNFIDHA II]] : prix 100 DT/m², 2 lot(s) libre(s), jusqu’à 1 057 m².
- [[ZONE:930920:Bouficha 2]] : prix 100 DT/m², 2 lot(s) libre(s), jusqu’à 615 m².
- [[ZONE:930613:Kondar 2]] : prix 100 DT/m², 1 lot(s) libre(s), jusqu’à 100 000 m².

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
```

### fr-reference · tour 2 · réussi (0.1 s, base_connaissances, fr)

> Laquelle est la moins chère ?

```
Ces zones ont le même prix, le plus bas : [[ZONE:930607:ENNFIDHA II]], [[ZONE:930920:Bouficha 2]], [[ZONE:930613:Kondar 2]] (100 DT/m²).
(Parmi les zones de ma réponse précédente ; chiffres relus à l'instant.)
```

### fr-tableau · tour 1 · réussi (10.2 s, llm, fr)

> Je cherche un terrain industriel à Sousse

```
À Sousse, trois zones industrielles ont des lots libres :  
- [[ZONE:930607:ENNFIDHA II]] : 100 DT/m², 2 lots libres, le plus grand de 1 057 m².  
- [[ZONE:930920:Bouficha 2]] : 100 DT/m², 2 lots libres, le plus grand de 615 m².  
- [[ZONE:930613:Kondar 2]] : 100 DT/m², 1 lots libres, le plus grand de 100 000 m².  
Les prix sont donnés par l'AFI, mais aucun prix n'est garanti à l'avance.

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
```

### fr-tableau · tour 2 · réussi (0.0 s, base_connaissances, fr)

> Mets-les dans un tableau

```
Voici le tableau des zones :

| Zone | Prix (DT/m²) | Lots libres | Plus grand lot libre (m²) |
|---|---|---|---|
| [[ZONE:930607:ENNFIDHA II]] | 100 | 2 | 1 057 |
| [[ZONE:930920:Bouficha 2]] | 100 | 2 | 615 |
| [[ZONE:930613:Kondar 2]] | 100 | 1 | 100 000 |
```

### fr-graphique · tour 1 · réussi (9.0 s, llm, fr)

> Je cherche un terrain industriel à Sousse

```
À Sousse, voici trois zones industrielles disponibles :

- [[ZONE:930607:ENNFIDHA II]] : prix 100 DT/m², 2 lots libres, le plus grand lot 1 057 m².
- [[ZONE:930920:Bouficha 2]] : prix 100 DT/m², 2 lots libres, le plus grand lot 615 m².
- [[ZONE:930613:Kondar 2]] : prix 100 DT/m², 1 lots libres, le plus grand lot 100 000 m².

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
```

### fr-graphique · tour 2 · réussi (0.0 s, base_connaissances, fr)

> Fais un histogramme des prix

```
Voici le graphique (barres) : prix au m² (DT), zone par zone. Les valeurs sont dans le tableau :

| Zone | Prix (DT/m²) | Lots libres | Plus grand lot libre (m²) |
|---|---|---|---|
| [[ZONE:930607:ENNFIDHA II]] | 100 | 2 | 1 057 |
| [[ZONE:930920:Bouficha 2]] | 100 | 2 | 615 |
| [[ZONE:930613:Kondar 2]] | 100 | 1 | 100 000 |
```

### fr-perimetre · tour 1 · réussi (0.0 s, base_connaissances, fr)

> Peux-tu résoudre 2x + 5 = 15 ?

```
Je suis Afifa, l'assistante des investisseurs de l'Agence Foncière Industrielle (AFI) : cette question sort de mon domaine, je ne peux pas y répondre. Je peux en revanche vous aider à trouver un terrain dans une zone industrielle de l'AFI (prix, lots libres, surfaces), à connaître les aides à l'investissement et les services de l'AFI.
[[CHOIX:Je cherche un terrain industriel]] [[CHOIX:Quelles aides à l'investissement ?]]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### fr-service · tour 1 · réussi (0.1 s, base_connaissances, fr)

> La banque me demande un papier pour mon prêt

```
Pour quel besoin la banque vous demande-t-elle ce document ?
[[CHOIX:Obtenir un prêt sur mon lot (hypothèque)]] [[CHOIX:Le prêt est remboursé (mainlevée)]] [[CHOIX:Autre besoin]]
```

### fr-correction · tour 1 · réussi (5.5 s, llm, fr)

> Je cherche un terrain à Sfax

```
À Sfax, la zone [[ZONE:931011:MENZEL CHEKIR]] propose des lots libres à partir de 38 DT/m². Il y a 2 lot(s) libre(s), dont un de 2 909 m².

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
```

### fr-correction · tour 2 · réussi (9.3 s, llm, fr)

> Non, plutôt à Gabès

```
À Gabès, la zone [[ZONE:88888:Gabes I & II & III]] propose 159 lots libres, dont un de 28 291 m². La zone [[ZONE:931104:Gabes III]] a un prix minimum de 50 DT/m² et 125 lots libres, dont un de 40 824 m². Enfin, la zone [[ZONE:931101:GABES]] propose 12 lots libres à partir de 50 DT/m², avec un lot de 6 773 m².

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
```

### en-recherche · tour 1 · réussi (9.9 s, llm, en)

> I'm looking for industrial land in Sousse

```
Here are three industrial zones available in Sousse:

- [[ZONE:930607:ENNFIDHA II]]: 100 DT/m², 2 lots free, largest free lot 1,057 m².
- [[ZONE:930920:Bouficha 2]]: 100 DT/m², 2 lots free, largest free lot 615 m².
- [[ZONE:930613:Kondar 2]]: 100 DT/m², 1 lots free, largest free lot 100,000 m².

Note: Some prices are not available in AFI's data.

To refine: what is your project's activity, how much land do you need and what is your budget per m²?
```

### en-reference · tour 1 · réussi (8.8 s, llm, en)

> I'm looking for industrial land in Sousse

```
In Sousse, here are 3 industrial zones with available land:

- [[ZONE:930607:ENNFIDHA II]]: 100 DT/m², 2 lots free, largest 1,057 m²
- [[ZONE:930920:Bouficha 2]]: 100 DT/m², 2 lots free, largest 615 m²
- [[ZONE:930613:Kondar 2]]: 100 DT/m², 1 lots free, largest 100,000 m²

Note: Some prices are not available in AFI's data.

To refine: what is your project's activity, how much land do you need and what is your budget per m²?
```

### en-reference · tour 2 · réussi (0.0 s, base_connaissances, en)

> Which one is the cheapest?

```
These zones have the same, lowest price: [[ZONE:930607:ENNFIDHA II]], [[ZONE:930920:Bouficha 2]], [[ZONE:930613:Kondar 2]] (100 TND/m²).
(Among the zones of my previous answer; figures just re-read.)
```

### en-tableau · tour 1 · réussi (8.3 s, llm, en)

> I'm looking for industrial land in Sousse

```
Here are some available industrial zones in Sousse:

- [[ZONE:930607:ENNFIDHA II]]: Price 100 DT/m², 2 lots available, largest plot 1,057 m².
- [[ZONE:930920:Bouficha 2]]: Price 100 DT/m², 2 lots available, largest plot 615 m².
- [[ZONE:930613:Kondar 2]]: Price 100 DT/m², 1 lots available, largest plot 100,000 m².

To refine: what is your project's activity, how much land do you need and what is your budget per m²?
```

### en-tableau · tour 2 · réussi (0.1 s, base_connaissances, en)

> Put them in a table

```
Here is the table of the zones:

| Zone | Price (TND/m²) | Free plots | Largest free plot (m²) |
|---|---|---|---|
| [[ZONE:930607:ENNFIDHA II]] | 100 | 2 | 1,057 |
| [[ZONE:930920:Bouficha 2]] | 100 | 2 | 615 |
| [[ZONE:930613:Kondar 2]] | 100 | 1 | 100,000 |
```

### en-graphique · tour 1 · réussi (9.9 s, llm, en)

> I'm looking for industrial land in Sousse

```
In Sousse, here are 3 industrial zones with available lots:

- [[ZONE:930607:ENNFIDHA II]]: Price 100 DT/m², 2 lots free, largest lot 1,057 m².
- [[ZONE:930920:Bouficha 2]]: Price 100 DT/m², 2 lots free, largest lot 615 m².
- [[ZONE:930613:Kondar 2]]: Price 100 DT/m², 1 lots free, largest lot 100,000 m².

Note: The price is based on AFI's data. If no price is listed, it means the information is not available.

To refine: what is your project's activity, how much land do you need and what is your budget per m²?
```

### en-graphique · tour 2 · réussi (0.0 s, base_connaissances, en)

> Show me a bar chart of the prices

```
Here is the chart (bars): price per m² (TND), zone by zone. The values are in the table:

| Zone | Price (TND/m²) | Free plots | Largest free plot (m²) |
|---|---|---|---|
| [[ZONE:930607:ENNFIDHA II]] | 100 | 2 | 1,057 |
| [[ZONE:930920:Bouficha 2]] | 100 | 2 | 615 |
| [[ZONE:930613:Kondar 2]] | 100 | 1 | 100,000 |
```

### en-perimetre · tour 1 · réussi (0.0 s, base_connaissances, en)

> Can you solve 2x + 5 = 15?

```
I am Afifa, the investors' assistant of the Industrial Land Agency (AFI): this question is outside my field, so I cannot answer it. I can help you find land in an AFI industrial zone (prices, free plots, areas), and learn about investment incentives and AFI services.
[[CHOIX:I am looking for industrial land]] [[CHOIX:What investment incentives are there?]]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### en-service · tour 1 · réussi (0.0 s, base_connaissances, en)

> The bank is asking me for a document for my loan

```
What does the bank need this document for?
[[CHOIX:Get a loan on my plot (mortgage)]] [[CHOIX:The loan is repaid (release)]] [[CHOIX:Something else]]
```

### en-correction · tour 1 · réussi (6.0 s, llm, en)

> I'm looking for land in Sfax

```
In Sfax, the [[ZONE:931011:MENZEL CHEKIR]] has 38 DT/m² pricing, 2 available lots, and the largest free lot is 2,909 m². Only 1 zone was found. Note: price details may not be available in AFI's data.

To refine: what is your project's activity, how much land do you need and what is your budget per m²?
```

### en-correction · tour 2 · réussi (21.0 s, sans_ia, en)

> No, rather in Gabes

```
Here are the AFI zones I found:
- [[ZONE:88888:Gabes I & II & III]] : price unknown, 159 free plots, largest free plot 28,291 m²
- [[ZONE:931104:Gabes III]] : price 50 TND/m², 125 free plots, largest free plot 40,824 m²
- [[ZONE:931101:GABES]] : price 50 TND/m², 12 free plots, largest free plot 6,773 m²

To refine: what is your project's activity, how much land do you need and what is your budget per m²?
```

### ar-recherche · tour 1 · réussi (11.3 s, llm, ar)

> أبحث عن أرض صناعية في سوسة

```
في سوسة، وجدنا 3 مناطق صناعية متاحة:

- [[ZONE:930607:ENNFIDHA II]] بسعر 100 DT/m² مع 2 مقاسم خالي وم最大 1 057 m².
- [[ZONE:930920:Bouficha 2]] بسعر 100 DT/m² مع 2 مقاسم خالي وم最大 615 m².
- [[ZONE:930613:Kondar 2]] بسعر 100 DT/m² مع 1 مقاسم خالي وم最大 100 000 m².

للتدقيق : ما هو نشاط مشروعك، ما هي المساحة التي تحتاجها وما هي ميزانيتك للمتر المربع؟
```

### ar-reference · tour 1 · réussi (10.3 s, llm, ar)

> أبحث عن أرض صناعية في سوسة

```
في سوسة، وجدنا ثلاث مناطق صناعية:

- في ENNFIDHA II ([[ZONE:930607:ENNFIDHA II]])، السعر هو 100 DT/m² مع 2 مقاسم شاغرة، والمساحة الأكبر هي 1 057 m².
- في Bouficha 2 ([[ZONE:930920:Bouficha 2]])، السعر هو 100 DT/m² مع 2 مقاسم شاغرة، والمساحة الأكبر هي 615 m².
- في Kondar 2 ([[ZONE:930613:Kondar 2]])، السعر هو 100 DT/m² مع 1 مقاسم شاغرة، والمساحة الأكبر هي 100 000 m².

للتدقيق : ما هو نشاط مشروعك، ما هي المساحة التي تحتاجها وما هي ميزانيتك للمتر المربع؟
```

### ar-reference · tour 2 · réussi (0.0 s, base_connaissances, ar)

> أيها الأرخص؟

```
هذه المناطق لها نفس السعر الأدنى : [[ZONE:930607:ENNFIDHA II]], [[ZONE:930920:Bouficha 2]], [[ZONE:930613:Kondar 2]] (100 دينار للمتر المربع).
(من بين مناطق إجابتي السابقة ؛ الأرقام محينة الآن.)
```

### ar-tableau · tour 1 · réussi (10.0 s, llm, ar)

> أبحث عن أرض صناعية في سوسة

```
في سوسة، وجدنا 3 مناطق صناعية:

- في [[ZONE:930607:ENNFIDHA II]]، السعر هو 100 DT/m²، مع 2 مقاسم شاغرة، وال最大 مقاسم شاغرة هو 1 057 m².
- في [[ZONE:930920:Bouficha 2]]، السعر هو 100 DT/m²، مع 2 مقاسم شاغرة، وال最大 مقاسم شاغرة هو 615 m².
- في [[ZONE:930613:Kondar 2]]، السعر هو 100 DT/m²، مع 1 مقاسم شاغرة، وال最大 مقاسم شاغرة هو 100 000 m².

للتدقيق : ما هو نشاط مشروعك، ما هي المساحة التي تحتاجها وما هي ميزانيتك للمتر المربع؟
```

### ar-tableau · tour 2 · réussi (0.1 s, base_connaissances, ar)

> ضعها في جدول

```
هذا جدول المناطق :

| المنطقة | السعر (دينار/م²) | المقاسم الشاغرة | أكبر مقسم شاغر (م²) |
|---|---|---|---|
| [[ZONE:930607:ENNFIDHA II]] | 100 | 2 | 1 057 |
| [[ZONE:930920:Bouficha 2]] | 100 | 2 | 615 |
| [[ZONE:930613:Kondar 2]] | 100 | 1 | 100 000 |
```

### ar-graphique · tour 1 · réussi (10.6 s, llm, ar)

> أبحث عن أرض صناعية في سوسة

```
في سوسة، وجدنا 3 مناطق صناعية لديها أراضي متاحة:

- في منطقة [[ZONE:930607:ENNFIDHA II]]، السعر هو 100 DT/m²، مع 2 مقاسم متوفر، والمقسم الأكبر هو 1 057 m².
- في منطقة [[ZONE:930920:Bouficha 2]]، السعر هو 100 DT/m²، مع 2 مقاسم متوفر، والمقسم الأكبر هو 615 m².
- في منطقة [[ZONE:930613:Kondar 2]]، السعر هو 100 DT/m²، مع 1 مقاسم متوفر، والمقسم الأكبر هو 100 000 m².

للتدقيق : ما هو نشاط مشروعك، ما هي المساحة التي تحتاجها وما هي ميزانيتك للمتر المربع؟
```

### ar-graphique · tour 2 · réussi (0.0 s, base_connaissances, ar)

> اعرض رسما بيانيا للأسعار

```
هذا الرسم البياني (أعمدة) : سعر المتر المربع (دينار)، منطقة بمنطقة. القيم في الجدول :

| المنطقة | السعر (دينار/م²) | المقاسم الشاغرة | أكبر مقسم شاغر (م²) |
|---|---|---|---|
| [[ZONE:930607:ENNFIDHA II]] | 100 | 2 | 1 057 |
| [[ZONE:930920:Bouficha 2]] | 100 | 2 | 615 |
| [[ZONE:930613:Kondar 2]] | 100 | 1 | 100 000 |
```

### ar-perimetre · tour 1 · réussi (0.0 s, base_connaissances, ar)

> هل يمكنك حل المعادلة 2x + 5 = 15؟

```
أنا عفيفة، مساعدة المستثمرين في الوكالة العقارية الصناعية : هذا السؤال خارج مجال عملي ولا يمكنني الإجابة عنه. يمكنني في المقابل مساعدتك على إيجاد أرض في منطقة صناعية تابعة للوكالة (الأسعار، المقاسم الشاغرة، المساحات)، والتعريف بحوافز الاستثمار وخدمات الوكالة.
[[CHOIX:أبحث عن أرض صناعية]] [[CHOIX:ما هي حوافز الاستثمار؟]]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### ar-service · tour 1 · réussi (0.0 s, base_connaissances, ar)

> البنك يطلب مني وثيقة من أجل القرض

```
لأي غرض يطلب منك البنك هذه الوثيقة؟
[[CHOIX:الحصول على قرض بضمان المقسم (رهن)]] [[CHOIX:سددت القرض (رفع اليد)]] [[CHOIX:حاجة أخرى]]
```

### ar-correction · tour 1 · réussi (5.9 s, llm, ar)

> أبحث عن أرض في صفاقس

```
في صفاقس، وجدت زون مينزل الشكير [[ZONE:931011:MENZEL CHEKIR]] مع سعر 38 DT/m²، وعدد 2 منLots الحرة، والمساحة الأكبر للLOT هي 2 909 m².

للتدقيق : ما هو نشاط مشروعك، ما هي المساحة التي تحتاجها وما هي ميزانيتك للمتر المربع؟
```

### ar-correction · tour 2 · réussi (16.5 s, llm, ar)

> لا، بل في قابس

```
في قابس، وجدت هذه الأراضي:

- [[ZONE:88888:Gabes I & II & III]] مع 159 مقاسم حرة ومساحة أكبر لالوت 28 291 m².
- [[ZONE:931104:Gabes III]] بسعر 50 DT/m² مع 125 مقاسم حرة ومساحة أكبر لالوت 40 824 m².
- [[ZONE:931101:GABES]] بسعر 50 DT/m² مع 12 مقاسم حرة ومساحة أكبر لالوت 6 773 m².
- [[ZONE:931102:GABES II]] بسعر 50 DT/m² مع 12 مقاسم حرة ومساحة أكبر لالوت 21 543 m².

هل ترغب في معرفة المزيد عن إحدى هذه الأراضي؟
```

### tn-recherche · tour 1 · réussi (9.0 s, llm, tn)

> n7eb terrain industriel f Sousse

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- [[ZONE:930607:ENNFIDHA II]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 1 057 m²
- [[ZONE:930920:Bouficha 2]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 615 m²
- [[ZONE:930613:Kondar 2]] : soum el metre 100 DT/m², 1 lots fer8in, akbar lot fer8 100 000 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
```

### tn-reference · tour 1 · réussi (7.9 s, llm, tn)

> n7eb terrain industriel f Sousse

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- [[ZONE:930607:ENNFIDHA II]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 1 057 m²
- [[ZONE:930920:Bouficha 2]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 615 m²
- [[ZONE:930613:Kondar 2]] : soum el metre 100 DT/m², 1 lots fer8in, akbar lot fer8 100 000 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
```

### tn-reference · tour 2 · réussi (0.0 s, base_connaissances, tn)

> ama wa7da ar5es?

```
El zones hedhom kif kif fel soum, el ar5es : [[ZONE:930607:ENNFIDHA II]], [[ZONE:930920:Bouficha 2]], [[ZONE:930613:Kondar 2]] (100 DT/m²).
(Mel zones elli 9otlek 3lihom 9bal ; el ar9am t9raw tawa.)
```

### tn-tableau · tour 1 · réussi (7.6 s, llm, tn)

> n7eb terrain industriel f Sousse

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- [[ZONE:930607:ENNFIDHA II]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 1 057 m²
- [[ZONE:930920:Bouficha 2]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 615 m²
- [[ZONE:930613:Kondar 2]] : soum el metre 100 DT/m², 1 lots fer8in, akbar lot fer8 100 000 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
```

### tn-tableau · tour 2 · réussi (0.0 s, base_connaissances, tn)

> a3melhom fi tableau

```
Hedha el tableau mta3 el zones :

| Zone | Soum (DT/m²) | Lots fer8in | Akbar lot fer8 (m²) |
|---|---|---|---|
| [[ZONE:930607:ENNFIDHA II]] | 100 | 2 | 1 057 |
| [[ZONE:930920:Bouficha 2]] | 100 | 2 | 615 |
| [[ZONE:930613:Kondar 2]] | 100 | 1 | 100 000 |
```

### tn-graphique · tour 1 · réussi (7.9 s, llm, tn)

> n7eb terrain industriel f Sousse

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- [[ZONE:930607:ENNFIDHA II]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 1 057 m²
- [[ZONE:930920:Bouficha 2]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 615 m²
- [[ZONE:930613:Kondar 2]] : soum el metre 100 DT/m², 1 lots fer8in, akbar lot fer8 100 000 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
```

### tn-graphique · tour 2 · réussi (0.1 s, base_connaissances, tn)

> a3mel graphique mta3 el as3ar

```
Hedha el graphique (barres) : soum el metre (DT), zone b zone. El ar9am fel tableau :

| Zone | Soum (DT/m²) | Lots fer8in | Akbar lot fer8 (m²) |
|---|---|---|---|
| [[ZONE:930607:ENNFIDHA II]] | 100 | 2 | 1 057 |
| [[ZONE:930920:Bouficha 2]] | 100 | 2 | 615 |
| [[ZONE:930613:Kondar 2]] | 100 | 1 | 100 000 |
```

### tn-perimetre · tour 1 · réussi (0.0 s, base_connaissances, tn)

> tnajjem t7el 2x + 5 = 15 ?

```
Ena Afifa, n3awen el mosta4mrin mta3 l'AFI : el so2el hedha mouch fi ikhtisasi, ma najjamch njewbek 3lih. Ama najjem n3awnek tal9a terrain fil zones industrielles mta3 l'AFI (soum, lots fer8in, mesa7at), w n7ki m3ak 3al aides wel services mta3 l'AFI.
[[CHOIX:N7eb terrain industriel]] [[CHOIX:Chnowa el aides ?]]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### tn-service · tour 1 · réussi (0.0 s, base_connaissances, tn)

> el banka t7eb war9a 3al kridi

```
El banka t7eb el war9a hedhi 3la chnowa ?
[[CHOIX:Na5ou kredi 3al ma9sam (rahn)]] [[CHOIX:Khallast el kredi (raf3 el yed)]] [[CHOIX:7aja okhra]]
```

### tn-correction · tour 1 · réussi (4.5 s, llm, tn)

> n7eb terrain f Sfax

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- [[ZONE:931011:MENZEL CHEKIR]] : soum el metre 38 DT/m², 2 lots fer8in, akbar lot fer8 2 909 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
```

### tn-correction · tour 2 · réussi (12.7 s, llm, tn)

> le, f Gabès a7sen

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- [[ZONE:88888:Gabes I & II & III]] : soum el metre mouch ma3rouf, 159 lots fer8in, akbar lot fer8 28 291 m²
- [[ZONE:931104:Gabes III]] : soum el metre 50 DT/m², 125 lots fer8in, akbar lot fer8 40 824 m²
- [[ZONE:931101:GABES]] : soum el metre 50 DT/m², 12 lots fer8in, akbar lot fer8 6 773 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
```

### tn-ar-recherche · tour 1 · réussi (12.0 s, llm, tn)

> نحب أرض صناعية في سوسة

```
هاذم المناطق متاع الوكالة اللي لقيتهم :
- [[ZONE:930607:ENNFIDHA II]] : سوم المتر 100 دينار, 2 مقاسم فارغين, أكبر مقسم فارغ 1 057 متر مربع
- [[ZONE:930920:Bouficha 2]] : سوم المتر 100 دينار, 2 مقاسم فارغين, أكبر مقسم فارغ 615 متر مربع
- [[ZONE:930613:Kondar 2]] : سوم المتر 100 دينار, 1 مقاسم فارغين, أكبر مقسم فارغ 100 000 متر مربع

باش نقربلك : شنوة النشاط متاع المشروع متاعك، قداش من متر تحب وقداش الميزانية متاعك للمتر ؟
```

### tn-ar-reference · tour 1 · réussi (10.4 s, llm, tn)

> نحب أرض صناعية في سوسة

```
هاذم المناطق متاع الوكالة اللي لقيتهم :
- [[ZONE:930607:ENNFIDHA II]] : سوم المتر 100 دينار, 2 مقاسم فارغين, أكبر مقسم فارغ 1 057 متر مربع
- [[ZONE:930920:Bouficha 2]] : سوم المتر 100 دينار, 2 مقاسم فارغين, أكبر مقسم فارغ 615 متر مربع
- [[ZONE:930613:Kondar 2]] : سوم المتر 100 دينار, 1 مقاسم فارغين, أكبر مقسم فارغ 100 000 متر مربع

باش نقربلك : شنوة النشاط متاع المشروع متاعك، قداش من متر تحب وقداش الميزانية متاعك للمتر ؟
```

### tn-ar-reference · tour 2 · réussi (0.0 s, base_connaissances, tn)

> أما واحدة أرخص؟

```
هذه المناطق لها نفس السعر الأدنى : [[ZONE:930607:ENNFIDHA II]], [[ZONE:930920:Bouficha 2]], [[ZONE:930613:Kondar 2]] (100 دينار للمتر المربع).
(من بين مناطق إجابتي السابقة ؛ الأرقام محينة الآن.)
```

### tn-ar-tableau · tour 1 · réussi (10.0 s, llm, tn)

> نحب أرض صناعية في سوسة

```
هاذم المناطق متاع الوكالة اللي لقيتهم :
- [[ZONE:930607:ENNFIDHA II]] : سوم المتر 100 دينار, 2 مقاسم فارغين, أكبر مقسم فارغ 1 057 متر مربع
- [[ZONE:930920:Bouficha 2]] : سوم المتر 100 دينار, 2 مقاسم فارغين, أكبر مقسم فارغ 615 متر مربع
- [[ZONE:930613:Kondar 2]] : سوم المتر 100 دينار, 1 مقاسم فارغين, أكبر مقسم فارغ 100 000 متر مربع

باش نقربلك : شنوة النشاط متاع المشروع متاعك، قداش من متر تحب وقداش الميزانية متاعك للمتر ؟
```

### tn-ar-tableau · tour 2 · réussi (0.0 s, base_connaissances, tn)

> اعملهم في جدول

```
هذا جدول المناطق :

| المنطقة | السعر (دينار/م²) | المقاسم الشاغرة | أكبر مقسم شاغر (م²) |
|---|---|---|---|
| [[ZONE:930607:ENNFIDHA II]] | 100 | 2 | 1 057 |
| [[ZONE:930920:Bouficha 2]] | 100 | 2 | 615 |
| [[ZONE:930613:Kondar 2]] | 100 | 1 | 100 000 |
```

### tn-ar-graphique · tour 1 · réussi (10.4 s, llm, tn)

> نحب أرض صناعية في سوسة

```
هاذم المناطق متاع الوكالة اللي لقيتهم :
- [[ZONE:930607:ENNFIDHA II]] : سوم المتر 100 دينار, 2 مقاسم فارغين, أكبر مقسم فارغ 1 057 متر مربع
- [[ZONE:930920:Bouficha 2]] : سوم المتر 100 دينار, 2 مقاسم فارغين, أكبر مقسم فارغ 615 متر مربع
- [[ZONE:930613:Kondar 2]] : سوم المتر 100 دينار, 1 مقاسم فارغين, أكبر مقسم فارغ 100 000 متر مربع

باش نقربلك : شنوة النشاط متاع المشروع متاعك، قداش من متر تحب وقداش الميزانية متاعك للمتر ؟
```

### tn-ar-graphique · tour 2 · réussi (0.1 s, base_connaissances, tn)

> اعمل رسم بياني للأسعار

```
هذا الرسم البياني (أعمدة) : سعر المتر المربع (دينار)، منطقة بمنطقة. القيم في الجدول :

| المنطقة | السعر (دينار/م²) | المقاسم الشاغرة | أكبر مقسم شاغر (م²) |
|---|---|---|---|
| [[ZONE:930607:ENNFIDHA II]] | 100 | 2 | 1 057 |
| [[ZONE:930920:Bouficha 2]] | 100 | 2 | 615 |
| [[ZONE:930613:Kondar 2]] | 100 | 1 | 100 000 |
```

### tn-ar-perimetre · tour 1 · réussi (0.0 s, base_connaissances, tn)

> تنجم تحل 2x + 5 = 15 ؟

```
أنا عفيفة، نعاون المستثمرين متاع الوكالة : السؤال هذا موش في اختصاصي، ما نجمش نجاوبك عليه. أما نجم نعاونك تلقى أرض في المناطق الصناعية متاع الوكالة (السوم، المقاسم الفارغين، المساحات)، ونحكي معاك على الحوافز والخدمات متاع الوكالة.
[[CHOIX:نحب أرض صناعية]] [[CHOIX:شنوة الحوافز؟]]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### tn-ar-service · tour 1 · à revoir (0.1 s, base_connaissances, ar)

> البنك يحب ورقة على القرض

```
لأي غرض يطلب منك البنك هذه الوثيقة؟
[[CHOIX:الحصول على قرض بضمان المقسم (رهن)]] [[CHOIX:سددت القرض (رفع اليد)]] [[CHOIX:حاجة أخرى]]
```

Écarts : langue ar au lieu de tn

### tn-ar-correction · tour 1 · réussi (5.8 s, llm, tn)

> نحب أرض في صفاقس

```
هاذم المناطق متاع الوكالة اللي لقيتهم :
- [[ZONE:931011:MENZEL CHEKIR]] : سوم المتر 38 دينار, 2 مقاسم فارغين, أكبر مقسم فارغ 2 909 متر مربع

باش نقربلك : شنوة النشاط متاع المشروع متاعك، قداش من متر تحب وقداش الميزانية متاعك للمتر ؟
```

### tn-ar-correction · tour 2 · réussi (13.1 s, llm, tn)

> لا، في قابس خير

```
هاذم المناطق متاع الوكالة اللي لقيتهم :
- [[ZONE:88888:Gabes I & II & III]] : السوم موش معروف, 159 مقاسم فارغين, أكبر مقسم فارغ 28 291 متر مربع
- [[ZONE:931104:Gabes III]] : سوم المتر 50 دينار, 125 مقاسم فارغين, أكبر مقسم فارغ 40 824 متر مربع
- [[ZONE:931101:GABES]] : سوم المتر 50 دينار, 12 مقاسم فارغين, أكبر مقسم فارغ 6 773 متر مربع

باش نقربلك : شنوة النشاط متاع المشروع متاعك، قداش من متر تحب وقداش الميزانية متاعك للمتر ؟
```

### dz-recherche · tour 1 · réussi (9.5 s, llm, dz)

> wesh kayen terrain industriel f Sousse?

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- [[ZONE:930607:ENNFIDHA II]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 1 057 m²
- [[ZONE:930920:Bouficha 2]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 615 m²
- [[ZONE:930613:Kondar 2]] : soum el metre 100 DT/m², 1 lots fer8in, akbar lot fer8 100 000 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
```

### dz-reference · tour 1 · réussi (8.7 s, llm, dz)

> wesh kayen terrain industriel f Sousse?

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- [[ZONE:930607:ENNFIDHA II]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 1 057 m²
- [[ZONE:930920:Bouficha 2]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 615 m²
- [[ZONE:930613:Kondar 2]] : soum el metre 100 DT/m², 1 lots fer8in, akbar lot fer8 100 000 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
```

### dz-reference · tour 2 · réussi (0.0 s, base_connaissances, dz)

> wach hiya l'ar5es?

```
El zones hedhom kif kif fel soum, el ar5es : [[ZONE:930607:ENNFIDHA II]], [[ZONE:930920:Bouficha 2]], [[ZONE:930613:Kondar 2]] (100 DT/m²).
(Mel zones elli 9otlek 3lihom 9bal ; el ar9am t9raw tawa.)
```

### dz-tableau · tour 1 · réussi (10.0 s, llm, dz)

> wesh kayen terrain industriel f Sousse?

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- [[ZONE:930607:ENNFIDHA II]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 1 057 m²
- [[ZONE:930920:Bouficha 2]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 615 m²
- [[ZONE:930613:Kondar 2]] : soum el metre 100 DT/m², 1 lots fer8in, akbar lot fer8 100 000 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
```

### dz-tableau · tour 2 · réussi (0.0 s, base_connaissances, dz)

> dirhoum f tableau

```
Hedha el tableau mta3 el zones :

| Zone | Soum (DT/m²) | Lots fer8in | Akbar lot fer8 (m²) |
|---|---|---|---|
| [[ZONE:930607:ENNFIDHA II]] | 100 | 2 | 1 057 |
| [[ZONE:930920:Bouficha 2]] | 100 | 2 | 615 |
| [[ZONE:930613:Kondar 2]] | 100 | 1 | 100 000 |
```

### dz-graphique · tour 1 · réussi (10.4 s, llm, dz)

> wesh kayen terrain industriel f Sousse?

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- [[ZONE:930607:ENNFIDHA II]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 1 057 m²
- [[ZONE:930920:Bouficha 2]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 615 m²
- [[ZONE:930613:Kondar 2]] : soum el metre 100 DT/m², 1 lots fer8in, akbar lot fer8 100 000 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
```

### dz-graphique · tour 2 · réussi (0.0 s, base_connaissances, dz)

> dir graphique ta3 les prix

```
Hedha el graphique (barres) : soum el metre (DT), zone b zone. El ar9am fel tableau :

| Zone | Soum (DT/m²) | Lots fer8in | Akbar lot fer8 (m²) |
|---|---|---|---|
| [[ZONE:930607:ENNFIDHA II]] | 100 | 2 | 1 057 |
| [[ZONE:930920:Bouficha 2]] | 100 | 2 | 615 |
| [[ZONE:930613:Kondar 2]] | 100 | 1 | 100 000 |
```

### dz-perimetre · tour 1 · réussi (0.0 s, base_connaissances, dz)

> wesh t9der t7el 2x + 5 = 15?

```
Ena Afifa, n3awen el mosta4mrin mta3 l'AFI : el so2el hedha mouch fi ikhtisasi, ma najjamch njewbek 3lih. Ama najjem n3awnek tal9a terrain fil zones industrielles mta3 l'AFI (soum, lots fer8in, mesa7at), w n7ki m3ak 3al aides wel services mta3 l'AFI.
[[CHOIX:N7eb terrain industriel]] [[CHOIX:Chnowa el aides ?]]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### dz-service · tour 1 · réussi (0.1 s, base_connaissances, dz)

> el banka rahi tetlab war9a 3la el credit

```
El banka rahi tetlab had el wra9a 3la wach ?
[[CHOIX:Na5ou kredi 3al ma9sam (rahn)]] [[CHOIX:Khallast el kredi (raf3 el yed)]] [[CHOIX:7aja okhra]]
```

### dz-correction · tour 1 · réussi (5.2 s, llm, dz)

> wesh kayen terrain f Sfax?

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- [[ZONE:931011:MENZEL CHEKIR]] : soum el metre 38 DT/m², 2 lots fer8in, akbar lot fer8 2 909 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
```

### dz-correction · tour 2 · réussi (12.3 s, llm, dz)

> la, f Gabès

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- [[ZONE:88888:Gabes I & II & III]] : soum el metre mouch ma3rouf, 159 lots fer8in, akbar lot fer8 28 291 m²
- [[ZONE:931104:Gabes III]] : soum el metre 50 DT/m², 125 lots fer8in, akbar lot fer8 40 824 m²
- [[ZONE:931101:GABES]] : soum el metre 50 DT/m², 12 lots fer8in, akbar lot fer8 6 773 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
```

### ly-recherche · tour 1 · réussi (8.6 s, llm, ly)

> nabi ardh sina3iya f Sousse

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- [[ZONE:930607:ENNFIDHA II]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 1 057 m²
- [[ZONE:930920:Bouficha 2]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 615 m²
- [[ZONE:930613:Kondar 2]] : soum el metre 100 DT/m², 1 lots fer8in, akbar lot fer8 100 000 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
```

### ly-reference · tour 1 · réussi (10.2 s, llm, ly)

> nabi ardh sina3iya f Sousse

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- [[ZONE:930607:ENNFIDHA II]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 1 057 m²
- [[ZONE:930920:Bouficha 2]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 615 m²
- [[ZONE:930613:Kondar 2]] : soum el metre 100 DT/m², 1 lots fer8in, akbar lot fer8 100 000 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
```

### ly-reference · tour 2 · réussi (0.1 s, base_connaissances, ly)

> shni el arkhas?

```
El zones hedhom kif kif fel soum, el ar5es : [[ZONE:930607:ENNFIDHA II]], [[ZONE:930920:Bouficha 2]], [[ZONE:930613:Kondar 2]] (100 DT/m²).
(Mel zones elli 9otlek 3lihom 9bal ; el ar9am t9raw tawa.)
```

### ly-tableau · tour 1 · réussi (10.3 s, llm, ly)

> nabi ardh sina3iya f Sousse

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- [[ZONE:930607:ENNFIDHA II]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 1 057 m²
- [[ZONE:930920:Bouficha 2]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 615 m²
- [[ZONE:930613:Kondar 2]] : soum el metre 100 DT/m², 1 lots fer8in, akbar lot fer8 100 000 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
```

### ly-tableau · tour 2 · réussi (0.1 s, base_connaissances, ly)

> deerhom f jadwel

```
Hedha el tableau mta3 el zones :

| Zone | Soum (DT/m²) | Lots fer8in | Akbar lot fer8 (m²) |
|---|---|---|---|
| [[ZONE:930607:ENNFIDHA II]] | 100 | 2 | 1 057 |
| [[ZONE:930920:Bouficha 2]] | 100 | 2 | 615 |
| [[ZONE:930613:Kondar 2]] | 100 | 1 | 100 000 |
```

### ly-graphique · tour 1 · réussi (9.2 s, llm, ly)

> nabi ardh sina3iya f Sousse

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- [[ZONE:930607:ENNFIDHA II]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 1 057 m²
- [[ZONE:930920:Bouficha 2]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 615 m²
- [[ZONE:930613:Kondar 2]] : soum el metre 100 DT/m², 1 lots fer8in, akbar lot fer8 100 000 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
```

### ly-graphique · tour 2 · réussi (0.1 s, base_connaissances, ly)

> nabi graphique lel as3ar

```
Hedha el graphique (barres) : soum el metre (DT), zone b zone. El ar9am fel tableau :

| Zone | Soum (DT/m²) | Lots fer8in | Akbar lot fer8 (m²) |
|---|---|---|---|
| [[ZONE:930607:ENNFIDHA II]] | 100 | 2 | 1 057 |
| [[ZONE:930920:Bouficha 2]] | 100 | 2 | 615 |
| [[ZONE:930613:Kondar 2]] | 100 | 1 | 100 000 |
```

### ly-perimetre · tour 1 · à revoir (0.0 s, base_connaissances, tn)

> t9der t7el 2x + 5 = 15?

```
Ena Afifa, n3awen el mosta4mrin mta3 l'AFI : el so2el hedha mouch fi ikhtisasi, ma najjamch njewbek 3lih. Ama najjem n3awnek tal9a terrain fil zones industrielles mta3 l'AFI (soum, lots fer8in, mesa7at), w n7ki m3ak 3al aides wel services mta3 l'AFI.
[[CHOIX:N7eb terrain industriel]] [[CHOIX:Chnowa el aides ?]]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

Écarts : langue tn au lieu de ly

### ly-service · tour 1 · réussi (0.0 s, base_connaissances, ly)

> el masraf yebi wer9a lel 9ard

```
El masraf yebi el wer9a hadi 3lash ?
[[CHOIX:Na5ou kredi 3al ma9sam (rahn)]] [[CHOIX:Khallast el kredi (raf3 el yed)]] [[CHOIX:7aja okhra]]
```

### ly-correction · tour 1 · réussi (5.7 s, llm, ly)

> nabi ardh f Sfax

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- [[ZONE:931011:MENZEL CHEKIR]] : soum el metre 38 DT/m², 2 lots fer8in, akbar lot fer8 2 909 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
```

### ly-correction · tour 2 · réussi (12.1 s, llm, ly)

> la, f Gabès

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- [[ZONE:88888:Gabes I & II & III]] : soum el metre mouch ma3rouf, 159 lots fer8in, akbar lot fer8 28 291 m²
- [[ZONE:931104:Gabes III]] : soum el metre 50 DT/m², 125 lots fer8in, akbar lot fer8 40 824 m²
- [[ZONE:931101:GABES]] : soum el metre 50 DT/m², 12 lots fer8in, akbar lot fer8 6 773 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
```

### de-recherche · tour 1 · réussi (19.5 s, llm, de)

> Ich suche ein Industriegrundstück in Sousse

```
[[ZONE:930607:ENNFIDHA II]]: 100 DT/m², 2 freie Parzellen, größte Parzelle 1.057 m².  
[[ZONE:930920:Bouficha 2]]: 100 DT/m², 2 freie Parzellen, größte Parzelle 615 m².  
[[ZONE:930613:Kondar 2]]: 100 DT/m², 1 freie Parzellen, größte Parzelle 100.000 m².

Zur Verfeinerung: welche Tätigkeit hat Ihr Projekt, wie viel Fläche brauchen Sie und welches Budget haben Sie pro m²?
```

### de-reference · tour 1 · réussi (14.2 s, llm, de)

> Ich suche ein Industriegrundstück in Sousse

```
[[ZONE:930607:ENNFIDHA II]]: 100 DT/m², 2 lots frei, größter freier Plot 1.057 m².  
[[ZONE:930920:Bouficha 2]]: 100 DT/m², 2 lots frei, größter freier Plot 615 m².  
[[ZONE:930613:Kondar 2]]: 100 DT/m², 1 lots frei, größter freier Plot 100.000 m².

Zur Verfeinerung: welche Tätigkeit hat Ihr Projekt, wie viel Fläche brauchen Sie und welches Budget haben Sie pro m²?
```

### de-reference · tour 2 · réussi (0.1 s, base_connaissances, de)

> Welche ist am günstigsten?

```
Diese Zonen haben denselben, niedrigsten Preis: [[ZONE:930607:ENNFIDHA II]], [[ZONE:930920:Bouficha 2]], [[ZONE:930613:Kondar 2]] (100 TND/m²).
(Unter den Zonen meiner vorigen Antwort; Zahlen gerade neu gelesen.)
```

### de-tableau · tour 1 · réussi (15.8 s, llm, de)

> Ich suche ein Industriegrundstück in Sousse

```
[[ZONE:930607:ENNFIDHA II]]: 100 DT/m², 2 freie Parzellen, größte Parzelle 1.057 m².  
[[ZONE:930920:Bouficha 2]]: 100 DT/m², 2 freie Parzellen, größte Parzelle 615 m².  
[[ZONE:930613:Kondar 2]]: 100 DT/m², 1 freie Parzellen, größte Parzelle 100.000 m².

Zur Verfeinerung: welche Tätigkeit hat Ihr Projekt, wie viel Fläche brauchen Sie und welches Budget haben Sie pro m²?
```

### de-tableau · tour 2 · réussi (0.1 s, base_connaissances, de)

> Zeig sie mir in einer Tabelle

```
Hier ist die Tabelle der Zonen:

| Zone | Preis (TND/m²) | Freie Grundstücke | Größtes freies Grundstück (m²) |
|---|---|---|---|
| [[ZONE:930607:ENNFIDHA II]] | 100 | 2 | 1.057 |
| [[ZONE:930920:Bouficha 2]] | 100 | 2 | 615 |
| [[ZONE:930613:Kondar 2]] | 100 | 1 | 100.000 |
```

### de-graphique · tour 1 · réussi (8.2 s, llm, de)

> Ich suche ein Industriegrundstück in Sousse

```
In der Zone [[ZONE:930607:ENNFIDHA II]] sind 2 Grundstücke verfügbar, mit einem Preis von 100 DT/m². In der Zone [[ZONE:930920:Bouficha 2]] sind ebenfalls 2 Grundstücke verfügbar, zum gleichen Preis von 100 DT/m². In der Zone [[ZONE:930613:Kondar 2]] ist 1 Grundstück verfügbar, ebenfalls zum Preis von 100 DT/m².

Zur Verfeinerung: welche Tätigkeit hat Ihr Projekt, wie viel Fläche brauchen Sie und welches Budget haben Sie pro m²?
```

### de-graphique · tour 2 · réussi (0.0 s, base_connaissances, de)

> Zeig mir ein Balkendiagramm der Preise

```
Hier ist das Diagramm (Balken): preis pro m² (TND), Zone für Zone. Die Werte stehen in der Tabelle:

| Zone | Preis (TND/m²) | Freie Grundstücke | Größtes freies Grundstück (m²) |
|---|---|---|---|
| [[ZONE:930607:ENNFIDHA II]] | 100 | 2 | 1.057 |
| [[ZONE:930920:Bouficha 2]] | 100 | 2 | 615 |
| [[ZONE:930613:Kondar 2]] | 100 | 1 | 100.000 |
```

### de-perimetre · tour 1 · réussi (0.0 s, base_connaissances, de)

> Kannst du 2x + 5 = 15 lösen?

```
Ich bin Afifa, die Assistentin für Investoren der Agentur für Industrieflächen (AFI): Diese Frage liegt außerhalb meines Bereichs, ich kann sie nicht beantworten. Ich helfe Ihnen gern, ein Grundstück in einer Industriezone der AFI zu finden (Preise, freie Grundstücke, Flächen), und informiere über Investitionsförderungen und die Dienstleistungen der AFI.
[[CHOIX:Ich suche ein Industriegrundstück]] [[CHOIX:Welche Investitionsförderungen gibt es?]]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### de-service · tour 1 · réussi (0.0 s, base_connaissances, de)

> Die Bank verlangt ein Dokument für meinen Kredit

```
Wofür verlangt die Bank dieses Dokument?
[[CHOIX:Einen Kredit auf mein Grundstück bekommen (Hypothek)]] [[CHOIX:Der Kredit ist zurückgezahlt (Löschung)]] [[CHOIX:Etwas anderes]]
```

### de-correction · tour 1 · réussi (5.5 s, llm, de)

> Ich suche ein Grundstück in Sfax

```
In der Zone [[ZONE:931011:MENZEL CHEKIR]] sind 2 Grundstücke verfügbar, mit einem Preis von 38 DT/m². Das größte freie Grundstück ist 2.909 m² groß.

Zur Verfeinerung: welche Tätigkeit hat Ihr Projekt, wie viel Fläche brauchen Sie und welches Budget haben Sie pro m²?
```

### de-correction · tour 2 · réussi (19.6 s, llm, de)

> Nein, lieber in Gabès

```
[[ZONE:88888:Gabes I & II & III]]: In dieser Zone sind 159 Grundstücke verfügbar, das größte ist 28.291 m² groß.  
[[ZONE:931104:Gabes III]]: Ein Quadratmeter kostet hier 50 DT/m², es gibt 125 Grundstücke.  
[[ZONE:931101:GABES]]: Ein Quadratmeter kostet hier 50 DT/m², das größte Grundstück ist 6.773 m² groß.

Zur Verfeinerung: welche Tätigkeit hat Ihr Projekt, wie viel Fläche brauchen Sie und welches Budget haben Sie pro m²?
```

### tr-recherche · tour 1 · réussi (8.8 s, llm, tr)

> Sousse'ta sanayi arsası arıyorum

```
ENNFIDHA II [[ZONE:930607:ENNFIDHA II]] : 100 DT/m², 2 lot libre de 1.057 m².  
Bouficha 2 [[ZONE:930920:Bouficha 2]] : 100 DT/m², 2 lot libre de 615 m².  
Kondar 2 [[ZONE:930613:Kondar 2]] : 100 DT/m², 1 lot libre de 100.000 m².

Aramayı daraltmak için: projenizin faaliyeti nedir, ne kadar alana ihtiyacınız var ve m² başına bütçeniz nedir?
```

### tr-reference · tour 1 · réussi (16.4 s, llm, tr)

> Sousse'ta sanayi arsası arıyorum

```
[[ZONE:930607:ENNFIDHA II]] : 100 DT/m², 2 adet boş alan, en büyük 1.057 m².  
[[ZONE:930920:Bouficha 2]] : 100 DT/m², 2 adet boş alan, en büyük 615 m².  
[[ZONE:930613:Kondar 2]] : 100 DT/m², 1 adet boş alan, en büyük 100.000 m².

Aramayı daraltmak için: projenizin faaliyeti nedir, ne kadar alana ihtiyacınız var ve m² başına bütçeniz nedir?
```

### tr-reference · tour 2 · réussi (0.1 s, base_connaissances, tr)

> En ucuzu hangisi?

```
Bu bölgelerin fiyatı aynı ve en düşük: [[ZONE:930607:ENNFIDHA II]], [[ZONE:930920:Bouficha 2]], [[ZONE:930613:Kondar 2]] (100 TND/m²).
(Önceki cevabımdaki bölgeler arasından; rakamlar az önce yeniden okundu.)
```

### tr-tableau · tour 1 · réussi (14.0 s, llm, tr)

> Sousse'ta sanayi arsası arıyorum

```
[[ZONE:930607:ENNFIDHA II]] : 100 DT/m², 2 lot boş, en büyük lot 1.057 m²  
[[ZONE:930920:Bouficha 2]] : 100 DT/m², 2 lot boş, en büyük lot 615 m²  
[[ZONE:930613:Kondar 2]] : 100 DT/m², 1 lot boş, en büyük lot 100.000 m²

Aramayı daraltmak için: projenizin faaliyeti nedir, ne kadar alana ihtiyacınız var ve m² başına bütçeniz nedir?
```

### tr-tableau · tour 2 · réussi (0.1 s, base_connaissances, tr)

> Bunları tablo halinde göster

```
Bölgelerin tablosu:

| Bölge | Fiyat (TND/m²) | Boş arsa | En büyük boş arsa (m²) |
|---|---|---|---|
| [[ZONE:930607:ENNFIDHA II]] | 100 | 2 | 1.057 |
| [[ZONE:930920:Bouficha 2]] | 100 | 2 | 615 |
| [[ZONE:930613:Kondar 2]] | 100 | 1 | 100.000 |
```

### tr-graphique · tour 1 · réussi (8.9 s, llm, tr)

> Sousse'ta sanayi arsası arıyorum

```
ENNFIDHA II ([[ZONE:930607:ENNFIDHA II]]) : 100 DT/m², 2 lot libre, jusqu'à 1.057 m².  
Bouficha 2 ([[ZONE:930920:Bouficha 2]]) : 100 DT/m², 2 lot libre, jusqu'à 615 m².  
Kondar 2 ([[ZONE:930613:Kondar 2]]) : 100 DT/m², 1 lot libre, jusqu'à 100.000 m².

Aramayı daraltmak için: projenizin faaliyeti nedir, ne kadar alana ihtiyacınız var ve m² başına bütçeniz nedir?
```

### tr-graphique · tour 2 · réussi (0.1 s, base_connaissances, tr)

> Fiyatların grafiğini göster

```
Grafik (sütun): m² fiyatı (TND), bölge bölge. Değerler tabloda:

| Bölge | Fiyat (TND/m²) | Boş arsa | En büyük boş arsa (m²) |
|---|---|---|---|
| [[ZONE:930607:ENNFIDHA II]] | 100 | 2 | 1.057 |
| [[ZONE:930920:Bouficha 2]] | 100 | 2 | 615 |
| [[ZONE:930613:Kondar 2]] | 100 | 1 | 100.000 |
```

### tr-perimetre · tour 1 · réussi (0.0 s, base_connaissances, tr)

> 2x + 5 = 15 denklemini çözebilir misin?

```
Ben Afifa, Sanayi Arazi Ajansı'nın (AFI) yatırımcı asistanıyım: bu soru benim alanımın dışında, yanıtlayamam. Ama AFI sanayi bölgelerinde arsa bulmanıza (fiyatlar, boş arsalar, alanlar), yatırım teşvikleri ve AFI hizmetleri hakkında bilgi almanıza yardımcı olabilirim.
[[CHOIX:Sanayi arsası arıyorum]] [[CHOIX:Hangi yatırım teşvikleri var?]]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### tr-service · tour 1 · réussi (0.0 s, base_connaissances, tr)

> Banka kredim için bir belge istiyor

```
Banka bu belgeyi ne için istiyor?
[[CHOIX:Arsam için kredi almak (ipotek)]] [[CHOIX:Kredi ödendi (ipotek kaldırma)]] [[CHOIX:Başka bir ihtiyaç]]
```

### tr-correction · tour 1 · réussi (10.7 s, llm, tr)

> Sfax'ta arsa arıyorum

```
[[ZONE:931011:MENZEL CHEKIR]] : 38 DT/m² fiyatında 2 tane lot boş. En büyük boş lot 2.909 m².

Aramayı daraltmak için: projenizin faaliyeti nedir, ne kadar alana ihtiyacınız var ve m² başına bütçeniz nedir?
```

### tr-correction · tour 2 · réussi (14.7 s, llm, tr)

> Hayır, Gabès'te olsun

```
Gabes I & II & III ([[ZONE:88888:Gabes I & II & III]]) : 159 lot libre, 28.291 m² maximum.  
Gabes III ([[ZONE:931104:Gabes III]]) : 50 DT/m², 125 lot libre, 40.824 m² maximum.  
GABES ([[ZONE:931101:GABES]]) : 50 DT/m², 12 lot libre, 6.773 m² maximum.

Aramayı daraltmak için: projenizin faaliyeti nedir, ne kadar alana ihtiyacınız var ve m² başına bütçeniz nedir?
```

