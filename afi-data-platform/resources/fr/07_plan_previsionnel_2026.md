---
language: fr (extraction structurée ; les lignes de données restent dans leur langue d'origine)
document: Plan prévisionnel annuel 2026 — dictionnaire
source: "Cycle de vie des marchés publics/المخطط التقديري للصفقات تحيين سبتمبر 2026(2).xlsx"
---

# Plan prévisionnel annuel des marchés 2026 (actualisé septembre 2026) — dictionnaire de données

**Usage dans le projet :** source d'import pour Afif (module 1, programmation). Besoin N9. Le contenu des lignes (objets, dates) reste en arabe, tel que saisi par l'AFI.

## Feuilles

| Feuille | Signification | Lignes | Total |
|---|---|---|---|
| طلبات العروض | Plan annuel des marchés publics (appels d'offres) | 26 | 61 206 mille DT |
| الإستشارات | Plan annuel des achats hors marché (consultations) | 5 | 370 mille DT |
| Feuil2 | Gabarit vide (copie de l'en-tête des consultations) | 0 | — |
| Feuil3 | Vide | 0 | — |

En-tête : République tunisienne / Ministère de l'Industrie, des Mines et de l'Énergie / Agence Foncière Industrielle — « pour l'année 2026, actualisé ». En-têtes sur les lignes 7–8, données à partir de la ligne 9.

## Colonnes — feuille طلبات العروض

| Colonne | En-tête d'origine | Signification | Valeurs / format |
|---|---|---|---|
| A | رقم | N° d'ordre | 1…26 |
| B | الموضوع | Objet du marché | texte arabe |
| C | الكلفة التقديرية بالألف دينار | Coût estimé, en milliers de DT | entier ; HT ou TTC non précisé |
| D | آجال الإنجاز (1) | Délai d'exécution (jours) | 45…630 |
| E | طريقة الإبرام (2) | Mode de passation | طلب عروض · ميزانية الوكالة · ميزانية الدولة |
| F | الإجراءات (3) | Procédure | عادي · عادية · إجراءات مبسطة · وفق الإجراءات المبسطة |
| G | مصدر التمويل (4) | Source de financement | الوكالة · الدولة · ميزانية الوكالة · الوكالة + تمويل أجنبي |
| H | التاريخ التقديري (5) — لإعداد كراس الشروط | Date prévue : préparation du cahier des charges | « mois année » en arabe |
| I | للإعلان عن المنافسة | … lancement de l'appel à la concurrence | idem |
| J | لفتح العروض | … ouverture des offres | idem |
| K | لتعهد لجنة الشراءات بالملف (6) | … saisine de la commission d'achats (procédure simplifiée uniquement) | idem |
| L | للإحالة الملف على لجنة الصفقات | … transmission à la commission des marchés | idem |
| M | لإجابة لجنة الصفقات | … réponse de la commission des marchés | idem |
| N | لنشر النتائج | … publication des résultats | idem |
| O | لتبليغ الصفقة | … notification du marché | idem |
| P | لبداية الإنجاز | … début d'exécution | idem |

La feuille الإستشارات a les colonnes A–D, puis « التمويل » (financement) et les dates prévues : cahier des charges, annonce, ouverture, saisine commission d'achats, **transmission au PDG** (للإحالة على السيد الرئيس المدير العام), **avis du PDG** (رأي السيد الرئيس المدير العام), publication, notification, début. Pas de colonnes mode/procédure : les consultations ne passent pas par la commission des marchés.

## Vocabulaire contrôlé (à normaliser à l'import)

| Valeur brute | Valeur normalisée | Lignes |
|---|---|---|
| عادي · عادية | procédure = ordinaire | 16 |
| إجراءات مبسطة · وفق الإجراءات المبسطة | procédure = simplifiée (art. 50–51) | 10 (2, 3, 5, 8, 9, 11, 13, 22, 25, 26) |
| طلب عروض | mode = appel d'offres | 23 |
| ميزانية الوكالة · ميزانية الدولة (col. E) | ⚠ financement saisi dans la colonne « mode » (lignes 4, 5, 6) → mode = appel d'offres, financement = cette valeur | 3 |
| الوكالة · ميزانية الوكالة | financement = AFI | — |
| الدولة · ميزانية الدولة | financement = État | — |
| الوكالة + تمويل أجنبي | financement = AFI + étranger | 1 (18) |

## Points de qualité des données

- Les dates sont des textes « mois année » (ex. « فيفري 2026 »), pas des dates Excel. Parser avec la table des mois tunisiens : جانفي, فيفري, مارس, أفريل, ماي, جوان, جويلية, أوت, سبتمبر, أكتوبر, نوفمبر, ديسمبر.
- Faute de frappe « حانفي 2027 » (ligne 26) pour « جانفي ». Plage « جويلية وأوت 2026 » (lignes 10–11). Ligne 24 : « ديسمبر 2027 » pour la notification puis « جانفي 2027 » pour le début — incohérence (probablement 2026).
- Le coût n'indique pas HT/TTC : nécessaire pour tester l'éligibilité art. 50 (seuils TTC).
- Cas de test utiles : les 10 lignes « simplifiée » tombent dans les fourchettes art. 50 (travaux 240–430 k ; études 60–90 k) — bon jeu de test pour BF04.
- Les notes de bas de page (1)–(3) ne sont pas présentes dans le fichier ; (4) financement : « budget – don ou prêt de … », (5) format date jj/mm/aa (non respecté), (6) propre à la procédure simplifiée.

## Cible d'import (proposée)

```
plan_item(id, year, sheet[ao|consultation], row_no, subject_ar, est_cost_ktnd, duration_days,
          method, procedure[ordinaire|simplifiee], funding,
          planned_{cc, announce, opening, purchasing_cttee, referral, cttee_answer, publication, notification, start}: month)
```
