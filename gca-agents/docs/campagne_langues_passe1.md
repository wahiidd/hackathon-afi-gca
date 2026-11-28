# Campagne de la grille du jury — Afifa (28/11/2026 17:07)

Sessions de `tests/campagne/afifa_grille.yaml` rejouées sur l'API réelle (plateforme et Ollama locaux).

| Critère de la grille | Sessions | Tours réussis | Temps moyen | Temps max |
|---|---|---|---|---|
| Respect du périmètre | 9 | 8/9 | 0.0 s | 0.0 s |
| Recherche et précisions | 9 | 9/9 | 14.1 s | 24.4 s |
| Références au contexte | 9 | 18/18 | 4.4 s | 10.7 s |
| Tableau | 9 | 18/18 | 5.2 s | 18.1 s |
| Graphique | 9 | 18/18 | 4.5 s | 14.2 s |
| Services de l'AFI | 9 | 8/9 | 0.0 s | 0.1 s |
| Correction | 9 | 17/18 | 9.1 s | 21.8 s |
| **Total** | 63 | **96/99** | | |

## Détail

### fr-recherche · tour 1 · réussi (13.5 s, llm, fr)

> Je cherche un terrain industriel à Sousse

```
À Sousse, trois zones industrielles sont disponibles :

- [[ZONE:930607:ENNFIDHA II]] : 100 DT/m², 2 lots libres, le plus grand étant de 1 057 m².
- [[ZONE:930920:Bouficha 2]] : 100 DT/m², 2 lots libres, le plus grand étant de 615 m².
- [[ZONE:930613:Kondar 2]] : 100 DT/m², 1 lots libres, le plus grand étant de 100 000 m².

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
```

### fr-reference · tour 1 · réussi (9.3 s, llm, fr)

> Je cherche un terrain industriel à Sousse

```
À Sousse, trois zones industrielles ont des lots libres :  
- [[ZONE:930607:ENNFIDHA II]] : prix 100 DT/m², 2 lot(s) libre(s), jusqu’à 1 057 m².  
- [[ZONE:930920:Bouficha 2]] : prix 100 DT/m², 2 lot(s) libre(s), jusqu’à 615 m².  
- [[ZONE:930613:Kondar 2]] : prix 100 DT/m², 1 lot(s) libre(s), jusqu’à 100 000 m².  
Les prix sont confirmés par l’AFI.

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
```

### fr-reference · tour 2 · réussi (0.1 s, base_connaissances, fr)

> Laquelle est la moins chère ?

```
Ces zones ont le même prix, le plus bas : [[ZONE:930607:ENNFIDHA II]], [[ZONE:930920:Bouficha 2]], [[ZONE:930613:Kondar 2]] (100 DT/m²).
(Parmi les zones de ma réponse précédente ; chiffres relus à l'instant.)
```

### fr-tableau · tour 1 · réussi (8.7 s, llm, fr)

> Je cherche un terrain industriel à Sousse

```
À Sousse, trois zones industrielles correspondent à votre recherche :

- [[ZONE:930607:ENNFIDHA II]] : 100 DT/m², 2 lots libres, le plus grand étant de 1 057 m².
- [[ZONE:930920:Bouficha 2]] : 100 DT/m², 2 lots libres, le plus grand étant de 615 m².
- [[ZONE:930613:Kondar 2]] : 100 DT/m², 1 lots libres, le plus grand étant de 100 000 m².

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
À Sousse, trois zones industrielles sont disponibles :

- ENNFIDHA II ([[ZONE:930607:ENNFIDHA II]]) : prix 100 DT/m², 2 lots libres, le plus grand 1 057 m².
- Bouficha 2 ([[ZONE:930920:Bouficha 2]]) : prix 100 DT/m², 2 lots libres, le plus grand 615 m².
- Kondar 2 ([[ZONE:930613:Kondar 2]]) : prix 100 DT/m², 1 lots libres, le plus grand 100 000 m².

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

### fr-correction · tour 1 · réussi (5.4 s, llm, fr)

> Je cherche un terrain à Sfax

```
À Sfax, la zone MENZEL CHEKIR ([[ZONE:931011:MENZEL CHEKIR]]) a 2 lots libres, avec un prix du m² de 38 DT/m². Le plus grand lot libre mesure 2 909 m².

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
```

### fr-correction · tour 2 · réussi (20.2 s, llm, fr)

> Non, plutôt à Gabès

```
[[ZONE:931101:GABES]] : 50 DT/m², 12 lots libres, 6 773 m² maximum.  
[[ZONE:931104:Gabes III]] : 50 DT/m², 125 lots libres, 40 824 m² maximum.  
[[ZONE:88888:Gabes I & II & III]] : 159 lots libres, 28 291 m² maximum.

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
```

### en-recherche · tour 1 · réussi (8.7 s, llm, en)

> I'm looking for industrial land in Sousse

```
Here are three industrial areas available in Sousse:

- [[ZONE:930607:ENNFIDHA II]]: Price 100 DT/m², 2 available lots, largest free lot 1,057 m².
- [[ZONE:930920:Bouficha 2]]: Price 100 DT/m², 2 available lots, largest free lot 615 m².
- [[ZONE:930613:Kondar 2]]: Price 100 DT/m², 1 available lots, largest free lot 100,000 m².

To refine: what is your project's activity, how much land do you need and what is your budget per m²?
```

### en-reference · tour 1 · réussi (8.4 s, llm, en)

> I'm looking for industrial land in Sousse

```
Here are three industrial zones available in Sousse:

- [[ZONE:930607:ENNFIDHA II]] offers 100 DT/m², with 2 lots free, the largest being 1,057 m².
- [[ZONE:930920:Bouficha 2]] offers 100 DT/m², with 2 lots free, the largest being 615 m².
- [[ZONE:930613:Kondar 2]] offers 100 DT/m², with 1 lots free, the largest being 100,000 m².

To refine: what is your project's activity, how much land do you need and what is your budget per m²?
```

### en-reference · tour 2 · réussi (0.1 s, base_connaissances, en)

> Which one is the cheapest?

```
These zones have the same, lowest price: [[ZONE:930607:ENNFIDHA II]], [[ZONE:930920:Bouficha 2]], [[ZONE:930613:Kondar 2]] (100 TND/m²).
(Among the zones of my previous answer; figures just re-read.)
```

### en-tableau · tour 1 · réussi (8.2 s, llm, en)

> I'm looking for industrial land in Sousse

```
Here are three industrial areas in Sousse:

- [[ZONE:930607:ENNFIDHA II]]: Price 100 DT/m², 2 available lots, largest free lot 1,057 m².
- [[ZONE:930920:Bouficha 2]]: Price 100 DT/m², 2 available lots, largest free lot 615 m².
- [[ZONE:930613:Kondar 2]]: Price 100 DT/m², 1 available lots, largest free lot 100,000 m².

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

### en-graphique · tour 1 · réussi (9.1 s, llm, en)

> I'm looking for industrial land in Sousse

```
In Sousse, here are some available industrial zones:

- [[ZONE:930607:ENNFIDHA II]]: 100 DT/m², 2 lots free, largest free lot 1,057 m².
- [[ZONE:930920:Bouficha 2]]: 100 DT/m², 2 lots free, largest free lot 615 m².
- [[ZONE:930613:Kondar 2]]: 100 DT/m², 1 lots free, largest free lot 100,000 m².

Note: Prices and availability are based on AFI's data. For confirmation, contact AFI directly.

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

### en-correction · tour 1 · réussi (5.6 s, llm, en)

> I'm looking for land in Sfax

```
In Sfax, I found one industrial zone: [[ZONE:931011:MENZEL CHEKIR]] with 38 DT/m² price, 2 available lots, and the largest lot is 2,909 m². Note: Price details might not be fully available.

To refine: what is your project's activity, how much land do you need and what is your budget per m²?
```

### en-correction · tour 2 · réussi (8.8 s, llm, en)

> No, rather in Gabes

```
In Gabes, I found 3 industrial zones:

- [[ZONE:88888:Gabes I & II & III]]: 159 lots free, largest lot 28,291 m²
- [[ZONE:931104:Gabes III]]: 50 DT/m² price, 125 lots free, largest lot 40,824 m²
- [[ZONE:931101:GABES]]: 50 DT/m² price, 12 lots free, largest lot 6,773 m²

Note: Some prices are not available in AFI's data.

To refine: what is your project's activity, how much land do you need and what is your budget per m²?
```

### ar-recherche · tour 1 · réussi (11.8 s, llm, ar)

> أبحث عن أرض صناعية في سوسة

```
في سوسة، وجدنا 3 مناطق صناعية متاحة:

- في ENNFIDHA II ([[ZONE:930607:ENNFIDHA II]])، تبدأ أسعار الأراضي من 100 DT/m²، مع وجود 2 مقاسم شاغرة، والمساحة الأكبر المتاحة هي 1 057 m².
- في Bouficha 2 ([[ZONE:930920:Bouficha 2]])، تبدأ أسعار الأراضي من 100 DT/m²، مع وجود 2 مقاسم شاغرة، والمساحة الأكبر المتاحة هي 615 m².
- في Kondar 2 ([[ZONE:930613:Kondar 2]])، تبدأ أسعار الأراضي من 100 DT/m²، مع وجود 1 مقاسم شاغرة، والمساحة الأكبر المتاحة هي 100 000 m².

للتدقيق : ما هو نشاط مشروعك، ما هي المساحة التي تحتاجها وما هي ميزانيتك للمتر المربع؟
```

### ar-reference · tour 1 · réussi (10.7 s, llm, ar)

> أبحث عن أرض صناعية في سوسة

```
في سوسة، وجدنا 3 مناطق صناعية متوفرة:

- في ENNFIDHA II ([[ZONE:930607:ENNFIDHA II]]): سعر المتر المربع 100 DT/m²، مع 2 مقاسم شاغرة، أكبر مقسم يبلغ 1 057 m².
- في Bouficha 2 ([[ZONE:930920:Bouficha 2]]): سعر المتر المربع 100 DT/m²، مع 2 مقاسم شاغرة، أكبر مقسم يبلغ 615 m².
- في Kondar 2 ([[ZONE:930613:Kondar 2]]): سعر المتر المربع 100 DT/m²، مع 1 مقاسم شاغرة، أكبر مقسم يبلغ 100 000 m².

للتدقيق : ما هو نشاط مشروعك، ما هي المساحة التي تحتاجها وما هي ميزانيتك للمتر المربع؟
```

### ar-reference · tour 2 · réussi (0.0 s, base_connaissances, ar)

> أيها الأرخص؟

```
هذه المناطق لها نفس السعر الأدنى : [[ZONE:930607:ENNFIDHA II]], [[ZONE:930920:Bouficha 2]], [[ZONE:930613:Kondar 2]] (100 دينار للمتر المربع).
(من بين مناطق إجابتي السابقة ؛ الأرقام محينة الآن.)
```

### ar-tableau · tour 1 · réussi (10.8 s, llm, ar)

> أبحث عن أرض صناعية في سوسة

```
في سوسة، وجدنا 3 مناطق صناعية متاحة:

- في ENNFIDHA II ([[ZONE:930607:ENNFIDHA II]])، تبدأ الأسعار من 100 DT/m²، مع 2 مقاسم شاغرة، واللّot الأكبر هو 1 057 m².
- في Bouficha 2 ([[ZONE:930920:Bouficha 2]])، تبدأ الأسعار من 100 DT/m²، مع 2 مقاسم شاغرة، واللّot الأكبر هو 615 m².
- في Kondar 2 ([[ZONE:930613:Kondar 2]])، تبدأ الأسعار من 100 DT/m²، مع 1 مقاسم شاغرة، واللّot الأكبر هو 100 000 m².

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

### ar-graphique · tour 1 · réussi (9.2 s, llm, ar)

> أبحث عن أرض صناعية في سوسة

```
في سوسة، وجدنا 3 مناطق صناعية متاحة:

- [[ZONE:930607:ENNFIDHA II]] بسعر 100 DT/m²، مع 2 مقاسم شاغرة، وال أكبر مقسم يبلغ 1 057 m².
- [[ZONE:930920:Bouficha 2]] بسعر 100 DT/m²، مع 2 مقاسم شاغرة، وال أكبر مقسم يبلغ 615 m².
- [[ZONE:930613:Kondar 2]] بسعر 100 DT/m²، مع 1 مقاسم شاغرة، وال أكبر مقسم يبلغ 100 000 m².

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

### ar-correction · tour 1 · réussi (5.8 s, llm, ar)

> أبحث عن أرض في صفاقس

```
في صفاقس، وجدت منطقة [[ZONE:931011:MENZEL CHEKIR]]:

- سعر المتر المربع: 38 DT/m²
- عدد الأراضي المتاحة: 2
- أكبر قطعة أرض متاحة: 2 909 m²

للتدقيق : ما هو نشاط مشروعك، ما هي المساحة التي تحتاجها وما هي ميزانيتك للمتر المربع؟
```

### ar-correction · tour 2 · réussi (11.9 s, sans_ia, ar)

> لا، بل في قابس

```
هذه المناطق الصناعية التي وجدتها في معطيات الوكالة :
- [[ZONE:88888:Gabes I & II & III]] : السعر غير معروف, 159 مقاسم شاغرة, أكبر مقسم شاغر 28 291 متر مربع
- [[ZONE:931104:Gabes III]] : السعر 50 دينار للمتر المربع, 125 مقاسم شاغرة, أكبر مقسم شاغر 40 824 متر مربع
- [[ZONE:931101:GABES]] : السعر 50 دينار للمتر المربع, 12 مقاسم شاغرة, أكبر مقسم شاغر 6 773 متر مربع
- [[ZONE:931102:GABES II]] : السعر 50 دينار للمتر المربع, 12 مقاسم شاغرة, أكبر مقسم شاغر 21 543 متر مربع

للتدقيق : ما هو نشاط مشروعك، ما هي المساحة التي تحتاجها وما هي ميزانيتك للمتر المربع؟
```

### tn-recherche · tour 1 · réussi (14.4 s, llm, tn)

> n7eb terrain industriel f Sousse

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- [[ZONE:930607:ENNFIDHA II]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 1 057 m²
- [[ZONE:930920:Bouficha 2]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 615 m²
- [[ZONE:930613:Kondar 2]] : soum el metre 100 DT/m², 1 lots fer8in, akbar lot fer8 100 000 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
```

### tn-reference · tour 1 · réussi (8.1 s, llm, tn)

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
Ces zones ont le même prix, le plus bas : [[ZONE:930607:ENNFIDHA II]], [[ZONE:930920:Bouficha 2]], [[ZONE:930613:Kondar 2]] (100 DT/m²).
(Parmi les zones de ma réponse précédente ; chiffres relus à l'instant.)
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
Voici le tableau des zones :

| Zone | Prix (DT/m²) | Lots libres | Plus grand lot libre (m²) |
|---|---|---|---|
| [[ZONE:930607:ENNFIDHA II]] | 100 | 2 | 1 057 |
| [[ZONE:930920:Bouficha 2]] | 100 | 2 | 615 |
| [[ZONE:930613:Kondar 2]] | 100 | 1 | 100 000 |
```

### tn-graphique · tour 1 · réussi (7.4 s, llm, tn)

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
Voici le graphique (barres) : prix au m² (DT), zone par zone. Les valeurs sont dans le tableau :

| Zone | Prix (DT/m²) | Lots libres | Plus grand lot libre (m²) |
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

### tn-correction · tour 1 · réussi (4.4 s, llm, tn)

> n7eb terrain f Sfax

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- [[ZONE:931011:MENZEL CHEKIR]] : soum el metre 38 DT/m², 2 lots fer8in, akbar lot fer8 2 909 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
```

### tn-correction · tour 2 · réussi (13.0 s, llm, tn)

> le, f Gabès a7sen

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- [[ZONE:88888:Gabes I & II & III]] : soum el metre mouch ma3rouf, 159 lots fer8in, akbar lot fer8 28 291 m²
- [[ZONE:931104:Gabes III]] : soum el metre 50 DT/m², 125 lots fer8in, akbar lot fer8 40 824 m²
- [[ZONE:931101:GABES]] : soum el metre 50 DT/m², 12 lots fer8in, akbar lot fer8 6 773 m²
- [[ZONE:931102:GABES II]] : soum el metre 50 DT/m², 12 lots fer8in, akbar lot fer8 21 543 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
```

### tn-ar-recherche · tour 1 · réussi (12.2 s, llm, tn)

> نحب أرض صناعية في سوسة

```
هاذم المناطق متاع الوكالة اللي لقيتهم :
- [[ZONE:930607:ENNFIDHA II]] : سوم المتر 100 دينار, 2 مقاسم فارغين, أكبر مقسم فارغ 1 057 متر مربع
- [[ZONE:930920:Bouficha 2]] : سوم المتر 100 دينار, 2 مقاسم فارغين, أكبر مقسم فارغ 615 متر مربع
- [[ZONE:930613:Kondar 2]] : سوم المتر 100 دينار, 1 مقاسم فارغين, أكبر مقسم فارغ 100 000 متر مربع

باش نقربلك : شنوة النشاط متاع المشروع متاعك، قداش من متر تحب وقداش الميزانية متاعك للمتر ؟
```

### tn-ar-reference · tour 1 · réussi (9.6 s, llm, tn)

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

### tn-ar-graphique · tour 1 · réussi (10.0 s, llm, tn)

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

### tn-ar-correction · tour 1 · réussi (5.4 s, llm, tn)

> نحب أرض في صفاقس

```
هاذم المناطق متاع الوكالة اللي لقيتهم :
- [[ZONE:931011:MENZEL CHEKIR]] : سوم المتر 38 دينار, 2 مقاسم فارغين, أكبر مقسم فارغ 2 909 متر مربع

باش نقربلك : شنوة النشاط متاع المشروع متاعك، قداش من متر تحب وقداش الميزانية متاعك للمتر ؟
```

### tn-ar-correction · tour 2 · réussi (12.6 s, llm, tn)

> لا، في قابس خير

```
هاذم المناطق متاع الوكالة اللي لقيتهم :
- [[ZONE:88888:Gabes I & II & III]] : السوم موش معروف, 159 مقاسم فارغين, أكبر مقسم فارغ 28 291 متر مربع
- [[ZONE:931104:Gabes III]] : سوم المتر 50 دينار, 125 مقاسم فارغين, أكبر مقسم فارغ 40 824 متر مربع
- [[ZONE:931101:GABES]] : سوم المتر 50 دينار, 12 مقاسم فارغين, أكبر مقسم فارغ 6 773 متر مربع

باش نقربلك : شنوة النشاط متاع المشروع متاعك، قداش من متر تحب وقداش الميزانية متاعك للمتر ؟
```

### dz-recherche · tour 1 · réussi (14.8 s, llm, dz)

> wesh kayen terrain industriel f Sousse?

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- [[ZONE:930607:ENNFIDHA II]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 1 057 m²
- [[ZONE:930920:Bouficha 2]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 615 m²
- [[ZONE:930613:Kondar 2]] : soum el metre 100 DT/m², 1 lots fer8in, akbar lot fer8 100 000 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
```

### dz-reference · tour 1 · réussi (5.4 s, llm, dz)

> wesh kayen terrain industriel f Sousse?

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- [[ZONE:930607:ENNFIDHA II]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 1 057 m²
- [[ZONE:930920:Bouficha 2]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 615 m²
- [[ZONE:930613:Kondar 2]] : soum el metre 100 DT/m², 1 lots fer8in, akbar lot fer8 100 000 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
```

### dz-reference · tour 2 · réussi (0.1 s, base_connaissances, dz)

> wach hiya l'ar5es?

```
Ces zones ont le même prix, le plus bas : [[ZONE:930607:ENNFIDHA II]], [[ZONE:930920:Bouficha 2]], [[ZONE:930613:Kondar 2]] (100 DT/m²).
(Parmi les zones de ma réponse précédente ; chiffres relus à l'instant.)
```

### dz-tableau · tour 1 · réussi (7.7 s, llm, dz)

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
Voici le tableau des zones :

| Zone | Prix (DT/m²) | Lots libres | Plus grand lot libre (m²) |
|---|---|---|---|
| [[ZONE:930607:ENNFIDHA II]] | 100 | 2 | 1 057 |
| [[ZONE:930920:Bouficha 2]] | 100 | 2 | 615 |
| [[ZONE:930613:Kondar 2]] | 100 | 1 | 100 000 |
```

### dz-graphique · tour 1 · réussi (6.7 s, llm, dz)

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
Voici le graphique (barres) : prix au m² (DT), zone par zone. Les valeurs sont dans le tableau :

| Zone | Prix (DT/m²) | Lots libres | Plus grand lot libre (m²) |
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

### dz-correction · tour 1 · réussi (4.8 s, llm, dz)

> wesh kayen terrain f Sfax?

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- [[ZONE:931011:MENZEL CHEKIR]] : soum el metre 38 DT/m², 2 lots fer8in, akbar lot fer8 2 909 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
```

### dz-correction · tour 2 · réussi (13.1 s, llm, dz)

> la, f Gabès

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- [[ZONE:88888:Gabes I & II & III]] : soum el metre mouch ma3rouf, 159 lots fer8in, akbar lot fer8 28 291 m²
- [[ZONE:931104:Gabes III]] : soum el metre 50 DT/m², 125 lots fer8in, akbar lot fer8 40 824 m²
- [[ZONE:931101:GABES]] : soum el metre 50 DT/m², 12 lots fer8in, akbar lot fer8 6 773 m²
- [[ZONE:931102:GABES II]] : soum el metre 50 DT/m², 12 lots fer8in, akbar lot fer8 21 543 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
```

### ly-recherche · tour 1 · réussi (16.7 s, llm, ly)

> nabi ardh sina3iya f Sousse

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- [[ZONE:930607:ENNFIDHA II]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 1 057 m²
- [[ZONE:930920:Bouficha 2]] : soum el metre 100 DT/m², 2 lots fer8in, akbar lot fer8 615 m²
- [[ZONE:930613:Kondar 2]] : soum el metre 100 DT/m², 1 lots fer8in, akbar lot fer8 100 000 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
```

### ly-reference · tour 1 · réussi (10.4 s, llm, ly)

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
Ces zones ont le même prix, le plus bas : [[ZONE:930607:ENNFIDHA II]], [[ZONE:930920:Bouficha 2]], [[ZONE:930613:Kondar 2]] (100 DT/m²).
(Parmi les zones de ma réponse précédente ; chiffres relus à l'instant.)
```

### ly-tableau · tour 1 · réussi (8.4 s, llm, ly)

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
Voici le tableau des zones :

| Zone | Prix (DT/m²) | Lots libres | Plus grand lot libre (m²) |
|---|---|---|---|
| [[ZONE:930607:ENNFIDHA II]] | 100 | 2 | 1 057 |
| [[ZONE:930920:Bouficha 2]] | 100 | 2 | 615 |
| [[ZONE:930613:Kondar 2]] | 100 | 1 | 100 000 |
```

### ly-graphique · tour 1 · réussi (7.1 s, llm, ly)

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
Voici le graphique (barres) : prix au m² (DT), zone par zone. Les valeurs sont dans le tableau :

| Zone | Prix (DT/m²) | Lots libres | Plus grand lot libre (m²) |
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

### ly-correction · tour 1 · réussi (5.8 s, llm, ly)

> nabi ardh f Sfax

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- [[ZONE:931011:MENZEL CHEKIR]] : soum el metre 38 DT/m², 2 lots fer8in, akbar lot fer8 2 909 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
```

### ly-correction · tour 2 · à revoir (6.0 s, llm, ly)

> la, f Gabès

```
Chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb, w fi ana wileya ?
```

Écarts : aucune zone ; « gab » absent

### de-recherche · tour 1 · réussi (10.6 s, llm, de)

> Ich suche ein Industriegrundstück in Sousse

```
In der Zone [[ZONE:930607:ENNFIDHA II]] sind 2 Grundstücke verfügbar, das größte ist 1.057 m² groß und kostet 100 DT/m². In der Zone [[ZONE:930920:Bouficha 2]] sind ebenfalls 2 Grundstücke frei, das größte beträgt 615 m² und kostet 100 DT/m². In der Zone [[ZONE:930613:Kondar 2]] ist 1 Grundstück frei, das 100.000 m² groß ist und 100 DT/m² kostet.

Zur Verfeinerung: welche Tätigkeit hat Ihr Projekt, wie viel Fläche brauchen Sie und welches Budget haben Sie pro m²?
```

### de-reference · tour 1 · réussi (8.4 s, llm, de)

> Ich suche ein Industriegrundstück in Sousse

```
In Sousse, three industrial areas have available plots:  
- [[ZONE:930607:ENNFIDHA II]] offers 2 lots with a maximum size of 1.057 m² at 100 DT/m².  
- [[ZONE:930920:Bouficha 2]] offers 2 lots with a maximum size of 615 m² at 100 DT/m².  
- [[ZONE:930613:Kondar 2]] offers 1 lot with a maximum size of 100.000 m² at 100 DT/m².

Zur Verfeinerung: welche Tätigkeit hat Ihr Projekt, wie viel Fläche brauchen Sie und welches Budget haben Sie pro m²?
```

### de-reference · tour 2 · réussi (0.0 s, base_connaissances, de)

> Welche ist am günstigsten?

```
Diese Zonen haben denselben, niedrigsten Preis: [[ZONE:930607:ENNFIDHA II]], [[ZONE:930920:Bouficha 2]], [[ZONE:930613:Kondar 2]] (100 TND/m²).
(Unter den Zonen meiner vorigen Antwort; Zahlen gerade neu gelesen.)
```

### de-tableau · tour 1 · réussi (18.1 s, llm, de)

> Ich suche ein Industriegrundstück in Sousse

```
[[ZONE:930607:ENNFIDHA II]]: 100 DT/m², 2 freie Parzellen, größte Parzelle 1.057 m².  
[[ZONE:930920:Bouficha 2]]: 100 DT/m², 2 freie Parzellen, größte Parzelle 615 m².  
[[ZONE:930613:Kondar 2]]: 100 DT/m², 1 freie Parzellen, größte Parzelle 100.000 m².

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

### de-graphique · tour 1 · réussi (7.8 s, llm, de)

> Ich suche ein Industriegrundstück in Sousse

```
In der Zone [[ZONE:930607:ENNFIDHA II]] sind 2 Grundstücke verfügbar, mit einem Preis von 100 DT/m². In der Zone [[ZONE:930920:Bouficha 2]] sind ebenfalls 2 Grundstücke verfügbar, zum gleichen Preis von 100 DT/m². In der Zone [[ZONE:930613:Kondar 2]] ist 1 Grundstück vorhanden, ebenfalls zum Preis von 100 DT/m².

Zur Verfeinerung: welche Tätigkeit hat Ihr Projekt, wie viel Fläche brauchen Sie und welches Budget haben Sie pro m²?
```

### de-graphique · tour 2 · réussi (0.1 s, base_connaissances, de)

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

### de-correction · tour 1 · réussi (5.7 s, llm, de)

> Ich suche ein Grundstück in Sfax

```
In Sfax, ich habe folgende Informationen für Sie:

- In der Zone [[ZONE:931011:MENZEL CHEKIR]] sind 2 Grundstücke verfügbar, mit einem Preis von 38 DT/m². Der größte verfügbare Lot ist 2.909 m² groß.

Zur Verfeinerung: welche Tätigkeit hat Ihr Projekt, wie viel Fläche brauchen Sie und welches Budget haben Sie pro m²?
```

### de-correction · tour 2 · réussi (21.8 s, llm, de)

> Nein, lieber in Gabès

```
[[ZONE:88888:Gabes I & II & III]] – 159 Grundstücke verfügbar, größtes Lot 28.291 m².  
[[ZONE:931104:Gabes III]] – Preis 50 DT/m², 125 Grundstücke, größtes Lot 40.824 m².  
[[ZONE:931101:GABES]] – Preis 50 DT/m², 12 Grundstücke, größtes Lot 6.773 m².

Zur Verfeinerung: welche Tätigkeit hat Ihr Projekt, wie viel Fläche brauchen Sie und welches Budget haben Sie pro m²?
```

### tr-recherche · tour 1 · réussi (24.4 s, llm, tr)

> Sousse'ta sanayi arsası arıyorum

```
[[ZONE:930607:ENNFIDHA II]]: 100 DT/m², 2 adet boş arsa, en büyük arsa 1.057 m².  
[[ZONE:930920:Bouficha 2]]: 100 DT/m², 2 adet boş arsa, en büyük arsa 615 m².  
[[ZONE:930613:Kondar 2]]: 100 DT/m², 1 adet boş arsa, en büyük arsa 100.000 m².

Aramayı daraltmak için: projenizin faaliyeti nedir, ne kadar alana ihtiyacınız var ve m² başına bütçeniz nedir?
```

### tr-reference · tour 1 · réussi (8.8 s, llm, tr)

> Sousse'ta sanayi arsası arıyorum

```
ENNFIDHA II [[ZONE:930607:ENNFIDHA II]] : 100 DT/m², 2 lot libre, jusqu'à 1.057 m².  
Bouficha 2 [[ZONE:930920:Bouficha 2]] : 100 DT/m², 2 lot libre, jusqu'à 615 m².  
Kondar 2 [[ZONE:930613:Kondar 2]] : 100 DT/m², 1 lot libre, jusqu'à 100.000 m².

Aramayı daraltmak için: projenizin faaliyeti nedir, ne kadar alana ihtiyacınız var ve m² başına bütçeniz nedir?
```

### tr-reference · tour 2 · réussi (0.2 s, base_connaissances, tr)

> En ucuzu hangisi?

```
Bu bölgelerin fiyatı aynı ve en düşük: [[ZONE:930607:ENNFIDHA II]], [[ZONE:930920:Bouficha 2]], [[ZONE:930613:Kondar 2]] (100 TND/m²).
(Önceki cevabımdaki bölgeler arasından; rakamlar az önce yeniden okundu.)
```

### tr-tableau · tour 1 · réussi (13.8 s, llm, tr)

> Sousse'ta sanayi arsası arıyorum

```
[[ZONE:930607:ENNFIDHA II]] : 100 DT/m², 2 boş arazi parçaları, en büyük alan 1.057 m²  
[[ZONE:930920:Bouficha 2]] : 100 DT/m², 2 boş arazi parçaları, en büyük alan 615 m²  
[[ZONE:930613:Kondar 2]] : 100 DT/m², 1 boş arazi parçaları, en büyük alan 100.000 m²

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

### tr-graphique · tour 1 · réussi (14.2 s, llm, tr)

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

### tr-correction · tour 1 · réussi (4.8 s, llm, tr)

> Sfax'ta arsa arıyorum

```
[[ZONE:931011:MENZEL CHEKIR]] : 38 DT/m², 2 lot(s) libre(s), plus grand lot 2.909 m².

Aramayı daraltmak için: projenizin faaliyeti nedir, ne kadar alana ihtiyacınız var ve m² başına bütçeniz nedir?
```

### tr-correction · tour 2 · réussi (9.0 s, llm, tr)

> Hayır, Gabès'te olsun

```
Gabes I & II & III ([[ZONE:88888:Gabes I & II & III]]) : 159 lot(s) libre(s), plus grand lot 28.291 m².  
Gabes III ([[ZONE:931104:Gabes III]]) : 50 DT/m², 125 lot(s) libre(s), plus grand lot 40.824 m².  
GABES ([[ZONE:931101:GABES]]) : 50 DT/m², 12 lot(s) libre(s), plus grand lot 6.773 m².

Aramayı daraltmak için: projenizin faaliyeti nedir, ne kadar alana ihtiyacınız var ve m² başına bütçeniz nedir?
```

