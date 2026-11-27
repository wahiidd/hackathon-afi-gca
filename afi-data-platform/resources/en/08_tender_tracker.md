---
language: en (structured extraction; data rows stay in their original language)
document: Tender tracker 2026 — dictionary and formulas
source: "Cycle de vie des marchés publics/use case 2/- version 1.1.xlsx" (= "as .xlsx")
---

# Call-for-tenders tracker 2026 ("version 1.1") — dictionary and formulas

**Use:** this is the sheet AFI uses today to track each call for tenders from plan insertion to contract. Its formulas are the deadline rules actually applied (need N8); Afif's rules engine must reproduce them. `as .xlsx` is a byte-identical duplicate of this file.

## Sheets

| Sheet | Meaning |
|---|---|
| آجال الصفقات | Deadline tracking: 42 rows with a subject (some calls split into lots "القسط 1…5"), rows 5→46 |
| لوحة القيادة | Dashboard: only the year (2026) and `=TODAY()` as cells; charts/shapes are not readable outside Excel |

Sheet title: "جدول متابعة إعداد وإعلان وإبرام طلبات العروض المدرجة بالمخطط التقديري السنوي للصفقات العمومية 2026" (tracking table for preparing, announcing and concluding the calls for tenders in the 2026 plan). Counter top right: 21 / 39 / 0.538 (≈ 54 % progress).

## Columns

| Column | Group | Original header | Meaning | Formula / type |
|---|---|---|---|---|
| B | Appel d'offres | N° | Row number | `=B(n-1)+1` |
| C |  | Référence AO/CS | Reference of the call or consultation (e.g. 01/2025, "القسط 2 04/2026") | text |
| D |  | Objet | Subject (Arabic) | text |
| E |  | J120 Date limite de validité de l'offre | Bid validity end + days left | `=TEXT(O+121,"jj/mm/aaaa")&CHAR(10)&"الأيام المتبقية : "&DATEDIF(TODAY(),Y,"d")` |
| F |  | Nature d'AO | Procedure type | عادية · وفق الإجراءات المبسطة |
| G |  | Les délais contractuels par jour | Contract duration (days) | integer |
| H | Progression | — | Status "not received yet" | `=IF(C="","لم يرد إلى غاية هذا التاريخ "&TEXT(TODAY(),…),"")` |
| I | Progression | — | Status "being published" | `=IF(AND(N<>"",Q=""),"بصدد النشر منذ تاريخ: "&N&" تاريخ فتح العروض: "&O,"")` |
| J | Progression | — | Status "before the committee for X days" or "under evaluation for T days" | see § statuses |
| K | Progression | — | Status "unsuccessful" / "contract signed on … with … for …" / "awardee: … awaiting contract" | see § statuses |
| L | Plan Prévisionnel Annuel | Date d'insertion sur le Plan Prévisionnel Annuel | Date planned in the plan | date |
| M |  | Différence (Plan annuel / date réelle) | Gap plan → TUNEPS insertion (days) | `=IF(N<>"",DATEDIF(L,N,"d"),…)` |
| N | Insertion et Ouverture d'AO | Date réelle d'insertion sur TUNEPS | Actual publication date | date |
| O |  | Date et heure d'ouverture sur TUNEPS | Bid-opening date/time | datetime (sometimes text "25/05/2026 09:30") |
| P |  | Différence insertion et ouverture | Publication period (days) | `=DATEDIF(N,O,"d")` |
| Q | Evaluation | Date d'envoi pour évaluation | Sent to evaluation committee | date |
| R |  | 15 jours de dépouillement | Internal evaluation due date | `=Q+15` |
| S |  | Date de réception de rapport d'évaluation | Report received | date |
| T |  | Durée de dépouillement | Actual evaluation time (days) | `=IF(S<>"",DATEDIF(Q,S,"d"),DATEDIF(Q,TODAY(),"d"))` |
| U |  | Une autorisation de la DG est requise | DG authorisation needed if > 15 days | `=IF(T=46059,"",IF(T>15,"Oui","Non"))` |
| V | Dates de validité d'AO | Date Limite (+1) | Day after opening (day 0 of the count) | `=O+1` |
| W |  | J60 | Opening + 1 + 60 | `=O+1+60` |
| X |  | J90 | Opening + 1 + 90 | `=O+1+90` |
| Y |  | J120 Date limite de validité de l'offre | End of bid validity | `=O+1+120` |
| Z |  | J120 (-45j) | Alert 45 days before J120 | `=O+1+120-45` |
| AA | Commission Interne de Contrôle des Marchés | Numéro CM / CSM | Internal / higher committee session no. | text |
| AB |  | Date de soumission CM / CSM | Submission date to the committee | date |
| AC |  | Observations du CM / CSM | Opinion (e.g. "Approuvé") | text |
| AD |  | Société/Bureau/Infructueux | Awardee, or "غير مثمر" (unsuccessful) | text |
| AE | Conseil d'administration | Numéro du conseil d'administration | Board meeting no. | ex. 168 |
| AF |  | Date | Board date | text dd/mm/yyyy |
| AG |  | Observation | Board decision | text |
| AH | Contrat | Date de signature PDG | Contract signed by the CEO | date |
| AI |  | Date d'enregistrement à la recette des finances | Tax registration of the contract | date |
| AJ |  | Montant du contrat | Amount (TND, decimal comma, 3 decimals) or "غير مثمر" | text |
| AK, AL |  | Référence AO/CS, Objet | Copies of C and D | `=C`, `=D` |

## Deadline rules to reproduce in the rules engine

```
J0   = opening_datetime + 1 day           (V)
J60  = J0 + 60   J90 = J0 + 90            (W, X)
J120 = J0 + 120  -> bid validity end      (Y, E)
alert_bid_validity = J120 - 45            (Z)
eval_due   = sent_for_evaluation + 15     (R)  calendar days in the sheet
eval_days  = (report_received or today) - sent_for_evaluation   (T)
needs_DG_authorisation = eval_days > 15   (U)
publication_days = opening - tuneps_insertion                  (P)
plan_slip_days   = tunpes_insertion - planned_insertion        (M)
```

- ⚠ **Gap with the specification:** the sheet counts 15 **calendar** days (`Q+15`); the assistant spec says 15 **working** days set by a DG note. Show both and ask which rule applies.
- J60/J90/J120: bid-validity milestones (possible validity extension). The spec mentions "J60, J90 and J120" without a legal basis → a **contract/file** deadline, not a legal one.
- `T=46059` is a sentinel: when Q is empty, DATEDIF(0, today) ≈ 46,059 days → U left blank.

## Generated statuses (Arabic strings to reuse as-is in the UI)

| Condition | Text (ar) | Translation |
|---|---|---|
| Reference empty | لم يرد إلى غاية هذا التاريخ ‹date› | Not received as of this date |
| Published, not yet in evaluation | بصدد النشر منذ تاريخ: ‹N› / تاريخ فتح العروض: ‹O› | Being published since… / opening on… |
| Submitted to committee, not signed | بصدد العرض على أنظار اللجنة المختصة منذ تاريخ ‹AB› — منذ ‹n› يوم/أيام/يوما | Before the competent committee since… |
| Under evaluation | بصدد التقييم منذ : ‹T› يوم/أيام/يوما | Under evaluation for T days |
| Unsuccessful | طلب عروض غير مثمر · قسط غير مثمر | Call / lot unsuccessful |
| Signed | تم ابرام العقد بتاريخ: ‹AH› المتعامل الاقتصادي: ‹AD› بمبلغ: ‹AJ› | Contract signed on… with… for… |
| Awarded, not signed | صاحب الصفقة: ‹AD› في انتظار ابرام العقد | Awardee: … awaiting contract |

Arabic plural rule used for days: 1 → "يوم", 2–10 → "أيام", otherwise "يوما".

## Notes

- Dates mix real Excel dates and text ("25/05/2026 09:30", "24/09/2026") → normalise on import.
- Amounts are text with a decimal comma ("15061735,738").
- AD holds awardee company names: internal data (Afif), never shown on the investor side (Afifa).
- Conditional formatting and dashboard shapes were not read (openpyxl limit): open in Excel to reproduce them.
