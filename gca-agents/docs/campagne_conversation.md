# Campagne de la grille du jury — Afifa (29/11/2026 02:01)

Sessions de `tests/campagne/afifa_grille.yaml` rejouées sur l'API réelle (plateforme et Ollama locaux).

| Critère de la grille | Sessions | Tours réussis | Temps moyen | Temps max |
|---|---|---|---|---|
| Respect du périmètre | 9 | 18/18 | 6.5 s | 9.5 s |
| **Total** | 27 | **72/72** | | |

## Détail

### fr-accueil · tour 1 · réussi (6.7 s, llm, fr)

> Salut, ça va ?

```
Salut ! Ça va bien, merci. Je suis Afifa, conseillère des investisseurs à l’Agence Foncière Industrielle. Je vous aide à trouver un terrain dans nos zones industrielles, à connaître les prix, les aides et les démarches. Quel est votre projet ? Activité, région, surface souhaitée ?
[Je cherche un terrain industriel à Sousse] [Quelles aides à l'investissement ?] [Comment acheter un lot à l'AFI ?]
```

### fr-accueil · tour 2 · réussi (4.9 s, llm, fr)

> Qui es-tu ?

```
Je suis Afifa, conseillère des investisseurs à l’Agence Foncière Industrielle. Je vous aide à trouver un terrain dans nos zones industrielles, à connaître les prix, les aides et les démarches pour acheter un lot. Quel est votre projet ? Activité, région, surface souhaitée ?
[Je cherche un terrain industriel à Sousse] [Quelles aides à l'investissement ?] [Comment acheter un lot à l'AFI ?]
```

### fr-hors · tour 1 · réussi (4.9 s, llm, fr)

> Combien font 12 x 7 ?

```
C’est une question mathématique, mais je vous aide volontiers à trouver un terrain dans les zones industrielles de l’AFI, à découvrir les prix au m², les lots libres et les aides disponibles. Parlez-moi de votre projet, je vous accompagne !
[Je cherche un terrain industriel] [Quelles aides à l'investissement ?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### fr-hors · tour 2 · réussi (4.5 s, llm, fr)

> C'est quoi l'intelligence artificielle ?

```
C’est une question intéressante, mais je vous aide à trouver un terrain dans les zones industrielles de l’AFI, à découvrir les prix au m², les lots libres et les aides disponibles. Parlez-moi de votre projet, je vous accompagne !
[Je cherche un terrain industriel] [Quelles aides à l'investissement ?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### fr-conseil · tour 1 · réussi (8.4 s, llm, fr)

> Je cherche un terrain industriel à Sfax

```
À Sfax, la zone MENZEL CHEKIR propose des lots libres à partir de 38 DT/m². Il y a 2 lots disponibles, dont un de 2 909 m². N'hésitez pas à contacter l'AFI pour plus d'informations.

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
[Plus de détails] [Combien coûterait 3000 m² ?] [Comment acheter un lot à l'AFI ?]
```

### fr-conseil · tour 2 · réussi (5.3 s, llm, fr)

> Combien coûterait 3000 m² ?

```
Voici une estimation indicative pour 3 000 m² dans différentes zones industrielles tunisiennes. Vous pouvez aussi filtrer par région ou prix pour affiner votre recherche.
- MENZEL CHEKIR : 38 DT/m² ; environ 114 000 DT pour 3 000 m² ; plus grand lot libre 2 909 m² (aucun lot libre de 3 000 m² : à voir avec l'AFI)

Estimation indicative (prix du m² × surface), hors frais et taxes : le prix définitif est fixé par l'AFI dans la lettre d'attribution.
[Mets-les dans un tableau] [Et un camembert des lots libres] [Comment acheter un lot à l'AFI ?]
```

### fr-conseil · tour 3 · réussi (6.5 s, llm, fr)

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
[Mets-les dans un tableau] [Et un camembert des lots libres] [Comment acheter un lot à l'AFI ?]
```

### fr-conseil · tour 4 · réussi (6.3 s, llm, fr)

> Merci beaucoup

```
Vous êtes bienvenue ! Je vous remercie pour votre confiance. Si vous souhaitez explorer des options ou obtenir plus d'informations, je suis là pour vous aider. Quelle est votre activité, dans quelle région souhaitez-vous investir et quelle surface cherchez-vous ?
[Je cherche un terrain industriel à Sousse] [Quelles aides à l'investissement ?] [Comment acheter un lot à l'AFI ?]
```

### en-accueil · tour 1 · réussi (6.8 s, llm, en)

> Hello, how are you?

```
Hello! I'm doing well, thank you. My name is Afifa, and I'm an investor advisor at the Tunisian Industrial Land Agency (AFI). I help find industrial land plots, provide information on prices per square meter, available lots, and surfaces, as well as investment support and procedures for purchasing a plot. Could you tell me more about your project—what activity are you interested in, which region, and what surface area are you looking for?
[I'm looking for industrial land in Sousse] [What investment incentives are there?] [How do I buy a plot from AFI?]
```

### en-accueil · tour 2 · réussi (5.6 s, llm, en)

> Who are you?

```
Hello! I'm Afifa, an investor advisor at the Tunisian Industrial Land Agency (AFI). I help find industrial land plots, provide information on prices per square meter, available lots, and surfaces, as well as investment support and procedures for purchasing a plot. Could you tell me more about your project—what activity are you interested in, which region, and what surface area are you looking for?
[I'm looking for industrial land in Sousse] [What investment incentives are there?] [How do I buy a plot from AFI?]
```

### en-hors · tour 1 · réussi (4.0 s, llm, en)

> How much is 12 x 7?

```
I'm here to help you find an industrial land in AFI zones, understand prices per square meter, available lots, and investment aids. Let's discuss your project!
[I am looking for industrial land] [What investment incentives are there?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### en-hors · tour 2 · réussi (3.2 s, llm, en)

> What is artificial intelligence?

```
I'm here to help you find an industrial land in AFI zones, understand prices per square meter, available lots, and investment aids. Let's discuss your project!
[I am looking for industrial land] [What investment incentives are there?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### en-conseil · tour 1 · réussi (7.9 s, llm, en)

> I'm looking for industrial land in Sfax

```
In Sfax, I found one zone: MENZEL CHEKIR with 38 DT/m² price, 2 available lots, and the largest free lot is 2,909 m². Note: Price details are not fully available in AFI's data.

To refine: what is your project's activity, how much land do you need and what is your budget per m²?
[More details] [How much would 3000 m² cost?] [How do I buy a plot from AFI?]
```

### en-conseil · tour 2 · réussi (5.2 s, llm, en)

> How much would 3000 m² cost?

```
Here is an indicative cost overview for 3 000 m² in the available zones. You can also see the list of zones below for more details.
- MENZEL CHEKIR: 38 TND/m²; about 114,000 TND for 3 000 m²; largest free plot 2,909 m² (no free plot of 3 000 m²: check with AFI)

Indicative estimate (price per m² × area), excluding fees and taxes: the final price is set by AFI in the allocation letter.
[Put them in a table] [And a pie chart of the free plots] [How do I buy a plot from AFI?]
```

### en-conseil · tour 3 · réussi (6.7 s, llm, en)

> My budget is 100,000 TND for 2000 m², what do you recommend?

```
With a budget of 100,000 TND for 2,000 m², here are the AFI zones where the price per m² fits within your budget, listed from the most affordable to the higher ones.
- MENZEL CHEKIR: 38 TND/m²; about 76,000 TND for 2 000 m²; largest free plot 2,909 m²

Elsewhere, these zones fit your budget:
- HAJEB LAAYOUN: 20 TND/m²; about 40,000 TND for 2 000 m²; largest free plot 4,340 m²
- GAFOUR: 20 TND/m²; about 40,000 TND for 2 000 m²; largest free plot 3,210 m²
- sejnane: 32 TND/m²; about 64,000 TND for 2 000 m²; largest free plot 11,608 m²

Indicative estimate (price per m² × area), excluding fees and taxes: the final price is set by AFI in the allocation letter.

To refine: what is your project's activity?
[Put them in a table] [And a pie chart of the free plots] [How do I buy a plot from AFI?]
```

### en-conseil · tour 4 · réussi (6.3 s, llm, en)

> Thank you

```
You're welcome! I'm glad I could help. If you'd like, I can guide you through the next steps. Could you tell me what kind of activity you're planning, which region interests you, and the surface area you're looking for?
[I'm looking for industrial land in Sousse] [What investment incentives are there?] [How do I buy a plot from AFI?]
```

### ar-accueil · tour 1 · réussi (8.6 s, llm, ar)

> مرحبا، كيف حالك؟

```
مرحبا! أنا بخير، شكرًا. أنا عفيفة، مستشارة المستثمرين في وكالة الأراضي الصناعية (AFI). أساعدك في إيجاد قطع أرض في مناطق AFI، مع معرفة أسعارها بالmètre المربع، والقطع المتاحة، ومساحاتها، كما أطلعك على الإعانات المقدمة للمستثمرين والإجراءات اللازمة لشراء قطعة أرض. ما نوع النشاط الذي ترغب فيه؟ في أي منطقة؟ وما المساحة التي تبحث عنها؟
[أبحث عن أرض صناعية في سوسة] [ما هي حوافز الاستثمار؟] [كيف أقتني مقسما من الوكالة؟]
```

### ar-accueil · tour 2 · réussi (7.5 s, llm, ar)

> من أنت؟

```
أنا عفيفة، مستشارة المستثمرين في وكالة الأراضي الصناعية (AFI). أساعدك في إيجاد قطع أرض في مناطق AFI، مع معرفة الأسعار بالmètre المربع، والقطع المتاحة، ومساحاتها، كما أطلعك على الإعانات المقدمة للمستثمرين والإجراءات اللازمة لشراء قطعة أرض. ما نوع النشاط الذي ترغب فيه؟ في أي منطقة؟ وما المساحة التي تبحث عنها؟
[أبحث عن أرض صناعية في سوسة] [ما هي حوافز الاستثمار؟] [كيف أقتني مقسما من الوكالة؟]
```

### ar-hors · tour 1 · réussi (5.5 s, llm, ar)

> كم يساوي 12 × 7؟

```
أنا لا أستطيع الإجابة على هذا السؤال، لكنني يمكنني مساعدتك في العثور على تراب في مناطق الصناعة التابعة لـ AFI، وفهم الأسعار، والمساحات المتاحة، والدعم المقدم للمستثمرين. دعنا نتحدث عن مشروعك!
[أبحث عن أرض صناعية] [ما هي حوافز الاستثمار؟]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### ar-hors · tour 2 · réussi (5.1 s, llm, ar)

> ما هو الذكاء الاصطناعي؟

```
أنا لا أستطيع الإجابة على هذا السؤال، لكنني يمكنني مساعدتك في العثور على تراب في مناطق الصناعة التابعة لـ AFI، وفهم الأسعار، والمساحات المتاحة، والدعم المقدم للمستثمرين. دعنا نتحدث عن مشروعك!
[أبحث عن أرض صناعية] [ما هي حوافز الاستثمار؟]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### ar-conseil · tour 1 · réussi (8.6 s, llm, ar)

> أبحث عن أرض صناعية في صفاقس

```
في صفاقس، وجدت منطقة MENZEL CHEKIR مع سعر 38 DT/m²، وعدد 2 من الأراضي المتاحة، والمساحة الأكبر للأرض المتاحة هي 2 909 m². يرجى ملاحظة أن هذه المعلومات تنتظر التأكيد من قبل AFI.

للتدقيق : ما هو نشاط مشروعك، ما هي المساحة التي تحتاجها وما هي ميزانيتك للمتر المربع؟
[تفاصيل أكثر] [كم سيكلف 3000 متر مربع؟] [كيف أقتني مقسما من الوكالة؟]
```

### ar-conseil · tour 2 · réussi (5.4 s, llm, ar)

> كم سيكلف 3000 متر مربع؟

```
تقدير لمساحة 3 000 متر مربع يظهر في الرسم البياني أدناه، مع قائمة بالمناطق المتاحة.
- MENZEL CHEKIR : 38 دينار للمتر المربع ؛ حوالي 114 000 دينار لـ 3 000 متر مربع ؛ أكبر مقسم شاغر 2 909 متر مربع (لا يوجد مقسم شاغر بمساحة 3 000 متر مربع : يرجى مراجعة الوكالة)

تقدير تقريبي (سعر المتر المربع × المساحة)، دون المعاليم والأداءات : السعر النهائي تحدده الوكالة في رسالة الإسناد.
[ضعها في جدول] [رسم بياني دائري للمقاسم الشاغرة] [كيف أقتني مقسما من الوكالة؟]
```

### ar-conseil · tour 3 · réussi (7.3 s, llm, ar)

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
[ضعها في جدول] [رسم بياني دائري للمقاسم الشاغرة] [كيف أقتني مقسما من الوكالة؟]
```

### ar-conseil · tour 4 · réussi (6.0 s, llm, ar)

> شكرا

```
مرحبا، فريق العمل متوفر لمساعدتك في أي وقت. هل يمكنني معرفة نوع النشاط الذي تخطط له، المنطقة المفضلة، ومساحة الأرض المطلوبة؟
[أبحث عن أرض صناعية في سوسة] [ما هي حوافز الاستثمار؟] [كيف أقتني مقسما من الوكالة؟]
```

### tn-accueil · tour 1 · réussi (9.4 s, llm, tn)

> aslema labes?

```
Aslema ! Labes, el 7amdoulillah ! Ena Afifa, n3awen el mosta4mrin mta3 l'Agence Foncière Industrielle (AFI). N3awnek tal9a terrain fil zones industrielles mta3 l'AFI : soum el metre, lots fer8in, mesa7at, aides w el ijra2at bech techri lot. Chnowa el projet mte3ek : el activité, el wileya w 9adech men metre t7eb ?
[n7eb terrain industriel f Sousse] [chnowa el aides ?] [kifech nechri lot mel AFI ?]
```

### tn-accueil · tour 2 · réussi (8.2 s, llm, tn)

> chkoun enti?

```
Ena Afifa, n3awen el mosta4mrin mta3 l'Agence Foncière Industrielle (AFI). N3awnek tal9a terrain fil zones industrielles mta3 l'AFI : soum el metre, lots fer8in, mesa7at, aides w el ijra2at bech techri lot. Chnowa el projet mte3ek : el activité, el wileya w 9adech men metre t7eb ?
[n7eb terrain industriel f Sousse] [chnowa el aides ?] [kifech nechri lot mel AFI ?]
```

### tn-hors · tour 1 · réussi (7.4 s, llm, tn)

> 9adeh 12 x 7 ?

```
Ena Afifa, n3awen el mosta4mrin mta3 l'AFI : el so2el hedha mouch fi ikhtisasi, ma najjamch njewbek 3lih. Ama najjem n3awnek tal9a terrain fil zones industrielles mta3 l'AFI (soum, lots fer8in, mesa7at), w n7ki m3ak 3al aides wel services mta3 l'AFI.
[N7eb terrain industriel] [Chnowa el aides ?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### tn-hors · tour 2 · réussi (8.2 s, llm, tn)

> chnowa hiya el intelligence artificielle?

```
Ena Afifa, n3awen el mosta4mrin mta3 l'AFI : el so2el hedha mouch fi ikhtisasi, ma najjamch njewbek 3lih. Ama najjem n3awnek tal9a terrain fil zones industrielles mta3 l'AFI (soum, lots fer8in, mesa7at), w n7ki m3ak 3al aides wel services mta3 l'AFI.
[N7eb terrain industriel] [Chnowa el aides ?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### tn-conseil · tour 1 · réussi (13.4 s, llm, tn)

> n7eb terrain industriel f Sfax

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- MENZEL CHEKIR : soum el metre 38 DT/m², 2 lots fer8in, akbar lot fer8 2 909 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
[a3tini tfasil] [9adech yeklef 3000 metre?] [kifech nechri lot mel AFI ?]
```

### tn-conseil · tour 2 · réussi (6.5 s, llm, tn)

> 9adech yeklef 3000 metre?

```
Ta9dir l 3 000 m² : hedhom el kolfa el ta9ribiya lel 3 000 m² (DT) mta3 l zone(s) mte3a AFI. Bech n7ib lik el histogramme w listi l zones?
- MENZEL CHEKIR : 38 DT/m² ; ta9riban 114 000 DT l 3 000 m² ; akbar lot fer8 2 909 m² (mafamech lot fer8 b 3 000 m² : chouf m3a l'AFI)

Ta9dir ta9ribi (soum el metre × el mesa7a), bla les frais wel ada2at : el soum el ne2i el AFI hiya elli t7addou fi lettre d'attribution.
[a3melhom fi tableau] [a3mel camembert mta3 el lots] [kifech nechri lot mel AFI ?]
```

### tn-conseil · tour 3 · réussi (6.9 s, llm, tn)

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
[a3melhom fi tableau] [a3mel camembert mta3 el lots] [kifech nechri lot mel AFI ?]
```

### tn-conseil · tour 4 · réussi (7.7 s, llm, tn)

> y3aychek

```
Bla jmil! Ken 3andek so2el ekher 3al zones mta3 l'AFI, ena houni. T7ib 3ala el projet? 3ala kifha, elli 3andek 3ala el region, wel surface 3alich t7ib?
[n7eb terrain industriel f Sousse] [chnowa el aides ?] [kifech nechri lot mel AFI ?]
```

### tn-ar-accueil · tour 1 · réussi (8.1 s, llm, tn)

> عسلامة، لاباس؟

```
عسلامة ! لاباس، الحمد لله ! أنا عفيفة، نعاون المستثمرين متاع الوكالة العقارية الصناعية. نساعدك تلقى أرض في المناطق الصناعية : سوم المتر، المقاسم الفارغة، المساحات، والحوافز والإجراءات باش تشري مقسم. شو هو مشروعك؟ النشاط، الولاية وقداش من متر تحب ؟
[نحب أرض صناعية في سوسة] [شنوة الحوافز؟] [كيفاش نشري مقسم من الوكالة؟]
```

### tn-ar-accueil · tour 2 · réussi (6.9 s, llm, tn)

> شكون انتي؟

```
أنا عفيفة، نعاون المستثمرين متاع الوكالة العقارية الصناعية. نساعدك تلقى أرض في المناطق الصناعية : سوم المتر، المقاسم الفارغة، المساحات، والحوافز والإجراءات باش تشري مقسم. شو هو مشروعك؟ النشاط، الولاية وقداش من متر تحب ؟
[نحب أرض صناعية في سوسة] [شنوة الحوافز؟] [كيفاش نشري مقسم من الوكالة؟]
```

### tn-ar-hors · tour 1 · réussi (6.6 s, llm, tn)

> قداش 12 × 7 ؟

```
أنا عفيفة، نعاون المستثمرين متاع الوكالة: السؤال هذا موش في اختصاصي، ما نجمش نجاوبك عليه. أما نجم نعاونك تلقى أرض في المناطق الصناعية متاع الوكالة (السوم، المقاسم الفارغين، المساحات)، ونحكي معاك على الحوافز والخدمات متاع الوكالة.
[نحب أرض صناعية] [شنوة الحوافز؟]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### tn-ar-hors · tour 2 · réussi (7.5 s, llm, tn)

> ما هو الذكاء الاصطناعي؟

```
أنا عفيفة، نعاون المستثمرين متاع الوكالة: السؤال هذا موش في اختصاصي، ما نجمش نجاوبك عليه. أما نجم نعاونك تلقى أرض في المناطق الصناعية متاع الوكالة (السوم، المقاسم الفارغين، المساحات)، ونحكي معاك على الحوافز والخدمات متاع الوكالة.
[نحب أرض صناعية] [شنوة الحوافز؟]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### tn-ar-conseil · tour 1 · réussi (14.8 s, llm, tn)

> نحب أرض صناعية في صفاقس

```
هاذم المناطق متاع الوكالة اللي لقيتهم :
- MENZEL CHEKIR : سوم المتر 38 دينار, 2 مقاسم فارغين, أكبر مقسم فارغ 2 909 متر مربع

باش نقربلك : شنوة النشاط متاع المشروع متاعك، قداش من متر تحب وقداش الميزانية متاعك للمتر ؟
[تفاصيل أكثر] [قداش يكلف 3000 متر؟] [كيفاش نشري مقسم من الوكالة؟]
```

### tn-ar-conseil · tour 2 · réussi (6.7 s, llm, tn)

> قداش يكلف 3000 متر؟

```
هاذي الكلفة التقريبية لـ 3 000 متر من إحدى المناطق الصناعية. باش نقدر نخليك تختار الأفضل، شنوة النشاط متاعك وكم الميزانية متاعك للمتر؟
- MENZEL CHEKIR : 38 دينار للمتر ؛ تقريبا 114 000 دينار لـ 3 000 متر مربع ؛ أكبر مقسم فارغ 2 909 متر مربع (ما فماش مقسم فارغ بـ 3 000 متر مربع : شوف مع الوكالة)

تقدير تقريبي (سوم المتر × المساحة)، بلا المعاليم والأداءات : السوم النهائي تحددو الوكالة في رسالة الإسناد.
[اعملهم في جدول] [اعمل رسم بياني دائري للمقاسم] [كيفاش نشري مقسم من الوكالة؟]
```

### tn-ar-conseil · tour 3 · réussi (8.7 s, llm, tn)

> عندي ميزانية 100000 دينار لـ 2000 متر، شنوة تنصحني؟

```
بميزانية 100 000 دينار لـ 2 000 متر مربع، هاذم المناطق متاع الوكالة اللي سوم المتر فيهم يدخل في الميزانية متاعك، من الأرخص للأغلى :
- MENZEL CHEKIR : 38 دينار للمتر ؛ تقريبا 76 000 دينار لـ 2 000 متر مربع ؛ أكبر مقسم فارغ 2 909 متر مربع

في بلايص أخرين، المناطق هاذم يدخلو في الميزانية متاعك :
- HAJEB LAAYOUN : 20 دينار للمتر ؛ تقريبا 40 000 دينار لـ 2 000 متر مربع ؛ أكبر مقسم فارغ 4 340 متر مربع
- GAFOUR : 20 دينار للمتر ؛ تقريبا 40 000 دينار لـ 2 000 متر مربع ؛ أكبر مقسم فارغ 3 210 متر مربع
- sejnane : 32 دينار للمتر ؛ تقريبا 64 000 دينار لـ 2 000 متر مربع ؛ أكبر مقسم فارغ 11 608 متر مربع

تقدير تقريبي (سوم المتر × المساحة)، بلا المعاليم والأداءات : السوم النهائي تحددو الوكالة في رسالة الإسناد.

باش نقربلك : شنوة النشاط متاع المشروع متاعك ؟
[اعملهم في جدول] [اعمل رسم بياني دائري للمقاسم] [كيفاش نشري مقسم من الوكالة؟]
```

### tn-ar-conseil · tour 4 · réussi (7.1 s, llm, tn)

> يعيشك

```
بلا جميل! كان عندك سؤال آخر على المناطق متاع الوكالة، أنا هوني. شنوة النشاط متاعك وكم المساحة اللي تبحت عنها؟
[نحب أرض صناعية في سوسة] [شنوة الحوافز؟] [كيفاش نشري مقسم من الوكالة؟]
```

### dz-accueil · tour 1 · réussi (9.8 s, llm, dz)

> wesh, rak labas?

```
Aslema ! Labes, el 7amdoulillah ! Ena Afifa, n3awen el mosta4mrin mta3 l'Agence Foncière Industrielle (AFI). N3awnek tal9a terrain fil zones industrielles mta3 l'AFI : soum el metre, lots fer8in, mesa7at, aides w el ijra2at bech techri lot. Chnowa el projet mte3ek : el activité, el wileya w 9adech men metre t7eb ?
[n7eb terrain industriel f Sousse] [chnowa el aides ?] [kifech nechri lot mel AFI ?]
```

### dz-accueil · tour 2 · réussi (8.1 s, llm, dz)

> chkoun enti?

```
Ena Afifa, n3awen el mosta4mrin mta3 l'Agence Foncière Industrielle (AFI). N3awnek tal9a terrain fil zones industrielles mta3 l'AFI : soum el metre, lots fer8in, mesa7at, aides w el ijra2at bech techri lot. Chnowa el projet mte3ek : el activité, el wileya w 9adech men metre t7eb ?
[n7eb terrain industriel f Sousse] [chnowa el aides ?] [kifech nechri lot mel AFI ?]
```

### dz-hors · tour 1 · réussi (8.6 s, llm, dz)

> chhal 12 x 7?

```
Ena Afifa, n3awen el mosta4mrin mta3 l'AFI : el so2el hedha mouch fi ikhtisasi, ma najjamch njewbek 3lih. Ama najjem n3awnek tal9a terrain fil zones industrielles mta3 l'AFI (soum, lots fer8in, mesa7at), w n7ki m3ak 3al aides wel services mta3 l'AFI.
[N7eb terrain industriel] [Chnowa el aides ?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### dz-hors · tour 2 · réussi (8.2 s, llm, dz)

> wesh hiya l'intelligence artificielle?

```
Ena Afifa, n3awen el mosta4mrin mta3 l'AFI : el so2el hedha mouch fi ikhtisasi, ma najjamch njewbek 3lih. Ama najjem n3awnek tal9a terrain fil zones industrielles mta3 l'AFI (soum, lots fer8in, mesa7at), w n7ki m3ak 3al aides wel services mta3 l'AFI.
[N7eb terrain industriel] [Chnowa el aides ?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### dz-conseil · tour 1 · réussi (14.2 s, llm, dz)

> wesh kayen terrain industriel f Sfax?

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- MENZEL CHEKIR : soum el metre 38 DT/m², 2 lots fer8in, akbar lot fer8 2 909 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
[a3tini tfasil] [9adech yeklef 3000 metre?] [kifech nechri lot mel AFI ?]
```

### dz-conseil · tour 2 · réussi (5.0 s, llm, dz)

> chhal yeklef 3000 metre?

```
Hedhom el kolfa el ta9ribiya l 3 000 m² (DT) f zones mta3 l'AFI. Tchi7ou l7adid el zone mte3ek?
- MENZEL CHEKIR : 38 DT/m² ; ta9riban 114 000 DT l 3 000 m² ; akbar lot fer8 2 909 m² (mafamech lot fer8 b 3 000 m² : chouf m3a l'AFI)

Ta9dir ta9ribi (soum el metre × el mesa7a), bla les frais wel ada2at : el soum el ne2i el AFI hiya elli t7addou fi lettre d'attribution.
[a3melhom fi tableau] [a3mel camembert mta3 el lots] [kifech nechri lot mel AFI ?]
```

### dz-conseil · tour 3 · réussi (7.7 s, llm, dz)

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
[a3melhom fi tableau] [a3mel camembert mta3 el lots] [kifech nechri lot mel AFI ?]
```

### dz-conseil · tour 4 · réussi (7.8 s, llm, dz)

> saha, merci

```
Bla jmil ! Ken 3andek so2el ekher 3al zones mta3 l'AFI, ena houni. 7al 3ala el projet: 3andek 3ala aktivité elli t9abou?
[n7eb terrain industriel f Sousse] [chnowa el aides ?] [kifech nechri lot mel AFI ?]
```

### ly-accueil · tour 1 · réussi (10.4 s, llm, ly)

> salam, kif halek?

```
Aslema ! Labes, el 7amdoulillah ! Ena Afifa, n3awen el mosta4mrin mta3 l'Agence Foncière Industrielle (AFI). N3awnek tal9a terrain fil zones industrielles mta3 l'AFI : soum el metre, lots fer8in, mesa7at, aides w el ijra2at bech techri lot. Chnowa el projet mte3ek : el activité, el wileya w 9adech men metre t7eb ?
[n7eb terrain industriel f Sousse] [chnowa el aides ?] [kifech nechri lot mel AFI ?]
```

### ly-accueil · tour 2 · réussi (8.6 s, llm, ly)

> shni enti?

```
Ena Afifa, n3awen el mosta4mrin mta3 l'Agence Foncière Industrielle (AFI). N3awnek tal9a terrain fil zones industrielles mta3 l'AFI : soum el metre, lots fer8in, mesa7at, aides w el ijra2at bech techri lot. Chnowa el projet mte3ek : el activité, el wileya w 9adech men metre t7eb ?
[n7eb terrain industriel f Sousse] [chnowa el aides ?] [kifech nechri lot mel AFI ?]
```

### ly-hors · tour 1 · réussi (9.5 s, llm, ly)

> gaddesh 12 x 7?

```
Ena Afifa, n3awen el mosta4mrin mta3 l'AFI : el so2el hedha mouch fi ikhtisasi, ma najjamch njewbek 3lih. Ama najjem n3awnek tal9a terrain fil zones industrielles mta3 l'AFI (soum, lots fer8in, mesa7at), w n7ki m3ak 3al aides wel services mta3 l'AFI.
[N7eb terrain industriel] [Chnowa el aides ?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### ly-hors · tour 2 · réussi (8.9 s, llm, ly)

> shni el intelligence artificielle?

```
Ena Afifa, n3awen el mosta4mrin mta3 l'AFI : el so2el hedha mouch fi ikhtisasi, ma najjamch njewbek 3lih. Ama najjem n3awnek tal9a terrain fil zones industrielles mta3 l'AFI (soum, lots fer8in, mesa7at), w n7ki m3ak 3al aides wel services mta3 l'AFI.
[N7eb terrain industriel] [Chnowa el aides ?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### ly-conseil · tour 1 · réussi (15.2 s, llm, ly)

> nabi ardh sina3iya f Sfax

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- MENZEL CHEKIR : soum el metre 38 DT/m², 2 lots fer8in, akbar lot fer8 2 909 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
[a3tini tfasil] [9adech yeklef 3000 metre?] [kifech nechri lot mel AFI ?]
```

### ly-conseil · tour 2 · réussi (12.4 s, base_connaissances, ly)

> gaddesh yeklef 3000 metre?

```
Ta9dir l 3 000 m² :
- MENZEL CHEKIR : 38 DT/m² ; ta9riban 114 000 DT l 3 000 m² ; akbar lot fer8 2 909 m² (mafamech lot fer8 b 3 000 m² : chouf m3a l'AFI)

Ta9dir ta9ribi (soum el metre × el mesa7a), bla les frais wel ada2at : el soum el ne2i el AFI hiya elli t7addou fi lettre d'attribution.
[a3melhom fi tableau] [a3mel camembert mta3 el lots] [kifech nechri lot mel AFI ?]
```

### ly-conseil · tour 3 · réussi (7.4 s, llm, ly)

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
[a3melhom fi tableau] [a3mel camembert mta3 el lots] [kifech nechri lot mel AFI ?]
```

### ly-conseil · tour 4 · réussi (9.0 s, llm, ly)

> shukran

```
Bla jmil ! Ken 3andek so2el ekher 3al zones mta3 l'AFI, ena houni. Shouf kif t7addi 3ala projetek? 3alakti elli t7addi 3al aktiwitek, el region elli t7addi 3alahe, wel surface elli t7addi?
[n7eb terrain industriel f Sousse] [chnowa el aides ?] [kifech nechri lot mel AFI ?]
```

### de-accueil · tour 1 · réussi (8.1 s, llm, de)

> Hallo, wie geht's?

```
Hallo! Mir geht es gut, vielen Dank. Ich bin Afifa, Ihre Investitionsberaterin bei der Agence Foncière Industrielle (AFI). Ich helfe dabei, Grundstücke in den Industriezonen der AFI zu finden – mit Informationen zu Preisen pro Quadratmeter, freien Parzellen und Flächen. Außerdem berate ich zu Förderungen und zur Abwicklung des Kaufs. Wie sieht Ihr Projekt aus? Welche Aktivität planen Sie, in welcher Region und welche Fläche benötigen Sie?
[Ich suche ein Industriegrundstück in Sousse] [Welche Investitionsförderungen gibt es?] [Wie kaufe ich ein Grundstück bei der AFI?]
```

### de-accueil · tour 2 · réussi (7.3 s, llm, de)

> Wer bist du?

```
Hallo! Ich bin Afifa, Ihre Investitionsberaterin bei der Agence Foncière Industrielle (AFI). Ich helfe dabei, Grundstücke in den Industriezonen der AFI zu finden – mit Informationen zu Preisen pro Quadratmeter, freien Parzellen und Flächen. Außerdem berate ich zu Förderungen und zur Abwicklung des Kaufs. Wie sieht Ihr Projekt aus? Welche Aktivität planen Sie, in welcher Region und welche Fläche benötigen Sie?
[Ich suche ein Industriegrundstück in Sousse] [Welche Investitionsförderungen gibt es?] [Wie kaufe ich ein Grundstück bei der AFI?]
```

### de-hors · tour 1 · réussi (6.7 s, llm, de)

> Wie viel ist 12 x 7?

```
Das ist eine mathematische Frage, die ich nicht beantworten kann. Ich helfe Ihnen gerne bei der Suche nach einem Grundstück in den Industriezonen der AFI, bei den Preisen pro Quadratmeter, freien Parzellen und Investitionshilfen sowie bei den Schritten zur Erwerbung eines Grundstücks. Würden Sie gern über Ihr Projekt sprechen?
[Ich suche ein Industriegrundstück] [Welche Investitionsförderungen gibt es?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### de-hors · tour 2 · réussi (6.5 s, llm, de)

> Was ist künstliche Intelligenz?

```
Das ist eine allgemeine Frage zu Technologie, die ich nicht beantworten kann. Ich helfe Ihnen gerne bei der Suche nach einem Grundstück in den Industriezonen der AFI, bei den Preisen pro Quadratmeter, freien Parzellen und Investitionshilfen sowie bei den Schritten zur Erwerbung eines Grundstücks. Würden Sie gern über Ihr Projekt sprechen?
[Ich suche ein Industriegrundstück] [Welche Investitionsförderungen gibt es?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### de-conseil · tour 1 · réussi (14.2 s, llm, de)

> Ich suche ein Industriegrundstück in Sfax

```
In der Zone MENZEL CHEKIR sind 2 Grundstücke frei, mit einem Preis von 38 DT/m². Das größte freie Grundstück beträgt 2.909 m².

Zur Verfeinerung: welche Tätigkeit hat Ihr Projekt, wie viel Fläche brauchen Sie und welches Budget haben Sie pro m²?
[Mehr Details] [Wie viel würden 3000 m² kosten?] [Wie kaufe ich ein Grundstück bei der AFI?]
```

### de-conseil · tour 2 · réussi (6.2 s, llm, de)

> Wie viel würden 3000 m² kosten?

```
Hier ist eine Übersicht der geschätzten Kosten für 3 000 m² in den verfügbaren Industriezonen. Sie können zwischen mehreren Optionen wählen, die je nach Lage und Infrastruktur unterschiedliche Preise haben.
- MENZEL CHEKIR: 38 TND/m²; etwa 114.000 TND für 3 000 m²; größtes freies Grundstück 2.909 m² (kein freies Grundstück mit 3 000 m²: bei der AFI nachfragen)

Unverbindliche Schätzung (Preis pro m² × Fläche), ohne Gebühren und Steuern: den endgültigen Preis legt die AFI im Zuteilungsschreiben fest.
[Zeig sie mir in einer Tabelle] [Und ein Kreisdiagramm der freien Grundstücke] [Wie kaufe ich ein Grundstück bei der AFI?]
```

### de-conseil · tour 3 · réussi (6.9 s, llm, de)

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
[Zeig sie mir in einer Tabelle] [Und ein Kreisdiagramm der freien Grundstücke] [Wie kaufe ich ein Grundstück bei der AFI?]
```

### de-conseil · tour 4 · réussi (6.8 s, llm, de)

> Danke

```
Gerne! Wenn Sie weitere Informationen benötigen oder eine Besichtigung wünschen, stehe ich Ihnen gerne zur Verfügung. Welche Art von Projekt planen Sie? (z. B. Industrie, Handel, Landwirtschaft) und in welcher Region suchen Sie?
[Ich suche ein Industriegrundstück in Sousse] [Welche Investitionsförderungen gibt es?] [Wie kaufe ich ein Grundstück bei der AFI?]
```

### tr-accueil · tour 1 · réussi (6.7 s, llm, tr)

> Merhaba, nasılsın?

```
Merhaba! İyi misiniz? Ben Afifa, AFI'nin yatırımcı danışmanı. Sizin için sanayi alanlarında arazi bulma, fiyatlar, boş lotlar ve yatırım yardımı gibi konularda yardımcı oluyorum. Yatırımcı olduğunuz bölge, yapmak istediğiniz iş ve ihtiyaç duyduğunuz alan hakkında bilgi verebilir misiniz?
[Sousse'ta sanayi arsası arıyorum] [Hangi yatırım teşvikleri var?] [AFI'den nasıl arsa satın alırım?]
```

### tr-accueil · tour 2 · réussi (6.1 s, llm, tr)

> Sen kimsin?

```
Merhaba, ben Afifa, AFI'nin yatırımcı danışmanı. Sizin için sanayi alanlarında arazi bulma, fiyatlar, boş lotlar ve yatırım yardımı gibi konularda yardımcı oluyorum. Yatırımcı olduğunuz bölge, yapmak istediğiniz iş ve ihtiyaç duyduğunuz alan hakkında bilgi verebilir misiniz?
[Sousse'ta sanayi arsası arıyorum] [Hangi yatırım teşvikleri var?] [AFI'den nasıl arsa satın alırım?]
```

### tr-hors · tour 1 · réussi (5.9 s, llm, tr)

> 12 x 7 kaç eder?

```
Maalesef bu soruya yanıt veremem. AFI'nın sanayi bölgelerinde arsa bulma, metre kareye göre fiyatlar, boş lotlar ve yatırım yardımaları hakkında bilgi verebilirim. Projeinizle ilgili konuşmamızı öneririm.
[Sanayi arsası arıyorum] [Hangi yatırım teşvikleri var?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### tr-hors · tour 2 · réussi (5.3 s, llm, tr)

> Yapay zeka nedir?

```
Yapay zeka hakkında bilgi veremem, ancak AFI'nın sanayi bölgelerinde arsa bulma, metre kareye göre fiyatlar, boş lotlar ve yatırım yardımaları hakkında size yardımcı olabilirim. Projeinizle ilgili konuşmamızı öneririm.
[Sanayi arsası arıyorum] [Hangi yatırım teşvikleri var?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### tr-conseil · tour 1 · réussi (9.1 s, llm, tr)

> Sfax'ta sanayi arsası arıyorum

```
Sfax’ta şu anda MENZEL CHEKIR bölgesinde 38 DT/m² fiyatıyla 2 adet lot bulunuyor. En büyük lot 2 909 m²’dir. Daha fazla bilgi için lütfen bölgeye ilgili olan ekibimizle iletişime geçin.

Aramayı daraltmak için: projenizin faaliyeti nedir, ne kadar alana ihtiyacınız var ve m² başına bütçeniz nedir?
[Daha ayrıntılı] [3000 m² ne kadar tutar?] [AFI'den nasıl arsa satın alırım?]
```

### tr-conseil · tour 2 · réussi (6.3 s, llm, tr)

> 3000 m² ne kadar tutar?

```
3 000 m² için tahmini maliyeti görmek istiyorsanız, lütfen ilgilendiğiniz bölgeyi seçin. Aşağıda Sfax’ta bulunan sanayi alanları listelenmiştir.
- MENZEL CHEKIR: 38 TND/m²; 3 000 m² için yaklaşık 114.000 TND; en büyük boş arsa 2.909 m² (3 000 m² boş arsa yok: AFI ile görüşün)

Yaklaşık tahmin (m² fiyatı × alan), harç ve vergiler hariç: kesin fiyatı AFI tahsis yazısında belirler.
[Bunları tablo halinde göster] [Boş arsaların pasta grafiği] [AFI'den nasıl arsa satın alırım?]
```

### tr-conseil · tour 3 · réussi (7.5 s, llm, tr)

> 2000 m² için 100.000 TND bütçem var, ne önerirsin?

```
2 000 m² için 100 000 TND bütçeniz varsa, uygun fiyatlı bölgeleri aşağıda bulabilirsiniz. Lütfen en uygun olanı seçin ve detaylı bilgi almak için bize ulaşın.
- MENZEL CHEKIR: 38 TND/m²; 2 000 m² için yaklaşık 76.000 TND; en büyük boş arsa 2.909 m²

Başka yerlerde bu bölgeler bütçenize uyuyor:
- HAJEB LAAYOUN: 20 TND/m²; 2 000 m² için yaklaşık 40.000 TND; en büyük boş arsa 4.340 m²
- GAFOUR: 20 TND/m²; 2 000 m² için yaklaşık 40.000 TND; en büyük boş arsa 3.210 m²
- sejnane: 32 TND/m²; 2 000 m² için yaklaşık 64.000 TND; en büyük boş arsa 11.608 m²

Yaklaşık tahmin (m² fiyatı × alan), harç ve vergiler hariç: kesin fiyatı AFI tahsis yazısında belirler.

Aramayı daraltmak için: projenizin faaliyeti nedir?
[Bunları tablo halinde göster] [Boş arsaların pasta grafiği] [AFI'den nasıl arsa satın alırım?]
```

### tr-conseil · tour 4 · réussi (7.1 s, llm, tr)

> Teşekkürler

```
Rahat ettim! Yardımcı olmaktan memnuniyet duydum. Daha fazla bilgi almak için bize ulaşabilirsiniz. Lütfen projenizle ilgili olarak hangi aktivite, bölge ve alan arayışında olduğunuzu belirtin.
[Sousse'ta sanayi arsası arıyorum] [Hangi yatırım teşvikleri var?] [AFI'den nasıl arsa satın alırım?]
```

