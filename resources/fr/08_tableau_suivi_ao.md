---
language: fr (extraction structurée ; les lignes de données restent dans leur langue d'origine)
document: Tableau de suivi des AO 2026 — dictionnaire et formules
source: "Cycle de vie des marchés publics/use case 2/- version 1.1.xlsx" (= "as .xlsx")
---

# Tableau de suivi des appels d'offres 2026 (« version 1.1 ») — dictionnaire et formules

**Usage :** c'est le tableau que l'AFI utilise aujourd'hui pour suivre chaque appel d'offres de l'insertion au plan jusqu'au contrat. Ses formules sont les règles d'échéances réellement appliquées (besoin N8) ; le moteur de règles de Afif doit les reproduire. `as .xlsx` est un doublon octet pour octet de ce fichier.

## Feuilles

| Feuille | Signification |
|---|---|
| آجال الصفقات | Suivi des délais : 42 lignes avec objet (certains AO découpés en lots « القسط 1…5 »), lignes 5→46 |
| لوحة القيادة | Tableau de bord : seulement l'année (2026) et `=TODAY()` en cellules ; les graphiques/formes ne sont pas lisibles hors Excel |

Titre de la feuille : « جدول متابعة إعداد وإعلان وإبرام طلبات العروض المدرجة بالمخطط التقديري السنوي للصفقات العمومية 2026 » (tableau de suivi de la préparation, de l'annonce et de la conclusion des appels d'offres inscrits au plan 2026). Compteur en haut à droite : 21 / 39 / 0,538 (≈ 54 % d'avancement).

## Colonnes

| Colonne | Groupe | En-tête d'origine | Signification | Formule / type |
|---|---|---|---|---|
| B | Appel d'offres | N° | N° d'ordre | `=B(n-1)+1` |
| C |  | Référence AO/CS | Référence de l'AO ou de la consultation (ex. 01/2025, « القسط 2 04/2026 ») | texte |
| D |  | Objet | Objet (arabe) | texte |
| E |  | J120 Date limite de validité de l'offre | Fin de validité des offres + jours restants | `=TEXT(O+121,"jj/mm/aaaa")&CHAR(10)&"الأيام المتبقية : "&DATEDIF(TODAY(),Y,"d")` |
| F |  | Nature d'AO | Nature de la procédure | عادية · وفق الإجراءات المبسطة |
| G |  | Les délais contractuels par jour | Délai contractuel (jours) | entier |
| H | Progression | — | Statut « pas encore reçu » | `=IF(C="","لم يرد إلى غاية هذا التاريخ "&TEXT(TODAY(),…),"")` |
| I | Progression | — | Statut « en cours de publication » | `=IF(AND(N<>"",Q=""),"بصدد النشر منذ تاريخ: "&N&" تاريخ فتح العروض: "&O,"")` |
| J | Progression | — | Statut « devant la commission depuis X jours » ou « en évaluation depuis T jours » | voir § statuts |
| K | Progression | — | Statut « infructueux » / « contrat conclu le … avec … pour … » / « attributaire : … en attente du contrat » | voir § statuts |
| L | Plan Prévisionnel Annuel | Date d'insertion sur le Plan Prévisionnel Annuel | Date prévue au plan | date |
| M |  | Différence (Plan annuel / date réelle) | Écart plan → insertion TUNEPS (jours) | `=IF(N<>"",DATEDIF(L,N,"d"),…)` |
| N | Insertion et Ouverture d'AO | Date réelle d'insertion sur TUNEPS | Date de publication réelle | date |
| O |  | Date et heure d'ouverture sur TUNEPS | Date/heure d'ouverture des plis | date-heure (parfois texte « 25/05/2026 09:30 ») |
| P |  | Différence insertion et ouverture | Durée de publication (jours) | `=DATEDIF(N,O,"d")` |
| Q | Evaluation | Date d'envoi pour évaluation | Envoi à la commission d'évaluation | date |
| R |  | 15 jours de dépouillement | Échéance interne d'évaluation | `=Q+15` |
| S |  | Date de réception de rapport d'évaluation | Réception du rapport | date |
| T |  | Durée de dépouillement | Durée réelle d'évaluation (jours) | `=IF(S<>"",DATEDIF(Q,S,"d"),DATEDIF(Q,TODAY(),"d"))` |
| U |  | Une autorisation de la DG est requise | Autorisation DG requise si > 15 j | `=IF(T=46059,"",IF(T>15,"Oui","Non"))` |
| V | Dates de validité d'AO | Date Limite (+1) | Lendemain de l'ouverture (J0 du calcul) | `=O+1` |
| W |  | J60 | Ouverture + 1 + 60 | `=O+1+60` |
| X |  | J90 | Ouverture + 1 + 90 | `=O+1+90` |
| Y |  | J120 Date limite de validité de l'offre | Fin de validité des offres | `=O+1+120` |
| Z |  | J120 (-45j) | Alerte 45 jours avant J120 | `=O+1+120-45` |
| AA | Commission Interne de Contrôle des Marchés | Numéro CM / CSM | N° de séance commission interne / supérieure | texte |
| AB |  | Date de soumission CM / CSM | Date de soumission à la commission | date |
| AC |  | Observations du CM / CSM | Avis (ex. « Approuvé ») | texte |
| AD |  | Société/Bureau/Infructueux | Attributaire, ou « غير مثمر » (infructueux) | texte |
| AE | Conseil d'administration | Numéro du conseil d'administration | N° de séance du CA | ex. 168 |
| AF |  | Date | Date du CA | texte jj/mm/aaaa |
| AG |  | Observation | Décision du CA | texte |
| AH | Contrat | Date de signature PDG | Signature du contrat par le PDG | date |
| AI |  | Date d'enregistrement à la recette des finances | Enregistrement fiscal du contrat | date |
| AJ |  | Montant du contrat | Montant (DT, virgule décimale, 3 décimales) ou « غير مثمر » | texte |
| AK, AL |  | Référence AO/CS, Objet | Copies de C et D | `=C`, `=D` |

## Règles d'échéance à reproduire dans le moteur de règles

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

- ⚠ **Écart avec le cahier des charges :** la feuille compte 15 jours **calendaires** (`Q+15`) ; le CC de l'assistant parle de 15 jours **ouvrables** fixés par une note DG. Afficher les deux et demander quelle règle vaut.
- J60/J90/J120 : jalons de validité des offres (prolongation éventuelle de la validité). Le CC parle de « J60, J90 et J120 » sans base légale citée → délai **contractuel/dossier**, pas légal.
- `T=46059` sert de sentinelle : quand Q est vide, DATEDIF(0, aujourd'hui) ≈ 46 059 jours → U vide.

## Statuts générés (textes arabes à réutiliser tels quels dans l'interface)

| Condition | Texte (ar) | Traduction |
|---|---|---|
| Référence vide | لم يرد إلى غاية هذا التاريخ ‹date› | Pas encore reçu à cette date |
| Publié, pas encore en évaluation | بصدد النشر منذ تاريخ: ‹N› / تاريخ فتح العروض: ‹O› | En publication depuis… / ouverture le… |
| Soumis à la commission, pas signé | بصدد العرض على أنظار اللجنة المختصة منذ تاريخ ‹AB› — منذ ‹n› يوم/أيام/يوما | Devant la commission compétente depuis… |
| En évaluation | بصدد التقييم منذ : ‹T› يوم/أيام/يوما | En évaluation depuis T jours |
| Infructueux | طلب عروض غير مثمر · قسط غير مثمر | AO / lot infructueux |
| Signé | تم ابرام العقد بتاريخ: ‹AH› المتعامل الاقتصادي: ‹AD› بمبلغ: ‹AJ› | Contrat conclu le… avec… pour… |
| Attribué, pas signé | صاحب الصفقة: ‹AD› في انتظار ابرام العقد | Attributaire : … en attente du contrat |

Accord arabe du nombre de jours utilisé : 1 → « يوم », 2–10 → « أيام », sinon « يوما ».

## Remarques

- Les dates mélangent vraies dates Excel et textes (« 25/05/2026 09:30 », « 24/09/2026 ») → normaliser à l'import.
- Les montants sont des textes avec virgule décimale (« 15061735,738 »).
- AD contient des noms de sociétés attributaires : donnée interne (Afif), jamais exposée côté investisseur (Afifa).
- Formatage conditionnel et formes du tableau de bord non lus (limite openpyxl) : ouvrir dans Excel pour les reproduire.
