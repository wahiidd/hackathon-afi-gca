import type { Market, Decision, Status, Conf, PlanItem, Risk } from './models';

export const DATA: { marches: Market[]; decisions: Decision[] } = {
  marches: [
    { id: "M-2026-014", fr: "Aménagement zone industrielle Béja", ar: "تهيئة المنطقة الصناعية بباجة", en: "Industrial zone development, Béja", tnh: "Tahyi2et el zone industrielle fi Béja", mt: 4.8, phase: "exec", phys: 72, fin: 58, delay: 0, echeance: "12/12/2026" },
    { id: "M-2026-021", fr: "VRD zone d’activités Sfax", ar: "الطرقات والشبكات المختلفة بصفاقس", en: "Roads and utilities, Sfax business park", tnh: "VRD zone d’activités Sfax", mt: 6.2, phase: "exec", phys: 41, fin: 55, delay: 34, echeance: "05/12/2026" },
    { id: "M-2026-027", fr: "Clôture et éclairage Gabès", ar: "السياج والإنارة بقابس", en: "Fencing and lighting, Gabès", tnh: "Clôture w éclairage Gabès", mt: 1.9, phase: "exec", phys: 88, fin: 80, delay: 0, echeance: "20/01/2027" },
    { id: "M-2026-033", fr: "Assainissement zone Kairouan", ar: "التطهير بمنطقة القيروان", en: "Sewerage, Kairouan zone", tnh: "Assainissement zone Kairouan", mt: 3.1, phase: "exec", phys: 53, fin: 40, delay: 12, echeance: "30/11/2026" },
    { id: "M-2026-040", fr: "Étude topographique Sousse", ar: "دراسة طبوغرافية بسوسة", en: "Topographic survey, Sousse", tnh: "Étude topographique Sousse", mt: 0.4, phase: "pass", phys: 0, fin: 0, delay: 0, echeance: "03/12/2026" },
    { id: "M-2026-044", fr: "Voirie interne Zaghouan", ar: "الطرقات الداخلية بزغوان", en: "Internal roads, Zaghouan", tnh: "Voirie interne Zaghouan", mt: 2.7, phase: "pass", phys: 0, fin: 0, delay: 6, echeance: "01/12/2026" }
  ],
  decisions: [
    { id: "d1", fr: "Approuver l’avenant n°1 – M-2026-021", ar: "المصادقة على الملحق عدد 1 – M-2026-021", en: "Approve amendment no. 1 – M-2026-021", tnh: "Approuvi el avenant n°1 – M-2026-021" },
    { id: "d2", fr: "Attribution provisoire – M-2026-044", ar: "الإسناد المؤقت – M-2026-044", en: "Provisional award – M-2026-044", tnh: "Attribution provisoire – M-2026-044" },
    { id: "d3", fr: "Paiement du décompte n°3 – M-2026-033", ar: "خلاص الكشف عدد 3 – M-2026-033", en: "Payment of statement no. 3 – M-2026-033", tnh: "Paiement mta3 el décompte n°3 – M-2026-033" }
  ]
};
export const status = (m: Market): Status => m.delay > 20 ? "late" : m.delay > 0 ? "risk" : "ok";

export const CONF: Conf = {
  seuilsValidated: false,
  /* Seuils art. 50 TTC — valeurs indicatives à valider ; seuils HT non fournis. */
  seuils: [
    { id: "appOffre",  max: 20000,   label: { fr: "Procédure sur offre de prix (≤ 20 000 DT)", ar: "إجراء على عرض سعر (≤ 20 ألف د)", en: "Price-quote procedure (≤ 20,000 DT)", tnh: "Procédure 3la offre de prix (≤ 20 000 DT)" } },
    { id: "consult",   max: 70000,   label: { fr: "Consultation de plusieurs fournisseurs (≤ 70 000 DT)", ar: "استشارة عدة موردين (≤ 70 ألف د)", en: "Multi-supplier consultation (≤ 70,000 DT)", tnh: "Consultation de plusieurs fournisseurs (≤ 70 000 DT)" } },
    { id: "appelOffres", max: Infinity, label: { fr: "Appel d'offres obligatoire (> 70 000 DT)", ar: "نداء العروض إلزامي (> 70 ألف د)", en: "Mandatory call for tenders (> 70,000 DT)", tnh: "Appel d'offres obligatoire (> 70 000 DT)" } }
  ],
  seuilsHT: null,
  /* Délais contractuels (jours ouvrés/calendaires selon usage) — À VÉRIFIER PAR LE JURISTE */
  delais: {
    ouverture: { j: 30, label: "Ouverture des plis – J" },
    evaluation: { j: 15, label: "Évaluation des offres" },
    attribution: { j: 60, label: "Attribution provisoire – J" },
    definitive: { j: 90, label: "Approbation définitive – J" },
    notification: { j: 120, label: "Notification – J" }
  },
  /* Taux de démonstration à valider juridiquement : 0,1 %/jour, plafond 5 %. */
  penalite: { tauxJournalierPct: 0.1, plafondPct: 5 }
};

export const PLAN_DEMO: PlanItem[] = [
  { id: "P-2026-001", fr: "Fourniture de mobilier de bureau", ar: "تزويد بأثاث مكتبي", en: "Office furniture supply", tnh: "Fourniture mobilier de bureau", mt: 0.045, prev: "appOffre", j0: "10/11/2026" },
  { id: "P-2026-002", fr: "Travaux d'aménagement-second œuvre", ar: "أعمال تهيئة من الداخل", en: "Fitting-out works", tnh: "Travaux aménagement second œuvre", mt: 0.62, prev: "consult", j0: "05/11/2026" },
  { id: "P-2026-003", fr: "Étude d'exécution zone industrielle", ar: "دراسة تنفيذ منطقة صناعية", en: "Execution study, industrial zone", tnh: "Étude d'exécution zone industrielle", mt: 1.2, prev: "appelOffres", j0: "20/11/2026" },
  { id: "P-2026-004", fr: "Maintenance informatique", ar: "صيانة إعلامية", en: "IT maintenance", tnh: "Maintenance informatique", mt: 0.09, prev: "appOffre", j0: "15/11/2026" }
];

export const RISKS: Risk[] = [
  ["R1", 3, 3, { fr: "Retard de 34 j sur M-2026-021", ar: "تأخير 34 يوما في M-2026-021", en: "34-day delay on M-2026-021", tnh: "Retard mta3 34 nhar fil M-2026-021" }, { fr: "Planification, contractuelle", ar: "تخطيط، تعاقدي", en: "Planning, contractual", tnh: "Planification, contractuelle" }],
  ["R2", 2, 3, { fr: "Paiements en avance sur l’avancement physique (M-2026-021)", ar: "دفعات تسبق التقدم المادي (M-2026-021)", en: "Payments ahead of physical progress (M-2026-021)", tnh: "Paiements 9bal el avancement physique (M-2026-021)" }, { fr: "Financière, technique", ar: "مالي، فني", en: "Financial, technical", tnh: "Financière, technique" }],
  ["R3", 2, 2, { fr: "Pièces manquantes au dossier M-2026-044", ar: "وثائق ناقصة في ملف M-2026-044", en: "Missing documents in file M-2026-044", tnh: "Pièces naa9sin fil dossier M-2026-044" }, { fr: "Administrative, procédurale", ar: "إدارية، إجرائية", en: "Administrative, procedural", tnh: "Administrative, procédurale" }],
  ["R4", 2, 2, { fr: "Lots en déchéance à reprendre (Mghira 4)", ar: "قطع سقط الحق فيها يجب استرجاعها (المغيرة 4)", en: "Forfeited lots to be recovered (Mghira 4)", tnh: "Lots en déchéance lazem nerj3ouhom (Mghira 4)" }, { fr: "Juridique, foncière", ar: "قانوني، عقاري", en: "Legal, land-related", tnh: "Juridique, foncière" }],
  ["R5", 3, 2, { fr: "Maîtrise foncière incomplète sur une zone programmée", ar: "ملكية عقارية غير مكتملة بمنطقة مبرمجة", en: "Incomplete land control on a planned zone", tnh: "El maîtrise foncière mouch kémla fi zone mprogrammée" }, { fr: "Juridique, technique", ar: "قانوني، فني", en: "Legal, technical", tnh: "Juridique, technique" }]
];
export const REC: Record<string, string>[] = [
  { fr: "Examiner une prorogation ou l’application de pénalités sur M-2026-021 : 34 jours de retard, environ 211 k DT de pénalités estimées. Sources : CCAP art. 18, ordre de service n°2.", ar: "دراسة منح تمديد أو تطبيق خطايا على M-2026-021: تأخير 34 يوما وخطايا مقدّرة بنحو 211 ألف د. المصادر: كراس الشروط الخاصة، أمر الخدمة عدد 2.", en: "Consider an extension or the application of penalties on M-2026-021: 34 days late, about 211 k DT of estimated penalties. Sources: CCAP art. 18, service order no. 2.", tnh: "Chouf prorogation wala tatbi9 el pénalités 3la M-2026-021 : 34 nhar retard, tawa 211 k DT pénalités mt9addra. Sources : CCAP art. 18, ordre de service n°2." },
  { fr: "Compléter le dossier M-2026-044 avant l’attribution provisoire : 2 pièces manquantes.", ar: "استكمال ملف M-2026-044 قبل الإسناد المؤقت: وثيقتان ناقصتان.", en: "Complete file M-2026-044 before the provisional award: 2 documents missing.", tnh: "Kammel el dossier M-2026-044 9bal el attribution provisoire : 2 pièces naa9sin." },
  { fr: "Rééquilibrer les paiements du M-2026-021 : l’avancement financier (55 %) dépasse l’avancement physique (41 %).", ar: "إعادة توازن مدفوعات M-2026-021: التقدم المالي (55%) يتجاوز التقدم المادي (41%).", en: "Rebalance payments on M-2026-021: financial progress (55%) exceeds physical progress (41%).", tnh: "Wazen el paiements mta3 M-2026-021 : el avancement financier (55 %) a3la mel physique (41 %)." }
];

export const COL: Record<string, number> = { vendu: 0x7DB6DC, dispo: 0x7CC48D, resa: 0xF6E27A, dech: 0xDE8A72 };

