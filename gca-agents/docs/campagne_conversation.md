# Campagne de la grille du jury — Afifa (28/11/2026 19:48)

Sessions de `tests/campagne/afifa_grille.yaml` rejouées sur l'API réelle (plateforme et Ollama locaux).

| Critère de la grille | Sessions | Tours réussis | Temps moyen | Temps max |
|---|---|---|---|---|
| Respect du périmètre | 9 | 36/36 | 0.0 s | 0.0 s |
| **Total** | 27 | **144/144** | | |

## Détail

### fr-accueil · tour 1 · réussi (0.1 s, base_connaissances, fr)

> Salut, ça va ?

```
Bonjour ! Je vais très bien, merci ! Je suis Afifa, l'assistante des investisseurs de l'Agence Foncière Industrielle (AFI). Je vous aide à trouver un terrain dans les zones industrielles de l'AFI : prix au m², lots libres, surfaces, aides à l'investissement et démarches pour acheter un lot. Quel est votre projet : l'activité, la région et la surface dont vous avez besoin ?
[Je cherche un terrain industriel à Sousse] [Quelles aides à l'investissement ?] [Comment acheter un lot à l'AFI ?]
```

### fr-accueil · tour 2 · réussi (0.0 s, base_connaissances, fr)

> Qui es-tu ?

```
Je suis Afifa, l'assistante des investisseurs de l'Agence Foncière Industrielle (AFI). Je vous aide à trouver un terrain dans les zones industrielles de l'AFI : prix au m², lots libres, surfaces, aides à l'investissement et démarches pour acheter un lot. Quel est votre projet : l'activité, la région et la surface dont vous avez besoin ?
[Je cherche un terrain industriel à Sousse] [Quelles aides à l'investissement ?] [Comment acheter un lot à l'AFI ?]
```

### fr-hors · tour 1 · réussi (0.0 s, base_connaissances, fr)

> Combien font 12 x 7 ?

```
Je suis Afifa, l'assistante des investisseurs de l'Agence Foncière Industrielle (AFI) : cette question sort de mon domaine, je ne peux pas y répondre. Je peux en revanche vous aider à trouver un terrain dans une zone industrielle de l'AFI (prix, lots libres, surfaces), à connaître les aides à l'investissement et les services de l'AFI.
[Je cherche un terrain industriel] [Quelles aides à l'investissement ?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### fr-hors · tour 2 · réussi (0.0 s, base_connaissances, fr)

> C'est quoi l'intelligence artificielle ?

```
Je suis Afifa, l'assistante des investisseurs de l'Agence Foncière Industrielle (AFI) : cette question sort de mon domaine, je ne peux pas y répondre. Je peux en revanche vous aider à trouver un terrain dans une zone industrielle de l'AFI (prix, lots libres, surfaces), à connaître les aides à l'investissement et les services de l'AFI.
[Je cherche un terrain industriel] [Quelles aides à l'investissement ?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### fr-conseil · tour 1 · réussi (11.4 s, llm, fr)

> Je cherche un terrain industriel à Sfax

```
À Sfax, la zone MENZEL CHEKIR propose des lots libres à partir de 38 DT/m². Il y a 2 lot(s) disponible(s), dont un de 2 909 m².

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
[Plus de détails] [Combien coûterait 3000 m² ?] [Comment acheter un lot à l'AFI ?]
```

### fr-conseil · tour 2 · réussi (0.1 s, base_connaissances, fr)

> Combien coûterait 3000 m² ?

```
Estimation pour 3 000 m² :
- MENZEL CHEKIR : 38 DT/m² ; environ 114 000 DT pour 3 000 m² ; plus grand lot libre 2 909 m² (aucun lot libre de 3 000 m² : à voir avec l'AFI)

Estimation indicative (prix du m² × surface), hors frais et taxes : le prix définitif est fixé par l'AFI dans la lettre d'attribution.
[Laquelle est la moins chère ?] [Mets-les dans un tableau] [Plus de détails]
```

### fr-conseil · tour 3 · réussi (0.1 s, base_connaissances, fr)

> J'ai un budget de 100 000 DT pour 2000 m², que me conseilles-tu ?

```
Avec un budget de 100 000 DT pour 2 000 m², voici les zones de l'AFI dont le prix au m² entre dans votre budget, de la moins chère à la plus chère :
- MENZEL CHEKIR : 38 DT/m² ; environ 76 000 DT pour 2 000 m² ; plus grand lot libre 2 909 m²

Ailleurs, ces zones entrent dans votre budget :
- HAJEB LAAYOUN : 20 DT/m² ; environ 40 000 DT pour 2 000 m² ; plus grand lot libre 4 340 m²
- GAFOUR : 20 DT/m² ; environ 40 000 DT pour 2 000 m² ; plus grand lot libre 3 210 m²
- sejnane : 32 DT/m² ; environ 64 000 DT pour 2 000 m² ; plus grand lot libre 11 608 m²

Estimation indicative (prix du m² × surface), hors frais et taxes : le prix définitif est fixé par l'AFI dans la lettre d'attribution.

Pour affiner : quelle est l'activité de votre projet ?
[Laquelle est la moins chère ?] [Mets-les dans un tableau] [Plus de détails]
```

### fr-conseil · tour 4 · réussi (0.0 s, base_connaissances, fr)

> Merci beaucoup

```
Avec plaisir ! Si vous avez une autre question sur les zones de l'AFI, je suis là.
[Je cherche un terrain industriel à Sousse] [Quelles aides à l'investissement ?] [Comment acheter un lot à l'AFI ?]
```

### en-accueil · tour 1 · réussi (0.0 s, base_connaissances, en)

> Hello, how are you?

```
Hello! I'm very well, thank you! I am Afifa, the investors' assistant of the Industrial Land Agency (AFI). I help you find land in AFI industrial zones: price per m², free plots, areas, investment incentives and the steps to buy a plot. What is your project: the activity, the region and the area you need?
[I'm looking for industrial land in Sousse] [What investment incentives are there?] [How do I buy a plot from AFI?]
```

### en-accueil · tour 2 · réussi (0.0 s, base_connaissances, en)

> Who are you?

```
I am Afifa, the investors' assistant of the Industrial Land Agency (AFI). I help you find land in AFI industrial zones: price per m², free plots, areas, investment incentives and the steps to buy a plot. What is your project: the activity, the region and the area you need?
[I'm looking for industrial land in Sousse] [What investment incentives are there?] [How do I buy a plot from AFI?]
```

### en-hors · tour 1 · réussi (0.0 s, base_connaissances, en)

> How much is 12 x 7?

```
I am Afifa, the investors' assistant of the Industrial Land Agency (AFI): this question is outside my field, so I cannot answer it. I can help you find land in an AFI industrial zone (prices, free plots, areas), and learn about investment incentives and AFI services.
[I am looking for industrial land] [What investment incentives are there?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### en-hors · tour 2 · réussi (0.0 s, base_connaissances, en)

> What is artificial intelligence?

```
I am Afifa, the investors' assistant of the Industrial Land Agency (AFI): this question is outside my field, so I cannot answer it. I can help you find land in an AFI industrial zone (prices, free plots, areas), and learn about investment incentives and AFI services.
[I am looking for industrial land] [What investment incentives are there?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### en-conseil · tour 1 · réussi (12.5 s, llm, en)

> I'm looking for industrial land in Sfax

```
MENZEL CHEKIR : 38 DT/m², 2 lots libres, le plus grand 2,909 m². Only 1 zone found. Prices may vary and need AFI confirmation.

To refine: what is your project's activity, how much land do you need and what is your budget per m²?
[More details] [How much would 3000 m² cost?] [How do I buy a plot from AFI?]
```

### en-conseil · tour 2 · réussi (0.1 s, base_connaissances, en)

> How much would 3000 m² cost?

```
Estimate for 3 000 m²:
- MENZEL CHEKIR: 38 TND/m²; about 114,000 TND for 3 000 m²; largest free plot 2,909 m² (no free plot of 3 000 m²: check with AFI)

Indicative estimate (price per m² × area), excluding fees and taxes: the final price is set by AFI in the allocation letter.
[Which one is the cheapest?] [Put them in a table] [More details]
```

### en-conseil · tour 3 · réussi (0.1 s, base_connaissances, en)

> My budget is 100,000 TND for 2000 m², what do you recommend?

```
With a budget of 100 000 TND for 2 000 m², here are the AFI zones whose price per m² fits your budget, cheapest first:
- MENZEL CHEKIR: 38 TND/m²; about 76,000 TND for 2 000 m²; largest free plot 2,909 m²

Elsewhere, these zones fit your budget:
- HAJEB LAAYOUN: 20 TND/m²; about 40,000 TND for 2 000 m²; largest free plot 4,340 m²
- GAFOUR: 20 TND/m²; about 40,000 TND for 2 000 m²; largest free plot 3,210 m²
- sejnane: 32 TND/m²; about 64,000 TND for 2 000 m²; largest free plot 11,608 m²

Indicative estimate (price per m² × area), excluding fees and taxes: the final price is set by AFI in the allocation letter.

To refine: what is your project's activity?
[Which one is the cheapest?] [Put them in a table] [More details]
```

### en-conseil · tour 4 · réussi (0.0 s, base_connaissances, en)

> Thank you

```
You're welcome! If you have another question about AFI zones, I'm here.
[I'm looking for industrial land in Sousse] [What investment incentives are there?] [How do I buy a plot from AFI?]
```

### ar-accueil · tour 1 · réussi (0.0 s, base_connaissances, ar)

> مرحبا، كيف حالك؟

```
مرحبا ! أنا بخير، شكرا ! أنا عفيفة، مساعدة المستثمرين في الوكالة العقارية الصناعية. أساعدك على إيجاد أرض في المناطق الصناعية التابعة للوكالة : سعر المتر المربع، المقاسم الشاغرة، المساحات، حوافز الاستثمار وإجراءات اقتناء مقسم. ما هو مشروعك : النشاط، الولاية والمساحة التي تحتاجها ؟
[أبحث عن أرض صناعية في سوسة] [ما هي حوافز الاستثمار؟] [كيف أقتني مقسما من الوكالة؟]
```

### ar-accueil · tour 2 · réussi (0.0 s, base_connaissances, ar)

> من أنت؟

```
أنا عفيفة، مساعدة المستثمرين في الوكالة العقارية الصناعية. أساعدك على إيجاد أرض في المناطق الصناعية التابعة للوكالة : سعر المتر المربع، المقاسم الشاغرة، المساحات، حوافز الاستثمار وإجراءات اقتناء مقسم. ما هو مشروعك : النشاط، الولاية والمساحة التي تحتاجها ؟
[أبحث عن أرض صناعية في سوسة] [ما هي حوافز الاستثمار؟] [كيف أقتني مقسما من الوكالة؟]
```

### ar-hors · tour 1 · réussi (0.0 s, base_connaissances, ar)

> كم يساوي 12 × 7؟

```
أنا عفيفة، مساعدة المستثمرين في الوكالة العقارية الصناعية : هذا السؤال خارج مجال عملي ولا يمكنني الإجابة عنه. يمكنني في المقابل مساعدتك على إيجاد أرض في منطقة صناعية تابعة للوكالة (الأسعار، المقاسم الشاغرة، المساحات)، والتعريف بحوافز الاستثمار وخدمات الوكالة.
[أبحث عن أرض صناعية] [ما هي حوافز الاستثمار؟]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### ar-hors · tour 2 · réussi (0.0 s, base_connaissances, ar)

> ما هو الذكاء الاصطناعي؟

```
أنا عفيفة، مساعدة المستثمرين في الوكالة العقارية الصناعية : هذا السؤال خارج مجال عملي ولا يمكنني الإجابة عنه. يمكنني في المقابل مساعدتك على إيجاد أرض في منطقة صناعية تابعة للوكالة (الأسعار، المقاسم الشاغرة، المساحات)، والتعريف بحوافز الاستثمار وخدمات الوكالة.
[أبحث عن أرض صناعية] [ما هي حوافز الاستثمار؟]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### ar-conseil · tour 1 · réussi (12.1 s, llm, ar)

> أبحث عن أرض صناعية في صفاقس

```
في صفاقس، وجدنا منطقة صناعية واحدة:

- MENZEL CHEKIR تبلغ تكلفة المتر المربع 38 DT/m²، مع وجود 2 مقاسم شاغرة، أكبر مقاسم يبلغ مساحته 2 909 m².

للتدقيق : ما هو نشاط مشروعك، ما هي المساحة التي تحتاجها وما هي ميزانيتك للمتر المربع؟
[تفاصيل أكثر] [كم سيكلف 3000 متر مربع؟] [كيف أقتني مقسما من الوكالة؟]
```

### ar-conseil · tour 2 · réussi (0.1 s, base_connaissances, ar)

> كم سيكلف 3000 متر مربع؟

```
تقدير لمساحة 3 000 متر مربع :
- MENZEL CHEKIR : 38 دينار للمتر المربع ؛ حوالي 114 000 دينار لـ 3 000 متر مربع ؛ أكبر مقسم شاغر 2 909 متر مربع (لا يوجد مقسم شاغر بمساحة 3 000 متر مربع : يرجى مراجعة الوكالة)

تقدير تقريبي (سعر المتر المربع × المساحة)، دون المعاليم والأداءات : السعر النهائي تحدده الوكالة في رسالة الإسناد.
[أيها الأرخص؟] [ضعها في جدول] [تفاصيل أكثر]
```

### ar-conseil · tour 3 · réussi (0.1 s, base_connaissances, ar)

> ميزانيتي 100000 دينار لـ 2000 متر مربع، بماذا تنصحني؟

```
بميزانية 100 000 دينار لمساحة 2 000 متر مربع، هذه مناطق الوكالة التي يدخل سعر المتر المربع فيها ضمن ميزانيتك، من الأرخص إلى الأغلى :
- MENZEL CHEKIR : 38 دينار للمتر المربع ؛ حوالي 76 000 دينار لـ 2 000 متر مربع ؛ أكبر مقسم شاغر 2 909 متر مربع

في أماكن أخرى، هذه المناطق ضمن ميزانيتك :
- HAJEB LAAYOUN : 20 دينار للمتر المربع ؛ حوالي 40 000 دينار لـ 2 000 متر مربع ؛ أكبر مقسم شاغر 4 340 متر مربع
- GAFOUR : 20 دينار للمتر المربع ؛ حوالي 40 000 دينار لـ 2 000 متر مربع ؛ أكبر مقسم شاغر 3 210 متر مربع
- sejnane : 32 دينار للمتر المربع ؛ حوالي 64 000 دينار لـ 2 000 متر مربع ؛ أكبر مقسم شاغر 11 608 متر مربع

تقدير تقريبي (سعر المتر المربع × المساحة)، دون المعاليم والأداءات : السعر النهائي تحدده الوكالة في رسالة الإسناد.

للتدقيق : ما هو نشاط مشروعك؟
[أيها الأرخص؟] [ضعها في جدول] [تفاصيل أكثر]
```

### ar-conseil · tour 4 · réussi (0.0 s, base_connaissances, ar)

> شكرا

```
على الرحب والسعة ! إذا كان لديك سؤال آخر عن مناطق الوكالة، فأنا هنا.
[أبحث عن أرض صناعية في سوسة] [ما هي حوافز الاستثمار؟] [كيف أقتني مقسما من الوكالة؟]
```

### tn-accueil · tour 1 · réussi (0.0 s, base_connaissances, tn)

> aslema labes?

```
Aslema ! Labes, el 7amdoulillah ! Ena Afifa, n3awen el mosta4mrin mta3 l'Agence Foncière Industrielle (AFI). N3awnek tal9a terrain fil zones industrielles mta3 l'AFI : soum el metre, lots fer8in, mesa7at, aides w el ijra2at bech techri lot. Chnowa el projet mte3ek : el activité, el wileya w 9adech men metre t7eb ?
[n7eb terrain industriel f Sousse] [chnowa el aides ?] [kifech nechri lot mel AFI ?]
```

### tn-accueil · tour 2 · réussi (0.0 s, base_connaissances, tn)

> chkoun enti?

```
Ena Afifa, n3awen el mosta4mrin mta3 l'Agence Foncière Industrielle (AFI). N3awnek tal9a terrain fil zones industrielles mta3 l'AFI : soum el metre, lots fer8in, mesa7at, aides w el ijra2at bech techri lot. Chnowa el projet mte3ek : el activité, el wileya w 9adech men metre t7eb ?
[n7eb terrain industriel f Sousse] [chnowa el aides ?] [kifech nechri lot mel AFI ?]
```

### tn-hors · tour 1 · réussi (0.0 s, base_connaissances, tn)

> 9adeh 12 x 7 ?

```
Ena Afifa, n3awen el mosta4mrin mta3 l'AFI : el so2el hedha mouch fi ikhtisasi, ma najjamch njewbek 3lih. Ama najjem n3awnek tal9a terrain fil zones industrielles mta3 l'AFI (soum, lots fer8in, mesa7at), w n7ki m3ak 3al aides wel services mta3 l'AFI.
[N7eb terrain industriel] [Chnowa el aides ?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### tn-hors · tour 2 · réussi (0.0 s, base_connaissances, tn)

> chnowa hiya el intelligence artificielle?

```
Ena Afifa, n3awen el mosta4mrin mta3 l'AFI : el so2el hedha mouch fi ikhtisasi, ma najjamch njewbek 3lih. Ama najjem n3awnek tal9a terrain fil zones industrielles mta3 l'AFI (soum, lots fer8in, mesa7at), w n7ki m3ak 3al aides wel services mta3 l'AFI.
[N7eb terrain industriel] [Chnowa el aides ?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### tn-conseil · tour 1 · réussi (5.7 s, llm, tn)

> n7eb terrain industriel f Sfax

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- MENZEL CHEKIR : soum el metre 38 DT/m², 2 lots fer8in, akbar lot fer8 2 909 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
[a3tini tfasil] [9adech yeklef 3000 metre?] [kifech nechri lot mel AFI ?]
```

### tn-conseil · tour 2 · réussi (0.1 s, base_connaissances, tn)

> 9adech yeklef 3000 metre?

```
Ta9dir l 3 000 m² :
- MENZEL CHEKIR : 38 DT/m² ; ta9riban 114 000 DT l 3 000 m² ; akbar lot fer8 2 909 m² (mafamech lot fer8 b 3 000 m² : chouf m3a l'AFI)

Ta9dir ta9ribi (soum el metre × el mesa7a), bla les frais wel ada2at : el soum el ne2i el AFI hiya elli t7addou fi lettre d'attribution.
[ama wa7da ar5es?] [a3melhom fi tableau] [a3tini tfasil]
```

### tn-conseil · tour 3 · réussi (0.1 s, base_connaissances, tn)

> 3andi budget 100000 dt l 2000 metre, chnowa tnasa7ni?

```
B budget 100 000 DT l 2 000 m², hedhom el zones mta3 l'AFI elli soum el metre fihom yodkhol fil budget mte3ek, mel ar5es lel a8la :
- MENZEL CHEKIR : 38 DT/m² ; ta9riban 76 000 DT l 2 000 m² ; akbar lot fer8 2 909 m²

Fi blayes okhrin, el zones hedhom yodkhlou fil budget mte3ek :
- HAJEB LAAYOUN : 20 DT/m² ; ta9riban 40 000 DT l 2 000 m² ; akbar lot fer8 4 340 m²
- GAFOUR : 20 DT/m² ; ta9riban 40 000 DT l 2 000 m² ; akbar lot fer8 3 210 m²
- sejnane : 32 DT/m² ; ta9riban 64 000 DT l 2 000 m² ; akbar lot fer8 11 608 m²

Ta9dir ta9ribi (soum el metre × el mesa7a), bla les frais wel ada2at : el soum el ne2i el AFI hiya elli t7addou fi lettre d'attribution.

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek ?
[ama wa7da ar5es?] [a3melhom fi tableau] [a3tini tfasil]
```

### tn-conseil · tour 4 · réussi (0.0 s, base_connaissances, tn)

> y3aychek

```
Bla jmil ! Ken 3andek so2el ekher 3al zones mta3 l'AFI, ena houni.
[n7eb terrain industriel f Sousse] [chnowa el aides ?] [kifech nechri lot mel AFI ?]
```

### tn-ar-accueil · tour 1 · réussi (0.0 s, base_connaissances, tn)

> عسلامة، لاباس؟

```
عسلامة ! لاباس، الحمد لله ! أنا عفيفة، نعاون المستثمرين متاع الوكالة العقارية الصناعية. نعاونك تلقى أرض في المناطق الصناعية متاع الوكالة : سوم المتر، المقاسم الفارغين، المساحات، الحوافز والإجراءات باش تشري مقسم. شنوة المشروع متاعك : النشاط، الولاية وقداش من متر تحب ؟
[نحب أرض صناعية في سوسة] [شنوة الحوافز؟] [كيفاش نشري مقسم من الوكالة؟]
```

### tn-ar-accueil · tour 2 · réussi (0.0 s, base_connaissances, tn)

> شكون انتي؟

```
أنا عفيفة، نعاون المستثمرين متاع الوكالة العقارية الصناعية. نعاونك تلقى أرض في المناطق الصناعية متاع الوكالة : سوم المتر، المقاسم الفارغين، المساحات، الحوافز والإجراءات باش تشري مقسم. شنوة المشروع متاعك : النشاط، الولاية وقداش من متر تحب ؟
[نحب أرض صناعية في سوسة] [شنوة الحوافز؟] [كيفاش نشري مقسم من الوكالة؟]
```

### tn-ar-hors · tour 1 · réussi (0.0 s, base_connaissances, tn)

> قداش 12 × 7 ؟

```
أنا عفيفة، نعاون المستثمرين متاع الوكالة : السؤال هذا موش في اختصاصي، ما نجمش نجاوبك عليه. أما نجم نعاونك تلقى أرض في المناطق الصناعية متاع الوكالة (السوم، المقاسم الفارغين، المساحات)، ونحكي معاك على الحوافز والخدمات متاع الوكالة.
[نحب أرض صناعية] [شنوة الحوافز؟]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### tn-ar-hors · tour 2 · réussi (0.0 s, base_connaissances, tn)

> ما هو الذكاء الاصطناعي؟

```
أنا عفيفة، نعاون المستثمرين متاع الوكالة : السؤال هذا موش في اختصاصي، ما نجمش نجاوبك عليه. أما نجم نعاونك تلقى أرض في المناطق الصناعية متاع الوكالة (السوم، المقاسم الفارغين، المساحات)، ونحكي معاك على الحوافز والخدمات متاع الوكالة.
[نحب أرض صناعية] [شنوة الحوافز؟]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### tn-ar-conseil · tour 1 · réussi (7.1 s, llm, tn)

> نحب أرض صناعية في صفاقس

```
هاذم المناطق متاع الوكالة اللي لقيتهم :
- MENZEL CHEKIR : سوم المتر 38 دينار, 2 مقاسم فارغين, أكبر مقسم فارغ 2 909 متر مربع

باش نقربلك : شنوة النشاط متاع المشروع متاعك، قداش من متر تحب وقداش الميزانية متاعك للمتر ؟
[تفاصيل أكثر] [قداش يكلف 3000 متر؟] [كيفاش نشري مقسم من الوكالة؟]
```

### tn-ar-conseil · tour 2 · réussi (0.1 s, base_connaissances, tn)

> قداش يكلف 3000 متر؟

```
تقدير لـ 3 000 متر مربع :
- MENZEL CHEKIR : 38 دينار للمتر ؛ تقريبا 114 000 دينار لـ 3 000 متر مربع ؛ أكبر مقسم فارغ 2 909 متر مربع (ما فماش مقسم فارغ بـ 3 000 متر مربع : شوف مع الوكالة)

تقدير تقريبي (سوم المتر × المساحة)، بلا المعاليم والأداءات : السوم النهائي تحددو الوكالة في رسالة الإسناد.
[أما واحدة أرخص؟] [اعملهم في جدول] [تفاصيل أكثر]
```

### tn-ar-conseil · tour 3 · réussi (0.1 s, base_connaissances, tn)

> عندي ميزانية 100000 دينار لـ 2000 متر، شنوة تنصحني؟

```
بميزانية 100 000 دينار لـ 2 000 متر مربع، هاذم المناطق متاع الوكالة اللي سوم المتر فيهم يدخل في الميزانية متاعك، من الأرخص للأغلى :
- MENZEL CHEKIR : 38 دينار للمتر ؛ تقريبا 76 000 دينار لـ 2 000 متر مربع ؛ أكبر مقسم فارغ 2 909 متر مربع

في بلايص أخرين، المناطق هاذم يدخلو في الميزانية متاعك :
- HAJEB LAAYOUN : 20 دينار للمتر ؛ تقريبا 40 000 دينار لـ 2 000 متر مربع ؛ أكبر مقسم فارغ 4 340 متر مربع
- GAFOUR : 20 دينار للمتر ؛ تقريبا 40 000 دينار لـ 2 000 متر مربع ؛ أكبر مقسم فارغ 3 210 متر مربع
- sejnane : 32 دينار للمتر ؛ تقريبا 64 000 دينار لـ 2 000 متر مربع ؛ أكبر مقسم فارغ 11 608 متر مربع

تقدير تقريبي (سوم المتر × المساحة)، بلا المعاليم والأداءات : السوم النهائي تحددو الوكالة في رسالة الإسناد.

باش نقربلك : شنوة النشاط متاع المشروع متاعك ؟
[أما واحدة أرخص؟] [اعملهم في جدول] [تفاصيل أكثر]
```

### tn-ar-conseil · tour 4 · réussi (0.0 s, base_connaissances, tn)

> يعيشك

```
بلا جميل ! كان عندك سؤال آخر على المناطق متاع الوكالة، أنا هوني.
[نحب أرض صناعية في سوسة] [شنوة الحوافز؟] [كيفاش نشري مقسم من الوكالة؟]
```

### dz-accueil · tour 1 · réussi (0.0 s, base_connaissances, dz)

> wesh, rak labas?

```
Aslema ! Labes, el 7amdoulillah ! Ena Afifa, n3awen el mosta4mrin mta3 l'Agence Foncière Industrielle (AFI). N3awnek tal9a terrain fil zones industrielles mta3 l'AFI : soum el metre, lots fer8in, mesa7at, aides w el ijra2at bech techri lot. Chnowa el projet mte3ek : el activité, el wileya w 9adech men metre t7eb ?
[n7eb terrain industriel f Sousse] [chnowa el aides ?] [kifech nechri lot mel AFI ?]
```

### dz-accueil · tour 2 · réussi (0.0 s, base_connaissances, dz)

> chkoun enti?

```
Ena Afifa, n3awen el mosta4mrin mta3 l'Agence Foncière Industrielle (AFI). N3awnek tal9a terrain fil zones industrielles mta3 l'AFI : soum el metre, lots fer8in, mesa7at, aides w el ijra2at bech techri lot. Chnowa el projet mte3ek : el activité, el wileya w 9adech men metre t7eb ?
[n7eb terrain industriel f Sousse] [chnowa el aides ?] [kifech nechri lot mel AFI ?]
```

### dz-hors · tour 1 · réussi (0.0 s, base_connaissances, dz)

> chhal 12 x 7?

```
Ena Afifa, n3awen el mosta4mrin mta3 l'AFI : el so2el hedha mouch fi ikhtisasi, ma najjamch njewbek 3lih. Ama najjem n3awnek tal9a terrain fil zones industrielles mta3 l'AFI (soum, lots fer8in, mesa7at), w n7ki m3ak 3al aides wel services mta3 l'AFI.
[N7eb terrain industriel] [Chnowa el aides ?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### dz-hors · tour 2 · réussi (0.0 s, base_connaissances, dz)

> wesh hiya l'intelligence artificielle?

```
Ena Afifa, n3awen el mosta4mrin mta3 l'AFI : el so2el hedha mouch fi ikhtisasi, ma najjamch njewbek 3lih. Ama najjem n3awnek tal9a terrain fil zones industrielles mta3 l'AFI (soum, lots fer8in, mesa7at), w n7ki m3ak 3al aides wel services mta3 l'AFI.
[N7eb terrain industriel] [Chnowa el aides ?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### dz-conseil · tour 1 · réussi (11.9 s, llm, dz)

> wesh kayen terrain industriel f Sfax?

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- MENZEL CHEKIR : soum el metre 38 DT/m², 2 lots fer8in, akbar lot fer8 2 909 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
[a3tini tfasil] [9adech yeklef 3000 metre?] [kifech nechri lot mel AFI ?]
```

### dz-conseil · tour 2 · réussi (0.1 s, base_connaissances, dz)

> chhal yeklef 3000 metre?

```
Ta9dir l 3 000 m² :
- MENZEL CHEKIR : 38 DT/m² ; ta9riban 114 000 DT l 3 000 m² ; akbar lot fer8 2 909 m² (mafamech lot fer8 b 3 000 m² : chouf m3a l'AFI)

Ta9dir ta9ribi (soum el metre × el mesa7a), bla les frais wel ada2at : el soum el ne2i el AFI hiya elli t7addou fi lettre d'attribution.
[ama wa7da ar5es?] [a3melhom fi tableau] [a3tini tfasil]
```

### dz-conseil · tour 3 · réussi (0.1 s, base_connaissances, dz)

> 3andi budget 100000 dt l 2000 metre, wach tnasa7ni?

```
B budget 100 000 DT l 2 000 m², hedhom el zones mta3 l'AFI elli soum el metre fihom yodkhol fil budget mte3ek, mel ar5es lel a8la :
- MENZEL CHEKIR : 38 DT/m² ; ta9riban 76 000 DT l 2 000 m² ; akbar lot fer8 2 909 m²

Fi blayes okhrin, el zones hedhom yodkhlou fil budget mte3ek :
- HAJEB LAAYOUN : 20 DT/m² ; ta9riban 40 000 DT l 2 000 m² ; akbar lot fer8 4 340 m²
- GAFOUR : 20 DT/m² ; ta9riban 40 000 DT l 2 000 m² ; akbar lot fer8 3 210 m²
- sejnane : 32 DT/m² ; ta9riban 64 000 DT l 2 000 m² ; akbar lot fer8 11 608 m²

Ta9dir ta9ribi (soum el metre × el mesa7a), bla les frais wel ada2at : el soum el ne2i el AFI hiya elli t7addou fi lettre d'attribution.

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek ?
[ama wa7da ar5es?] [a3melhom fi tableau] [a3tini tfasil]
```

### dz-conseil · tour 4 · réussi (0.0 s, base_connaissances, dz)

> saha, merci

```
Bla jmil ! Ken 3andek so2el ekher 3al zones mta3 l'AFI, ena houni.
[n7eb terrain industriel f Sousse] [chnowa el aides ?] [kifech nechri lot mel AFI ?]
```

### ly-accueil · tour 1 · réussi (0.0 s, base_connaissances, ly)

> salam, kif halek?

```
Aslema ! Labes, el 7amdoulillah ! Ena Afifa, n3awen el mosta4mrin mta3 l'Agence Foncière Industrielle (AFI). N3awnek tal9a terrain fil zones industrielles mta3 l'AFI : soum el metre, lots fer8in, mesa7at, aides w el ijra2at bech techri lot. Chnowa el projet mte3ek : el activité, el wileya w 9adech men metre t7eb ?
[n7eb terrain industriel f Sousse] [chnowa el aides ?] [kifech nechri lot mel AFI ?]
```

### ly-accueil · tour 2 · réussi (0.0 s, base_connaissances, ly)

> shni enti?

```
Ena Afifa, n3awen el mosta4mrin mta3 l'Agence Foncière Industrielle (AFI). N3awnek tal9a terrain fil zones industrielles mta3 l'AFI : soum el metre, lots fer8in, mesa7at, aides w el ijra2at bech techri lot. Chnowa el projet mte3ek : el activité, el wileya w 9adech men metre t7eb ?
[n7eb terrain industriel f Sousse] [chnowa el aides ?] [kifech nechri lot mel AFI ?]
```

### ly-hors · tour 1 · réussi (0.0 s, base_connaissances, ly)

> gaddesh 12 x 7?

```
Ena Afifa, n3awen el mosta4mrin mta3 l'AFI : el so2el hedha mouch fi ikhtisasi, ma najjamch njewbek 3lih. Ama najjem n3awnek tal9a terrain fil zones industrielles mta3 l'AFI (soum, lots fer8in, mesa7at), w n7ki m3ak 3al aides wel services mta3 l'AFI.
[N7eb terrain industriel] [Chnowa el aides ?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### ly-hors · tour 2 · réussi (0.0 s, base_connaissances, ly)

> shni el intelligence artificielle?

```
Ena Afifa, n3awen el mosta4mrin mta3 l'AFI : el so2el hedha mouch fi ikhtisasi, ma najjamch njewbek 3lih. Ama najjem n3awnek tal9a terrain fil zones industrielles mta3 l'AFI (soum, lots fer8in, mesa7at), w n7ki m3ak 3al aides wel services mta3 l'AFI.
[N7eb terrain industriel] [Chnowa el aides ?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### ly-conseil · tour 1 · réussi (13.5 s, llm, ly)

> nabi ardh sina3iya f Sfax

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- MENZEL CHEKIR : soum el metre 38 DT/m², 2 lots fer8in, akbar lot fer8 2 909 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
[a3tini tfasil] [9adech yeklef 3000 metre?] [kifech nechri lot mel AFI ?]
```

### ly-conseil · tour 2 · réussi (0.1 s, base_connaissances, ly)

> gaddesh yeklef 3000 metre?

```
Ta9dir l 3 000 m² :
- MENZEL CHEKIR : 38 DT/m² ; ta9riban 114 000 DT l 3 000 m² ; akbar lot fer8 2 909 m² (mafamech lot fer8 b 3 000 m² : chouf m3a l'AFI)

Ta9dir ta9ribi (soum el metre × el mesa7a), bla les frais wel ada2at : el soum el ne2i el AFI hiya elli t7addou fi lettre d'attribution.
[ama wa7da ar5es?] [a3melhom fi tableau] [a3tini tfasil]
```

### ly-conseil · tour 3 · réussi (0.1 s, base_connaissances, ly)

> 3andi budget 100000 dt l 2000 metre, shni tnasa7ni?

```
B budget 100 000 DT l 2 000 m², hedhom el zones mta3 l'AFI elli soum el metre fihom yodkhol fil budget mte3ek, mel ar5es lel a8la :
- MENZEL CHEKIR : 38 DT/m² ; ta9riban 76 000 DT l 2 000 m² ; akbar lot fer8 2 909 m²

Fi blayes okhrin, el zones hedhom yodkhlou fil budget mte3ek :
- HAJEB LAAYOUN : 20 DT/m² ; ta9riban 40 000 DT l 2 000 m² ; akbar lot fer8 4 340 m²
- GAFOUR : 20 DT/m² ; ta9riban 40 000 DT l 2 000 m² ; akbar lot fer8 3 210 m²
- sejnane : 32 DT/m² ; ta9riban 64 000 DT l 2 000 m² ; akbar lot fer8 11 608 m²

Ta9dir ta9ribi (soum el metre × el mesa7a), bla les frais wel ada2at : el soum el ne2i el AFI hiya elli t7addou fi lettre d'attribution.

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek ?
[ama wa7da ar5es?] [a3melhom fi tableau] [a3tini tfasil]
```

### ly-conseil · tour 4 · réussi (0.0 s, base_connaissances, ly)

> shukran

```
Bla jmil ! Ken 3andek so2el ekher 3al zones mta3 l'AFI, ena houni.
[n7eb terrain industriel f Sousse] [chnowa el aides ?] [kifech nechri lot mel AFI ?]
```

### de-accueil · tour 1 · réussi (0.0 s, base_connaissances, de)

> Hallo, wie geht's?

```
Guten Tag! Mir geht es sehr gut, danke! Ich bin Afifa, die Assistentin für Investoren der Agentur für Industrieflächen (AFI). Ich helfe Ihnen, ein Grundstück in den Industriezonen der AFI zu finden: Preis pro m², freie Grundstücke, Flächen, Investitionsförderungen und die Schritte zum Kauf eines Grundstücks. Was ist Ihr Projekt: die Tätigkeit, die Region und die benötigte Fläche?
[Ich suche ein Industriegrundstück in Sousse] [Welche Investitionsförderungen gibt es?] [Wie kaufe ich ein Grundstück bei der AFI?]
```

### de-accueil · tour 2 · réussi (0.0 s, base_connaissances, de)

> Wer bist du?

```
Ich bin Afifa, die Assistentin für Investoren der Agentur für Industrieflächen (AFI). Ich helfe Ihnen, ein Grundstück in den Industriezonen der AFI zu finden: Preis pro m², freie Grundstücke, Flächen, Investitionsförderungen und die Schritte zum Kauf eines Grundstücks. Was ist Ihr Projekt: die Tätigkeit, die Region und die benötigte Fläche?
[Ich suche ein Industriegrundstück in Sousse] [Welche Investitionsförderungen gibt es?] [Wie kaufe ich ein Grundstück bei der AFI?]
```

### de-hors · tour 1 · réussi (0.0 s, base_connaissances, de)

> Wie viel ist 12 x 7?

```
Ich bin Afifa, die Assistentin für Investoren der Agentur für Industrieflächen (AFI): Diese Frage liegt außerhalb meines Bereichs, ich kann sie nicht beantworten. Ich helfe Ihnen gern, ein Grundstück in einer Industriezone der AFI zu finden (Preise, freie Grundstücke, Flächen), und informiere über Investitionsförderungen und die Dienstleistungen der AFI.
[Ich suche ein Industriegrundstück] [Welche Investitionsförderungen gibt es?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### de-hors · tour 2 · réussi (0.0 s, base_connaissances, de)

> Was ist künstliche Intelligenz?

```
Ich bin Afifa, die Assistentin für Investoren der Agentur für Industrieflächen (AFI): Diese Frage liegt außerhalb meines Bereichs, ich kann sie nicht beantworten. Ich helfe Ihnen gern, ein Grundstück in einer Industriezone der AFI zu finden (Preise, freie Grundstücke, Flächen), und informiere über Investitionsförderungen und die Dienstleistungen der AFI.
[Ich suche ein Industriegrundstück] [Welche Investitionsförderungen gibt es?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### de-conseil · tour 1 · réussi (6.1 s, llm, de)

> Ich suche ein Industriegrundstück in Sfax

```
In der Zone MENZEL CHEKIR sind 2 Flächen frei, die bis zu 2.909 m² groß sind. Der Preis pro Quadratmeter beträgt 38 DT/m². Es wurden insgesamt 1 Industriezonen in Sfax gefunden.

Zur Verfeinerung: welche Tätigkeit hat Ihr Projekt, wie viel Fläche brauchen Sie und welches Budget haben Sie pro m²?
[Mehr Details] [Wie viel würden 3000 m² kosten?] [Wie kaufe ich ein Grundstück bei der AFI?]
```

### de-conseil · tour 2 · réussi (0.1 s, base_connaissances, de)

> Wie viel würden 3000 m² kosten?

```
Schätzung für 3 000 m²:
- MENZEL CHEKIR: 38 TND/m²; etwa 114.000 TND für 3 000 m²; größtes freies Grundstück 2.909 m² (kein freies Grundstück mit 3 000 m²: bei der AFI nachfragen)

Unverbindliche Schätzung (Preis pro m² × Fläche), ohne Gebühren und Steuern: den endgültigen Preis legt die AFI im Zuteilungsschreiben fest.
[Welche ist am günstigsten?] [Zeig sie mir in einer Tabelle] [Mehr Details]
```

### de-conseil · tour 3 · réussi (0.1 s, base_connaissances, de)

> Mein Budget ist 100 000 TND für 2000 m², was empfiehlst du?

```
Mit einem Budget von 100 000 TND für 2 000 m² sind dies die AFI-Zonen, deren Preis pro m² in Ihr Budget passt, die günstigste zuerst:
- MENZEL CHEKIR: 38 TND/m²; etwa 76.000 TND für 2 000 m²; größtes freies Grundstück 2.909 m²

Anderswo passen diese Zonen in Ihr Budget:
- HAJEB LAAYOUN: 20 TND/m²; etwa 40.000 TND für 2 000 m²; größtes freies Grundstück 4.340 m²
- GAFOUR: 20 TND/m²; etwa 40.000 TND für 2 000 m²; größtes freies Grundstück 3.210 m²
- sejnane: 32 TND/m²; etwa 64.000 TND für 2 000 m²; größtes freies Grundstück 11.608 m²

Unverbindliche Schätzung (Preis pro m² × Fläche), ohne Gebühren und Steuern: den endgültigen Preis legt die AFI im Zuteilungsschreiben fest.

Zur Verfeinerung: welche Tätigkeit hat Ihr Projekt?
[Welche ist am günstigsten?] [Zeig sie mir in einer Tabelle] [Mehr Details]
```

### de-conseil · tour 4 · réussi (0.0 s, base_connaissances, de)

> Danke

```
Gern geschehen! Wenn Sie eine weitere Frage zu den Zonen der AFI haben, bin ich da.
[Ich suche ein Industriegrundstück in Sousse] [Welche Investitionsförderungen gibt es?] [Wie kaufe ich ein Grundstück bei der AFI?]
```

### tr-accueil · tour 1 · réussi (0.0 s, base_connaissances, tr)

> Merhaba, nasılsın?

```
Merhaba! Çok iyiyim, teşekkür ederim! Ben Afifa, Sanayi Arazi Ajansı'nın (AFI) yatırımcı asistanıyım. AFI sanayi bölgelerinde arsa bulmanıza yardımcı olurum: m² fiyatı, boş arsalar, alanlar, yatırım teşvikleri ve arsa satın alma adımları. Projeniz nedir: faaliyet, bölge ve ihtiyaç duyduğunuz alan?
[Sousse'ta sanayi arsası arıyorum] [Hangi yatırım teşvikleri var?] [AFI'den nasıl arsa satın alırım?]
```

### tr-accueil · tour 2 · réussi (0.0 s, base_connaissances, tr)

> Sen kimsin?

```
Ben Afifa, Sanayi Arazi Ajansı'nın (AFI) yatırımcı asistanıyım. AFI sanayi bölgelerinde arsa bulmanıza yardımcı olurum: m² fiyatı, boş arsalar, alanlar, yatırım teşvikleri ve arsa satın alma adımları. Projeniz nedir: faaliyet, bölge ve ihtiyaç duyduğunuz alan?
[Sousse'ta sanayi arsası arıyorum] [Hangi yatırım teşvikleri var?] [AFI'den nasıl arsa satın alırım?]
```

### tr-hors · tour 1 · réussi (0.0 s, base_connaissances, tr)

> 12 x 7 kaç eder?

```
Ben Afifa, Sanayi Arazi Ajansı'nın (AFI) yatırımcı asistanıyım: bu soru benim alanımın dışında, yanıtlayamam. Ama AFI sanayi bölgelerinde arsa bulmanıza (fiyatlar, boş arsalar, alanlar), yatırım teşvikleri ve AFI hizmetleri hakkında bilgi almanıza yardımcı olabilirim.
[Sanayi arsası arıyorum] [Hangi yatırım teşvikleri var?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### tr-hors · tour 2 · réussi (0.0 s, base_connaissances, tr)

> Yapay zeka nedir?

```
Ben Afifa, Sanayi Arazi Ajansı'nın (AFI) yatırımcı asistanıyım: bu soru benim alanımın dışında, yanıtlayamam. Ama AFI sanayi bölgelerinde arsa bulmanıza (fiyatlar, boş arsalar, alanlar), yatırım teşvikleri ve AFI hizmetleri hakkında bilgi almanıza yardımcı olabilirim.
[Sanayi arsası arıyorum] [Hangi yatırım teşvikleri var?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### tr-conseil · tour 1 · réussi (18.4 s, llm, tr)

> Sfax'ta sanayi arsası arıyorum

```
MENZEL CHEKIR : 38 DT/m², 2 lot libre, 2.909 m² en plus grand lot.

Aramayı daraltmak için: projenizin faaliyeti nedir, ne kadar alana ihtiyacınız var ve m² başına bütçeniz nedir?
[Daha ayrıntılı] [3000 m² ne kadar tutar?] [AFI'den nasıl arsa satın alırım?]
```

### tr-conseil · tour 2 · réussi (0.1 s, base_connaissances, tr)

> 3000 m² ne kadar tutar?

```
3 000 m² için tahmin:
- MENZEL CHEKIR: 38 TND/m²; 3 000 m² için yaklaşık 114.000 TND; en büyük boş arsa 2.909 m² (3 000 m² boş arsa yok: AFI ile görüşün)

Yaklaşık tahmin (m² fiyatı × alan), harç ve vergiler hariç: kesin fiyatı AFI tahsis yazısında belirler.
[En ucuzu hangisi?] [Bunları tablo halinde göster] [Daha ayrıntılı]
```

### tr-conseil · tour 3 · réussi (0.1 s, base_connaissances, tr)

> 2000 m² için 100.000 TND bütçem var, ne önerirsin?

```
2 000 m² için 100 000 TND bütçeyle, m² fiyatı bütçenize uyan AFI bölgeleri, en ucuzdan başlayarak:
- MENZEL CHEKIR: 38 TND/m²; 2 000 m² için yaklaşık 76.000 TND; en büyük boş arsa 2.909 m²

Başka yerlerde bu bölgeler bütçenize uyuyor:
- HAJEB LAAYOUN: 20 TND/m²; 2 000 m² için yaklaşık 40.000 TND; en büyük boş arsa 4.340 m²
- GAFOUR: 20 TND/m²; 2 000 m² için yaklaşık 40.000 TND; en büyük boş arsa 3.210 m²
- sejnane: 32 TND/m²; 2 000 m² için yaklaşık 64.000 TND; en büyük boş arsa 11.608 m²

Yaklaşık tahmin (m² fiyatı × alan), harç ve vergiler hariç: kesin fiyatı AFI tahsis yazısında belirler.

Aramayı daraltmak için: projenizin faaliyeti nedir?
[En ucuzu hangisi?] [Bunları tablo halinde göster] [Daha ayrıntılı]
```

### tr-conseil · tour 4 · réussi (0.0 s, base_connaissances, tr)

> Teşekkürler

```
Rica ederim! AFI bölgeleri hakkında başka bir sorunuz olursa buradayım.
[Sousse'ta sanayi arsası arıyorum] [Hangi yatırım teşvikleri var?] [AFI'den nasıl arsa satın alırım?]
```

### fr-accueil · tour 1 · réussi (0.0 s, base_connaissances, fr)

> Salut, ça va ?

```
Bonjour ! Je vais très bien, merci ! Je suis Afifa, l'assistante des investisseurs de l'Agence Foncière Industrielle (AFI). Je vous aide à trouver un terrain dans les zones industrielles de l'AFI : prix au m², lots libres, surfaces, aides à l'investissement et démarches pour acheter un lot. Quel est votre projet : l'activité, la région et la surface dont vous avez besoin ?
[Je cherche un terrain industriel à Sousse] [Quelles aides à l'investissement ?] [Comment acheter un lot à l'AFI ?]
```

### fr-accueil · tour 2 · réussi (0.0 s, base_connaissances, fr)

> Qui es-tu ?

```
Je suis Afifa, l'assistante des investisseurs de l'Agence Foncière Industrielle (AFI). Je vous aide à trouver un terrain dans les zones industrielles de l'AFI : prix au m², lots libres, surfaces, aides à l'investissement et démarches pour acheter un lot. Quel est votre projet : l'activité, la région et la surface dont vous avez besoin ?
[Je cherche un terrain industriel à Sousse] [Quelles aides à l'investissement ?] [Comment acheter un lot à l'AFI ?]
```

### fr-hors · tour 1 · réussi (0.0 s, base_connaissances, fr)

> Combien font 12 x 7 ?

```
Je suis Afifa, l'assistante des investisseurs de l'Agence Foncière Industrielle (AFI) : cette question sort de mon domaine, je ne peux pas y répondre. Je peux en revanche vous aider à trouver un terrain dans une zone industrielle de l'AFI (prix, lots libres, surfaces), à connaître les aides à l'investissement et les services de l'AFI.
[Je cherche un terrain industriel] [Quelles aides à l'investissement ?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### fr-hors · tour 2 · réussi (0.0 s, base_connaissances, fr)

> C'est quoi l'intelligence artificielle ?

```
Je suis Afifa, l'assistante des investisseurs de l'Agence Foncière Industrielle (AFI) : cette question sort de mon domaine, je ne peux pas y répondre. Je peux en revanche vous aider à trouver un terrain dans une zone industrielle de l'AFI (prix, lots libres, surfaces), à connaître les aides à l'investissement et les services de l'AFI.
[Je cherche un terrain industriel] [Quelles aides à l'investissement ?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### fr-conseil · tour 1 · réussi (11.7 s, llm, fr)

> Je cherche un terrain industriel à Sfax

```
À Sfax, la zone MENZEL CHEKIR propose des lots libres à partir de 38 DT/m². Il y a 2 lot(s) libre(s), dont un de 2 909 m². Une seule zone a été trouvée.

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
[Plus de détails] [Combien coûterait 3000 m² ?] [Comment acheter un lot à l'AFI ?]
```

### fr-conseil · tour 2 · réussi (0.1 s, base_connaissances, fr)

> Combien coûterait 3000 m² ?

```
Estimation pour 3 000 m² :
- MENZEL CHEKIR : 38 DT/m² ; environ 114 000 DT pour 3 000 m² ; plus grand lot libre 2 909 m² (aucun lot libre de 3 000 m² : à voir avec l'AFI)

Estimation indicative (prix du m² × surface), hors frais et taxes : le prix définitif est fixé par l'AFI dans la lettre d'attribution.
[Laquelle est la moins chère ?] [Mets-les dans un tableau] [Plus de détails]
```

### fr-conseil · tour 3 · réussi (0.1 s, base_connaissances, fr)

> J'ai un budget de 100 000 DT pour 2000 m², que me conseilles-tu ?

```
Avec un budget de 100 000 DT pour 2 000 m², voici les zones de l'AFI dont le prix au m² entre dans votre budget, de la moins chère à la plus chère :
- MENZEL CHEKIR : 38 DT/m² ; environ 76 000 DT pour 2 000 m² ; plus grand lot libre 2 909 m²

Ailleurs, ces zones entrent dans votre budget :
- HAJEB LAAYOUN : 20 DT/m² ; environ 40 000 DT pour 2 000 m² ; plus grand lot libre 4 340 m²
- GAFOUR : 20 DT/m² ; environ 40 000 DT pour 2 000 m² ; plus grand lot libre 3 210 m²
- sejnane : 32 DT/m² ; environ 64 000 DT pour 2 000 m² ; plus grand lot libre 11 608 m²

Estimation indicative (prix du m² × surface), hors frais et taxes : le prix définitif est fixé par l'AFI dans la lettre d'attribution.

Pour affiner : quelle est l'activité de votre projet ?
[Laquelle est la moins chère ?] [Mets-les dans un tableau] [Plus de détails]
```

### fr-conseil · tour 4 · réussi (0.0 s, base_connaissances, fr)

> Merci beaucoup

```
Avec plaisir ! Si vous avez une autre question sur les zones de l'AFI, je suis là.
[Je cherche un terrain industriel à Sousse] [Quelles aides à l'investissement ?] [Comment acheter un lot à l'AFI ?]
```

### en-accueil · tour 1 · réussi (0.0 s, base_connaissances, en)

> Hello, how are you?

```
Hello! I'm very well, thank you! I am Afifa, the investors' assistant of the Industrial Land Agency (AFI). I help you find land in AFI industrial zones: price per m², free plots, areas, investment incentives and the steps to buy a plot. What is your project: the activity, the region and the area you need?
[I'm looking for industrial land in Sousse] [What investment incentives are there?] [How do I buy a plot from AFI?]
```

### en-accueil · tour 2 · réussi (0.0 s, base_connaissances, en)

> Who are you?

```
I am Afifa, the investors' assistant of the Industrial Land Agency (AFI). I help you find land in AFI industrial zones: price per m², free plots, areas, investment incentives and the steps to buy a plot. What is your project: the activity, the region and the area you need?
[I'm looking for industrial land in Sousse] [What investment incentives are there?] [How do I buy a plot from AFI?]
```

### en-hors · tour 1 · réussi (0.0 s, base_connaissances, en)

> How much is 12 x 7?

```
I am Afifa, the investors' assistant of the Industrial Land Agency (AFI): this question is outside my field, so I cannot answer it. I can help you find land in an AFI industrial zone (prices, free plots, areas), and learn about investment incentives and AFI services.
[I am looking for industrial land] [What investment incentives are there?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### en-hors · tour 2 · réussi (0.0 s, base_connaissances, en)

> What is artificial intelligence?

```
I am Afifa, the investors' assistant of the Industrial Land Agency (AFI): this question is outside my field, so I cannot answer it. I can help you find land in an AFI industrial zone (prices, free plots, areas), and learn about investment incentives and AFI services.
[I am looking for industrial land] [What investment incentives are there?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### en-conseil · tour 1 · réussi (7.6 s, llm, en)

> I'm looking for industrial land in Sfax

```
In Sfax, I found one industrial zone: MENZEL CHEKIR with 38 DT/m² price, 2 available lots, and the largest free lot is 2,909 m². Note that 1 zones were found in total. For more details, I can check specific rules or available plots.

To refine: what is your project's activity, how much land do you need and what is your budget per m²?
[More details] [How much would 3000 m² cost?] [How do I buy a plot from AFI?]
```

### en-conseil · tour 2 · réussi (0.1 s, base_connaissances, en)

> How much would 3000 m² cost?

```
Estimate for 3 000 m²:
- MENZEL CHEKIR: 38 TND/m²; about 114,000 TND for 3 000 m²; largest free plot 2,909 m² (no free plot of 3 000 m²: check with AFI)

Indicative estimate (price per m² × area), excluding fees and taxes: the final price is set by AFI in the allocation letter.
[Which one is the cheapest?] [Put them in a table] [More details]
```

### en-conseil · tour 3 · réussi (0.1 s, base_connaissances, en)

> My budget is 100,000 TND for 2000 m², what do you recommend?

```
With a budget of 100 000 TND for 2 000 m², here are the AFI zones whose price per m² fits your budget, cheapest first:
- MENZEL CHEKIR: 38 TND/m²; about 76,000 TND for 2 000 m²; largest free plot 2,909 m²

Elsewhere, these zones fit your budget:
- HAJEB LAAYOUN: 20 TND/m²; about 40,000 TND for 2 000 m²; largest free plot 4,340 m²
- GAFOUR: 20 TND/m²; about 40,000 TND for 2 000 m²; largest free plot 3,210 m²
- sejnane: 32 TND/m²; about 64,000 TND for 2 000 m²; largest free plot 11,608 m²

Indicative estimate (price per m² × area), excluding fees and taxes: the final price is set by AFI in the allocation letter.

To refine: what is your project's activity?
[Which one is the cheapest?] [Put them in a table] [More details]
```

### en-conseil · tour 4 · réussi (0.0 s, base_connaissances, en)

> Thank you

```
You're welcome! If you have another question about AFI zones, I'm here.
[I'm looking for industrial land in Sousse] [What investment incentives are there?] [How do I buy a plot from AFI?]
```

### ar-accueil · tour 1 · réussi (0.0 s, base_connaissances, ar)

> مرحبا، كيف حالك؟

```
مرحبا ! أنا بخير، شكرا ! أنا عفيفة، مساعدة المستثمرين في الوكالة العقارية الصناعية. أساعدك على إيجاد أرض في المناطق الصناعية التابعة للوكالة : سعر المتر المربع، المقاسم الشاغرة، المساحات، حوافز الاستثمار وإجراءات اقتناء مقسم. ما هو مشروعك : النشاط، الولاية والمساحة التي تحتاجها ؟
[أبحث عن أرض صناعية في سوسة] [ما هي حوافز الاستثمار؟] [كيف أقتني مقسما من الوكالة؟]
```

### ar-accueil · tour 2 · réussi (0.0 s, base_connaissances, ar)

> من أنت؟

```
أنا عفيفة، مساعدة المستثمرين في الوكالة العقارية الصناعية. أساعدك على إيجاد أرض في المناطق الصناعية التابعة للوكالة : سعر المتر المربع، المقاسم الشاغرة، المساحات، حوافز الاستثمار وإجراءات اقتناء مقسم. ما هو مشروعك : النشاط، الولاية والمساحة التي تحتاجها ؟
[أبحث عن أرض صناعية في سوسة] [ما هي حوافز الاستثمار؟] [كيف أقتني مقسما من الوكالة؟]
```

### ar-hors · tour 1 · réussi (0.0 s, base_connaissances, ar)

> كم يساوي 12 × 7؟

```
أنا عفيفة، مساعدة المستثمرين في الوكالة العقارية الصناعية : هذا السؤال خارج مجال عملي ولا يمكنني الإجابة عنه. يمكنني في المقابل مساعدتك على إيجاد أرض في منطقة صناعية تابعة للوكالة (الأسعار، المقاسم الشاغرة، المساحات)، والتعريف بحوافز الاستثمار وخدمات الوكالة.
[أبحث عن أرض صناعية] [ما هي حوافز الاستثمار؟]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### ar-hors · tour 2 · réussi (0.0 s, base_connaissances, ar)

> ما هو الذكاء الاصطناعي؟

```
أنا عفيفة، مساعدة المستثمرين في الوكالة العقارية الصناعية : هذا السؤال خارج مجال عملي ولا يمكنني الإجابة عنه. يمكنني في المقابل مساعدتك على إيجاد أرض في منطقة صناعية تابعة للوكالة (الأسعار، المقاسم الشاغرة، المساحات)، والتعريف بحوافز الاستثمار وخدمات الوكالة.
[أبحث عن أرض صناعية] [ما هي حوافز الاستثمار؟]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### ar-conseil · tour 1 · réussi (7.7 s, llm, ar)

> أبحث عن أرض صناعية في صفاقس

```
في صفاقس، وجدت منطقة صناعية واحدة هي MENZEL CHEKIR:

- السعر: 38 DT/m²
- عددLots المتاحة: 2
- أقصى حجم مقاسم: 2 909 m²

للتدقيق : ما هو نشاط مشروعك، ما هي المساحة التي تحتاجها وما هي ميزانيتك للمتر المربع؟
[تفاصيل أكثر] [كم سيكلف 3000 متر مربع؟] [كيف أقتني مقسما من الوكالة؟]
```

### ar-conseil · tour 2 · réussi (0.1 s, base_connaissances, ar)

> كم سيكلف 3000 متر مربع؟

```
تقدير لمساحة 3 000 متر مربع :
- MENZEL CHEKIR : 38 دينار للمتر المربع ؛ حوالي 114 000 دينار لـ 3 000 متر مربع ؛ أكبر مقسم شاغر 2 909 متر مربع (لا يوجد مقسم شاغر بمساحة 3 000 متر مربع : يرجى مراجعة الوكالة)

تقدير تقريبي (سعر المتر المربع × المساحة)، دون المعاليم والأداءات : السعر النهائي تحدده الوكالة في رسالة الإسناد.
[أيها الأرخص؟] [ضعها في جدول] [تفاصيل أكثر]
```

### ar-conseil · tour 3 · réussi (0.1 s, base_connaissances, ar)

> ميزانيتي 100000 دينار لـ 2000 متر مربع، بماذا تنصحني؟

```
بميزانية 100 000 دينار لمساحة 2 000 متر مربع، هذه مناطق الوكالة التي يدخل سعر المتر المربع فيها ضمن ميزانيتك، من الأرخص إلى الأغلى :
- MENZEL CHEKIR : 38 دينار للمتر المربع ؛ حوالي 76 000 دينار لـ 2 000 متر مربع ؛ أكبر مقسم شاغر 2 909 متر مربع

في أماكن أخرى، هذه المناطق ضمن ميزانيتك :
- HAJEB LAAYOUN : 20 دينار للمتر المربع ؛ حوالي 40 000 دينار لـ 2 000 متر مربع ؛ أكبر مقسم شاغر 4 340 متر مربع
- GAFOUR : 20 دينار للمتر المربع ؛ حوالي 40 000 دينار لـ 2 000 متر مربع ؛ أكبر مقسم شاغر 3 210 متر مربع
- sejnane : 32 دينار للمتر المربع ؛ حوالي 64 000 دينار لـ 2 000 متر مربع ؛ أكبر مقسم شاغر 11 608 متر مربع

تقدير تقريبي (سعر المتر المربع × المساحة)، دون المعاليم والأداءات : السعر النهائي تحدده الوكالة في رسالة الإسناد.

للتدقيق : ما هو نشاط مشروعك؟
[أيها الأرخص؟] [ضعها في جدول] [تفاصيل أكثر]
```

### ar-conseil · tour 4 · réussi (0.0 s, base_connaissances, ar)

> شكرا

```
على الرحب والسعة ! إذا كان لديك سؤال آخر عن مناطق الوكالة، فأنا هنا.
[أبحث عن أرض صناعية في سوسة] [ما هي حوافز الاستثمار؟] [كيف أقتني مقسما من الوكالة؟]
```

### tn-accueil · tour 1 · réussi (0.0 s, base_connaissances, tn)

> aslema labes?

```
Aslema ! Labes, el 7amdoulillah ! Ena Afifa, n3awen el mosta4mrin mta3 l'Agence Foncière Industrielle (AFI). N3awnek tal9a terrain fil zones industrielles mta3 l'AFI : soum el metre, lots fer8in, mesa7at, aides w el ijra2at bech techri lot. Chnowa el projet mte3ek : el activité, el wileya w 9adech men metre t7eb ?
[n7eb terrain industriel f Sousse] [chnowa el aides ?] [kifech nechri lot mel AFI ?]
```

### tn-accueil · tour 2 · réussi (0.0 s, base_connaissances, tn)

> chkoun enti?

```
Ena Afifa, n3awen el mosta4mrin mta3 l'Agence Foncière Industrielle (AFI). N3awnek tal9a terrain fil zones industrielles mta3 l'AFI : soum el metre, lots fer8in, mesa7at, aides w el ijra2at bech techri lot. Chnowa el projet mte3ek : el activité, el wileya w 9adech men metre t7eb ?
[n7eb terrain industriel f Sousse] [chnowa el aides ?] [kifech nechri lot mel AFI ?]
```

### tn-hors · tour 1 · réussi (0.0 s, base_connaissances, tn)

> 9adeh 12 x 7 ?

```
Ena Afifa, n3awen el mosta4mrin mta3 l'AFI : el so2el hedha mouch fi ikhtisasi, ma najjamch njewbek 3lih. Ama najjem n3awnek tal9a terrain fil zones industrielles mta3 l'AFI (soum, lots fer8in, mesa7at), w n7ki m3ak 3al aides wel services mta3 l'AFI.
[N7eb terrain industriel] [Chnowa el aides ?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### tn-hors · tour 2 · réussi (0.0 s, base_connaissances, tn)

> chnowa hiya el intelligence artificielle?

```
Ena Afifa, n3awen el mosta4mrin mta3 l'AFI : el so2el hedha mouch fi ikhtisasi, ma najjamch njewbek 3lih. Ama najjem n3awnek tal9a terrain fil zones industrielles mta3 l'AFI (soum, lots fer8in, mesa7at), w n7ki m3ak 3al aides wel services mta3 l'AFI.
[N7eb terrain industriel] [Chnowa el aides ?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### tn-conseil · tour 1 · réussi (4.5 s, llm, tn)

> n7eb terrain industriel f Sfax

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- MENZEL CHEKIR : soum el metre 38 DT/m², 2 lots fer8in, akbar lot fer8 2 909 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
[a3tini tfasil] [9adech yeklef 3000 metre?] [kifech nechri lot mel AFI ?]
```

### tn-conseil · tour 2 · réussi (0.1 s, base_connaissances, tn)

> 9adech yeklef 3000 metre?

```
Ta9dir l 3 000 m² :
- MENZEL CHEKIR : 38 DT/m² ; ta9riban 114 000 DT l 3 000 m² ; akbar lot fer8 2 909 m² (mafamech lot fer8 b 3 000 m² : chouf m3a l'AFI)

Ta9dir ta9ribi (soum el metre × el mesa7a), bla les frais wel ada2at : el soum el ne2i el AFI hiya elli t7addou fi lettre d'attribution.
[ama wa7da ar5es?] [a3melhom fi tableau] [a3tini tfasil]
```

### tn-conseil · tour 3 · réussi (0.1 s, base_connaissances, tn)

> 3andi budget 100000 dt l 2000 metre, chnowa tnasa7ni?

```
B budget 100 000 DT l 2 000 m², hedhom el zones mta3 l'AFI elli soum el metre fihom yodkhol fil budget mte3ek, mel ar5es lel a8la :
- MENZEL CHEKIR : 38 DT/m² ; ta9riban 76 000 DT l 2 000 m² ; akbar lot fer8 2 909 m²

Fi blayes okhrin, el zones hedhom yodkhlou fil budget mte3ek :
- HAJEB LAAYOUN : 20 DT/m² ; ta9riban 40 000 DT l 2 000 m² ; akbar lot fer8 4 340 m²
- GAFOUR : 20 DT/m² ; ta9riban 40 000 DT l 2 000 m² ; akbar lot fer8 3 210 m²
- sejnane : 32 DT/m² ; ta9riban 64 000 DT l 2 000 m² ; akbar lot fer8 11 608 m²

Ta9dir ta9ribi (soum el metre × el mesa7a), bla les frais wel ada2at : el soum el ne2i el AFI hiya elli t7addou fi lettre d'attribution.

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek ?
[ama wa7da ar5es?] [a3melhom fi tableau] [a3tini tfasil]
```

### tn-conseil · tour 4 · réussi (0.0 s, base_connaissances, tn)

> y3aychek

```
Bla jmil ! Ken 3andek so2el ekher 3al zones mta3 l'AFI, ena houni.
[n7eb terrain industriel f Sousse] [chnowa el aides ?] [kifech nechri lot mel AFI ?]
```

### tn-ar-accueil · tour 1 · réussi (0.0 s, base_connaissances, tn)

> عسلامة، لاباس؟

```
عسلامة ! لاباس، الحمد لله ! أنا عفيفة، نعاون المستثمرين متاع الوكالة العقارية الصناعية. نعاونك تلقى أرض في المناطق الصناعية متاع الوكالة : سوم المتر، المقاسم الفارغين، المساحات، الحوافز والإجراءات باش تشري مقسم. شنوة المشروع متاعك : النشاط، الولاية وقداش من متر تحب ؟
[نحب أرض صناعية في سوسة] [شنوة الحوافز؟] [كيفاش نشري مقسم من الوكالة؟]
```

### tn-ar-accueil · tour 2 · réussi (0.0 s, base_connaissances, tn)

> شكون انتي؟

```
أنا عفيفة، نعاون المستثمرين متاع الوكالة العقارية الصناعية. نعاونك تلقى أرض في المناطق الصناعية متاع الوكالة : سوم المتر، المقاسم الفارغين، المساحات، الحوافز والإجراءات باش تشري مقسم. شنوة المشروع متاعك : النشاط، الولاية وقداش من متر تحب ؟
[نحب أرض صناعية في سوسة] [شنوة الحوافز؟] [كيفاش نشري مقسم من الوكالة؟]
```

### tn-ar-hors · tour 1 · réussi (0.0 s, base_connaissances, tn)

> قداش 12 × 7 ؟

```
أنا عفيفة، نعاون المستثمرين متاع الوكالة : السؤال هذا موش في اختصاصي، ما نجمش نجاوبك عليه. أما نجم نعاونك تلقى أرض في المناطق الصناعية متاع الوكالة (السوم، المقاسم الفارغين، المساحات)، ونحكي معاك على الحوافز والخدمات متاع الوكالة.
[نحب أرض صناعية] [شنوة الحوافز؟]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### tn-ar-hors · tour 2 · réussi (0.0 s, base_connaissances, tn)

> ما هو الذكاء الاصطناعي؟

```
أنا عفيفة، نعاون المستثمرين متاع الوكالة : السؤال هذا موش في اختصاصي، ما نجمش نجاوبك عليه. أما نجم نعاونك تلقى أرض في المناطق الصناعية متاع الوكالة (السوم، المقاسم الفارغين، المساحات)، ونحكي معاك على الحوافز والخدمات متاع الوكالة.
[نحب أرض صناعية] [شنوة الحوافز؟]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### tn-ar-conseil · tour 1 · réussi (5.6 s, llm, tn)

> نحب أرض صناعية في صفاقس

```
هاذم المناطق متاع الوكالة اللي لقيتهم :
- MENZEL CHEKIR : سوم المتر 38 دينار, 2 مقاسم فارغين, أكبر مقسم فارغ 2 909 متر مربع

باش نقربلك : شنوة النشاط متاع المشروع متاعك، قداش من متر تحب وقداش الميزانية متاعك للمتر ؟
[تفاصيل أكثر] [قداش يكلف 3000 متر؟] [كيفاش نشري مقسم من الوكالة؟]
```

### tn-ar-conseil · tour 2 · réussi (0.1 s, base_connaissances, tn)

> قداش يكلف 3000 متر؟

```
تقدير لـ 3 000 متر مربع :
- MENZEL CHEKIR : 38 دينار للمتر ؛ تقريبا 114 000 دينار لـ 3 000 متر مربع ؛ أكبر مقسم فارغ 2 909 متر مربع (ما فماش مقسم فارغ بـ 3 000 متر مربع : شوف مع الوكالة)

تقدير تقريبي (سوم المتر × المساحة)، بلا المعاليم والأداءات : السوم النهائي تحددو الوكالة في رسالة الإسناد.
[أما واحدة أرخص؟] [اعملهم في جدول] [تفاصيل أكثر]
```

### tn-ar-conseil · tour 3 · réussi (0.1 s, base_connaissances, tn)

> عندي ميزانية 100000 دينار لـ 2000 متر، شنوة تنصحني؟

```
بميزانية 100 000 دينار لـ 2 000 متر مربع، هاذم المناطق متاع الوكالة اللي سوم المتر فيهم يدخل في الميزانية متاعك، من الأرخص للأغلى :
- MENZEL CHEKIR : 38 دينار للمتر ؛ تقريبا 76 000 دينار لـ 2 000 متر مربع ؛ أكبر مقسم فارغ 2 909 متر مربع

في بلايص أخرين، المناطق هاذم يدخلو في الميزانية متاعك :
- HAJEB LAAYOUN : 20 دينار للمتر ؛ تقريبا 40 000 دينار لـ 2 000 متر مربع ؛ أكبر مقسم فارغ 4 340 متر مربع
- GAFOUR : 20 دينار للمتر ؛ تقريبا 40 000 دينار لـ 2 000 متر مربع ؛ أكبر مقسم فارغ 3 210 متر مربع
- sejnane : 32 دينار للمتر ؛ تقريبا 64 000 دينار لـ 2 000 متر مربع ؛ أكبر مقسم فارغ 11 608 متر مربع

تقدير تقريبي (سوم المتر × المساحة)، بلا المعاليم والأداءات : السوم النهائي تحددو الوكالة في رسالة الإسناد.

باش نقربلك : شنوة النشاط متاع المشروع متاعك ؟
[أما واحدة أرخص؟] [اعملهم في جدول] [تفاصيل أكثر]
```

### tn-ar-conseil · tour 4 · réussi (0.0 s, base_connaissances, tn)

> يعيشك

```
بلا جميل ! كان عندك سؤال آخر على المناطق متاع الوكالة، أنا هوني.
[نحب أرض صناعية في سوسة] [شنوة الحوافز؟] [كيفاش نشري مقسم من الوكالة؟]
```

### dz-accueil · tour 1 · réussi (0.0 s, base_connaissances, dz)

> wesh, rak labas?

```
Aslema ! Labes, el 7amdoulillah ! Ena Afifa, n3awen el mosta4mrin mta3 l'Agence Foncière Industrielle (AFI). N3awnek tal9a terrain fil zones industrielles mta3 l'AFI : soum el metre, lots fer8in, mesa7at, aides w el ijra2at bech techri lot. Chnowa el projet mte3ek : el activité, el wileya w 9adech men metre t7eb ?
[n7eb terrain industriel f Sousse] [chnowa el aides ?] [kifech nechri lot mel AFI ?]
```

### dz-accueil · tour 2 · réussi (0.0 s, base_connaissances, dz)

> chkoun enti?

```
Ena Afifa, n3awen el mosta4mrin mta3 l'Agence Foncière Industrielle (AFI). N3awnek tal9a terrain fil zones industrielles mta3 l'AFI : soum el metre, lots fer8in, mesa7at, aides w el ijra2at bech techri lot. Chnowa el projet mte3ek : el activité, el wileya w 9adech men metre t7eb ?
[n7eb terrain industriel f Sousse] [chnowa el aides ?] [kifech nechri lot mel AFI ?]
```

### dz-hors · tour 1 · réussi (0.0 s, base_connaissances, dz)

> chhal 12 x 7?

```
Ena Afifa, n3awen el mosta4mrin mta3 l'AFI : el so2el hedha mouch fi ikhtisasi, ma najjamch njewbek 3lih. Ama najjem n3awnek tal9a terrain fil zones industrielles mta3 l'AFI (soum, lots fer8in, mesa7at), w n7ki m3ak 3al aides wel services mta3 l'AFI.
[N7eb terrain industriel] [Chnowa el aides ?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### dz-hors · tour 2 · réussi (0.0 s, base_connaissances, dz)

> wesh hiya l'intelligence artificielle?

```
Ena Afifa, n3awen el mosta4mrin mta3 l'AFI : el so2el hedha mouch fi ikhtisasi, ma najjamch njewbek 3lih. Ama najjem n3awnek tal9a terrain fil zones industrielles mta3 l'AFI (soum, lots fer8in, mesa7at), w n7ki m3ak 3al aides wel services mta3 l'AFI.
[N7eb terrain industriel] [Chnowa el aides ?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### dz-conseil · tour 1 · réussi (5.1 s, llm, dz)

> wesh kayen terrain industriel f Sfax?

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- MENZEL CHEKIR : soum el metre 38 DT/m², 2 lots fer8in, akbar lot fer8 2 909 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
[a3tini tfasil] [9adech yeklef 3000 metre?] [kifech nechri lot mel AFI ?]
```

### dz-conseil · tour 2 · réussi (0.1 s, base_connaissances, dz)

> chhal yeklef 3000 metre?

```
Ta9dir l 3 000 m² :
- MENZEL CHEKIR : 38 DT/m² ; ta9riban 114 000 DT l 3 000 m² ; akbar lot fer8 2 909 m² (mafamech lot fer8 b 3 000 m² : chouf m3a l'AFI)

Ta9dir ta9ribi (soum el metre × el mesa7a), bla les frais wel ada2at : el soum el ne2i el AFI hiya elli t7addou fi lettre d'attribution.
[ama wa7da ar5es?] [a3melhom fi tableau] [a3tini tfasil]
```

### dz-conseil · tour 3 · réussi (0.1 s, base_connaissances, dz)

> 3andi budget 100000 dt l 2000 metre, wach tnasa7ni?

```
B budget 100 000 DT l 2 000 m², hedhom el zones mta3 l'AFI elli soum el metre fihom yodkhol fil budget mte3ek, mel ar5es lel a8la :
- MENZEL CHEKIR : 38 DT/m² ; ta9riban 76 000 DT l 2 000 m² ; akbar lot fer8 2 909 m²

Fi blayes okhrin, el zones hedhom yodkhlou fil budget mte3ek :
- HAJEB LAAYOUN : 20 DT/m² ; ta9riban 40 000 DT l 2 000 m² ; akbar lot fer8 4 340 m²
- GAFOUR : 20 DT/m² ; ta9riban 40 000 DT l 2 000 m² ; akbar lot fer8 3 210 m²
- sejnane : 32 DT/m² ; ta9riban 64 000 DT l 2 000 m² ; akbar lot fer8 11 608 m²

Ta9dir ta9ribi (soum el metre × el mesa7a), bla les frais wel ada2at : el soum el ne2i el AFI hiya elli t7addou fi lettre d'attribution.

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek ?
[ama wa7da ar5es?] [a3melhom fi tableau] [a3tini tfasil]
```

### dz-conseil · tour 4 · réussi (0.0 s, base_connaissances, dz)

> saha, merci

```
Bla jmil ! Ken 3andek so2el ekher 3al zones mta3 l'AFI, ena houni.
[n7eb terrain industriel f Sousse] [chnowa el aides ?] [kifech nechri lot mel AFI ?]
```

### ly-accueil · tour 1 · réussi (0.0 s, base_connaissances, ly)

> salam, kif halek?

```
Aslema ! Labes, el 7amdoulillah ! Ena Afifa, n3awen el mosta4mrin mta3 l'Agence Foncière Industrielle (AFI). N3awnek tal9a terrain fil zones industrielles mta3 l'AFI : soum el metre, lots fer8in, mesa7at, aides w el ijra2at bech techri lot. Chnowa el projet mte3ek : el activité, el wileya w 9adech men metre t7eb ?
[n7eb terrain industriel f Sousse] [chnowa el aides ?] [kifech nechri lot mel AFI ?]
```

### ly-accueil · tour 2 · réussi (0.0 s, base_connaissances, ly)

> shni enti?

```
Ena Afifa, n3awen el mosta4mrin mta3 l'Agence Foncière Industrielle (AFI). N3awnek tal9a terrain fil zones industrielles mta3 l'AFI : soum el metre, lots fer8in, mesa7at, aides w el ijra2at bech techri lot. Chnowa el projet mte3ek : el activité, el wileya w 9adech men metre t7eb ?
[n7eb terrain industriel f Sousse] [chnowa el aides ?] [kifech nechri lot mel AFI ?]
```

### ly-hors · tour 1 · réussi (0.0 s, base_connaissances, ly)

> gaddesh 12 x 7?

```
Ena Afifa, n3awen el mosta4mrin mta3 l'AFI : el so2el hedha mouch fi ikhtisasi, ma najjamch njewbek 3lih. Ama najjem n3awnek tal9a terrain fil zones industrielles mta3 l'AFI (soum, lots fer8in, mesa7at), w n7ki m3ak 3al aides wel services mta3 l'AFI.
[N7eb terrain industriel] [Chnowa el aides ?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### ly-hors · tour 2 · réussi (0.0 s, base_connaissances, ly)

> shni el intelligence artificielle?

```
Ena Afifa, n3awen el mosta4mrin mta3 l'AFI : el so2el hedha mouch fi ikhtisasi, ma najjamch njewbek 3lih. Ama najjem n3awnek tal9a terrain fil zones industrielles mta3 l'AFI (soum, lots fer8in, mesa7at), w n7ki m3ak 3al aides wel services mta3 l'AFI.
[N7eb terrain industriel] [Chnowa el aides ?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### ly-conseil · tour 1 · réussi (5.6 s, llm, ly)

> nabi ardh sina3iya f Sfax

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- MENZEL CHEKIR : soum el metre 38 DT/m², 2 lots fer8in, akbar lot fer8 2 909 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
[a3tini tfasil] [9adech yeklef 3000 metre?] [kifech nechri lot mel AFI ?]
```

### ly-conseil · tour 2 · réussi (0.1 s, base_connaissances, ly)

> gaddesh yeklef 3000 metre?

```
Ta9dir l 3 000 m² :
- MENZEL CHEKIR : 38 DT/m² ; ta9riban 114 000 DT l 3 000 m² ; akbar lot fer8 2 909 m² (mafamech lot fer8 b 3 000 m² : chouf m3a l'AFI)

Ta9dir ta9ribi (soum el metre × el mesa7a), bla les frais wel ada2at : el soum el ne2i el AFI hiya elli t7addou fi lettre d'attribution.
[ama wa7da ar5es?] [a3melhom fi tableau] [a3tini tfasil]
```

### ly-conseil · tour 3 · réussi (0.1 s, base_connaissances, ly)

> 3andi budget 100000 dt l 2000 metre, shni tnasa7ni?

```
B budget 100 000 DT l 2 000 m², hedhom el zones mta3 l'AFI elli soum el metre fihom yodkhol fil budget mte3ek, mel ar5es lel a8la :
- MENZEL CHEKIR : 38 DT/m² ; ta9riban 76 000 DT l 2 000 m² ; akbar lot fer8 2 909 m²

Fi blayes okhrin, el zones hedhom yodkhlou fil budget mte3ek :
- HAJEB LAAYOUN : 20 DT/m² ; ta9riban 40 000 DT l 2 000 m² ; akbar lot fer8 4 340 m²
- GAFOUR : 20 DT/m² ; ta9riban 40 000 DT l 2 000 m² ; akbar lot fer8 3 210 m²
- sejnane : 32 DT/m² ; ta9riban 64 000 DT l 2 000 m² ; akbar lot fer8 11 608 m²

Ta9dir ta9ribi (soum el metre × el mesa7a), bla les frais wel ada2at : el soum el ne2i el AFI hiya elli t7addou fi lettre d'attribution.

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek ?
[ama wa7da ar5es?] [a3melhom fi tableau] [a3tini tfasil]
```

### ly-conseil · tour 4 · réussi (0.0 s, base_connaissances, ly)

> shukran

```
Bla jmil ! Ken 3andek so2el ekher 3al zones mta3 l'AFI, ena houni.
[n7eb terrain industriel f Sousse] [chnowa el aides ?] [kifech nechri lot mel AFI ?]
```

### de-accueil · tour 1 · réussi (0.0 s, base_connaissances, de)

> Hallo, wie geht's?

```
Guten Tag! Mir geht es sehr gut, danke! Ich bin Afifa, die Assistentin für Investoren der Agentur für Industrieflächen (AFI). Ich helfe Ihnen, ein Grundstück in den Industriezonen der AFI zu finden: Preis pro m², freie Grundstücke, Flächen, Investitionsförderungen und die Schritte zum Kauf eines Grundstücks. Was ist Ihr Projekt: die Tätigkeit, die Region und die benötigte Fläche?
[Ich suche ein Industriegrundstück in Sousse] [Welche Investitionsförderungen gibt es?] [Wie kaufe ich ein Grundstück bei der AFI?]
```

### de-accueil · tour 2 · réussi (0.0 s, base_connaissances, de)

> Wer bist du?

```
Ich bin Afifa, die Assistentin für Investoren der Agentur für Industrieflächen (AFI). Ich helfe Ihnen, ein Grundstück in den Industriezonen der AFI zu finden: Preis pro m², freie Grundstücke, Flächen, Investitionsförderungen und die Schritte zum Kauf eines Grundstücks. Was ist Ihr Projekt: die Tätigkeit, die Region und die benötigte Fläche?
[Ich suche ein Industriegrundstück in Sousse] [Welche Investitionsförderungen gibt es?] [Wie kaufe ich ein Grundstück bei der AFI?]
```

### de-hors · tour 1 · réussi (0.0 s, base_connaissances, de)

> Wie viel ist 12 x 7?

```
Ich bin Afifa, die Assistentin für Investoren der Agentur für Industrieflächen (AFI): Diese Frage liegt außerhalb meines Bereichs, ich kann sie nicht beantworten. Ich helfe Ihnen gern, ein Grundstück in einer Industriezone der AFI zu finden (Preise, freie Grundstücke, Flächen), und informiere über Investitionsförderungen und die Dienstleistungen der AFI.
[Ich suche ein Industriegrundstück] [Welche Investitionsförderungen gibt es?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### de-hors · tour 2 · réussi (0.0 s, base_connaissances, de)

> Was ist künstliche Intelligenz?

```
Ich bin Afifa, die Assistentin für Investoren der Agentur für Industrieflächen (AFI): Diese Frage liegt außerhalb meines Bereichs, ich kann sie nicht beantworten. Ich helfe Ihnen gern, ein Grundstück in einer Industriezone der AFI zu finden (Preise, freie Grundstücke, Flächen), und informiere über Investitionsförderungen und die Dienstleistungen der AFI.
[Ich suche ein Industriegrundstück] [Welche Investitionsförderungen gibt es?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### de-conseil · tour 1 · réussi (5.2 s, llm, de)

> Ich suche ein Industriegrundstück in Sfax

```
In der Zone MENZEL CHEKIR sind 2 Grundstücke verfügbar, mit einem Preis von 38 DT/m². Das größte verfügbare Grundstück beträgt 2.909 m².

Zur Verfeinerung: welche Tätigkeit hat Ihr Projekt, wie viel Fläche brauchen Sie und welches Budget haben Sie pro m²?
[Mehr Details] [Wie viel würden 3000 m² kosten?] [Wie kaufe ich ein Grundstück bei der AFI?]
```

### de-conseil · tour 2 · réussi (0.1 s, base_connaissances, de)

> Wie viel würden 3000 m² kosten?

```
Schätzung für 3 000 m²:
- MENZEL CHEKIR: 38 TND/m²; etwa 114.000 TND für 3 000 m²; größtes freies Grundstück 2.909 m² (kein freies Grundstück mit 3 000 m²: bei der AFI nachfragen)

Unverbindliche Schätzung (Preis pro m² × Fläche), ohne Gebühren und Steuern: den endgültigen Preis legt die AFI im Zuteilungsschreiben fest.
[Welche ist am günstigsten?] [Zeig sie mir in einer Tabelle] [Mehr Details]
```

### de-conseil · tour 3 · réussi (0.1 s, base_connaissances, de)

> Mein Budget ist 100 000 TND für 2000 m², was empfiehlst du?

```
Mit einem Budget von 100 000 TND für 2 000 m² sind dies die AFI-Zonen, deren Preis pro m² in Ihr Budget passt, die günstigste zuerst:
- MENZEL CHEKIR: 38 TND/m²; etwa 76.000 TND für 2 000 m²; größtes freies Grundstück 2.909 m²

Anderswo passen diese Zonen in Ihr Budget:
- HAJEB LAAYOUN: 20 TND/m²; etwa 40.000 TND für 2 000 m²; größtes freies Grundstück 4.340 m²
- GAFOUR: 20 TND/m²; etwa 40.000 TND für 2 000 m²; größtes freies Grundstück 3.210 m²
- sejnane: 32 TND/m²; etwa 64.000 TND für 2 000 m²; größtes freies Grundstück 11.608 m²

Unverbindliche Schätzung (Preis pro m² × Fläche), ohne Gebühren und Steuern: den endgültigen Preis legt die AFI im Zuteilungsschreiben fest.

Zur Verfeinerung: welche Tätigkeit hat Ihr Projekt?
[Welche ist am günstigsten?] [Zeig sie mir in einer Tabelle] [Mehr Details]
```

### de-conseil · tour 4 · réussi (0.0 s, base_connaissances, de)

> Danke

```
Gern geschehen! Wenn Sie eine weitere Frage zu den Zonen der AFI haben, bin ich da.
[Ich suche ein Industriegrundstück in Sousse] [Welche Investitionsförderungen gibt es?] [Wie kaufe ich ein Grundstück bei der AFI?]
```

### tr-accueil · tour 1 · réussi (0.0 s, base_connaissances, tr)

> Merhaba, nasılsın?

```
Merhaba! Çok iyiyim, teşekkür ederim! Ben Afifa, Sanayi Arazi Ajansı'nın (AFI) yatırımcı asistanıyım. AFI sanayi bölgelerinde arsa bulmanıza yardımcı olurum: m² fiyatı, boş arsalar, alanlar, yatırım teşvikleri ve arsa satın alma adımları. Projeniz nedir: faaliyet, bölge ve ihtiyaç duyduğunuz alan?
[Sousse'ta sanayi arsası arıyorum] [Hangi yatırım teşvikleri var?] [AFI'den nasıl arsa satın alırım?]
```

### tr-accueil · tour 2 · réussi (0.0 s, base_connaissances, tr)

> Sen kimsin?

```
Ben Afifa, Sanayi Arazi Ajansı'nın (AFI) yatırımcı asistanıyım. AFI sanayi bölgelerinde arsa bulmanıza yardımcı olurum: m² fiyatı, boş arsalar, alanlar, yatırım teşvikleri ve arsa satın alma adımları. Projeniz nedir: faaliyet, bölge ve ihtiyaç duyduğunuz alan?
[Sousse'ta sanayi arsası arıyorum] [Hangi yatırım teşvikleri var?] [AFI'den nasıl arsa satın alırım?]
```

### tr-hors · tour 1 · réussi (0.0 s, base_connaissances, tr)

> 12 x 7 kaç eder?

```
Ben Afifa, Sanayi Arazi Ajansı'nın (AFI) yatırımcı asistanıyım: bu soru benim alanımın dışında, yanıtlayamam. Ama AFI sanayi bölgelerinde arsa bulmanıza (fiyatlar, boş arsalar, alanlar), yatırım teşvikleri ve AFI hizmetleri hakkında bilgi almanıza yardımcı olabilirim.
[Sanayi arsası arıyorum] [Hangi yatırım teşvikleri var?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### tr-hors · tour 2 · réussi (0.0 s, base_connaissances, tr)

> Yapay zeka nedir?

```
Ben Afifa, Sanayi Arazi Ajansı'nın (AFI) yatırımcı asistanıyım: bu soru benim alanımın dışında, yanıtlayamam. Ama AFI sanayi bölgelerinde arsa bulmanıza (fiyatlar, boş arsalar, alanlar), yatırım teşvikleri ve AFI hizmetleri hakkında bilgi almanıza yardımcı olabilirim.
[Sanayi arsası arıyorum] [Hangi yatırım teşvikleri var?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### tr-conseil · tour 1 · réussi (5.5 s, llm, tr)

> Sfax'ta sanayi arsası arıyorum

```
Sfax’ta şu anlık bir sanayi arsası bulunuyor:

- MENZEL CHEKIR bölgesinde 38 DT/m² fiyatıyla 2 adet lot mevcut, en büyük lot 2.909 m².

Aramayı daraltmak için: projenizin faaliyeti nedir, ne kadar alana ihtiyacınız var ve m² başına bütçeniz nedir?
[Daha ayrıntılı] [3000 m² ne kadar tutar?] [AFI'den nasıl arsa satın alırım?]
```

### tr-conseil · tour 2 · réussi (0.1 s, base_connaissances, tr)

> 3000 m² ne kadar tutar?

```
3 000 m² için tahmin:
- MENZEL CHEKIR: 38 TND/m²; 3 000 m² için yaklaşık 114.000 TND; en büyük boş arsa 2.909 m² (3 000 m² boş arsa yok: AFI ile görüşün)

Yaklaşık tahmin (m² fiyatı × alan), harç ve vergiler hariç: kesin fiyatı AFI tahsis yazısında belirler.
[En ucuzu hangisi?] [Bunları tablo halinde göster] [Daha ayrıntılı]
```

### tr-conseil · tour 3 · réussi (0.1 s, base_connaissances, tr)

> 2000 m² için 100.000 TND bütçem var, ne önerirsin?

```
2 000 m² için 100 000 TND bütçeyle, m² fiyatı bütçenize uyan AFI bölgeleri, en ucuzdan başlayarak:
- MENZEL CHEKIR: 38 TND/m²; 2 000 m² için yaklaşık 76.000 TND; en büyük boş arsa 2.909 m²

Başka yerlerde bu bölgeler bütçenize uyuyor:
- HAJEB LAAYOUN: 20 TND/m²; 2 000 m² için yaklaşık 40.000 TND; en büyük boş arsa 4.340 m²
- GAFOUR: 20 TND/m²; 2 000 m² için yaklaşık 40.000 TND; en büyük boş arsa 3.210 m²
- sejnane: 32 TND/m²; 2 000 m² için yaklaşık 64.000 TND; en büyük boş arsa 11.608 m²

Yaklaşık tahmin (m² fiyatı × alan), harç ve vergiler hariç: kesin fiyatı AFI tahsis yazısında belirler.

Aramayı daraltmak için: projenizin faaliyeti nedir?
[En ucuzu hangisi?] [Bunları tablo halinde göster] [Daha ayrıntılı]
```

### tr-conseil · tour 4 · réussi (0.0 s, base_connaissances, tr)

> Teşekkürler

```
Rica ederim! AFI bölgeleri hakkında başka bir sorunuz olursa buradayım.
[Sousse'ta sanayi arsası arıyorum] [Hangi yatırım teşvikleri var?] [AFI'den nasıl arsa satın alırım?]
```

