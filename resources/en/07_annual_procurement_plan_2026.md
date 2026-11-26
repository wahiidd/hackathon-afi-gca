---
language: en (structured extraction; data rows stay in their original language)
document: Annual procurement plan 2026 — dictionary
source: "Cycle de vie des marchés publics/المخطط التقديري للصفقات تحيين سبتمبر 2026(2).xlsx"
---

# Annual procurement forecast plan 2026 (September 2026 update) — data dictionary

**Use in the build:** import source for Afif (module 1, programming). Need N9. Row contents (subjects, dates) stay in Arabic, as entered by AFI.

## Sheets

| Sheet | Meaning | Rows | Total |
|---|---|---|---|
| طلبات العروض | Annual public-contract plan (calls for tenders) | 26 | 61,206 thousand TND |
| الإستشارات | Annual plan of purchases outside contracts (consultations) | 5 | 370 thousand TND |
| Feuil2 | Empty template (copy of the consultations header) | 0 | — |
| Feuil3 | Empty | 0 | — |

Header block: Republic of Tunisia / Ministry of Industry, Mines and Energy / Agence Foncière Industrielle — "for the year 2026, updated". Column headers on rows 7–8, data from row 9.

## Columns — sheet طلبات العروض

| Column | Original header | Meaning | Values / format |
|---|---|---|---|
| A | رقم | Row number | 1…26 |
| B | الموضوع | Contract subject | Arabic text |
| C | الكلفة التقديرية بالألف دينار | Estimated cost, in thousands of TND | integer; excl./incl. tax not stated |
| D | آجال الإنجاز (1) | Completion time (days) | 45…630 |
| E | طريقة الإبرام (2) | Award method | طلب عروض · ميزانية الوكالة · ميزانية الدولة |
| F | الإجراءات (3) | Procedure | عادي · عادية · إجراءات مبسطة · وفق الإجراءات المبسطة |
| G | مصدر التمويل (4) | Funding source | الوكالة · الدولة · ميزانية الوكالة · الوكالة + تمويل أجنبي |
| H | التاريخ التقديري (5) — لإعداد كراس الشروط | Planned date: preparing the specifications | "month year" in Arabic |
| I | للإعلان عن المنافسة | … announcing the call for competition | same |
| J | لفتح العروض | … opening of bids | same |
| K | لتعهد لجنة الشراءات بالملف (6) | … purchasing committee takes up the file (simplified procedure only) | same |
| L | للإحالة الملف على لجنة الصفقات | … referral to the procurement committee | same |
| M | لإجابة لجنة الصفقات | … procurement committee's answer | same |
| N | لنشر النتائج | … publication of results | same |
| O | لتبليغ الصفقة | … notification of the contract | same |
| P | لبداية الإنجاز | … start of works | same |

Sheet الإستشارات has columns A–D, then "التمويل" (funding) and planned dates: specifications, announcement, opening, purchasing committee, **referral to the CEO** (للإحالة على السيد الرئيس المدير العام), **CEO's opinion** (رأي السيد الرئيس المدير العام), publication, notification, start. No method/procedure columns: consultations do not go to the procurement committee.

## Controlled vocabulary (normalise on import)

| Raw value | Normalised value | Rows |
|---|---|---|
| عادي · عادية | procedure = ordinary | 16 |
| إجراءات مبسطة · وفق الإجراءات المبسطة | procedure = simplified (art. 50–51) | 10 (2, 3, 5, 8, 9, 11, 13, 22, 25, 26) |
| طلب عروض | method = call for tenders | 23 |
| ميزانية الوكالة · ميزانية الدولة (col. E) | ⚠ funding typed in the "method" column (rows 4, 5, 6) → method = call for tenders, funding = this value | 3 |
| الوكالة · ميزانية الوكالة | funding = AFI | — |
| الدولة · ميزانية الدولة | funding = State | — |
| الوكالة + تمويل أجنبي | funding = AFI + foreign | 1 (18) |

## Data-quality issues

- Dates are "month year" text (e.g. "فيفري 2026"), not Excel dates. Parse with the Tunisian month names: جانفي, فيفري, مارس, أفريل, ماي, جوان, جويلية, أوت, سبتمبر, أكتوبر, نوفمبر, ديسمبر.
- Typo "حانفي 2027" (row 26) for "جانفي". Range "جويلية وأوت 2026" (rows 10–11). Row 24: notification "ديسمبر 2027" but start "جانفي 2027" — inconsistent (probably 2026).
- Cost does not say excl./incl. tax: needed to test art. 50 eligibility (thresholds are incl. tax).
- Useful test cases: the 10 "simplified" rows fall inside the art. 50 ranges (works 240–430 k; studies 60–90 k) — a good test set for BF04.
- Footnotes (1)–(3) are missing from the file; (4) funding: "budget – grant or loan from …", (5) date format dd/mm/yy (not followed), (6) simplified procedure only.

## Import target (proposed)

```
plan_item(id, year, sheet[ao|consultation], row_no, subject_ar, est_cost_ktnd, duration_days,
          method, procedure[ordinaire|simplifiee], funding,
          planned_{cc, announce, opening, purchasing_cttee, referral, cttee_answer, publication, notification, start}: month)
```
