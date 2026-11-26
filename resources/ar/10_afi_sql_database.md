---
language: ar (استخراج مهيكل؛ تبقى أسطر المعطيات بلغتها الأصلية)
document: قاعدة afi.sql — قاموس
source: "Chatbot Dalila/Dalila use case 1/afi.sql"
---

<div dir="rtl">

# قاعدة المعطيات `afi.sql` — قاموس المعطيات

**الاستعمال:** المعطيات الحقيقية للخريطة التفاعلية و«عفيفة» (الحاجتان N3 وN5). نسخة MariaDB؛ 13 جدولا معرفا منها 11 بمعطيات. تبقى القيم كما هي؛ ونشرح هنا الأسماء والرموز فقط.

> **السرية:** `lots.LOT_PROMOTEUR` و`LOT_CONTRAT_*` و`LOT_INV_ID` و`promoteur_id` معطيات شخصية أو تعاقدية. لا تُعرض أبدا للمستثمر ولا تُرسل إلى نموذج خارجي. بالنسبة لجيران المقسم: القطاع فقط، وليس الهوية أبدا (العرض، الشريحة 8).

## الجداول

| الجدول | الأسطر | المعنى |
|---|---|---|
| zones | 185 | المناطق الصناعية (50 معروضة `zone_show=1`، 66 بمناطق التنمية الجهوية، 24 ولاية) |
| lots | 6 579 | المقاسم (177 منطقة لها مقاسم) |
| lots_kml | 5 354 | هندسة المقاسم (الإحداثيات) |
| zone_kml | 0 | هندسة المناطق (فارغ في النسخة) |
| zone_commodites | 1 501 | المرافق القريبة (مطار، ميناء، محطة، طريق سيارة، غاز، OTC…) |
| zone_services | 1 628 | الخدمات حول المنطقة من OSM: 11 صنفا × 148 منطقة |
| zone_documents | 106 | 61 كراس شروط + 45 مثال تقسيم (23 كراسا فقط متوفرة) |
| zone_indicateurs | 0 | مواطن الشغل المباشرة لكل منطقة (فارغ) |
| chatbot_connaissances | 85 | قاعدة معارف أسئلة/أجوبة (81 «كل اللغات»، 3 فرنسية، 1 عربية) |
| chatbot_sources | 150 | صفحات رسمية مجمعة: sicad 127، tia 9، fipa 5، apia 5، apii 4 |
| chatbot_logs | 214 | سجل الأسئلة (فرنسية 192، عربية 20، إنجليزية 2) |
| chatbot_besoins | 38 | ملف الحاجة لكل جلسة، محلل بالذكاء الاصطناعي |
| chatbot_rapports | 1 | تقرير تحليل |

## zones

| العمود | المعنى | القيم / الصيغة |
|---|---|---|
| code_zone | معرف المنطقة (يُستعمل في `[[ZONE:id:nom]]`) | ex. 930301 |
| zone_libelle_arabe / _francais | اسم المنطقة | varchar(29/33) |
| gouv_id | الولاية | 24 قيمة؛ جدول التسميات غير موجود |
| zone_sup_total / zone_sup_amenager | المساحة الجملية / المهيأة | الوحدة غير محددة (م² أو هك) |
| zone_devReg | منطقة تنمية جهوية | 0/1 (66 × 1) |
| zone_type | صنف المنطقة | 0: 117، 2: 55، 1: 13 — **المعنى غير موثق** |
| niveau_id | المستوى / حالة التقدم | 3،1،8،9،6،2،0 — **غير موثق** (مهيأة / بصدد التهيئة / مبرمجة؟) |
| dirreg_id | الإدارة الجهوية للوكالة | int |
| prixunitaire | السعر بالمتر المربع (دينار) | 0–120؛ ⚠ 2022 لبئر القصعة 2 (سنة أُدخلت مكان السعر)؛ 0 لأربع مناطق معروضة |
| zone_prix_prive / zone_prix_taux | السعر الخاص / النسبة | النسبة: دائما NULL |
| datecreation | سنة الإحداث | varchar(4) |
| zone_long / zone_lat | الإحداثيات (نص) | varchar(20) |
| zone_show | معروضة على الخريطة | 0/1 |
| zone_assainie / annee_assainissement | مربوطة بالتطهير / السنة | 0/1, YYYY |

## lots

| العمود | المعنى | القيم / الصيغة |
|---|---|---|
| LOT_ID, ZONE_ID, LOT_NUM | المعرف، المنطقة، رقم المقسم (`[[LOT:…]]`) |  |
| LOT_SUP_LOTIS / _PIQ / _VENDU | المساحة المقسمة / المعلمة / المبيعة | m² |
| LOT_NATURE | طبيعة المقسم | 1: 6247 (≈ صناعي)، والبقية 0–97 — **غير موثق** (صناعي / حرفي / مهن صغرى؟) |
| LOT_ETAT_INIT, LOT_ETAT | الحالة الأولية / الحالية | 5: 2935، 1: 2182، 4: 1050، 2: 233، 3: 145، + نادرة (0،6،7،8،96–101) — **غير موثق** |
| LOT_ETAPE | المرحلة التجارية | 3: 3836، 0: 907، 1: 901، 5: 501، 2: 283، 4: 151. يذكر العرض 5 مراحل: متاح، محجوز، مسند، معروض بالمزاد، غير متاح — يجب تأكيد المطابقة مع الوكالة |
| LOT_VALID | المصادقة | 1: 4 851, 2: 758, 0: 606, 3: 363 |
| LOT_PROJET | النشاط / المشروع على المقسم (يُستعمل للجوار، القطاع فقط) | نص حر |
| LOT_PROMOTEUR, LOT_INV_ID | 🔒 المقتني (5249 اسما حقيقيا) | **لا يُعرض** |
| LOT_CONTRAT_DATE / _REF | 🔒 العقد | **لا يُعرض** |
| MAIN_LEVEE, MAIN_LEVEE_DATE | رفع اليد / التاريخ | 0/1, date |
| LOT_NUM_OTC, LOT_SUP_OTC | الرقم والمساحة بديوان قيس الأراضي (OTC) |  |

## المرافق والخدمات

| العمود | المعنى | القيم / الصيغة |
|---|---|---|
| zone_commodites.com_id | صنف المرفق | 1 مطار (تونس قرطاج، النفيضة، المنستير، طينة، طبرقة) · 2 ميناء (حلق الوادي، سوسة، صفاقس، بنزرت) · 3 محطة قطار (قرمبالية، قابس…) · 4 طريق سيارة (A1، A3، A4) · 5 طريق (GP1–7، RN1، RN13) · 10 غاز (GMG) · 12 OTC · 6/7/8/11 تسمية فارغة — مستنتج من القيم، يجب تأكيده |
| zc_distance, zc_unite, value | المسافة، الوحدة، القيمة |  |
| zone_services.categorie | صنف OSM | parking, hotel, restaurant, hospital, bank, poste, clinique, college, lycee, faculte, ecole |
| zone_services.distance_km, source, manuel | المسافة، المصدر (osm)، إدخال يدوي |  |

## جداول روبوت المحادثة

| العمود | المعنى | القيم / الصيغة |
|---|---|---|
| chatbot_connaissances.question / reponse / mots_cles | أسئلة/أجوبة مصادق عليها (الوضع المتدهور دون ذكاء اصطناعي) | الأجوبة بالفرنسية |
| … lang, reponse_directe, actif, nb_utilisations | اللغة، جواب مباشر دون ذكاء اصطناعي، نشط، عداد | toutes/fr/ar, 0/1, 0/1, int |
| chatbot_sources.source / url / titre / contenu | الصفحة الرسمية ونصها | sicad, tia, fipa, apia, apii |
| chatbot_logs.provider | من أجاب | gemini 126, qualification 26, lots 17, secours 12, etude 12, ollama 10, base 7, zone 3, proximite 1 |
| chatbot_logs.flagged_as_incomplete, traite, avis | حلقة التعلم: جواب ناقص، تمت معالجته، تقييم المستعمل | التقييم مُدخل 8 مرات من 214 |
| chatbot_besoins.lieux, superficie, secteurs, budget | المعايير المستخرجة من المحادثة | JSON |
| chatbot_besoins.analyse | التحليل الآلي للحاجة | JSON: resume, profil, projet, secteur, intention, stade, criteres{lieux, superficie, emplois, investissement}, sentiment, centres_interet, points_bloquants, questions_sans_reponse, action_recommandee |

## محتوى مفيد للاختبارات

- محاور قاعدة المعارف: الاتصال، المهام، الأرقام الرئيسية، المناطق المهيأة/بصدد التهيئة/المبرمجة، شروط الشراء (التنمية الجهوية مقابل الشريط الساحلي/تونس الكبرى)، الوثائق، المراحل، الشهادات (الوضعية العقارية، الرهن، رفع اليد)، عقد التدقيق، الإيجار المالي، البيع بالمزاد، APII (التصريح، ADD، التونسيون بالخارج، الأموال الذاتية)، دراسات CEPI، الدراسات القطاعية، معطيات حسب الولاية (24)، التزامات المقتني، قواعد البناء (COS، الارتفاع، الارتدادات)، الشبكات ومعايير التصريف.
- أسئلة حقيقية من السجل لإعادة تجربتها: «Prix des lots ?»، «Zones disponibles ?»، «المناطق المتاحة؟»، «إجراءات الاقتناء؟»، «Agba lot superier 15000 m2»، «slt, nheb na3mel usine mta3 plastique fi Sousse, kifech nebda?» (تونسية بالحروف اللاتينية)، «je veux lancer un projet emballage de poisson».
- صيغة الجواب الحالية: قوائم حسب الولاية مع وسوم `[[ZONE:930301:ARIANA AEROPORT]] — 100 DT/m²`.

## النقائص

- لا توجد جداول تسميات لـ gouv_id وdirreg_id وniveau_id وzone_type وLOT_ETAT وLOT_ETAPE وLOT_NATURE وLOT_VALID.
- يذكر كراس الشروط `chatbot_etudes` (6 أسطر) وجداول البيع بالمزاد و24 عرضا `carte_v_*`: غير موجودة في النسخة.
- المؤشرات الجهوية (السكان، التشغيل) المعلنة في العرض: `zone_indicateurs` فارغ.

</div>
