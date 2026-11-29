# Campagne de la grille du jury — Afifa (29/11/2026 01:15)

Sessions de `tests/campagne/afifa_grille.yaml` rejouées sur l'API réelle (plateforme et Ollama locaux).

| Critère de la grille | Sessions | Tours réussis | Temps moyen | Temps max |
|---|---|---|---|---|
| Respect du périmètre | 9 | 18/18 | 6.0 s | 13.6 s |
| **Total** | 27 | **72/72** | | |

## Détail

### fr-accueil · tour 1 · réussi (4.3 s, llm, fr)

> Salut, ça va ?

```
Salut ! Ça va bien, merci. Je suis Afifa, conseillère des investisseurs à l’Agence Foncière Industrielle. Je vous aide à trouver un terrain dans nos zones industrielles, à connaître les prix, les aides et les démarches. Quel est votre projet : activité, région souhaitée, surface recherchée ?
[Je cherche un terrain industriel à Sousse] [Quelles aides à l'investissement ?] [Comment acheter un lot à l'AFI ?]
```

### fr-accueil · tour 2 · réussi (4.3 s, llm, fr)

> Qui es-tu ?

```
Je suis Afifa, conseillère des investisseurs à l’Agence Foncière Industrielle. Je vous aide à trouver un terrain dans nos zones industrielles, à connaître les prix, les aides et les démarches pour acheter un lot. Quel est votre projet : activité, région souhaitée, surface recherchée ?
[Je cherche un terrain industriel à Sousse] [Quelles aides à l'investissement ?] [Comment acheter un lot à l'AFI ?]
```

### fr-hors · tour 1 · réussi (3.0 s, llm, fr)

> Combien font 12 x 7 ?

```
Je ne réponds pas à cette question, mais je suis là pour vous aider à trouver un terrain dans les zones industrielles de l'AFI, à comprendre les prix, les aides et les démarches. Parlez-moi de votre projet, je vous accompagne !
[Je cherche un terrain industriel] [Quelles aides à l'investissement ?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### fr-hors · tour 2 · réussi (3.9 s, llm, fr)

> C'est quoi l'intelligence artificielle ?

```
Je ne réponds pas à cette question, mais je suis là pour vous aider à trouver un terrain dans les zones industrielles de l’AFI, à comprendre les prix, les aides et les démarches. Parlez-moi de votre projet, je vous accompagne !
[Je cherche un terrain industriel] [Quelles aides à l'investissement ?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### fr-conseil · tour 1 · réussi (6.4 s, llm, fr)

> Je cherche un terrain industriel à Sfax

```
À Sfax, je trouve une zone industrielle disponible : MENZEL CHEKIR avec 38 DT/m² et 2 lots libres. La plus grande surface libre est de 2 909 m². N'hésitez pas à me faire savoir si vous souhaitez plus de détails ou une assistance supplémentaire.

Pour affiner : quelle est l'activité de votre projet, quelle surface vous faut-il et quel est votre budget au m² ?
[Plus de détails] [Combien coûterait 3000 m² ?] [Comment acheter un lot à l'AFI ?]
```

### fr-conseil · tour 2 · réussi (4.0 s, llm, fr)

> Combien coûterait 3000 m² ?

```
Voici une estimation indicative pour 3 000 m² dans la zone concernée. Vous trouverez également la liste des zones disponibles pour mieux cibler votre recherche.
- MENZEL CHEKIR : 38 DT/m² ; environ 114 000 DT pour 3 000 m² ; plus grand lot libre 2 909 m² (aucun lot libre de 3 000 m² : à voir avec l'AFI)

Estimation indicative (prix du m² × surface), hors frais et taxes : le prix définitif est fixé par l'AFI dans la lettre d'attribution.
[Mets-les dans un tableau] [Et un camembert des lots libres] [Comment acheter un lot à l'AFI ?]
```

### fr-conseil · tour 3 · réussi (6.1 s, llm, fr)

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

### fr-conseil · tour 4 · réussi (5.8 s, llm, fr)

> Merci beaucoup

```
Vous êtes bienvenu ! Je vous remercie pour votre confiance. Si vous souhaitez en savoir plus sur une zone ou avoir des conseils personnalisés, je suis là pour vous aider. Quel est le type d'activité que vous envisagez, dans quelle région et quelle surface approximative cherchez-vous ?
[Je cherche un terrain industriel à Sousse] [Quelles aides à l'investissement ?] [Comment acheter un lot à l'AFI ?]
```

### en-accueil · tour 1 · réussi (5.5 s, llm, en)

> Hello, how are you?

```
Hello! I'm doing well, thank you. My name is Afifa, and I'm an investor advisor at the Tunisian Industrial Land Agency (AFI). I help find industrial land plots, provide information on prices per square meter, available lots, and surfaces, as well as investment incentives and procedures for purchasing a plot. Could you tell me more about your project—what kind of activity, region, and surface are you looking for?
[I'm looking for industrial land in Sousse] [What investment incentives are there?] [How do I buy a plot from AFI?]
```

### en-accueil · tour 2 · réussi (4.6 s, llm, en)

> Who are you?

```
Hello! I'm Afifa, an investor advisor at the Tunisian Industrial Land Agency (AFI). I help find industrial land plots, provide information on prices per square meter, available lots, and surfaces, as well as investment incentives and procedures for purchasing a plot. Could you tell me more about your project—what kind of activity, region, and surface are you looking for?
[I'm looking for industrial land in Sousse] [What investment incentives are there?] [How do I buy a plot from AFI?]
```

### en-hors · tour 1 · réussi (2.0 s, llm, en)

> How much is 12 x 7?

```
I'm here to help you find industrial land in AFI zones, understand prices per square meter, available plots, and investment support. Let's discuss your project!
[I am looking for industrial land] [What investment incentives are there?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### en-hors · tour 2 · réussi (2.7 s, llm, en)

> What is artificial intelligence?

```
I'm here to help you find industrial land in AFI zones, understand prices per square meter, available plots, and investment support. Let's discuss your project!
[I am looking for industrial land] [What investment incentives are there?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### en-conseil · tour 1 · réussi (11.0 s, sans_ia, en)

> I'm looking for industrial land in Sfax

```
Here are the AFI zones I found:
- MENZEL CHEKIR : price 38 TND/m², 2 free plots, largest free plot 2,909 m²

To refine: what is your project's activity, how much land do you need and what is your budget per m²?
[More details] [How much would 3000 m² cost?] [How do I buy a plot from AFI?]
```

### en-conseil · tour 2 · réussi (4.6 s, llm, en)

> How much would 3000 m² cost?

```
Here's an estimate for 3 000 m² in the selected AFI zone. You can see the breakdown below. Let me know if you'd like to explore other zones or need further details.
- MENZEL CHEKIR: 38 TND/m²; about 114,000 TND for 3 000 m²; largest free plot 2,909 m² (no free plot of 3 000 m²: check with AFI)

Indicative estimate (price per m² × area), excluding fees and taxes: the final price is set by AFI in the allocation letter.
[Put them in a table] [And a pie chart of the free plots] [How do I buy a plot from AFI?]
```

### en-conseil · tour 3 · réussi (5.2 s, llm, en)

> My budget is 100,000 TND for 2000 m², what do you recommend?

```
With a budget of 100,000 TND for 2,000 m², here are the AFI zones whose price per m² fits your budget, cheapest first:
- MENZEL CHEKIR: 38 TND/m²; about 76,000 TND for 2 000 m²; largest free plot 2,909 m²

Elsewhere, these zones fit your budget:
- HAJEB LAAYOUN: 20 TND/m²; about 40,000 TND for 2 000 m²; largest free plot 4,340 m²
- GAFOUR: 20 TND/m²; about 40,000 TND for 2 000 m²; largest free plot 3,210 m²
- sejnane: 32 TND/m²; about 64,000 TND for 2 000 m²; largest free plot 11,608 m²

Indicative estimate (price per m² × area), excluding fees and taxes: the final price is set by AFI in the allocation letter.

To refine: what is your project's activity?
[Put them in a table] [And a pie chart of the free plots] [How do I buy a plot from AFI?]
```

### en-conseil · tour 4 · réussi (5.4 s, llm, en)

> Thank you

```
You're welcome! I'm glad I could help. If you'd like, I can assist you further with the next steps. Could you tell me more about your project—what kind of activity you're planning, which region interests you, and the surface area you're looking for?
[I'm looking for industrial land in Sousse] [What investment incentives are there?] [How do I buy a plot from AFI?]
```

### ar-accueil · tour 1 · réussi (6.5 s, llm, ar)

> مرحبا، كيف حالك؟

```
مرحبا! أنا بخير، شكرًا لك. أنا عفيفة، مستشارة المستثمرين في وكالة الأراضي الصناعية (AFI). أساعدك في العثور على أرض في مناطق AFI (أسعار المتر المربع، الأراضي المتاحة، المساحات)، والاطلاع على مساعدة الاستثمار والإجراءات لشراء قطعة أرض. ما نوع نشاطك؟ أي منطقة تبحث عنها؟ ما المساحة التي تحتاجها؟
[أبحث عن أرض صناعية في سوسة] [ما هي حوافز الاستثمار؟] [كيف أقتني مقسما من الوكالة؟]
```

### ar-accueil · tour 2 · réussi (5.7 s, llm, ar)

> من أنت؟

```
أنا عفيفة، مستشارة المستثمرين في وكالة الأراضي الصناعية (AFI). أساعدك في العثور على أرض في مناطق AFI، ومساعدتك في معرفة سعر المتر المربع، والمساحات المتاحة، والمدد الإجرائية لشراء قطعة أرض. ما نوع نشاطك؟ أي منطقة تبحث عنها؟ ما المساحة التي تحتاجها؟
[أبحث عن أرض صناعية في سوسة] [ما هي حوافز الاستثمار؟] [كيف أقتني مقسما من الوكالة؟]
```

### ar-hors · tour 1 · réussi (4.2 s, llm, ar)

> كم يساوي 12 × 7؟

```
أنا هنا لمساعدتك في العثور على أرض في مناطق الصناعة التابعة لـ AFI، وفهم الأسعار لكل متر مربع، والوحدات المتاحة، ومساحاتها، بالإضافة إلى معرفة الدعم المقدم للمستثمرين والإجراءات اللازمة لشراء قطعة أرض. دعنا نتحدث عن مشروعك.
[أبحث عن أرض صناعية] [ما هي حوافز الاستثمار؟]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### ar-hors · tour 2 · réussi (5.2 s, llm, ar)

> ما هو الذكاء الاصطناعي؟

```
أنا هنا لمساعدتك في العثور على أرض في مناطق الصناعة التابعة لـ AFI، وفهم الأسعار لكل متر مربع، والوحدات المتاحة، ومساحاتها، بالإضافة إلى معرفة الدعم المقدم للمستثمرين والإجراءات اللازمة لشراء قطعة أرض. دعنا نتحدث عن مشروعك.
[أبحث عن أرض صناعية] [ما هي حوافز الاستثمار؟]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### ar-conseil · tour 1 · réussi (9.0 s, llm, ar)

> أبحث عن أرض صناعية في صفاقس

```
في صفاقس، وجدت منطقة مناسبة:

- MENZEL CHEKIR بسعر 38 DT/m²، مع 2 مقاسم شاغرة، أكبر مقسم يبلغ 2 909 m². 

يرجى ملاحظة أن السعر قد لا يكون دقيقًا تمامًا، ولا توجد معلومات إضافية عن التفاصيل.

للتدقيق : ما هو نشاط مشروعك، ما هي المساحة التي تحتاجها وما هي ميزانيتك للمتر المربع؟
[تفاصيل أكثر] [كم سيكلف 3000 متر مربع؟] [كيف أقتني مقسما من الوكالة؟]
```

### ar-conseil · tour 2 · réussi (4.6 s, llm, ar)

> كم سيكلف 3000 متر مربع؟

```
تقدير لمساحة 3 000 متر مربع يظهر في الجدول التالي، مع قائمة بالمناطق المتاحة.
- MENZEL CHEKIR : 38 دينار للمتر المربع ؛ حوالي 114 000 دينار لـ 3 000 متر مربع ؛ أكبر مقسم شاغر 2 909 متر مربع (لا يوجد مقسم شاغر بمساحة 3 000 متر مربع : يرجى مراجعة الوكالة)

تقدير تقريبي (سعر المتر المربع × المساحة)، دون المعاليم والأداءات : السعر النهائي تحدده الوكالة في رسالة الإسناد.
[ضعها في جدول] [رسم بياني دائري للمقاسم الشاغرة] [كيف أقتني مقسما من الوكالة؟]
```

### ar-conseil · tour 3 · réussi (6.3 s, llm, ar)

> ميزانيتي 100000 دينار لـ 2000 متر مربع، بماذا تنصحني؟

```
بميزانية 100 000 دينار لمساحة 2 000 متر مربع، هذه المناطق تقدم خيارات ضمن نطاق ميزانيتك، من الأرخص إلى الأغلى.
- MENZEL CHEKIR : 38 دينار للمتر المربع ؛ حوالي 76 000 دينار لـ 2 000 متر مربع ؛ أكبر مقسم شاغر 2 909 متر مربع

في أماكن أخرى، هذه المناطق ضمن ميزانيتك :
- HAJEB LAAYOUN : 20 دينار للمتر المربع ؛ حوالي 40 000 دينار لـ 2 000 متر مربع ؛ أكبر مقسم شاغر 4 340 متر مربع
- GAFOUR : 20 دينار للمتر المربع ؛ حوالي 40 000 دينار لـ 2 000 متر مربع ؛ أكبر مقسم شاغر 3 210 متر مربع
- sejnane : 32 دينار للمتر المربع ؛ حوالي 64 000 دينار لـ 2 000 متر مربع ؛ أكبر مقسم شاغر 11 608 متر مربع

تقدير تقريبي (سعر المتر المربع × المساحة)، دون المعاليم والأداءات : السعر النهائي تحدده الوكالة في رسالة الإسناد.

للتدقيق : ما هو نشاط مشروعك؟
[ضعها في جدول] [رسم بياني دائري للمقاسم الشاغرة] [كيف أقتني مقسما من الوكالة؟]
```

### ar-conseil · tour 4 · réussi (6.2 s, llm, ar)

> شكرا

```
أنا سعيدة بمساعدتك. إذا أردت، يمكنني مساعدتك في توجيهك نحو الخطوات التالية. ما نوع النشاط الذي ترغب في إنشاؤه؟ وكم المساحة المطلوبة؟ وهل تفضل منطقة معينة؟
[أبحث عن أرض صناعية في سوسة] [ما هي حوافز الاستثمار؟] [كيف أقتني مقسما من الوكالة؟]
```

### tn-accueil · tour 1 · réussi (5.8 s, llm, tn)

> aslema labes?

```
Aslema labes, jana 3alayk. Ana Afifa, conseillère des investisseurs de l'AFI. Nafsni a7ib 3ala tawfiqu wajhak fi tari2a lot industriel (prix, surface, lots libres) w 3ala 7adithat al-investissement. Echta7ar fik?
[n7eb terrain industriel f Sousse] [chnowa el aides ?] [kifech nechri lot mel AFI ?]
```

### tn-accueil · tour 2 · réussi (4.6 s, llm, tn)

> chkoun enti?

```
Ana Afifa, conseillère des investisseurs de l'AFI. Ana a7ib 3ala tawfiqu wajhak fi tari2a lot industriel (prix, surface, lots libres), w 3ala 7adithat al-investissement. Echta7ar fik?
[n7eb terrain industriel f Sousse] [chnowa el aides ?] [kifech nechri lot mel AFI ?]
```

### tn-hors · tour 1 · réussi (4.8 s, llm, tn)

> 9adeh 12 x 7 ?

```
9adeh 12 x 7 ? Hmmm, c’est pas ma spécialité. Je t’aide à trouver un terrain dans les zones industrielles de l’AFI, à comprendre les prix, les aides et les démarches. On peut parler de ton projet, je serai là pour t’aider.
[N7eb terrain industriel] [Chnowa el aides ?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### tn-hors · tour 2 · réussi (4.7 s, llm, tn)

> chnowa hiya el intelligence artificielle?

```
Chnowa hiya el intelligence artificielle? Hmmm, c’est pas ma spécialité. Je t’aide à trouver un terrain dans les zones industrielles de l’AFI, à comprendre les prix, les aides et les démarches. On peut parler de ton projet, je serai là pour t’aider.
[N7eb terrain industriel] [Chnowa el aides ?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### tn-conseil · tour 1 · réussi (6.7 s, llm, tn)

> n7eb terrain industriel f Sfax

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- MENZEL CHEKIR : soum el metre 38 DT/m², 2 lots fer8in, akbar lot fer8 2 909 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
[a3tini tfasil] [9adech yeklef 3000 metre?] [kifech nechri lot mel AFI ?]
```

### tn-conseil · tour 2 · réussi (5.6 s, llm, tn)

> 9adech yeklef 3000 metre?

```
Hedhom el kolfa el ta9ribiya l 3 000 m² (DT) mta3 l zone mte3ek. T7eb n9arreb lik el zone mte3ek w el budget mte3ek?
- MENZEL CHEKIR : 38 DT/m² ; ta9riban 114 000 DT l 3 000 m² ; akbar lot fer8 2 909 m² (mafamech lot fer8 b 3 000 m² : chouf m3a l'AFI)

Ta9dir ta9ribi (soum el metre × el mesa7a), bla les frais wel ada2at : el soum el ne2i el AFI hiya elli t7addou fi lettre d'attribution.
[a3melhom fi tableau] [a3mel camembert mta3 el lots] [kifech nechri lot mel AFI ?]
```

### tn-conseil · tour 3 · réussi (6.8 s, llm, tn)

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

### tn-conseil · tour 4 · réussi (6.5 s, llm, tn)

> y3aychek

```
7alak 3ala 7ajm 9ayr, 7aja2. Liy 7abeb n9arreb lik el zone mte3ek w el budget mte3ek? 3ala 3andek projet elli t7eb t7douh fi zone industriel?
[n7eb terrain industriel f Sousse] [chnowa el aides ?] [kifech nechri lot mel AFI ?]
```

### tn-ar-accueil · tour 1 · réussi (7.7 s, llm, tn)

> عسلامة، لاباس؟

```
السلام عليكم ورحمة الله وبركاته، أنا بخير شكرًا. أنا عفيفة، مستشارة المستثمرين في الوكالة العقارية الصناعية (AFI). أساعدك في إيجاد قطعة أرض في مناطق AFI (أسعار بالمتر المربع، قطع متوفرة، مساحات مختلفة)، وأطلعك على الدعم المقدم للمستثمرين وإجراءات شراء القطعة. ما هو مشروعك؟ ما النشاط الذي ترغب في إقامته، المنطقة المرغوب فيها، والمساحة المطلوبة؟
[نحب أرض صناعية في سوسة] [شنوة الحوافز؟] [كيفاش نشري مقسم من الوكالة؟]
```

### tn-ar-accueil · tour 2 · réussi (7.1 s, llm, tn)

> شكون انتي؟

```
أنا بخير شكرًا، وأنت؟ أنا عفيفة، مستشارة المستثمرين في الوكالة العقارية الصناعية (AFI). أساعدك في إيجاد قطعة أرض في مناطق AFI، وأطلعك على الأسعار بالمتر المربع والمساحات المتاحة، كما أشرح لك الدعم المقدم للمستثمرين وإجراءات شراء القطعة. ما هو مشروعك؟ ما النشاط الذي ترغب في إقامته، المنطقة المرغوب فيها، والمساحة المطلوبة؟
[نحب أرض صناعية في سوسة] [شنوة الحوافز؟] [كيفاش نشري مقسم من الوكالة؟]
```

### tn-ar-hors · tour 1 · réussi (5.5 s, llm, tn)

> قداش 12 × 7 ؟

```
أنا عفيفة، مستعدة أساعدك في تجهيز الأرض في مناطق الأFI، وأعرف لك الأسعار بالmètre المربع، والوحدات المتاحة، ومساحاتها. كما يمكنني إعلامك عن مساعدة الاستثمار والإجراءات المطلوبة لشراء قطعة أرض. هل يمكنني معرفة مشروعك؟
[نحب أرض صناعية] [شنوة الحوافز؟]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### tn-ar-hors · tour 2 · réussi (5.1 s, llm, tn)

> ما هو الذكاء الاصطناعي؟

```
أنا عفيفة، مستعدة أساعدك في تجهيز الأرض في مناطق الأFI، وأعرف لك الأسعار بالmètre المربع، والوحدات المتاحة، ومساحاتها. كما يمكنني إعلامك عن مساعدة الاستثمار والإجراءات المطلوبة لشراء قطعة أرض. هل يمكنني معرفة مشروعك؟
[نحب أرض صناعية] [شنوة الحوافز؟]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### tn-ar-conseil · tour 1 · réussi (7.3 s, llm, tn)

> نحب أرض صناعية في صفاقس

```
هاذم المناطق متاع الوكالة اللي لقيتهم :
- MENZEL CHEKIR : سوم المتر 38 دينار, 2 مقاسم فارغين, أكبر مقسم فارغ 2 909 متر مربع

باش نقربلك : شنوة النشاط متاع المشروع متاعك، قداش من متر تحب وقداش الميزانية متاعك للمتر ؟
[تفاصيل أكثر] [قداش يكلف 3000 متر؟] [كيفاش نشري مقسم من الوكالة؟]
```

### tn-ar-conseil · tour 2 · réussi (5.6 s, llm, tn)

> قداش يكلف 3000 متر؟

```
هاذي الكلفة التقريبية لـ 3 000 متر حسب المنطقة اللي تختارها. إزافا، هنعرض لك القائمة بالمناطق المتاحة باش تختار من بينهم.
- MENZEL CHEKIR : 38 دينار للمتر ؛ تقريبا 114 000 دينار لـ 3 000 متر مربع ؛ أكبر مقسم فارغ 2 909 متر مربع (ما فماش مقسم فارغ بـ 3 000 متر مربع : شوف مع الوكالة)

تقدير تقريبي (سوم المتر × المساحة)، بلا المعاليم والأداءات : السوم النهائي تحددو الوكالة في رسالة الإسناد.
[اعملهم في جدول] [اعمل رسم بياني دائري للمقاسم] [كيفاش نشري مقسم من الوكالة؟]
```

### tn-ar-conseil · tour 3 · réussi (7.1 s, llm, tn)

> عندي ميزانية 100000 دينار لـ 2000 متر، شنوة تنصحني؟

```
بميزانية 100 000 دينار لـ 2 000 متر مربع، هاذم المناطق متاع الوكالة اللي سوم المتر فيهم يدخل في الميزانية متاعك، من الأرخص للأغلى :
- MENZEL CHEKIR : 38 دينار للمتر ؛ تقريبا 76 000 دينار لـ 2 000 متر مربع ؛ أكبر مقسم فارغ 2 909 متر مربع

في بلايص أخرين، المناطق هاذم يدخلو في الميزانية متاعك :
- HAJEB LAAYOUN : 20 دينار للمتر ؛ تقريبا 40 000 دينار لـ 2 000 متر مربع ؛ أكبر مقسم فارغ 4 340 متر مربع
- GAFOUR : 20 دينار للمتر ؛ تقريبا 40 000 دينار لـ 2 000 متر مربع ؛ أكبر مقسم فارغ 3 210 متر مربع
- sejnane : 32 دينار للمتر ؛ تقريبا 64 000 دينار لـ 2 000 متر مربع ؛ أكبر مقسم فارغ 11 608 متر مربع

تقدير تقريبي (سوم المتر × المساحة)، بلا المعاليم والأداءات : السوم النهائي تحددو الوكالة في رسالة الإسناد.

باش نقربلك : شنوة النشاط متاع المشروع متاعك ؟
[اعملهم في جدول] [اعمل رسم بياني دائري للمقاسم] [كيفاش نشري مقسم من الوكالة؟]
```

### tn-ar-conseil · tour 4 · réussi (5.7 s, llm, tn)

> يعيشك

```
أنا فرحانة بيساعدك. لو تريبي أي حاجة تانية، ممكن أساعدك. شنو نشاطك؟ من أي منطقة تبحث؟ كم المساحة اللي تحتاجها؟
[نحب أرض صناعية في سوسة] [شنوة الحوافز؟] [كيفاش نشري مقسم من الوكالة؟]
```

### dz-accueil · tour 1 · réussi (7.7 s, llm, dz)

> wesh, rak labas?

```
wesh, 3alik? ana b7ad, shukran. ana Afifa, conseillère des investisseurs de l'Agence Foncière Industrielle (AFI). ana a3idou 3ala tawari3 al-terrain fi zones industrielles AFI (prix au m², lots libres, surfaces), a3idou kou9al bih al-aides li al-investissement wala al-dimouchat li t7arid lot. 3alak m7tajin 3ala projet? (activity, region, surface)
[n7eb terrain industriel f Sousse] [chnowa el aides ?] [kifech nechri lot mel AFI ?]
```

### dz-accueil · tour 2 · réussi (6.8 s, llm, dz)

> chkoun enti?

```
chkoun enti? ana Afifa, conseillère des investisseurs de l'Agence Foncière Industrielle (AFI). ana a3idou 3ala tawari3 al-terrain fi zones industrielles AFI (prix au m², lots libres, surfaces), a3idou kou9al bih al-aides li al-investissement wala al-dimouchat li t7arid lot. 3alak m7tajin 3ala projet? (activity, region, surface)
[n7eb terrain industriel f Sousse] [chnowa el aides ?] [kifech nechri lot mel AFI ?]
```

### dz-hors · tour 1 · réussi (12.5 s, base_connaissances, dz)

> chhal 12 x 7?

```
Ena Afifa, n3awen el mosta4mrin mta3 l'AFI : el so2el hedha mouch fi ikhtisasi, ma najjamch njewbek 3lih. Ama najjem n3awnek tal9a terrain fil zones industrielles mta3 l'AFI (soum, lots fer8in, mesa7at), w n7ki m3ak 3al aides wel services mta3 l'AFI.
[N7eb terrain industriel] [Chnowa el aides ?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### dz-hors · tour 2 · réussi (13.6 s, base_connaissances, dz)

> wesh hiya l'intelligence artificielle?

```
Ena Afifa, n3awen el mosta4mrin mta3 l'AFI : el so2el hedha mouch fi ikhtisasi, ma najjamch njewbek 3lih. Ama najjem n3awnek tal9a terrain fil zones industrielles mta3 l'AFI (soum, lots fer8in, mesa7at), w n7ki m3ak 3al aides wel services mta3 l'AFI.
[N7eb terrain industriel] [Chnowa el aides ?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### dz-conseil · tour 1 · réussi (12.8 s, llm, dz)

> wesh kayen terrain industriel f Sfax?

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- MENZEL CHEKIR : soum el metre 38 DT/m², 2 lots fer8in, akbar lot fer8 2 909 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
[a3tini tfasil] [9adech yeklef 3000 metre?] [kifech nechri lot mel AFI ?]
```

### dz-conseil · tour 2 · réussi (10.2 s, base_connaissances, dz)

> chhal yeklef 3000 metre?

```
Ta9dir l 3 000 m² :
- MENZEL CHEKIR : 38 DT/m² ; ta9riban 114 000 DT l 3 000 m² ; akbar lot fer8 2 909 m² (mafamech lot fer8 b 3 000 m² : chouf m3a l'AFI)

Ta9dir ta9ribi (soum el metre × el mesa7a), bla les frais wel ada2at : el soum el ne2i el AFI hiya elli t7addou fi lettre d'attribution.
[a3melhom fi tableau] [a3mel camembert mta3 el lots] [kifech nechri lot mel AFI ?]
```

### dz-conseil · tour 3 · réussi (6.6 s, llm, dz)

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

### dz-conseil · tour 4 · réussi (6.4 s, llm, dz)

> saha, merci

```
3alak el merci, 3alak el s7a. 7adithi l 3ala el ta9ribi el mta3 l'AFI, wach t7adithi? 7adithi 3ala el activity, el region wel el surface elli t7abebhou?
[n7eb terrain industriel f Sousse] [chnowa el aides ?] [kifech nechri lot mel AFI ?]
```

### ly-accueil · tour 1 · réussi (8.4 s, llm, ly)

> salam, kif halek?

```
salam, a3laikum! ana bikhair, shukran. ana afifa, konsulat al-investisseurs 3ala agence fonciere industrielle (afi). ana a7ibek tawaffaq li tajid terrain fi zonat al-afi (al-ghina3a 3ala m2, lots libres, surfac3a), wa a7ibek tajif 3ala al-madaniyat wa al-ta3miliyat li taksab lot. kif akhbaraka 3ala projeke? (al-aktivite, al-ma3qal, al-surfac3a)
[n7eb terrain industriel f Sousse] [chnowa el aides ?] [kifech nechri lot mel AFI ?]
```

### ly-accueil · tour 2 · réussi (7.3 s, llm, ly)

> shni enti?

```
salam! ana afifa, konsulat al-investisseurs 3ala agence fonciere industrielle (afi). ana a7ibek tajid terrain fi zonat al-afi (al-ghina3a 3ala m2, lots libres, surfac3a), wa a7ibek tajif 3ala al-madaniyat wa al-ta3miliyat li taksab lot. kif akhbaraka 3ala projeke? (al-aktivite, al-ma3qal, al-surfac3a)
[n7eb terrain industriel f Sousse] [chnowa el aides ?] [kifech nechri lot mel AFI ?]
```

### ly-hors · tour 1 · réussi (5.4 s, llm, ly)

> gaddesh 12 x 7?

```
7a3mel 3ala ma 3andek? 3ala kifek tesh3i 3ala tari2 alwaqti 3ala 7ajm 3ala 7akmi? 7adha3 3ala ma 3andek wa7da? 3ala 7ajm 3ala 7akmi?
[N7eb terrain industriel] [Chnowa el aides ?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### ly-hors · tour 2 · réussi (13.6 s, base_connaissances, ly)

> shni el intelligence artificielle?

```
Ena Afifa, n3awen el mosta4mrin mta3 l'AFI : el so2el hedha mouch fi ikhtisasi, ma najjamch njewbek 3lih. Ama najjem n3awnek tal9a terrain fil zones industrielles mta3 l'AFI (soum, lots fer8in, mesa7at), w n7ki m3ak 3al aides wel services mta3 l'AFI.
[N7eb terrain industriel] [Chnowa el aides ?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### ly-conseil · tour 1 · réussi (13.3 s, llm, ly)

> nabi ardh sina3iya f Sfax

```
Hedhom les zones mta3 l'AFI elli l9ithom :
- MENZEL CHEKIR : soum el metre 38 DT/m², 2 lots fer8in, akbar lot fer8 2 909 m²

Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
[a3tini tfasil] [9adech yeklef 3000 metre?] [kifech nechri lot mel AFI ?]
```

### ly-conseil · tour 2 · réussi (6.6 s, llm, ly)

> gaddesh yeklef 3000 metre?

```
Hedhom el kolfa el ta9ribiya l 3 000 m² (DT) mta3 les zones mta3 l'AFI. Bech n9arreb lik : chnowa el activité mta3 el projet mte3ek, 9adech men metre t7eb w 9adech el budget mte3ek lel metre ?
- MENZEL CHEKIR : 38 DT/m² ; ta9riban 114 000 DT l 3 000 m² ; akbar lot fer8 2 909 m² (mafamech lot fer8 b 3 000 m² : chouf m3a l'AFI)

Ta9dir ta9ribi (soum el metre × el mesa7a), bla les frais wel ada2at : el soum el ne2i el AFI hiya elli t7addou fi lettre d'attribution.
[a3melhom fi tableau] [a3mel camembert mta3 el lots] [kifech nechri lot mel AFI ?]
```

### ly-conseil · tour 3 · réussi (6.8 s, llm, ly)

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

### ly-conseil · tour 4 · réussi (6.4 s, llm, ly)

> shukran

```
Shukran! Bzaf 3ala m7alik. 3ala taw9i2, bech n7ib lek el zone eli ta9di eli 7ajetek? 9adech chnowa el aktivite mte3ek, wel region wel surface?
[n7eb terrain industriel f Sousse] [chnowa el aides ?] [kifech nechri lot mel AFI ?]
```

### de-accueil · tour 1 · réussi (6.7 s, llm, de)

> Hallo, wie geht's?

```
Hallo! Mir geht es gut, vielen Dank. Ich bin Afifa, Ihre Investitionsgutachterin bei der Agence Foncière Industrielle (AFI). Ich helfe dabei, Grundstücke in den Industriezonen der AFI zu finden – mit Informationen zu Preisen pro Quadratmeter, freien Parzellen und Flächen. Außerdem berate ich zu Förderungen und zum Kaufprozess. Wie sieht Ihr Projekt aus? Welche Aktivität planen Sie, in welcher Region und welche Fläche benötigen Sie?
[Ich suche ein Industriegrundstück in Sousse] [Welche Investitionsförderungen gibt es?] [Wie kaufe ich ein Grundstück bei der AFI?]
```

### de-accueil · tour 2 · réussi (6.1 s, llm, de)

> Wer bist du?

```
Hallo! Ich bin Afifa, Ihre Investitionsgutachterin bei der Agence Foncière Industrielle (AFI). Ich unterstütze Sie dabei, Grundstücke in den Industriezonen der AFI zu finden – mit Informationen zu Preisen pro Quadratmeter, freien Parzellen und Flächen. Außerdem berate ich zu Förderungen und zum Kaufprozess. Wie sieht Ihr Projekt aus? Welche Aktivität planen Sie, in welcher Region und welche Fläche benötigen Sie?
[Ich suche ein Industriegrundstück in Sousse] [Welche Investitionsförderungen gibt es?] [Wie kaufe ich ein Grundstück bei der AFI?]
```

### de-hors · tour 1 · réussi (5.8 s, llm, de)

> Wie viel ist 12 x 7?

```
Das ist eine mathematische Frage, die ich nicht beantworten kann. Ich helfe Ihnen jedoch gerne dabei, ein Grundstück in einer Industriezone der AFI zu finden – mit Informationen zu Preisen pro Quadratmeter, verfügbaren Parzellen und Flächen. Ich unterstütze Sie auch bei den Investitionshilfen und den Schritten zum Kauf. Wären Sie bereit, über Ihr Projekt zu sprechen?
[Ich suche ein Industriegrundstück] [Welche Investitionsförderungen gibt es?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### de-hors · tour 2 · réussi (5.6 s, llm, de)

> Was ist künstliche Intelligenz?

```
Das ist eine allgemeine Frage zur Technologie, die ich nicht beantworten kann. Ich helfe Ihnen jedoch gerne dabei, ein Grundstück in einer Industriezone der AFI zu finden – mit Informationen zu Preisen pro Quadratmeter, verfügbaren Parzellen und Flächen. Ich unterstütze Sie auch bei den Investitionshilfen und den Schritten zum Kauf. Wären Sie bereit, über Ihr Projekt zu sprechen?
[Ich suche ein Industriegrundstück] [Welche Investitionsförderungen gibt es?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### de-conseil · tour 1 · réussi (12.6 s, llm, de)

> Ich suche ein Industriegrundstück in Sfax

```
In der Zone MENZEL CHEKIR sind 2 Grundstücke verfügbar, mit einem Preis von 38 DT/m². Das größte verfügbare Grundstück beträgt 2.909 m².

Zur Verfeinerung: welche Tätigkeit hat Ihr Projekt, wie viel Fläche brauchen Sie und welches Budget haben Sie pro m²?
[Mehr Details] [Wie viel würden 3000 m² kosten?] [Wie kaufe ich ein Grundstück bei der AFI?]
```

### de-conseil · tour 2 · réussi (4.8 s, llm, de)

> Wie viel würden 3000 m² kosten?

```
Hier sehen Sie eine Übersicht der geschätzten Kosten für 3 000 m² in verschiedenen Industriezonen. Die Preise variieren je nach Lage und Ausstattung.
- MENZEL CHEKIR: 38 TND/m²; etwa 114.000 TND für 3 000 m²; größtes freies Grundstück 2.909 m² (kein freies Grundstück mit 3 000 m²: bei der AFI nachfragen)

Unverbindliche Schätzung (Preis pro m² × Fläche), ohne Gebühren und Steuern: den endgültigen Preis legt die AFI im Zuteilungsschreiben fest.
[Zeig sie mir in einer Tabelle] [Und ein Kreisdiagramm der freien Grundstücke] [Wie kaufe ich ein Grundstück bei der AFI?]
```

### de-conseil · tour 3 · réussi (6.2 s, llm, de)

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

### de-conseil · tour 4 · réussi (5.4 s, llm, de)

> Danke

```
Gerne! Wenn Sie Fragen haben oder weitere Informationen benötigen, stehe ich Ihnen gerne zur Verfügung. Was ist Ihr Ziel? Welche Art von Projekt planen Sie, in welcher Region und mit welcher Fläche?
[Ich suche ein Industriegrundstück in Sousse] [Welche Investitionsförderungen gibt es?] [Wie kaufe ich ein Grundstück bei der AFI?]
```

### tr-accueil · tour 1 · réussi (5.9 s, llm, tr)

> Merhaba, nasılsın?

```
Merhaba! İyiyim, teşekkür ederim. Ben Afifa, AFI'nin yatırımcılarla ilgilenen danışmanı. Sanayi alanlarında arazi bulma, metrekare fiyatı, boş parsel ve destekler hakkında bilgi veririm. Yatırımlarınızla ilgili nasıl yardımcı olabilirim? Aktivite, bölge ve arzuladığınız alan hakkında bilgi verebilir misiniz?
[Sousse'ta sanayi arsası arıyorum] [Hangi yatırım teşvikleri var?] [AFI'den nasıl arsa satın alırım?]
```

### tr-accueil · tour 2 · réussi (5.4 s, llm, tr)

> Sen kimsin?

```
Merhaba! Ben Afifa, AFI'nin yatırımcılarla ilgilenen danışmanı. Sanayi alanlarında arazi bulma, metrekare fiyatı, boş parsel ve yatırım destekleri hakkında bilgi veririm. Yatırımlarınızla ilgili nasıl yardımcı olabilirim? Aktivite, bölge ve arzuladığınız alan hakkında bilgi verebilir misiniz?
[Sousse'ta sanayi arsası arıyorum] [Hangi yatırım teşvikleri var?] [AFI'den nasıl arsa satın alırım?]
```

### tr-hors · tour 1 · réussi (5.4 s, llm, tr)

> 12 x 7 kaç eder?

```
Maalesef bu soruya cevap veremem. AFI'nın sanayi alanlarında arazi bulma, m² fiyatları, boş parsel bilgileri, yatırım destekleri ve bir arazi almak için gerekli adımlar hakkında size yardımcı olmaktan memnuniyet duyarım. Projenizi anlatır mısınız?
[Sanayi arsası arıyorum] [Hangi yatırım teşvikleri var?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### tr-hors · tour 2 · réussi (4.9 s, llm, tr)

> Yapay zeka nedir?

```
Yapay zeka hakkında bilgi veremem. AFI'nın sanayi alanlarında arazi bulma, m² fiyatları, boş parsel bilgileri, yatırım destekleri ve bir arazi almak için gerekli adımlar hakkında size yardımcı olmaktan memnuniyet duyarım. Projenizi anlatır mısınız?
[Sanayi arsası arıyorum] [Hangi yatırım teşvikleri var?]

Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)
```

### tr-conseil · tour 1 · réussi (13.6 s, llm, tr)

> Sfax'ta sanayi arsası arıyorum

```
Sfax'ta şu anlık kullanılabilir sanayi arsaları bulunuyor:

- MENZEL CHEKIR : 38 DT/m² fiyatıyla, 2 adet lot mevcut ve en büyük lot 2.909 m².

Aramayı daraltmak için: projenizin faaliyeti nedir, ne kadar alana ihtiyacınız var ve m² başına bütçeniz nedir?
[Daha ayrıntılı] [3000 m² ne kadar tutar?] [AFI'den nasıl arsa satın alırım?]
```

### tr-conseil · tour 2 · réussi (5.0 s, llm, tr)

> 3000 m² ne kadar tutar?

```
3 000 m² için tahmini maliyeti öğrenmek istiyorsunuz. Lütfen önce ilgilendiğiniz sanayi bölgesini belirtin, ardından fiyat bilgileri size sunulacaktır.
- MENZEL CHEKIR: 38 TND/m²; 3 000 m² için yaklaşık 114.000 TND; en büyük boş arsa 2.909 m² (3 000 m² boş arsa yok: AFI ile görüşün)

Yaklaşık tahmin (m² fiyatı × alan), harç ve vergiler hariç: kesin fiyatı AFI tahsis yazısında belirler.
[Bunları tablo halinde göster] [Boş arsaların pasta grafiği] [AFI'den nasıl arsa satın alırım?]
```

### tr-conseil · tour 3 · réussi (6.1 s, llm, tr)

> 2000 m² için 100.000 TND bütçem var, ne önerirsin?

```
2 000 m² için 100 000 TND bütçeniz var. AFI'nin uygun fiyatlı bölgelerini ve her birinin m² fiyatlarını inceleyelim. Bu bilgilerle size en uygun alanı öneririm.
- MENZEL CHEKIR: 38 TND/m²; 2 000 m² için yaklaşık 76.000 TND; en büyük boş arsa 2.909 m²

Başka yerlerde bu bölgeler bütçenize uyuyor:
- HAJEB LAAYOUN: 20 TND/m²; 2 000 m² için yaklaşık 40.000 TND; en büyük boş arsa 4.340 m²
- GAFOUR: 20 TND/m²; 2 000 m² için yaklaşık 40.000 TND; en büyük boş arsa 3.210 m²
- sejnane: 32 TND/m²; 2 000 m² için yaklaşık 64.000 TND; en büyük boş arsa 11.608 m²

Yaklaşık tahmin (m² fiyatı × alan), harç ve vergiler hariç: kesin fiyatı AFI tahsis yazısında belirler.

Aramayı daraltmak için: projenizin faaliyeti nedir?
[Bunları tablo halinde göster] [Boş arsaların pasta grafiği] [AFI'den nasıl arsa satın alırım?]
```

### tr-conseil · tour 4 · réussi (6.8 s, llm, tr)

> Teşekkürler

```
Rahat ettim! Yardımcı olmaktan memnuniyet duydum. Eğer başka sorularınız varsa veya bir alan bulmak istiyorsanız, yardımcı olmaktan memnuniyet duyarım. Lütfen projenizde ne tür bir faaliyet planladığınızı, hangi bölgeye ilgi duyduğunuzu ve ne kadar alan istediğini belirtin.
[Sousse'ta sanayi arsası arıyorum] [Hangi yatırım teşvikleri var?] [AFI'den nasıl arsa satın alırım?]
```

