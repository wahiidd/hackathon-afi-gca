/* ---------- Connexion à AFIF ----------
   Passez MOCK à false et renseignez l'URL du backend AFIF.
   Contrat attendu (POST {AFIF_URL}/chat) :
   requête  { assistant:"passation|execution|dg", message, lang:"fr|ar|en|tnh", attachments?:[{name,type,data}] }
   réponse  { answer, categories:[…], sources:[{label,version,date}], conflicts?:[], contact?:string, needsValidation:boolean }
   GET {AFIF_URL}/portfolio → { marches:[…], decisions:[…] } (voir DATA). */
const CONFIG = { AFIF_URL: "https://afif.example/api/v1", MOCK: true }; // TUNEPS : accès en LECTURE SEULE uniquement, aucune écriture ni décision automatique

async function callAFIF(assistant, message, attachments = []) {
  if (!CONFIG.MOCK) {
    const r = await fetch(CONFIG.AFIF_URL + "/chat", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ assistant, message, lang, ...(attachments.length ? { attachments } : {}) }) });
    if (!r.ok) throw new Error("AFIF request failed with status " + r.status);
    const response = await r.json();
    if (!response || typeof response.answer !== "string") throw new Error("AFIF response is missing an answer");
    return response;
  }
  await new Promise(r => setTimeout(r, 650));
  return mock(assistant, message);
}

/* ---------- Données de démonstration ---------- */
const DATA = {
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
const status = m => m.delay > 20 ? "late" : m.delay > 0 ? "risk" : "ok";

/* ---------- Textes ---------- */
const T = {
  fr: { pass: "Passation des marchés", passs: "Juridique et procédural", exec: "Suivi de l’exécution", execs: "Contractuel, financier, technique", dg: "Direction Générale", dgs: "Décisionnel et pilotage",
    h1: "Portefeuille des marchés", sub: "Données consolidées de l’entrepôt décisionnel. Les indicateurs sont des aides au pilotage ; les décisions restent aux personnes habilitées.",
    k1: "Marchés suivis", k2: "Montant (M DT)", k3: "Marchés en retard", k4: "Décisions attendues", phys: "Avancement physique", fin: "Avancement financier", prog: "Avancement par marché",
    al: "Échéances proches", q: "Décisions attendues", val: "Valider", ret: "Renvoyer", done: "Validée", back: "Renvoyée", tbl: "Tous les marchés", obj: "Objet", ph: "Phase", pp: "Passation", ee: "Exécution", ech: "Échéance", stt: "Statut", late: "Retard", risk: "À surveiller", ok: "Dans les délais", d: "j",
    gov: "L’assistant analyse, vérifie, calcule et prépare des projets. Attribution, approbation, signature, notification et paiement restent soumis à validation humaine.", send: "Envoyer", ph1: "Posez votre question…", src: "Sources", needs: "Projet à faire valider par la personne habilitée.", nat: "Nature", hi: "Bonjour, comment puis-je vous aider ?",
    tc: "Assistant", tpl: "Planification", tn: "Natures de données mobilisées", pk1: "Marchés en retard", pk2: "Retard moyen (jours)", pk3: "Échéances sous 14 jours", pk4: "Prochaine échéance (jours)", pj: "Échéances", pd: "Retard cumulé par marché", jr: "J",
    tp: "Portefeuille", tfi: "Finances", tr: "Risques et décisions", maq: "Maquette 3D", maqs: "Lots des zones industrielles", board: "Tableau de bord",
    s_vendu: "Vendu", s_dispo: "Disponible", s_resa: "Réservé", s_dech: "Déchéance",
    fk1: "Lots", fk2: "Disponibles", fk3: "Taux d’occupation (%)", fk4: "Valeur disponible (M DT)", fz: "Répartition des lots par zone",
    insf: "La zone « {z} » concentre le plus de lots disponibles ({n}). Elle peut être proposée en priorité à la commercialisation, sous validation de la Direction.",
    ik1: "Engagé (M DT)", ik2: "Payé (M DT)", ik3: "Reste à payer (M DT)", ik4: "Pénalités estimées (k DT)", fg: "Écart financier – physique", fp: "Payé par rapport au montant engagé",
    rr: "Registre des risques", rm: "Matrice (probabilité en abscisse, impact en ordonnée)", rec: "Recommandations pour la Direction Générale",
    sim: "Simulation de prorogation", simd: "Jours de prorogation", simr: "Retard résiduel", simp: "Pénalité estimée",
    simn: "Simulation indicative : 1 ‰ du montant par jour de retard. L’octroi d’une prorogation relève de la personne habilitée.",
    lot: "Lot", surf: "Surface", prix: "Prix indicatif", pick: "Cliquez sur un lot pour voir son détail. Glissez pour tourner, molette pour zoomer.", ana: "Analyser ce lot", demo: "Données simulées pour la démonstration.",
    exp: "Génération de rapport", expPdf: "Rapport PDF", expCsv: "Exporter CSV", tCsv: "Rapport CSV généré et téléchargé.", tPdf: "Aperçu du rapport : choisissez « Enregistrer au format PDF » dans la boîte d’impression.", rap: "Rapport – Portefeuille des marchés AFI", gend: "Généré le",
    bot_hello: "Bonjour ! Je suis AFIF Bot. Posez-moi une question, ou appuyez sur le micro pour me parler.", ttsOn: "Lecture vocale activée.", ttsOff: "Lecture vocale désactivée.", micOn: "Je vous écoute…", micOff: "Micro arrêté.", noTts: "La synthèse vocale n’est pas disponible sur ce navigateur.", noStt: "La reconnaissance vocale n’est pas disponible sur ce navigateur.", listen: "Écouter", botSub: "Votre assistant vocal",
    botChoose: "Choisissez un assistant", attach: "Ajouter un fichier ou une photo", removeAttachment: "Retirer la pièce jointe", fileTooLarge: "La taille totale des pièces jointes ne doit pas dépasser 10 Mo.", fileReadError: "Impossible de lire un fichier sélectionné." },
  ar: { pass: "إبرام الصفقات", passs: "قانوني وإجرائي", exec: "متابعة التنفيذ", execs: "تعاقدي ومالي وفني", dg: "الإدارة العامة", dgs: "قرار وتوجيه",
    h1: "محفظة الصفقات", sub: "بيانات مجمّعة من مخزن البيانات. المؤشرات للمساعدة على القيادة، والقرارات تبقى للأشخاص المخوّلين.",
    k1: "الصفقات المتابَعة", k2: "المبلغ (م د)", k3: "صفقات متأخرة", k4: "قرارات منتظرة", phys: "التقدم المادي", fin: "التقدم المالي", prog: "التقدم حسب الصفقة",
    al: "آجال قريبة", q: "قرارات منتظرة", val: "مصادقة", ret: "إرجاع", done: "تمت المصادقة", back: "أُرجعت", tbl: "كل الصفقات", obj: "الموضوع", ph: "المرحلة", pp: "الإبرام", ee: "التنفيذ", ech: "الأجل", stt: "الحالة", late: "تأخير", risk: "تحت المراقبة", ok: "في الآجال", d: "ي",
    gov: "يحلّل المساعد ويتحقق ويحسب ويُعدّ مشاريع وثائق. الإسناد والمصادقة والإمضاء والإعلام والدفع تخضع لمصادقة بشرية.", send: "إرسال", ph1: "اطرح سؤالك…", src: "المصادر", needs: "مشروع يجب أن يصادق عليه الشخص المخوّل.", nat: "الطبيعة", hi: "مرحبا، كيف يمكنني مساعدتك؟",
    tc: "المساعد", tpl: "التخطيط", tn: "طبيعة البيانات المستعملة", pk1: "صفقات متأخرة", pk2: "متوسط التأخير (أيام)", pk3: "آجال خلال 14 يوما", pk4: "الأجل القادم (أيام)", pj: "الآجال", pd: "التأخير المتراكم حسب الصفقة", jr: "ي",
    tp: "المحفظة", tfi: "المالية", tr: "المخاطر والقرارات", maq: "مجسّم ثلاثي الأبعاد", maqs: "قطع المناطق الصناعية", board: "لوحة القيادة",
    s_vendu: "مباعة", s_dispo: "متاحة", s_resa: "محجوزة", s_dech: "سقوط حق",
    fk1: "القطع", fk2: "المتاحة", fk3: "نسبة الاستغلال (%)", fk4: "القيمة المتاحة (م د)", fz: "توزيع القطع حسب المنطقة",
    insf: "تضم منطقة «{z}» أكبر عدد من القطع المتاحة ({n}). يمكن اقتراحها أولوية للتسويق بعد مصادقة الإدارة.",
    ik1: "الملتزم به (م د)", ik2: "المدفوع (م د)", ik3: "المتبقي للدفع (م د)", ik4: "الخطايا المقدّرة (أ د)", fg: "الفارق المالي – المادي", fp: "المدفوع مقارنة بالمبلغ الملتزم به",
    rr: "سجل المخاطر", rm: "مصفوفة (الاحتمال أفقيا والأثر عموديا)", rec: "توصيات للإدارة العامة",
    sim: "محاكاة التمديد", simd: "أيام التمديد", simr: "التأخير المتبقي", simp: "الخطية المقدّرة",
    simn: "محاكاة إرشادية: 1 في الألف من المبلغ عن كل يوم تأخير. منح التمديد من اختصاص الشخص المخوّل.",
    lot: "القطعة", surf: "المساحة", prix: "السعر التقديري", pick: "انقر على قطعة لعرض تفاصيلها. اسحب للتدوير والعجلة للتكبير.", ana: "تحليل هذه القطعة", demo: "بيانات محاكاة للعرض.",
    exp: "توليد التقرير", expPdf: "تقرير PDF", expCsv: "تصدير CSV", tCsv: "تم توليد التقرير CSV وتنزيله.", tPdf: "معاينة التقرير: اختر «حفظ بصيغة PDF» في نافذة الطباعة.", rap: "تقرير – محفظة صفقات الوكالة", gend: "أُنتج في",
    bot_hello: "مرحبا! أنا AFIF Bot. اطرح عليّ سؤالا، أو اضغط على الميكروفون لتتحدث معي.", ttsOn: "تم تشغيل القراءة الصوتية.", ttsOff: "تم إيقاف القراءة الصوتية.", micOn: "أنا أصغي إليك…", micOff: "تم إيقاف الميكروفون.", noTts: "النطق الصوتي غير متوفر في هذا المتصفح.", noStt: "التعرف على الصوت غير متوفر في هذا المتصفح.", listen: "استماع", botSub: "مساعدك الصوتي",
    botChoose: "اختر مساعدا", attach: "إضافة ملف أو صورة", removeAttachment: "إزالة المرفق", fileTooLarge: "يجب ألا يتجاوز الحجم الإجمالي للمرفقات 10 ميغابايت.", fileReadError: "تعذرت قراءة الملف المحدد." }
};
const H = {
  fr: { hp: "Des assistants IA qui préparent l’action sur vos marchés : ils vérifient les textes, les clauses, les montants et les délais, et préparent les projets de documents. Vos équipes décident.", c1: "Tableau de bord",
    flow: [["Comprendre l’objectif", "Le besoin est reformulé et rattaché à un marché."], ["Coordonner les vérifications", "Textes, clauses, montants et délais sont contrôlés avec leurs sources et leurs versions."], ["Préparer l’action", "Un projet est proposé. La personne habilitée valide."]],
    agt: "Trois assistants, un même socle de données", open: "Ouvrir", d_passation: "Conformité, seuils, pièces, publicité et évaluation des offres.", d_execution: "Ordres de service, décomptes, pénalités, avenants et réceptions.", d_dg: "Portefeuille, retards, risques et décisions attendues.",
    gv: [["Traçable", "Chaque réponse cite ses sources et leur version."], ["Sous contrôle humain", "Attribution, approbation, signature et paiement restent aux personnes habilitées."], ["Prudent", "En cas de doute ou d’information manquante, l’assistant le signale."]] },
  ar: { hp: "مساعدون أذكياء يُعدّون الإجراء المناسب لصفقاتكم: يتحققون من النصوص والبنود والمبالغ والآجال، ويُعدّون مشاريع الوثائق. القرار يبقى لفرقكم.", c1: "لوحة القيادة",
    flow: [["فهم الهدف", "تتم إعادة صياغة الحاجة وربطها بصفقة."], ["تنسيق التحققات", "تُراقب النصوص والبنود والمبالغ والآجال مع مصادرها ونسخها."], ["إعداد الإجراء", "يُقترح مشروع، ويصادق عليه الشخص المخوّل."]],
    agt: "ثلاثة مساعدين على قاعدة بيانات واحدة", open: "فتح", d_passation: "المطابقة والعتبات والوثائق والإشهار وتقييم العروض.", d_execution: "أوامر الخدمة والكشوفات والخطايا والملاحق والاستلامات.", d_dg: "المحفظة والتأخيرات والمخاطر والقرارات المنتظرة.",
    gv: [["قابل للتتبع", "كل إجابة تذكر مصادرها ونسختها."], ["تحت رقابة بشرية", "الإسناد والمصادقة والإمضاء والدفع تبقى بيد الأشخاص المخوّلين."], ["حذر", "عند الشك أو نقص المعلومة، ينبّه المساعد إلى ذلك."]] }
};
const h = k => H[lang][k];
const HC = {
  fr: { hk: "Des assistants conçus pour la façon dont l’AFI travaille vraiment", hv: "Maquette 3D d’une zone industrielle. Cliquez sur un lot pour le détail.",
    q: ["Quels marchés sont en retard ?", "Quelle procédure pour 420 000 DT TTC ?", "Résume les risques du portefeuille"],
    cards: [
      ["board", "port", "Tableau de bord", "3 décisions attendues", "<small>Avenant, attribution, paiement</small>"],
      ["passation", "", "Passation", "Seuil de procédure", "<small>Décret n° 2014-1039</small><span class=\"st ok\">Vérifié</span>"],
      ["passation", "", "Dossier M-2026-044", "2 pièces manquantes", "<span class=\"st risk\">À compléter</span>"],
      ["execution", "", "Pénalités estimées", "211 k DT", "<small>M-2026-021, 34 jours de retard</small><div class=\"stk\"><i style=\"width:70%;background:var(--warn)\"></i></div>"],
      ["board", "ris", "Analyse des risques", "5 risques identifiés", "<small>2 à criticité élevée</small><span class=\"st risk\">À surveiller</span>"],
      ["board", "plan", "Planification", "Échéance dans 3 jours", "<small>M-2026-033, Kairouan</small><span class=\"st risk\">À surveiller</span>"]] },
  ar: { hk: "مساعدون صُمّموا لطريقة عمل الوكالة الفعلية", hv: "مجسّم ثلاثي الأبعاد لمنطقة صناعية. انقر على قطعة للتفاصيل.",
    q: ["ما هي الصفقات المتأخرة؟", "ما هي الإجراءات لصفقة بـ 420 ألف د؟", "لخّص مخاطر المحفظة"],
    cards: [
      ["board", "port", "لوحة القيادة", "3 قرارات منتظرة", "<small>ملحق، إسناد، دفع</small>"],
      ["passation", "", "إبرام الصفقات", "عتبة الإجراء", "<small>الأمر عدد 1039 لسنة 2014</small><span class=\"st ok\">تم التحقق</span>"],
      ["passation", "", "ملف M-2026-044", "وثيقتان ناقصتان", "<span class=\"st risk\">للاستكمال</span>"],
      ["execution", "", "الخطايا المقدّرة", "211 أ د", "<small>M-2026-021، تأخير 34 يوما</small><div class=\"stk\"><i style=\"width:70%;background:var(--warn)\"></i></div>"],
      ["board", "ris", "تحليل المخاطر", "5 مخاطر مرصودة", "<small>2 بخطورة مرتفعة</small><span class=\"st risk\">تحت المراقبة</span>"],
      ["board", "plan", "التخطيط", "أجل بعد 3 أيام", "<small>M-2026-033، القيروان</small><span class=\"st risk\">تحت المراقبة</span>"]] }
};
const NAT = { fr: { dec: "Décisionnelle", fin: "Financière", plan: "Planification", risk: "Analyse des risques", tech: "Technique", contr: "Contractuelle", admin: "Administrative" }, ar: { dec: "قرار", fin: "مالي", plan: "تخطيط", risk: "تحليل المخاطر", tech: "فني", contr: "تعاقدي", admin: "إداري" } };
const NATS = { chat: ["dec", "fin", "plan", "risk", "tech", "contr", "admin"], port: ["dec", "contr", "plan"], fin: ["fin", "contr"], plan: ["plan", "tech"], ris: ["risk", "fin", "contr"], conf: ["dec", "contr", "admin"], maq: ["tech", "dec", "admin"] };
const ASSIST = {
  passation: { k: "pass", s: "passs", p: { fr: ["Quelle procédure pour un marché estimé à 420 000 DT TTC ?", "Quelles pièces manquent au dossier M-2026-044 ?"], ar: ["ما هي الإجراءات لصفقة مقدّرة بـ420 ألف د؟", "ما هي الوثائق الناقصة في ملف M-2026-044؟"] } },
  execution: { k: "exec", s: "execs", p: { fr: ["Calcule les pénalités de retard du marché M-2026-021", "Où en est le décompte n°3 de M-2026-033 ?"], ar: ["احسب خطايا التأخير للصفقة M-2026-021", "أين وصل الكشف عدد 3 للصفقة M-2026-033؟"] } },
  dg: { k: "dg", s: "dgs", p: { fr: ["Quels marchés sont en retard ?", "Résume les risques du portefeuille"], ar: ["ما هي الصفقات المتأخرة؟", "لخّص مخاطر المحفظة"] } }
};

/* ---------- Langues : 4 langues complètes (fr, ar, en, tnh) ---------- */
const LANGS = ["fr", "ar", "en", "tnh"];
const LOC = { fr: "fr-FR", ar: "ar-TN", en: "en-GB", tnh: "fr-FR" };
/* tnh = tounsi écrit en arabizi (lettres latines + chiffres 3 7 9 5 8 2), sens de lecture gauche → droite */
Object.assign(T.fr, {
  bot_hello: "Bonjour ! Je suis AFIF Bot. Posez-moi une question ou dictez-la avec le micro.",
  err: "Impossible de joindre AFIF. Réessayez dans un instant.", no3d: "3D indisponible : bibliothèque non chargée.",
  hRisk: "Risque", hProb: "Probabilité", hImp: "Impact", hCrit: "Criticité /9", dlay: "Retard (j)", remain: "restant", askLot: "Analyse le lot ",
  theme: "Thème", langAria: "Langue", ttsTip: "Lire les réponses à voix haute", closeTip: "Fermer", micTip: "Dicter (parler)",
});
Object.assign(T.ar, {
  bot_hello: "مرحبا! أنا AFIF Bot. اطرح عليّ سؤالا أو أمْلِه باستخدام الميكروفون.",
  err: "تعذّر الاتصال بـ AFIF. أعد المحاولة بعد قليل.", no3d: "العرض ثلاثي الأبعاد غير متوفر: لم يتم تحميل المكتبة.",
  hRisk: "المخاطرة", hProb: "الاحتمال", hImp: "الأثر", hCrit: "الخطورة /9", dlay: "التأخير (ي)", remain: "متبقي", askLot: "حلّل القطعة ",
  theme: "المظهر", langAria: "اللغة", ttsTip: "قراءة الإجابات بصوت عال", closeTip: "إغلاق", micTip: "إملاء صوتي",
});

T.en = { pass: "Procurement", passs: "Legal and procedural", exec: "Contract execution", execs: "Contractual, financial, technical", dg: "General Management", dgs: "Decision-making and steering",
  h1: "Contract portfolio", sub: "Consolidated data from the decision-support warehouse. Indicators are steering aids; decisions remain with authorised people.",
  k1: "Contracts tracked", k2: "Amount (M DT)", k3: "Late contracts", k4: "Decisions pending", phys: "Physical progress", fin: "Financial progress", prog: "Progress by contract",
  al: "Upcoming deadlines", q: "Decisions pending", val: "Approve", ret: "Send back", done: "Approved", back: "Sent back", tbl: "All contracts", obj: "Subject", ph: "Phase", pp: "Procurement", ee: "Execution", ech: "Deadline", stt: "Status", late: "Late", risk: "To watch", ok: "On schedule", d: "d",
  gov: "The assistant analyses, checks, calculates and prepares drafts. Award, approval, signature, notification and payment remain subject to human validation.", send: "Send", ph1: "Ask your question…", src: "Sources", needs: "Draft to be validated by the authorised person.", nat: "Nature", hi: "Hello, how can I help you?",
  tc: "Assistant", tpl: "Planning", tn: "Data types used", pk1: "Late contracts", pk2: "Average delay (days)", pk3: "Deadlines within 14 days", pk4: "Next deadline (days)", pj: "Deadlines", pd: "Cumulative delay by contract", jr: "D",
  tp: "Portfolio", tfi: "Finance", tr: "Risks and decisions", maq: "3D model", maqs: "Industrial zone lots", board: "Dashboard",
  s_vendu: "Sold", s_dispo: "Available", s_resa: "Reserved", s_dech: "Forfeited",
  fk1: "Lots", fk2: "Available", fk3: "Occupancy rate (%)", fk4: "Available value (M DT)", fz: "Lots by zone",
  insf: "Zone “{z}” has the most available lots ({n}). It can be offered first for marketing, subject to Management validation.",
  ik1: "Committed (M DT)", ik2: "Paid (M DT)", ik3: "Left to pay (M DT)", ik4: "Estimated penalties (k DT)", fg: "Financial – physical gap", fp: "Paid versus committed amount",
  rr: "Risk register", rm: "Matrix (probability on the x-axis, impact on the y-axis)", rec: "Recommendations for General Management",
  sim: "Extension simulation", simd: "Extension days", simr: "Remaining delay", simp: "Estimated penalty",
  simn: "Indicative simulation: 1 ‰ of the amount per day of delay. Granting an extension is up to the authorised person.",
  lot: "Lot", surf: "Area", prix: "Indicative price", pick: "Click a lot to see its details. Drag to rotate, scroll to zoom.", ana: "Analyse this lot", demo: "Simulated data for demonstration.",
  exp: "Report generation", expPdf: "PDF report", expCsv: "Export CSV", tCsv: "CSV report generated and downloaded.", tPdf: "Report preview: choose “Save as PDF” in the print dialog.", rap: "Report – AFI contract portfolio", gend: "Generated on",
  bot_hello: "Hello! I’m AFIF Bot. Ask a question or dictate it with the microphone.", ttsOn: "Voice reading enabled.", ttsOff: "Voice reading disabled.", micOn: "I’m listening…", micOff: "Microphone stopped.", noTts: "Speech synthesis is not available in this browser.", noStt: "Speech recognition is not available in this browser.",
  listen: "Listen", botSub: "Your voice assistant", botChoose: "Choose an assistant", attach: "Add a file or photo", removeAttachment: "Remove attachment", fileTooLarge: "Attachments must total no more than 10 MB.", fileReadError: "Unable to read a selected file.",
  err: "Unable to reach AFIF. Please try again in a moment.", no3d: "3D unavailable: library not loaded.",
  hRisk: "Risk", hProb: "Probability", hImp: "Impact", hCrit: "Criticality /9", dlay: "Delay (d)", remain: "left", askLot: "Analyse lot ",
  theme: "Theme", langAria: "Language", ttsTip: "Read answers aloud", closeTip: "Close", micTip: "Dictate (speak)",
};

T.tnh = { pass: "Passation el marchés", passs: "Juridique w procédural", exec: "Suivi mta3 el exécution", execs: "Contractuel, financier, technique", dg: "Direction Générale", dgs: "Décisionnel w pilotage",
  h1: "Portefeuille mta3 el marchés", sub: "Données mjam3a mel entrepôt décisionnel. El indicateurs ysa3dou fil pilotage, ama el décisions yab9aw 3and el nass el moxawla.",
  k1: "Marchés mtab3in", k2: "Montant (M DT)", k3: "Marchés fil retard", k4: "Décisions mestanya", phys: "Avancement physique", fin: "Avancement financier", prog: "Avancement par marché",
  al: "Échéances 9rib", q: "Décisions mestanya", val: "Valider", ret: "Raja3", done: "Validée", back: "Mraj3a", tbl: "Kol el marchés", obj: "Objet", ph: "Phase", pp: "Passation", ee: "Exécution", ech: "Échéance", stt: "Statut", late: "Retard", risk: "Lazem mourakba", ok: "Fil délais", d: "j",
  gov: "El assistant y7allel, ychouf, y7seb w yjahhez projets. El attribution, approbation, signature w paiement yab9aw yetvalidaw men insén moxawal.", send: "Ab3ath", ph1: "Es2el souélek…", src: "Sources", needs: "Projet lazem yvalidih el chakhs el moxawal.", nat: "Nature", hi: "Aslema, kifech nnajem n3awnek ?",
  tc: "Assistant", tpl: "Planification", tn: "Natures de données el mesta3mla", pk1: "Marchés fil retard", pk2: "Retard moyen (jours)", pk3: "Échéances fi 14 jour", pk4: "Prochaine échéance (jours)", pj: "Échéances", pd: "Retard mtrakem par marché", jr: "J",
  tp: "Portefeuille", tfi: "Finances", tr: "Risques w décisions", maq: "Maquette 3D", maqs: "Lots mta3 el zones industrielles", board: "Tableau de bord",
  s_vendu: "Mabi3", s_dispo: "Mawjoud", s_resa: "Mahjouz", s_dech: "Déchéance",
  fk1: "Lots", fk2: "Mawjoudin", fk3: "Taux d’occupation (%)", fk4: "Valeur mawjouda (M DT)", fz: "Tawzi3 el lots par zone",
  insf: "Zone « {z} » fiha akther lots mawjoudin ({n}). Tnajem tet9addem lel commercialisation en priorité, ba3d validation mta3 el Direction.",
  ik1: "Engagé (M DT)", ik2: "Payé (M DT)", ik3: "Li bka yetkhalles (M DT)", ik4: "Pénalités mt9addra (k DT)", fg: "Fark financier – physique", fp: "Payé 9bal el montant el engagé",
  rr: "Registre mta3 el risques", rm: "Matrice (probabilité fil abscisse, impact fil ordonnée)", rec: "Recommandations lel Direction Générale",
  sim: "Simulation mta3 prorogation", simd: "Jours mta3 prorogation", simr: "Retard li bka", simp: "Pénalité mt9addra",
  simn: "Simulation indicative : 1 ‰ mel montant fi koll nhar retard. El prorogation ya3tiha el chakhs el moxawal.",
  lot: "Lot", surf: "Surface", prix: "Prix indicatif", pick: "Enzel 3la lot bech tchouf détails mta3ou. Jarr bech tdawwer, w molette bech tkabber.", ana: "7allel el lot hedha", demo: "Données msimulées lel démo.",
  exp: "Génération mta3 rapport", expPdf: "Rapport PDF", expCsv: "Exporter CSV", tCsv: "Rapport CSV tgénéra w tna99al.", tPdf: "Aperçu mta3 rapport : ekhtar « Enregistrer au format PDF » fil fenêtre d’impression.", rap: "Rapport – Portefeuille mta3 marchés AFI", gend: "Tgénéra fi",
  bot_hello: "Aslema ! Ena AFIF Bot. Es2elni swél wala dictih bil micro.", ttsOn: "El 9raya bil sawt tab9et.", ttsOff: "El 9raya bil sawt tw9fet.", micOn: "Nesma3 fik…", micOff: "El micro tw9ef.", noTts: "El synthèse vocale mouch mawjouda fil navigateur hedha.", noStt: "El reconnaissance vocale mouch mawjouda fil navigateur hedha.",
  listen: "Isma3", botSub: "Assistant mta3 el sawt mta3ek", botChoose: "Ekhtar assistant", attach: "Zid fichier wala taswira", removeAttachment: "Na77i el fichier", fileTooLarge: "Majmou3 el fichiers lezem ma yfoutch 10 Mo.", fileReadError: "Ma najamtech na9ra el fichier.",
  err: "Ma najamtech nwassel lel AFIF. 3awed jarreb ba3d chwaya.", no3d: "3D mouch mawjoud : el bibliothèque ma tcharjetch.",
  hRisk: "Risque", hProb: "Probabilité", hImp: "Impact", hCrit: "Criticité /9", dlay: "Retard (j)", remain: "li bka", askLot: "7allel el lot ",
  theme: "Thème", langAria: "Loughha", ttsTip: "Isma3 el jawabat bil sawt", closeTip: "Sakker", micTip: "Dicti b sawtek",
};

/* Étiquettes module conformité (4 langues) */
Object.assign(T.fr, { cf: "Conformité", cfTitre: "Plan de passation – conformité", cfSous: "Vérification automatique des procédures (seuils art. 50 – paramétrage à valider par le juriste) et des délais J0/J60/J90/J120.", cfPlan: "Vérification ligne à ligne", cfObj: "Objet", cfMt: "Montant", cfPrev: "Procédure déclarée", cfReq: "Procédure requise", cfConf: "Conformité", cfJ0: "J0 / notification", cfNot: "Notification J120 :", cfOk: "Conforme", cfKo: "Non conforme", cfSeuils: "Seuils (paramétrage éditable)", cfDelais: "Délais (J0 + n jours)", cfEdit: "Valeurs de démonstration : à vérifier et valider par le juriste avant tout usage.", cfPen: "Calcul des pénalités (règle fixe, non-IA)", cfPamt: "Montant du marché", cfPdays: "Jours de retard", cfPbrut: "Pénalité brute", cfPappl: "Pénalité applicable (plafonnée)", cfPEdit: "Taux et plafond éditables dans la configuration ; aucune pénalité n’est appliquée sans validation humaine.", cfS1: "Offre de prix", cfS2: "Consultation", cfS3: "Appel d’offres" });
Object.assign(T.ar, { cf: "المطابقة", cfTitre: "خطة الإبرام – المطابقة", cfSous: "تحقق آلي من الإجراءات (عتبات المادة 50 – إعدادات يجب أن يصادق عليها القانوني) وآجال J0/J60/J90/J120.", cfPlan: "تحقق سطرا بسطر", cfObj: "الموضوع", cfMt: "المبلغ", cfPrev: "الإجراء المصرّح به", cfReq: "الإجراء المطلوب", cfConf: "المطابقة", cfJ0: "J0 / الإعلام", cfNot: "الإعلام J120 :", cfOk: "مطابق", cfKo: "غير مطابق", cfSeuils: "العتبات (إعدادات قابلة للتعديل)", cfDelais: "الآجال (J0 + عدد أيام)", cfEdit: "قيم للعرض التجريبي : يجب التحقق منها ومصادقتها من القانوني قبل أي استعمال.", cfPen: "حساب الخطايا (قاعدة ثابتة، ليست ذكاء اصطناعي)", cfPamt: "مبلغ الصفقة", cfPdays: "أيام التأخير", cfPbrut: "الخطية الإجمالية", cfPappl: "الخطية المطبّقة (بسقف)", cfPEdit: "النسبة والسقف قابلة للتعديل في الإعدادات؛ لا تُطبَّق أي خطية دون مصادقة بشرية.", cfS1: "عرض سعر", cfS2: "استشارة", cfS3: "نداء عروض" });
Object.assign(T.en, { cf: "Compliance", cfTitre: "Procurement plan – compliance", cfSous: "Automatic check of procedures (art. 50 thresholds – settings to be validated by the legal counsel) and of J0/J60/J90/J120 deadlines.", cfPlan: "Line-by-line check", cfObj: "Subject", cfMt: "Amount", cfPrev: "Stated procedure", cfReq: "Required procedure", cfConf: "Compliance", cfJ0: "J0 / notification", cfNot: "Notification J120:", cfOk: "Compliant", cfKo: "Non-compliant", cfSeuils: "Thresholds (editable settings)", cfDelais: "Deadlines (J0 + n days)", cfEdit: "Demo values: to be checked and approved by the legal counsel before any use.", cfPen: "Penalty calculation (fixed rule, not AI)", cfPamt: "Contract amount", cfPdays: "Days of delay", cfPbrut: "Gross penalty", cfPappl: "Applicable penalty (capped)", cfPEdit: "Rate and cap are editable in the configuration; no penalty is applied without human validation.", cfS1: "Price quote", cfS2: "Consultation", cfS3: "Call for tenders" });
Object.assign(T.tnh, { cf: "Conformité", cfTitre: "Plan de passation – conformité", cfSous: "Tthakké el procédures automatiquement (seuils art. 50 – paramétrage lezm yetvalidih el juriste) w el délais J0/J60/J90/J120.", cfPlan: "Tthakké sa3r b sa3r", cfObj: "Objet", cfMt: "Montant", cfPrev: "Procédure m3awna", cfReq: "Procédure mtlouba", cfConf: "Conformité", cfJ0: "J0 / notification", cfNot: "Notification J120 :", cfOk: "Mouafek", cfKo: "Mouch mouafek", cfSeuils: "Seuils (paramétrage ynajem yetbadel)", cfDelais: "Délais (J0 + n jours)", cfEdit: "Valeurs mta3 démo : lezm yetthabbtou w yetvalidaw men el juriste 9bal ay sta3mel.", cfPen: "7seb el pénalités (9a3da thabta, mouch IA)", cfPamt: "Montant mta3 el marché", cfPdays: "Ayyem mta3 el retard", cfPbrut: "Pénalité brute", cfPappl: "Pénalité metbabba9 (b plafond)", cfPEdit: "El taux w el plafond ynajem yetbadlou fil configuration ; ma tetbbenech 7atta pénalité bla validation mta3 el insén.", cfS1: "Offre de prix", cfS2: "Consultation", cfS3: "Appel d’offres" });
Object.assign(T.fr, { kProgress: "Avancement physique moyen", kAlerts: "Alertes à traiter", cfHT: "Montant HT (DT)", cfTTC: "Montant TTC (DT)", cfReqHT: "Procédure requise HT", cfReqTTC: "Procédure requise TTC", cfReview: "À confirmer HT/TTC", cfMissingBase: "Base HT/TTC manquante", cfImport: "Importer le plan annuel (CSV)", cfImportFormat: "Colonnes : id; objet; montant_ht_dt; montant_ttc_dt; procedure_declaree; date_j0. Dates jj/mm/aaaa. Au moins un montant HT/TTC requis. Import temporaire à cette session.", cfPlanImported: "Plan annuel importé.", cfBadPlan: "CSV invalide : vérifiez les colonnes et les valeurs requises.", cfAlert: "Alerte J120−45", cfAlertDue: "Alerte à traiter", cfAlertPending: "Alerte à venir", cfNoAlerts: "Aucune alerte J120−45 active.", cfDeadlineNote: "Calculs calendaires indicatifs, à confirmer par le juriste. Les délais des articles 51–104 doivent être paramétrés depuis une source validée. Cette page ne déclenche pas de notification.", cfSourceDateMissing: "date de source non renseignée", cfNoSource: "Aucune source fournie : réponse juridique à vérifier.", cfConflict: "Conflit entre sources", cfContact: "Contact à solliciter", cfContactFallback: "Service des marchés de l’AFI (contact nominatif à configurer)" });
Object.assign(T.ar, { kProgress: "متوسط التقدم المادي", kAlerts: "تنبيهات للمعالجة", cfHT: "المبلغ دون أداءات (د.ت)", cfTTC: "المبلغ مع الأداءات (د.ت)", cfReqHT: "الإجراء المطلوب دون أداءات", cfReqTTC: "الإجراء المطلوب مع الأداءات", cfReview: "يجب التثبت من HT/TTC", cfMissingBase: "مبلغ HT/TTC مفقود", cfImport: "استيراد الخطة السنوية (CSV)", cfImportFormat: "الأعمدة: id; objet; montant_ht_dt; montant_ttc_dt; procedure_declaree; date_j0. التاريخ يوم/شهر/سنة. يجب إدخال مبلغ HT أو TTC على الأقل. الاستيراد مؤقت لهذه الجلسة.", cfPlanImported: "تم استيراد الخطة السنوية.", cfBadPlan: "ملف CSV غير صالح: تحقق من الأعمدة والقيم المطلوبة.", cfAlert: "تنبيه J120−45", cfAlertDue: "تنبيه للمعالجة", cfAlertPending: "تنبيه قادم", cfNoAlerts: "لا توجد تنبيهات J120−45 نشطة.", cfDeadlineNote: "الحسابات بالأيام التقويمية إرشادية ويجب أن يصادق عليها القانوني. يجب إعداد آجال المواد 51–104 بالاستناد إلى مصدر معتمد. هذه الصفحة لا ترسل تنبيهات.", cfSourceDateMissing: "تاريخ المصدر غير متوفر", cfNoSource: "لا يوجد مصدر: يجب التثبت من الإجابة القانونية.", cfConflict: "تعارض بين المصادر", cfContact: "جهة الاتصال", cfContactFallback: "مصلحة الصفقات بالوكالة (يجب إعداد جهة اتصال)" });
Object.assign(T.en, { kProgress: "Average physical progress", kAlerts: "Alerts to review", cfHT: "Amount excluding tax (DT)", cfTTC: "Amount including tax (DT)", cfReqHT: "Required procedure HT", cfReqTTC: "Required procedure TTC", cfReview: "Confirm HT/TTC basis", cfMissingBase: "HT/TTC amount missing", cfImport: "Import annual plan (CSV)", cfImportFormat: "Columns: id; objet; montant_ht_dt; montant_ttc_dt; procedure_declaree; date_j0. Dates DD/MM/YYYY. At least one HT/TTC amount is required. Import is temporary for this session.", cfPlanImported: "Annual plan imported.", cfBadPlan: "Invalid CSV: check the required columns and values.", cfAlert: "J120−45 alert", cfAlertDue: "Alert to review", cfAlertPending: "Upcoming alert", cfNoAlerts: "No active J120−45 alerts.", cfDeadlineNote: "Indicative calendar-day calculations must be confirmed by legal counsel. Deadlines under Articles 51–104 require validated source settings. This page does not send notifications.", cfSourceDateMissing: "source date not provided", cfNoSource: "No source provided: verify this legal answer.", cfConflict: "Conflicting sources", cfContact: "Contact", cfContactFallback: "AFI procurement service (named contact not configured)" });
Object.assign(T.tnh, { kProgress: "Moyenne avancement physique", kAlerts: "Alertes lezem tetchouf", cfHT: "Montant HT (DT)", cfTTC: "Montant TTC (DT)", cfReqHT: "Procédure lezm HT", cfReqTTC: "Procédure lezm TTC", cfReview: "Thabbet HT/TTC", cfMissingBase: "Montant HT/TTC mawjoudch", cfImport: "Importi el plan annuel (CSV)", cfImportFormat: "Colonnes: id; objet; montant_ht_dt; montant_ttc_dt; procedure_declaree; date_j0. Date jj/mm/aaaa. Lezem montant HT wala TTC au moins. Import temporaire lel session hedhi.", cfPlanImported: "El plan annuel timporta.", cfBadPlan: "CSV ghalet: thabbet fil colonnes w les valeurs.", cfAlert: "Alerte J120−45", cfAlertDue: "Alerte lezem tet3alaj", cfAlertPending: "Alerte jeya", cfNoAlerts: "Ma fama 7atta alerte J120−45 active.", cfDeadlineNote: "Les calculs en jours calendaires indicatifs, le juriste lezm yvalidihom. Les délais art. 51–104 lezm yetconfiguraw b source validée. El page hedhi ma teb3athch notifications.", cfSourceDateMissing: "date source ma fammech", cfNoSource: "Ma fama 7atta source: lezem tthabet fil jawab juridique.", cfConflict: "Sources fihom ta3arodh", cfContact: "Contact", cfContactFallback: "Service des marchés AFI (contact nominatif à configurer)" });
Object.assign(T.fr, { cfReqHT: "Procédure indicative HT", cfReqTTC: "Procédure indicative TTC", cfHTRuleMissing: "Seuils HT non configurés", cfRulesUnvalidated: "Seuils TTC à valider par le juriste", cfImportFormat: "Colonnes : id; objet; montant_ht_dt; montant_ttc_dt; procedure_declaree; date_j0. Dates jj/mm/aaaa. Les deux colonnes de montant sont requises. Import temporaire à cette session.", cfDeadlineNote: "Calculs calendaires indicatifs, à confirmer par le juriste. Le point de départ de l’évaluation +15 jours et les délais des articles 51–104 doivent être paramétrés depuis une source validée. Cette page ne déclenche pas de notification." });
Object.assign(T.ar, { cfReqHT: "الإجراء التقديري HT", cfReqTTC: "الإجراء التقديري TTC", cfHTRuleMissing: "عتبات HT غير مضبوطة", cfRulesUnvalidated: "يجب أن يصادق القانوني على عتبات TTC", cfImportFormat: "الأعمدة: id; objet; montant_ht_dt; montant_ttc_dt; procedure_declaree; date_j0. التاريخ يوم/شهر/سنة. عمودا المبلغ مطلوبان. الاستيراد مؤقت لهذه الجلسة.", cfDeadlineNote: "الحسابات بالأيام التقويمية إرشادية ويجب أن يصادق عليها القانوني. يجب تحديد نقطة بداية مهلة التقييم +15 يوما وآجال المواد 51–104 من مصدر معتمد. هذه الصفحة لا ترسل تنبيهات." });
Object.assign(T.en, { cfReqHT: "Indicative procedure HT", cfReqTTC: "Indicative procedure TTC", cfHTRuleMissing: "HT thresholds not configured", cfRulesUnvalidated: "TTC thresholds need legal approval", cfImportFormat: "Columns: id; objet; montant_ht_dt; montant_ttc_dt; procedure_declaree; date_j0. Dates DD/MM/YYYY. Both amount columns are required. Import is temporary for this session.", cfDeadlineNote: "Indicative calendar-day calculations need legal approval. The start point for evaluation +15 days and deadlines under Articles 51–104 must come from validated sources. This page does not send notifications." });
Object.assign(T.tnh, { cfReqHT: "Procédure indicative HT", cfReqTTC: "Procédure indicative TTC", cfHTRuleMissing: "Seuils HT ma configuriwch", cfRulesUnvalidated: "Seuils TTC lezem yvalidihom el juriste", cfImportFormat: "Colonnes: id; objet; montant_ht_dt; montant_ttc_dt; procedure_declaree; date_j0. Date jj/mm/aaaa. Les deux colonnes montant lezm mawjoudin. Import temporaire lel session hedhi.", cfDeadlineNote: "Les calculs en jours calendaires indicatifs, le juriste lezm yvalidihom. Point de départ évaluation +15 jours w délais art. 51–104 lezm yetconfiguraw b source validée. El page hedhi ma teb3athch notifications." });

H.en = { hp: "AI assistants that prepare action on your contracts: they check texts, clauses, amounts and deadlines, and prepare draft documents. Your teams decide.", c1: "Dashboard",
  flow: [["Understand the objective", "The need is rephrased and linked to a contract."], ["Coordinate the checks", "Texts, clauses, amounts and deadlines are checked with their sources and versions."], ["Prepare the action", "A draft is proposed. The authorised person validates."]],
  agt: "Three assistants, one shared data foundation", open: "Open", d_passation: "Compliance, thresholds, documents, publicity and bid evaluation.", d_execution: "Service orders, statements, penalties, amendments and acceptances.", d_dg: "Portfolio, delays, risks and pending decisions.",
  gv: [["Traceable", "Every answer cites its sources and their version."], ["Under human control", "Award, approval, signature and payment remain with authorised people."], ["Careful", "When in doubt or when information is missing, the assistant says so."]] };
H.tnh = { hp: "Assistants IA yjahhzou el 3amal 3la marchéthom : ychoufou el nosous, el clauses, el montants w el délais, w yjahhzou projets mta3 documents. El équipes mta3kom hiya li t9arrer.", c1: "Tableau de bord",
  flow: [["Nefhmou el objectif", "El besoin yet3awed yetsaggh w yertabet bi marché."], ["Ntansa9ou el vérifications", "El nosous, el clauses, el montants w el délais yetchakkou m3a sources mta3hom w versions."], ["Njahhzou el action", "Yet9tarah projet, w el chakhs el moxawal yvalidih."]],
  agt: "Tlata assistants, nafs el base mta3 données", open: "Eftah", d_passation: "Conformité, seuils, pièces, publicité w évaluation mta3 el offres.", d_execution: "Ordres de service, décomptes, pénalités, avenants w réceptions.", d_dg: "Portefeuille, retards, risques w décisions mestanya.",
  gv: [["Traçable", "Koll jawab yedhkor les sources w version mta3hom."], ["Taht contrôle men el nass", "Attribution, approbation, signature w paiement yab9aw 3and el nass el moxawla."], ["7athir", "Ki ykoun famma chakk wala info naa9sa, el assistant ynabbeh."]] };

HC.en = { hk: "Assistants designed for the way AFI really works", hv: "3D model of an industrial zone. Click a lot for details.",
  q: ["Which contracts are late?", "Which procedure for 420,000 DT incl. VAT?", "Summarise the portfolio risks"],
  cards: [
    ["board", "port", "Dashboard", "3 decisions pending", "<small>Amendment, award, payment</small>"],
    ["passation", "", "Procurement", "Procedure threshold", "<small>Decree No. 2014-1039</small><span class=\"st ok\">Verified</span>"],
    ["passation", "", "File M-2026-044", "2 documents missing", "<span class=\"st risk\">To complete</span>"],
    ["execution", "", "Estimated penalties", "211 k DT", "<small>M-2026-021, 34 days late</small><div class=\"stk\"><i style=\"width:70%;background:var(--warn)\"></i></div>"],
    ["board", "ris", "Risk analysis", "5 risks identified", "<small>2 with high criticality</small><span class=\"st risk\">To watch</span>"],
    ["board", "plan", "Planning", "Deadline in 3 days", "<small>M-2026-033, Kairouan</small><span class=\"st risk\">To watch</span>"]] };
HC.tnh = { hk: "Assistants msanna3in 3la kifech el AFI tekhdem fil 7a9i9a", hv: "Maquette 3D mta3 zone industrielle. Enzel 3la lot bech tchouf détails.",
  q: ["Chkoun el marchés fil retard ?", "Chnouwa el procédure l 420 000 DT TTC ?", "Lakhkhasli el risques mta3 el portefeuille"],
  cards: [
    ["board", "port", "Tableau de bord", "3 décisions mestanya", "<small>Avenant, attribution, paiement</small>"],
    ["passation", "", "Passation", "Seuil mta3 procédure", "<small>Décret n° 2014-1039</small><span class=\"st ok\">Mthabbet</span>"],
    ["passation", "", "Dossier M-2026-044", "2 pièces naa9sin", "<span class=\"st risk\">Lazem yetkammel</span>"],
    ["execution", "", "Pénalités mt9addra", "211 k DT", "<small>M-2026-021, 34 nhar retard</small><div class=\"stk\"><i style=\"width:70%;background:var(--warn)\"></i></div>"],
    ["board", "ris", "Analyse mta3 risques", "5 risques mawjoudin", "<small>2 criticité 3alya</small><span class=\"st risk\">Lazem mourakba</span>"],
    ["board", "plan", "Planification", "Échéance fi 3 ayyem", "<small>M-2026-033, Kairouan</small><span class=\"st risk\">Lazem mourakba</span>"]] };

NAT.en = { dec: "Decision-making", fin: "Financial", plan: "Planning", risk: "Risk analysis", tech: "Technical", contr: "Contractual", admin: "Administrative" };
NAT.tnh = { dec: "Décisionnelle", fin: "Financière", plan: "Planification", risk: "Analyse mta3 risques", tech: "Technique", contr: "Contractuelle", admin: "Administrative" };

ASSIST.passation.p.en = ["Which procedure for a contract estimated at 420,000 DT incl. VAT?", "Which documents are missing from file M-2026-044?"];
ASSIST.passation.p.tnh = ["Chnouwa el procédure l marché m9addar b 420 000 DT TTC ?", "Chnouwa el pièces naa9sin fil dossier M-2026-044 ?"];
ASSIST.execution.p.en = ["Calculate the late penalties for contract M-2026-021", "Where is statement no. 3 of M-2026-033?"];
ASSIST.execution.p.tnh = ["7seb el pénalités mta3 el retard lel marché M-2026-021", "Win wasel el décompte n°3 mta3 M-2026-033 ?"];
ASSIST.dg.p.en = ["Which contracts are late?", "Summarise the portfolio risks"];
ASSIST.dg.p.tnh = ["Chkoun el marchés fil retard ?", "Lakhkhasli el risques mta3 el portefeuille"];

/* ============================================================================
   MODULE RÈGLES FIXES (calcul 100 % déterministe, JAMAIS par IA)
   ⚠️ VALEURS À VÉRIFIER PAR LE JURISTE : les seuils et taux ci-dessous sont un
   paramétrage ÉDITABLE, non sourcé. Aucun article de texte n'est cité ici
   automatiquement : à confirmer avant tout usage.
   ============================================================================ */
const CONF = {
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
/* Les seuils sont en DT ; HT ne peut pas être contrôlé tant que ses seuils validés manquent. */
function procedureRequise(montantDT, base = "TTC") {
  const seuils = base === "HT" ? CONF.seuilsHT : CONF.seuils;
  return Number.isFinite(montantDT) && seuils ? seuils.find(s => montantDT <= s.max) || seuils[seuils.length - 1] : null;
}
function parseDateDMY(value) {
  const iso = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(value || "").trim());
  const dmy = /^(\d{1,2})\/(\d{1,2})\/(\d{4})$/.exec(String(value || "").trim());
  if (!iso && !dmy) return null;
  const year = Number(iso ? iso[1] : dmy[3]), month = Number(iso ? iso[2] : dmy[2]), day = Number(iso ? iso[3] : dmy[1]);
  const date = new Date(year, month - 1, day);
  return date.getFullYear() === year && date.getMonth() === month - 1 && date.getDate() === day ? date : null;
}
const addDays = (date, days) => { const result = new Date(date); result.setDate(result.getDate() + days); return result; };
const formatDate = date => date.toLocaleDateString(LOC[lang]);
function daysFromToday(date) {
  const today = new Date(); today.setHours(0, 0, 0, 0);
  return Math.round((Date.UTC(date.getFullYear(), date.getMonth(), date.getDate()) - Date.UTC(today.getFullYear(), today.getMonth(), today.getDate())) / 864e5);
}
function jalons(j0Str) {
  const J0 = parseDateDMY(j0Str);
  if (!J0) return null;
  const plus = n => formatDate(addDays(J0, n));
  return { J0: formatDate(J0), ouverture: plus(CONF.delais.ouverture.j), attribution: plus(CONF.delais.attribution.j), definitive: plus(CONF.delais.definitive.j), notification: plus(CONF.delais.notification.j), evaluation: plus(CONF.delais.evaluation.j), alertDate: addDays(J0, CONF.delais.notification.j - 45), notificationDate: addDays(J0, CONF.delais.notification.j) };
}
/* Pénalité = taux × montant × jours, plafonnée à 5 % (règle fixe, non-IA) */
function penalite(montantMDT, jours) { const brut = montantMDT * 1e6 * (CONF.penalite.tauxJournalierPct / 100) * jours, plafond = montantMDT * 1e6 * CONF.penalite.plafondPct / 100;
  return { brut: brut / 1e3, plafond: plafond / 1e3, appliquee: Math.min(brut, plafond) / 1e3, plafonne: brut > plafond }; }
/* Plan de passation (données de démonstration) */
let PLAN = [
  { id: "P-2026-001", fr: "Fourniture de mobilier de bureau", ar: "تزويد بأثاث مكتبي", en: "Office furniture supply", tnh: "Fourniture mobilier de bureau", mt: 0.045, prev: "appOffre", j0: "10/11/2026" },
  { id: "P-2026-002", fr: "Travaux d'aménagement-second œuvre", ar: "أعمال تهيئة من الداخل", en: "Fitting-out works", tnh: "Travaux aménagement second œuvre", mt: 0.62, prev: "consult", j0: "05/11/2026" },
  { id: "P-2026-003", fr: "Étude d'exécution zone industrielle", ar: "دراسة تنفيذ منطقة صناعية", en: "Execution study, industrial zone", tnh: "Étude d'exécution zone industrielle", mt: 1.2, prev: "appelOffres", j0: "20/11/2026" },
  { id: "P-2026-004", fr: "Maintenance informatique", ar: "صيانة إعلامية", en: "IT maintenance", tnh: "Maintenance informatique", mt: 0.09, prev: "appOffre", j0: "15/11/2026" }
];
function csvTable(text) {
  text = text.replace(/^\uFEFF/, "");
  const firstLine = text.split(/\r?\n/, 1)[0] || "";
  const delimiter = (firstLine.match(/;/g) || []).length >= (firstLine.match(/,/g) || []).length ? ";" : ",";
  const rows = []; let row = [], field = "", quoted = false;
  for (let i = 0; i < text.length; i++) {
    const ch = text[i];
    if (quoted && ch === '"' && text[i + 1] === '"') { field += '"'; i++; }
    else if (ch === '"') quoted = !quoted;
    else if (!quoted && ch === delimiter) { row.push(field.trim()); field = ""; }
    else if (!quoted && (ch === "\n" || ch === "\r")) {
      if (ch === "\r" && text[i + 1] === "\n") i++;
      row.push(field.trim()); field = "";
      if (row.some(cell => cell)) rows.push(row);
      row = [];
    } else field += ch;
  }
  row.push(field.trim());
  if (row.some(cell => cell)) rows.push(row);
  if (quoted) throw new Error("Unclosed quoted CSV field");
  return rows;
}
const normalizedHeader = value => String(value).normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().replace(/[^a-z0-9]+/g, "_").replace(/^_|_$/g, "");
function normalizeProcedure(value) {
  const key = normalizedHeader(value).replace(/_/g, "");
  const procedures = { appoffre: "appOffre", offredeprix: "appOffre", consult: "consult", consultation: "consult", appeloffres: "appelOffres", appeldoffres: "appelOffres" };
  return procedures[key] || null;
}
function parseAmountDT(value) {
  if (!String(value || "").trim()) return null;
  const amount = Number(String(value).replace(/[\s\u00a0]/g, "").replace(",", "."));
  return Number.isFinite(amount) && amount >= 0 ? amount : null;
}
function normalizeDate(value) {
  const date = parseDateDMY(value);
  return date ? [String(date.getDate()).padStart(2, "0"), String(date.getMonth() + 1).padStart(2, "0"), date.getFullYear()].join("/") : null;
}
function importAnnualPlan(text) {
  const rows = csvTable(text);
  if (rows.length < 2) throw new Error("CSV contains no procurement rows");
  const headers = rows[0].map(normalizedHeader), index = name => headers.indexOf(name);
  const idCol = index("id"), subjectCol = index("objet") >= 0 ? index("objet") : index("subject");
  const htCol = index("montant_ht_dt"), ttcCol = index("montant_ttc_dt");
  const procedureCol = index("procedure_declaree") >= 0 ? index("procedure_declaree") : index("procedure");
  const dateCol = index("date_j0") >= 0 ? index("date_j0") : index("j0");
  if ([idCol, subjectCol, procedureCol, dateCol, htCol, ttcCol].some(col => col < 0)) throw new Error("CSV is missing required columns");
  return rows.slice(1).map((cells, rowIndex) => {
    const rowNumber = rowIndex + 2, read = col => col < 0 ? "" : (cells[col] || "");
    const id = read(idCol), subject = read(subjectCol), procedure = normalizeProcedure(read(procedureCol)), j0 = normalizeDate(read(dateCol));
    const htDT = parseAmountDT(read(htCol)), ttcDT = parseAmountDT(read(ttcCol));
    if (!id || !subject || !procedure || !j0 || (htDT === null && ttcDT === null)) throw new Error("Invalid required value on CSV row " + rowNumber);
    return { id, fr: subject, ar: subject, en: subject, tnh: subject, htDT, ttcDT, prev: procedure, j0, imported: true };
  });
}
function deadlineAlertRecords() {
  const today = new Date(); today.setHours(0, 0, 0, 0);
  const latest = addDays(today, 45);
  return PLAN.flatMap(p => {
    const dates = jalons(p.j0);
    if (!dates || dates.alertDate > latest || dates.notificationDate < today) return [];
    return [{ id: p.id, subject: nm(p), alertDate: dates.alertDate, notificationDate: dates.notificationDate, due: dates.alertDate <= today }];
  }).sort((a, b) => a.alertDate - b.alertDate);
}
function evaluateProcedure(p) {
  const hasHT = Number.isFinite(p.htDT), hasTTC = Number.isFinite(p.ttcDT);
  const ht = hasHT ? procedureRequise(p.htDT, "HT") : null, ttc = hasTTC ? procedureRequise(p.ttcDT, "TTC") : null;
  const notices = [];
  if (!hasHT || !hasTTC) notices.push(t("cfMissingBase"));
  else {
    if (!ht) notices.push(t("cfHTRuleMissing"));
    if (!ttc || (ht && ttc && ht.id !== ttc.id)) notices.push(t("cfReview"));
    if (!CONF.seuilsValidated) notices.push(t("cfRulesUnvalidated"));
    if (!notices.length && p.prev !== ht.id) notices.push(t("cfKo"));
  }
  const result = notices.length ? notices.join(" · ") : t("cfOk");
  return { hasHT, hasTTC, ht, ttc, result, status: result === t("cfOk") ? "ok" : result === t("cfKo") ? "late" : "risk" };
}
function renderConf() {
  const rows = PLAN.map(p => {
    const evaluation = evaluateProcedure(p), { hasHT, hasTTC, ht, ttc, result, status } = evaluation, j = jalons(p.j0);
    const alert = j ? `<span class="st ${j.alertDate <= new Date() ? "risk" : "ok"}">${t(j.alertDate <= new Date() ? "cfAlertDue" : "cfAlertPending")}</span><br><small>${formatDate(j.alertDate)}</small>` : "—";
    return `<tr><td>${esc(p.id)}</td><td>${esc(nm(p))}</td><td>${hasHT ? num(p.htDT) : "—"}</td><td>${hasTTC ? num(p.ttcDT) : "—"}</td><td>${esc(t(ASSIST_LABEL(p.prev)))}</td><td>${ht ? esc(t(ASSIST_LABEL(ht.id))) : hasHT ? t("cfHTRuleMissing") : "—"}</td><td>${ttc ? esc(t(ASSIST_LABEL(ttc.id))) : "—"}</td><td><span class="st ${status}">${result}</span></td><td>${j ? j.J0 : "—"}<br><small>${t("cfNot")} ${j ? formatDate(j.notificationDate) : "—"}</small></td><td>${alert}</td></tr>`;
  }).join("");
  const seuils = CONF.seuils.map(s => `<div class="q"><span>${esc(s.label[lang])}</span><b>${s.max === Infinity ? "—" : num(s.max) + " DT"}</b></div>`).join("");
  const jal = Object.entries(CONF.delais).map(([k, v]) => `<div class="q"><span>${esc(v.label)}</span><b>J+${v.j}</b></div>`).join("");
  const alerts = deadlineAlertRecords(), alertRows = alerts.length ? alerts.map(a => `<li><span><b>${esc(a.id)}</b> ${esc(a.subject)}<br><small>${t("cfAlert")}: ${formatDate(a.alertDate)} · ${t("cfNot")} ${formatDate(a.notificationDate)}</small></span><span class="st ${a.due ? "risk" : "ok"}">${t(a.due ? "cfAlertDue" : "cfAlertPending")}</span></li>`).join("") : `<li>${t("cfNoAlerts")}</li>`;
  return `${expBar("conf")}<h1>${t("cfTitre")}</h1><p class="sub">${t("cfSous")}</p>
  <div class="gov">${IC.scale}<span>${t("cfJuriste")}</span></div>
  <section class="pn plan-import"><h2>${t("cfImport")}</h2><p class="note">${t("cfImportFormat")}</p><label class="btn p" for="annualPlanFile">${IC.doc} ${t("cfImport")}</label><input id="annualPlanFile" type="file" accept=".csv,text/csv" hidden></section>
  <section class="pn"><h2>${t("cfPlan")}</h2><div class="tw"><table><thead><tr><th>ID</th><th>${t("obj")}</th><th>${t("cfHT")}</th><th>${t("cfTTC")}</th><th>${t("cfPrev")}</th><th>${t("cfReqHT")}</th><th>${t("cfReqTTC")}</th><th>${t("cfConf")}</th><th>${t("cfJ0")}</th><th>${t("cfAlert")}</th></tr></thead><tbody>${rows}</tbody></table></div></section>
  <div class="grid"><section class="pn"><h2>${t("cfSeuils")}</h2>${seuils}<p class="note">${t("cfEdit")}</p></section><section class="pn"><h2>${t("cfDelais")}</h2>${jal}</section></div>
  <section class="pn"><h2>${t("cfAlert")}</h2><ul class="al">${alertRows}</ul><p class="note">${t("cfDeadlineNote")}</p></section>
  <section class="pn"><h2>${t("cfPen")}</h2><div class="kpis" style="grid-template-columns:1fr 1fr"><div><label>${t("cfPamt")} (M DT) <input id="penAmt" type="number" step="0.1" min="0" value="6.2"></label></div><div><label>${t("cfPdays")} <input id="penDays" type="number" step="1" min="0" value="34"></label></div></div>
  <div class="kpis" style="margin-top:12px"><div class="k"><b id="penBrut">—</b><span>${t("cfPbrut")}</span></div><div class="k bad"><b id="penAppl">—</b><span>${t("cfPappl")} (max ${CONF.penalite.plafondPct} %)</span></div></div><p class="note">${t("cfPEdit")}</p></section>`;
}
const ASSIST_LABEL = id => ({ appOffre: "cfS1", consult: "cfS2", appelOffres: "cfS3" }[id] || id);
function penCalc() { const a = +($id("penAmt")?.value || 0), d = +($id("penDays")?.value || 0), r = penalite(a, d);
  if ($id("penBrut")) { $id("penBrut").textContent = Math.round(r.brut) + " k DT"; $id("penAppl").textContent = Math.round(r.appliquee) + " k DT" + (r.plafonne ? " *" : ""); } }

/* ---------- Voix et envoi DANS la barre de discussion du chat ---------- */
function initChat() {
  const tts = $id("cTts"), mic = $id("cMic"); if (!tts) return;
  tts.innerHTML = IC.spk; mic.innerHTML = IC.mic;
  tts.title = t("ttsTip"); mic.title = t("micTip");
  tts.setAttribute("aria-label", t("ttsTip")); mic.setAttribute("aria-label", t("micTip"));
  tts.setAttribute("aria-pressed", BOT.tts); mic.setAttribute("aria-pressed", BOT.listening);
  tts.onclick = () => { BOT.tts = !BOT.tts; tts.setAttribute("aria-pressed", BOT.tts); toast(BOT.tts ? t("ttsOn") : t("ttsOff")); if (BOT.tts) botSpeak(t("ttsOn")); else if ("speechSynthesis" in window) { speechSynthesis.cancel(); setSpeaking(false); } };
  mic.onclick = botMic;
}

/* ---------- Réponses de démonstration (4 langues) ---------- */
function mock(a) {
  const day = new Date().toLocaleDateString(LOC[lang]), P = o => o[lang];
  const MK = {
    passation: {
      answer: { fr: "D’après le montant indiqué, le dossier relève probablement d’une procédure simplifiée. Je ne peux pas confirmer sans l’estimation détaillée : vérifiez le seuil applicable et la pièce de base de l’estimation.", ar: "حسب المبلغ المذكور، يندرج الملف على الأرجح ضمن إجراء مبسّط. لا يمكنني التأكيد دون التقدير المفصّل: تحقّق من العتبة المنطبقة.", en: "Based on the amount given, the file probably falls under a simplified procedure. I cannot confirm without the detailed estimate: check the applicable threshold and the estimate’s supporting document.", tnh: "Mel montant li dkhaltou, el dossier ghaleb yodkhol fi procédure simplifiée. Ma nnajemch n2akked men ghir l’estimation détaillée : thabbet fil seuil el mtabba9 w fil pièce de base mta3 el estimation." },
      cats: { fr: ["Juridique", "Procédurale", "Financière"], ar: ["قانوني", "إجرائي", "مالي"], en: ["Legal", "Procedural", "Financial"], tnh: ["Juridique", "Procédurale", "Financière"] },
      src: [[{ fr: "Décret n° 2014-1039", ar: "Décret n° 2014-1039", en: "Decree No. 2014-1039", tnh: "Décret n° 2014-1039" }, { fr: "version en vigueur", ar: "النسخة الجارية", en: "version in force", tnh: "version el jariya" }], [{ fr: "Procédure interne AFI", ar: "الإجراء الداخلي", en: "AFI internal procedure", tnh: "Procédure interne AFI" }, "v3.2"]], nv: true },
    execution: {
      answer: { fr: "Retard constaté : 34 jours. Pénalité estimée selon le CCAP : 3 % du montant du marché, à confirmer avec l’ordre de service n°2 comme point de départ du délai. Aucune pénalité n’est appliquée sans validation.", ar: "التأخير المسجّل: 34 يوما. الخطية المقدّرة حسب كراس الشروط الخاصة: 3% من مبلغ الصفقة، بعد تأكيد أمر الخدمة عدد 2.", en: "Recorded delay: 34 days. Penalty estimated under the CCAP: 3% of the contract amount, to be confirmed using service order no. 2 as the start of the period. No penalty is applied without validation.", tnh: "Retard msajjel : 34 nhar. Pénalité mt9addra 7asb el CCAP : 3 % mel montant mta3 el marché, lazem tet2akked bil ordre de service n°2 ka point de départ lel délai. Ma tetbbe9 7atta pénalité men ghir validation." },
      cats: { fr: ["Contractuelle", "Financière", "Planification"], ar: ["تعاقدي", "مالي", "تخطيط"], en: ["Contractual", "Financial", "Planning"], tnh: ["Contractuelle", "Financière", "Planification"] },
      src: [[{ fr: "CCAP M-2026-021, art. 18", ar: "CCAP M-2026-021, art. 18", en: "CCAP M-2026-021, art. 18", tnh: "CCAP M-2026-021, art. 18" }, { fr: "avenant 0", ar: "الملحق 0", en: "amendment 0", tnh: "avenant 0" }], [{ fr: "Ordre de service n°2", ar: "أمر الخدمة عدد 2", en: "Service order no. 2", tnh: "Ordre de service n°2" }, "12/07/2026"]], nv: true },
    dg: {
      answer: { fr: "Deux marchés d’exécution sont en retard (M-2026-021 : 34 j, M-2026-033 : 12 j). Le M-2026-021 cumule retard et écart entre avancement physique (41 %) et financier (55 %).", ar: "صفقتان في طور التنفيذ متأخرتان. الصفقة M-2026-021 تجمع بين التأخير وفارق بين التقدم المادي (41%) والمالي (55%).", en: "Two contracts in execution are late (M-2026-021: 34 d, M-2026-033: 12 d). M-2026-021 combines delay with a gap between physical progress (41%) and financial progress (55%).", tnh: "Famma zouz marchés fil exécution fil retard (M-2026-021 : 34 j, M-2026-033 : 12 j). El M-2026-021 fih retard w fark bin el avancement physique (41 %) w el financier (55 %)." },
      cats: { fr: ["Décisionnelle", "Planification", "Financière"], ar: ["قرار", "تخطيط", "مالي"], en: ["Decision-making", "Planning", "Financial"], tnh: ["Décisionnelle", "Planification", "Financière"] },
      src: [[{ fr: "Entrepôt décisionnel", ar: "مخزن البيانات", en: "Decision-support warehouse", tnh: "Entrepôt décisionnel" }, day]], nv: false }
  }, m = MK[a];
  return { answer: P(m.answer), categories: m.cats[lang], sources: m.src.map(([l, v]) => ({ label: P(l), version: typeof v === "string" ? v : P(v) })), needsValidation: m.nv };
}

/* ---------- Icônes SVG (aucun émoji) ---------- */
const IC = {
  scale: '<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M12 3v18M8 21h8M12 6l-6 2 6-2 6 2M6 8l-3 6a3.5 3.5 0 0 0 6 0L6 8zM18 8l-3 6a3.5 3.5 0 0 0 6 0l-3-6z"/></svg>',
  attach: '<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m8 12.5 7.8-7.8a4 4 0 0 1 5.7 5.7l-9.9 9.9a6 6 0 0 1-8.5-8.5l9.2-9.2"/></svg>',
  doc: '<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M7 3h7l5 5v13H7zM14 3v5h5M10 13h6M10 17h6"/></svg>',
  pdf: '<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M7 3h7l5 5v13H7zM14 3v5h5M9 15l2 2 4-4"/></svg>',
  csv: '<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M4 20V9M9 20V4M14 20v-8M19 20V7"/></svg>',
  bulb: '<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M9 18h6M10 21h4M12 3a6 6 0 0 1 4 10.5c-.8.7-1 1.5-1 2.5h-6c0-1-.2-1.8-1-2.5A6 6 0 0 1 12 3z"/></svg>',
  sun: '<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4.2"/><path d="M12 2.5v2.6M12 18.9v2.6M2.5 12h2.6M18.9 12h2.6M5 5l1.8 1.8M17.2 17.2 19 19M19 5l-1.8 1.8M6.8 17.2 5 19"/></svg>',
  moon: '<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M20 14.5A8.5 8.5 0 0 1 9.5 4a8.5 8.5 0 1 0 10.5 10.5z"/></svg>',
  up: '<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 19V5M5 12l7-7 7 7"/></svg>',
  spk: '<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M11 5 6.5 9H3v6h3.5L11 19zM15 9a4.2 4.2 0 0 1 0 6M17.5 6.5a8 8 0 0 1 0 11"/></svg>',
  mic: '<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5.5 11.5a6.5 6.5 0 0 0 13 0M12 18v3"/></svg>',
  x: '<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg>'
};

/* ---------- État ---------- */
let lang = "fr", view = "home", tab = "port", hAs = "dg", pendingFiles = [];
try { const sl = localStorage.getItem("afif-lang"); if (sl && ["fr", "ar", "en", "tnh"].includes(sl)) lang = sl; } catch (e) {}
try { const theme = localStorage.getItem("afif-theme"); if (theme === "light" || theme === "dark") document.documentElement.dataset.theme = theme; } catch (e) {}
const hist = { passation: [], execution: [], dg: [] }, dec = {};
let zone = "mg", sel = null, simDays = 0, stop3D = null, apply3D = null;
const flt = { vendu: 1, dispo: 1, resa: 1, dech: 1 };
const t = k => (T[lang][k] ?? T.fr[k] ?? k), esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const nm = m => m[lang];
const num = n => n.toLocaleString(LOC[lang]);

function toast(msg) {
  const el = document.getElementById("toast"); el.textContent = msg; el.classList.add("on");
  clearTimeout(el._t); el._t = setTimeout(() => el.classList.remove("on"), 3800);
}

/* ---------- Génération de rapport : CSV réel ---------- */
function expCsv(sec) {
  let rows, name;
  if (sec === "port") { name = "rapport_portefeuille"; rows = [["ID", t("obj"), t("ph"), t("k2"), t("phys") + " %", t("fin") + " %", t("dlay"), t("ech"), t("stt")]].concat(DATA.marches.map(m => [m.id, nm(m), t(m.phase === "exec" ? "ee" : "pp"), m.mt, m.phys, m.fin, m.delay, m.echeance, t(status(m))])); }
  else if (sec === "fin") { const ex = DATA.marches.filter(m => m.phase === "exec").map(m => ({ ...m, paid: m.mt * m.fin / 100, pen: penalite(m.mt, m.delay).appliquee * 1000 })); name = "rapport_finances"; rows = [["ID", t("ik1"), t("ik2"), t("ik3"), t("ik4")]].concat(ex.map(m => [m.id, m.mt, m.paid.toFixed(2), (m.mt - m.paid).toFixed(2), Math.round(m.pen)])); }
  else if (sec === "plan") { const dl = m => { const date = parseDateDMY(m.echeance); return date ? daysFromToday(date) : ""; }; name = "rapport_planification"; rows = [["ID", t("obj"), t("ech"), t("jr") + " " + t("remain"), t("dlay")]].concat(DATA.marches.map(m => [m.id, nm(m), m.echeance, dl(m), m.delay])); }
  else if (sec === "maq") { const z = ZN.find(x => x.id === zone); name = "rapport_lots_" + z.id; rows = [[t("lot"), t("stt"), t("surf") + " (m²)", t("prix") + " (DT)"]].concat(LOTS[z.id].map(l => [l.id, t("s_" + l.s), l.area, l.area * z.price])); }
  else if (sec === "conf") { name = "rapport_conformite"; rows = [["ID", t("cfObj"), t("cfHT"), t("cfTTC"), t("cfPrev"), t("cfReqHT"), t("cfReqTTC"), t("cfConf"), t("cfJ0"), t("cfAlert")]].concat(PLAN.map(p => { const evaluation = evaluateProcedure(p), { hasHT, hasTTC, ht, ttc, result } = evaluation, dates = jalons(p.j0); return [p.id, nm(p), hasHT ? p.htDT : "", hasTTC ? p.ttcDT : "", p.prev, ht ? ht.label[lang] : hasHT ? t("cfHTRuleMissing") : "-", ttc ? ttc.label[lang] : "-", result, p.j0, dates ? formatDate(dates.alertDate) : "-"]; })); }
  else { name = "rapport_risques"; rows = [["ID", t("hRisk"), t("hProb"), t("hImp"), t("hCrit")]].concat(RISKS.map(r => [r[0], r[3][lang], r[1], r[2], r[1] * r[2]])); }
  const csv = "\uFEFF" + rows.map(r => r.map(c => `"${String(c).replace(/"/g, '""')}"`).join(";")).join("\r\n");
  const a = Object.assign(document.createElement("a"), { href: URL.createObjectURL(new Blob([csv], { type: "text/csv;charset=utf-8" })), download: name + "_" + new Date().toISOString().slice(0, 10) + ".csv" });
  document.body.appendChild(a); a.click(); a.remove();
  toast(t("tCsv"));
}
function expPdf() { toast(t("tPdf")); setTimeout(() => window.print(), 450); }
const expBar = sec => `<div class="expbar"><span class="ttl">${IC.doc} ${t("exp")}</span><button class="btn p" data-x="pdf" data-sec="${sec}">${IC.pdf} ${t("expPdf")}</button><button class="btn" data-x="csv" data-sec="${sec}">${IC.csv} ${t("expCsv")}</button></div>`;

/* ---------- Barre de navigation (identique sur toutes les pages) ---------- */
const LN = { fr: ["FR", "Français"], ar: ["AR", "العربية"], en: ["EN", "English"], tnh: ["TN", "Tounsi"] };
const renderLangOptions = () => LANGS.map(x => `<button data-l="${x}" aria-pressed="${lang === x}" title="${LN[x][1]}" aria-label="${LN[x][1]}">${LN[x][0]}</button>`).join("");
const renderLangControl = () => `<div class="lang" role="group" aria-label="${t("langAria")}">${renderLangOptions()}</div>`;
const renderThemeControl = () => `<button class="thb" data-th="toggle" aria-label="${t("theme")}" title="${t("theme")}">${document.documentElement.dataset.theme === "dark" ? IC.sun : IC.moon}</button>`;
function setLang(x) {
  if (!LANGS.includes(x)) return;
  lang = x;
  try { localStorage.setItem("afif-lang", x); } catch (e) {}
  render(); initBot(); initChat();
}
function renderPill() {
  const wrap = document.getElementById("pillwrap");
  if (view === "home") { wrap.innerHTML = ""; return; }
  wrap.innerHTML = `<div class="topwrap"><header class="pill"><button class="logo" data-v="home" aria-label="AFIF">AFIF</button>
  <div class="links">
    <button data-v="passation" aria-current="${view === "passation"}">${t("pass")}</button>
    <button data-v="execution" aria-current="${view === "execution"}">${t("exec")}</button>
    <button data-v="dg" aria-current="${view === "dg"}">${t("dg")}</button>
  </div>
  <div class="right">${renderLangControl()}${renderThemeControl()}<button class="kcta" data-v="board" aria-current="${view === "board"}">${t("board")}</button></div></header></div>`;
}

/* ---------- Dashboard : Portefeuille ---------- */
function renderPort() {
  const M = DATA.marches, ex = M.filter(m => m.phase === "exec"), late = M.filter(m => m.delay > 20).length, pend = DATA.decisions.filter(d => !dec[d.id]).length;
  const total = M.reduce((s, m) => s + m.mt, 0).toFixed(1);
  const avgProgress = M.length ? Math.round(M.reduce((sum, m) => sum + m.phys, 0) / M.length) : 0;
  const marketAlerts = M.filter(m => { const date = parseDateDMY(m.echeance), days = date ? daysFromToday(date) : null; return m.delay > 0 || (days !== null && days <= 45 && m.phys < 100); }).length;
  const alertCount = marketAlerts + deadlineAlertRecords().length;
  const bars = ex.map(m => `<div class="bar"><span>${esc(m.id)}<br>${esc(nm(m))}</span><div><div class="tr" title="${t("phys")} ${m.phys}%"><i data-w="${m.phys}" style="background:var(--pri)"></i></div><div class="tr" title="${t("fin")} ${m.fin}%"><i data-w="${m.fin}" style="background:var(--warn)"></i></div><small>${m.phys}% · ${m.fin}%</small></div></div>`).join("");
  const al = [...M].filter(m => m.delay > 0 || m.phase === "pass").sort((a, b) => b.delay - a.delay).slice(0, 5).map(m => `<li><span>${esc(m.id)} – ${esc(nm(m))}</span><span class="st ${status(m)}">${m.delay ? m.delay + t("d") : m.echeance}</span></li>`).join("");
  const q = DATA.decisions.map(d => `<div class="q"><span>${esc(nm(d))}</span>${dec[d.id] ? `<b>${t(dec[d.id])}</b>` : `<span><button class="btn p" data-d="${d.id}" data-a="done">${t("val")}</button> <button class="btn" data-d="${d.id}" data-a="back">${t("ret")}</button></span>`}</div>`).join("");
  const rows = M.map(m => `<tr><td>${esc(m.id)}</td><td>${esc(nm(m))}</td><td>${t(m.phase === "exec" ? "ee" : "pp")}</td><td>${m.mt}</td><td>${m.phys}% / ${m.fin}%</td><td>${m.echeance}</td><td><span class="st ${status(m)}">${t(status(m))}</span></td></tr>`).join("");
  return `${expBar("port")}<h1>${t("h1")}</h1><p class="sub">${t("sub")}</p>
  <div class="kpis"><div class="k"><b>${M.length}</b><span>${t("k1")}</span></div><div class="k"><b>${total}</b><span>${t("k2")}</span></div><div class="k bad"><b>${late}</b><span>${t("k3")}</span></div><div class="k"><b>${pend}</b><span>${t("k4")}</span></div><div class="k"><b>${avgProgress}%</b><span>${t("kProgress")}</span></div><div class="k ${alertCount ? "bad" : ""}"><b>${alertCount}</b><span>${t("kAlerts")}</span></div></div>
  <div class="grid"><section class="pn"><h2>${t("prog")}</h2><div class="lg"><span><i style="background:var(--pri)"></i>${t("phys")}</span><span><i style="background:var(--warn)"></i>${t("fin")}</span></div>${bars}</section>
  <section class="pn"><h2>${t("al")}</h2><ul class="al">${al}</ul><h2 style="margin-top:18px">${t("q")}</h2>${q}</section></div>
  <section class="pn"><h2>${t("tbl")}</h2><div class="tw"><table><thead><tr><th>ID</th><th>${t("obj")}</th><th>${t("ph")}</th><th>${t("k2")}</th><th>${t("phys")} / ${t("fin")}</th><th>${t("ech")}</th><th>${t("stt")}</th></tr></thead><tbody>${rows}</tbody></table></div></section>`;
}

/* ---------- Chat ---------- */
function msgHTML(m) {
  if (m.role === "u") return `<div class="m u">${m.text ? `<div>${esc(m.text)}</div>` : ""}${(m.attachments || []).map(file => `<a class="message-attachment" href="${esc(file.data)}" download="${esc(file.name)}">${file.type.startsWith("image/") ? `<img src="${esc(file.data)}" alt="${esc(file.name)}">` : IC.doc}<span>${esc(file.name)}</span></a>`).join("")}</div>`;
  const tags = (m.categories || []).map(c => `<span class="tag">${esc(c)}</span>`).join("");
  const srcs = m.sources || [], src = srcs.map(s => `${esc(s.label)} (${esc(s.version || "—")}; ${esc(s.date || t("cfSourceDateMissing"))})`).join(" ; ");
  const conflicts = (m.conflicts || []).map(c => esc(typeof c === "string" ? c : c.description || c.summary || "")).filter(Boolean);
  const contact = m.contact ? `<div class="src"><b>${t("cfContact")} :</b> ${esc(m.contact)}</div>` : "";
  return `<div class="m">${esc(m.text)}${tags ? `<div class="tags" aria-label="${t("nat")}">${tags}</div>` : ""}${src ? `<div class="src">${t("src")} : ${src}</div>` : `<div class="val">${t("cfNoSource")}</div>`}${conflicts.length ? `<div class="val"><b>${t("cfConflict")} :</b> ${conflicts.join(" ; ")}</div>` : ""}${contact}${m.needsValidation ? `<div class="val">${t("needs")}</div>` : ""}</div>`;
}
function renderChat(id) {
  const a = ASSIST[id], hh = hist[id];
  return `<div class="chat"><h1>${t(a.k)}</h1><p class="sub">${t(a.s)}</p><div class="gov">${IC.scale}<span>${t("gov")}</span></div>
  <div class="msgs" id="msgs" aria-live="polite">${hh.length ? hh.map(msgHTML).join("") : `<div class="m">${t("hi")}</div>`}</div>
  <div class="chips">${a.p[lang].map(p => `<button data-p="${esc(p)}">${esc(p)}</button>`).join("")}</div>
  <div class="composer"><div class="in"><button class="icb d" id="cTts" aria-pressed="false"></button><button class="icb d" id="cMic" aria-pressed="false"></button><button class="icb d" id="attachBtn" type="button" aria-label="${t("attach")}" title="${t("attach")}">${IC.attach}</button><input id="attachmentsInput" type="file" accept="image/*,.pdf,.doc,.docx,.xls,.xlsx,.txt,.csv" multiple hidden><input id="inp" placeholder="${t("ph1")}" aria-label="${t("ph1")}" autocomplete="off"><button class="btn p" id="go" aria-label="${t("send")}">${IC.up}</button></div><div class="pending-attachments" id="pendingAttachments"></div></div>
  </div>`;
}
function fileAsDataURL(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => typeof reader.result === "string" ? resolve({ name: file.name, type: file.type || "application/octet-stream", data: reader.result }) : reject(new Error("FileReader returned no data"));
    reader.onerror = () => reject(reader.error || new Error("FileReader failed"));
    reader.readAsDataURL(file);
  });
}
function renderPendingFiles() {
  const el = $id("pendingAttachments");
  if (!el) return;
  el.innerHTML = pendingFiles.map((file, i) => `<span class="attachment-chip">${esc(file.name)}<button type="button" data-remove-file="${i}" aria-label="${t("removeAttachment")}">×</button></span>`).join("");
}
async function ask(id, text, files = []) {
  if (!text.trim() && !files.length) return;
  let attachments;
  try { attachments = await Promise.all(files.map(fileAsDataURL)); }
  catch (error) { console.error("Unable to read selected attachment", error); pendingFiles = [...files, ...pendingFiles]; renderPendingFiles(); toast(t("fileReadError")); return; }
  hist[id].push({ role: "u", text, attachments }); render();
  const box = document.getElementById("msgs"); box.insertAdjacentHTML("beforeend", `<div class="m"><span class="typ"><span></span><span></span><span></span></span></div>`); box.scrollTop = box.scrollHeight;
  let r; try { r = await callAFIF(id, text, attachments); } catch (e) { console.error("AFIF request failed", e); r = { answer: t("err"), sources: [], categories: [], contact: t("cfContactFallback") }; }
  hist[id].push({ role: "a", text: r.answer, categories: r.categories, sources: r.sources, conflicts: r.conflicts, contact: r.contact, needsValidation: r.needsValidation });
  if (view === id || (view === "dg" && id === "dg")) render();
  if (BOT.tts) botSpeak(r.answer);
}

/* ---------- Dashboard : Finances ---------- */
function renderFin() {
  const ex = DATA.marches.filter(m => m.phase === "exec").map(m => ({ ...m, paid: m.mt * m.fin / 100, pen: penalite(m.mt, m.delay).appliquee * 1000 }));
  const S = k => ex.reduce((s, m) => s + m[k], 0), mx = Math.max(...ex.map(m => m.mt));
  const bars = ex.map(m => `<div class="bar"><span>${esc(m.id)}<br>${esc(nm(m))}</span><div><div class="stk" style="width:${m.mt / mx * 100}%"><i data-w="${m.fin}" style="background:var(--pri)"></i></div><small>${m.paid.toFixed(1)} / ${m.mt} M DT</small></div></div>`).join("");
  const rows = ex.map(m => { const g = m.fin - m.phys; return `<tr><td>${esc(m.id)}</td><td>${m.mt}</td><td>${m.paid.toFixed(2)}</td><td>${(m.mt - m.paid).toFixed(2)}</td><td><span class="st ${g > 10 ? "late" : g > 0 ? "risk" : "ok"}">${g > 0 ? "+" : ""}${g} pts</span></td><td>${Math.round(m.pen)}</td></tr>`; }).join("");
  return `${expBar("fin")}<h1>${t("tfi")}</h1><p class="sub">${t("demo")}</p><div class="kpis"><div class="k"><b>${S("mt").toFixed(1)}</b><span>${t("ik1")}</span></div><div class="k"><b>${S("paid").toFixed(1)}</b><span>${t("ik2")}</span></div><div class="k"><b>${(S("mt") - S("paid")).toFixed(1)}</b><span>${t("ik3")}</span></div><div class="k bad"><b>${Math.round(S("pen"))}</b><span>${t("ik4")}</span></div></div><section class="pn" style="margin-bottom:14px"><h2>${t("fp")}</h2>${bars}</section><section class="pn"><div class="tw"><table><thead><tr><th>ID</th><th>${t("ik1")}</th><th>${t("ik2")}</th><th>${t("ik3")}</th><th>${t("fg")}</th><th>${t("ik4")}</th></tr></thead><tbody>${rows}</tbody></table></div></section>`;
}

/* ---------- Dashboard : Planification ---------- */
function renderPlan() {
  const dl = m => { const date = parseDateDMY(m.echeance); return date ? daysFromToday(date) : null; };
  const M = [...DATA.marches].sort((a, b) => (dl(a) ?? Infinity) - (dl(b) ?? Infinity)), late = M.filter(m => m.delay > 0), soon = M.filter(m => dl(m) !== null && dl(m) >= 0 && dl(m) <= 14), next = M.find(m => dl(m) !== null && dl(m) >= 0);
  const avg = late.length ? Math.round(late.reduce((s, m) => s + m.delay, 0) / late.length) : 0;
  const rows = M.map(m => { const d = dl(m), state = d === null ? "risk" : d < 0 ? "late" : d <= 7 ? "risk" : "ok"; return `<li><span>${esc(m.id)} ${esc(nm(m))}<br><small class="note">${t("ech")} ${m.echeance}</small></span><span class="st ${state}">${d === null ? "—" : t("jr") + (d >= 0 ? "+" : "") + d}</span></li>`; }).join("");
  const bars = late.map(m => `<div class="bar"><span>${esc(m.id)}<br>${esc(nm(m))}</span><div><div class="stk"><i data-w="${Math.min(100, m.delay / 40 * 100)}" style="background:${m.delay > 20 ? "var(--bad)" : "var(--warn)"}"></i></div><small>${m.delay} ${t("d")}</small></div></div>`).join("");
  return `${expBar("plan")}<h1>${t("tpl")}</h1><p class="sub">${t("demo")}</p><div class="kpis"><div class="k bad"><b>${late.length}</b><span>${t("pk1")}</span></div><div class="k"><b>${avg}</b><span>${t("pk2")}</span></div><div class="k"><b>${soon.length}</b><span>${t("pk3")}</span></div><div class="k"><b>${next ? dl(next) : "-"}</b><span>${t("pk4")}</span></div></div><div class="grid"><section class="pn"><h2>${t("pd")}</h2>${bars}</section><section class="pn"><h2>${t("pj")}</h2><ul class="al">${rows}</ul></section></div>`;
}

/* ---------- Dashboard : Risques et décisions ---------- */
const RISKS = [
  ["R1", 3, 3, { fr: "Retard de 34 j sur M-2026-021", ar: "تأخير 34 يوما في M-2026-021", en: "34-day delay on M-2026-021", tnh: "Retard mta3 34 nhar fil M-2026-021" }, { fr: "Planification, contractuelle", ar: "تخطيط، تعاقدي", en: "Planning, contractual", tnh: "Planification, contractuelle" }],
  ["R2", 2, 3, { fr: "Paiements en avance sur l’avancement physique (M-2026-021)", ar: "دفعات تسبق التقدم المادي (M-2026-021)", en: "Payments ahead of physical progress (M-2026-021)", tnh: "Paiements 9bal el avancement physique (M-2026-021)" }, { fr: "Financière, technique", ar: "مالي، فني", en: "Financial, technical", tnh: "Financière, technique" }],
  ["R3", 2, 2, { fr: "Pièces manquantes au dossier M-2026-044", ar: "وثائق ناقصة في ملف M-2026-044", en: "Missing documents in file M-2026-044", tnh: "Pièces naa9sin fil dossier M-2026-044" }, { fr: "Administrative, procédurale", ar: "إدارية، إجرائية", en: "Administrative, procedural", tnh: "Administrative, procédurale" }],
  ["R4", 2, 2, { fr: "Lots en déchéance à reprendre (Mghira 4)", ar: "قطع سقط الحق فيها يجب استرجاعها (المغيرة 4)", en: "Forfeited lots to be recovered (Mghira 4)", tnh: "Lots en déchéance lazem nerj3ouhom (Mghira 4)" }, { fr: "Juridique, foncière", ar: "قانوني، عقاري", en: "Legal, land-related", tnh: "Juridique, foncière" }],
  ["R5", 3, 2, { fr: "Maîtrise foncière incomplète sur une zone programmée", ar: "ملكية عقارية غير مكتملة بمنطقة مبرمجة", en: "Incomplete land control on a planned zone", tnh: "El maîtrise foncière mouch kémla fi zone mprogrammée" }, { fr: "Juridique, technique", ar: "قانوني، فني", en: "Legal, technical", tnh: "Juridique, technique" }]
];
const REC = [
  { fr: "Examiner une prorogation ou l’application de pénalités sur M-2026-021 : 34 jours de retard, environ 211 k DT de pénalités estimées. Sources : CCAP art. 18, ordre de service n°2.", ar: "دراسة منح تمديد أو تطبيق خطايا على M-2026-021: تأخير 34 يوما وخطايا مقدّرة بنحو 211 ألف د. المصادر: كراس الشروط الخاصة، أمر الخدمة عدد 2.", en: "Consider an extension or the application of penalties on M-2026-021: 34 days late, about 211 k DT of estimated penalties. Sources: CCAP art. 18, service order no. 2.", tnh: "Chouf prorogation wala tatbi9 el pénalités 3la M-2026-021 : 34 nhar retard, tawa 211 k DT pénalités mt9addra. Sources : CCAP art. 18, ordre de service n°2." },
  { fr: "Compléter le dossier M-2026-044 avant l’attribution provisoire : 2 pièces manquantes.", ar: "استكمال ملف M-2026-044 قبل الإسناد المؤقت: وثيقتان ناقصتان.", en: "Complete file M-2026-044 before the provisional award: 2 documents missing.", tnh: "Kammel el dossier M-2026-044 9bal el attribution provisoire : 2 pièces naa9sin." },
  { fr: "Rééquilibrer les paiements du M-2026-021 : l’avancement financier (55 %) dépasse l’avancement physique (41 %).", ar: "إعادة توازن مدفوعات M-2026-021: التقدم المالي (55%) يتجاوز التقدم المادي (41%).", en: "Rebalance payments on M-2026-021: financial progress (55%) exceeds physical progress (41%).", tnh: "Wazen el paiements mta3 M-2026-021 : el avancement financier (55 %) a3la mel physique (41 %)." }
];
function renderRis() {
  const cls = s => s >= 6 ? "l3" : s >= 3 ? "l2" : "l1", i18 = lang;
  const mx = [3, 2, 1].flatMap(i => [1, 2, 3].map(p => `<div class="${cls(p * i)}">${RISKS.filter(r => r[1] === p && r[2] === i).map(r => `<b>${r[0]}</b>`).join("")}</div>`)).join("");
  const reg = [...RISKS].sort((a, b) => b[1] * b[2] - a[1] * a[2]).map(r => { const s = r[1] * r[2]; return `<li><span><b>${r[0]}</b> ${esc(r[3][i18])}<div class="tags"><span class="tag">${esc(r[4][i18])}</span></div></span><span class="st ${s >= 6 ? "late" : s >= 3 ? "risk" : "ok"}">${s}/9</span></li>`; }).join("");
  const rec = REC.map(r => `<li><span>${esc(r[i18])}</span></li>`).join("");
  return `${expBar("ris")}<h1>${t("tr")}</h1><p class="sub">${t("demo")}</p><div class="grid"><section class="pn"><h2>${t("rr")}</h2><ul class="al">${reg}</ul></section><section class="pn"><h2>${t("rm")}</h2><div class="mx">${mx}</div></section></div><div class="grid"><section class="pn"><h2>${t("rec")}</h2><ul class="al">${rec}</ul><div class="gov" style="margin:12px 0 0">${IC.scale}<span>${t("gov")}</span></div></section><section class="pn"><h2>${t("sim")} – M-2026-021</h2><label>${t("simd")} : <b id="simv">0</b><input id="sim" type="range" min="0" max="45" value="${simDays}"></label><div class="kpis" style="margin:12px 0 0"><div class="k"><b id="simr"></b><span>${t("simr")}</span></div><div class="k"><b id="simp"></b><span>${t("simp")}</span></div></div><p class="note">${t("simn")}</p></section></div>`;
}
function simCalc() {
  const $ = i => document.getElementById(i), r = Math.max(0, 34 - simDays); if (!$("simr")) return;
  $("simv").textContent = simDays; $("simr").textContent = r + " " + t("d"); $("simp").textContent = Math.round(penalite(6.2, r).appliquee) + " k DT";
}

/* ---------- Maquette 3D (zones industrielles) ---------- */
const COL = { vendu: 0x7DB6DC, dispo: 0x7CC48D, resa: 0xF6E27A, dech: 0xDE8A72 }, hex = s => "#" + COL[s].toString(16).padStart(6, "0");
const ZN = [
  { id: "mg", fr: "Mghira 4 (Ben Arous)", ar: "المغيرة 4 (بن عروس)", en: "Mghira 4 (Ben Arous)", tnh: "Mghira 4 (Ben Arous)", c: 6, r: 4, price: 210, seed: 123456789 },
  { id: "jr", fr: "Jaâfar Raoued (Ariana)", ar: "جعفر الراوي (أريانة)", en: "Jaâfar Raoued (Ariana)", tnh: "Jaâfar Raoued (Ariana)", c: 6, r: 4, price: 260, seed: 987654321 },
  { id: "bb", fr: "Béja Bouteffeha", ar: "باجة بوطفة", en: "Béja Bouteffeha", tnh: "Béja Bouteffeha", c: 5, r: 4, price: 60, seed: 192837465 },
  { id: "ej", fr: "El Jem (Mahdia)", ar: "الجم (المهدية)", en: "El Jem (Mahdia)", tnh: "El Jem (Mahdia)", c: 5, r: 3, price: 55, seed: 564738291 }
];
const LOTS = {};
ZN.forEach(z => { let sd = z.seed; const R = () => (sd = sd * 16807 % 2147483647) / 2147483647, a = []; for (let i = 0; i < z.r; i++) for (let j = 0; j < z.c; j++) { const x = R(); a.push({ id: z.id.toUpperCase() + "-" + (i * z.c + j + 1), i, j, s: x < .45 ? "vendu" : x < .75 ? "dispo" : x < .9 ? "resa" : "dech", area: Math.round(1500 + R() * 4500), h: 3 + R() * 7 }); } LOTS[z.id] = a; });
const dispo = z => LOTS[z.id].filter(l => l.s === "dispo").length;

function renderMaq() {
  const z = ZN.find(x => x.id === zone), L = LOTS[z.id], b = ZN.reduce((a, c) => dispo(c) > dispo(a) ? c : a);
  const zs = ZN.map(x => `<button data-z="${x.id}" aria-pressed="${x.id === zone}">${esc(x[lang])}</button>`).join("");
  const fs = Object.keys(COL).map(k => `<button data-f="${k}" aria-pressed="${!!flt[k]}"><i class="dot" style="background:${hex(k)}"></i>${t("s_" + k)} (${L.filter(l => l.s === k).length})</button>`).join("");
  const all = ZN.flatMap(x => LOTS[x.id].map(l => ({ ...l, z: x }))), val = all.filter(l => l.s === "dispo").reduce((s, l) => s + l.area * l.z.price, 0) / 1e6, occ = Math.round(all.filter(l => l.s === "vendu").length / all.length * 100);
  const ins = `<div class="gov">${IC.bulb}<span>${t("insf").replace("{z}", b[lang]).replace("{n}", dispo(b))}</span></div>`;
  return `${expBar("maq")}<h1>${t("maq")}</h1><p class="sub">${t("maqs")} · ${t("demo")}</p>${ins}
  <div class="kpis"><div class="k"><b>${all.length}</b><span>${t("fk1")}</span></div><div class="k"><b>${all.filter(l => l.s === "dispo").length}</b><span>${t("fk2")}</span></div><div class="k"><b>${occ}</b><span>${t("fk3")}</span></div><div class="k"><b>${val.toFixed(1)}</b><span>${t("fk4")}</span></div></div>
  <div class="tabs">${zs}</div><div class="tabs">${fs}</div>
  <div class="mq"><canvas id="cv" role="img" aria-label="${t("maq")} – ${esc(z[lang])}"></canvas><div class="pn" id="lotinfo"></div></div>`;
}
function init3D() {
  const cv = document.getElementById("cv"); if (!cv) return;
  if (!window.THREE) { cv.replaceWith(Object.assign(document.createElement("p"), { textContent: t("no3d") })); return; }
  const z = ZN.find(x => x.id === zone), lots = LOTS[z.id], CS = 15, W = z.c * CS + 8, D = z.r * CS + 8;
  if (!lots.includes(sel)) sel = null;
  const ren = new THREE.WebGLRenderer({ canvas: cv, antialias: true, alpha: true }), sc = new THREE.Scene(), cam = new THREE.PerspectiveCamera(40, 1, 1, 1000);
  ren.setPixelRatio(Math.min(devicePixelRatio, 2));
  sc.add(new THREE.AmbientLight(0xffffff, .75)); const dl = new THREE.DirectionalLight(0xffffff, .7); dl.position.set(40, 80, 30); sc.add(dl);
  const g = new THREE.Mesh(new THREE.BoxGeometry(W, 1, D), new THREE.MeshLambertMaterial({ color: 0x9DB3C4 })); g.position.y = -.5; sc.add(g);
  const meshes = [];
  lots.forEach(l => {
    const lw = 8 + l.area / 1200, ld = lw * .95, grp = new THREE.Group();
    grp.position.set((l.j - (z.c - 1) / 2) * CS, 0, (l.i - (z.r - 1) / 2) * CS);
    const pad = new THREE.Mesh(new THREE.BoxGeometry(lw, .6, ld), new THREE.MeshLambertMaterial({ color: COL[l.s] })); pad.position.y = .3; grp.add(pad);
    const parts = [pad];
    if (l.s === "vendu") { const b = new THREE.Mesh(new THREE.BoxGeometry(lw * .7, l.h, ld * .6), new THREE.MeshLambertMaterial({ color: 0xf4f9fc })); b.position.y = .6 + l.h / 2; grp.add(b); parts.push(b); }
    parts.forEach(p => { p.userData.lot = l; }); l.grp = grp; l.pad = pad; sc.add(grp); meshes.push(...parts);
  });
  let th = .8, ph = .9, rad = Math.max(W, D) * 1.25, drag = null, moved = 0, raf = 0;
  const tgt = new THREE.Vector3(), draw = () => ren.render(sc, cam);
  const place = () => { cam.position.set(rad * Math.sin(ph) * Math.sin(th), rad * Math.cos(ph), rad * Math.sin(ph) * Math.cos(th)); cam.lookAt(tgt); draw(); };
  const info = () => { const el = document.getElementById("lotinfo"); if (!el) return; el.innerHTML = sel ? `<h2>${t("lot")} ${sel.id}</h2><p><i class="dot" style="background:${hex(sel.s)}"></i> ${t("s_" + sel.s)}</p><p>${t("surf")} : ${num(sel.area)} m²<br>${t("prix")} : ${num(sel.area * z.price)} DT</p><button class="btn p" data-ask="${sel.id}">${t("ana")}</button>` : `<p class="note">${t("pick")}</p>`; };
  const paint = () => { lots.forEach(l => { l.grp.position.y = l === sel ? 1.5 : 0; l.pad.material.emissive.setHex(l === sel ? 0x555555 : 0); }); draw(); };
  const ray = new THREE.Raycaster(), v = new THREE.Vector2();
  const pick = e => { const r = cv.getBoundingClientRect(); v.set((e.clientX - r.left) / r.width * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1); ray.setFromCamera(v, cam); const hit = ray.intersectObjects(meshes.filter(m => m.parent.visible))[0]; sel = hit ? hit.object.userData.lot : null; info(); paint(); };
  const pd = e => { drag = { x: e.clientX, y: e.clientY }; moved = 0; cv.setPointerCapture(e.pointerId); cv.style.cursor = "grabbing"; };
  const pm = e => { if (!drag) return; const dx = e.clientX - drag.x, dy = e.clientY - drag.y; moved += Math.abs(dx) + Math.abs(dy); th -= dx * .008; ph = Math.min(1.4, Math.max(.25, ph - dy * .006)); drag = { x: e.clientX, y: e.clientY }; place(); };
  const pu = e => { if (drag && moved < 5) pick(e); drag = null; cv.style.cursor = "grab"; };
  const wh = e => { e.preventDefault(); rad = Math.min(300, Math.max(30, rad * (1 + e.deltaY * .001))); place(); };
  const size = () => { const w = cv.clientWidth, hh = cv.clientHeight; ren.setSize(w, hh, false); cam.aspect = w / hh; cam.updateProjectionMatrix(); place(); };
  cv.addEventListener("pointerdown", pd); cv.addEventListener("pointermove", pm); cv.addEventListener("pointerup", pu); cv.addEventListener("wheel", wh, { passive: false }); window.addEventListener("resize", size);
  apply3D = () => { lots.forEach(l => { l.grp.visible = !!flt[l.s]; }); if (sel && !flt[sel.s]) { sel = null; info(); } paint(); };
  stop3D = () => { cancelAnimationFrame(raf); window.removeEventListener("resize", size); ren.dispose(); apply3D = null; };
  size(); apply3D(); info();
}

/* ---------- Hero accueil (titre AFIF, fond unique) ---------- */
function kvHero(L) {
  const cards = HC[lang].cards.map((c, i) => `<button class="fc f${i + 1}${i === 0 ? " on" : ""}" data-v="${c[0]}"${c[1] ? ` data-tab="${c[1]}"` : ""}><small>${c[2]}</small><b>${c[3]}</b>${c[4]}</button>`).join("");
  return `<section class="hero"><div class="kh">AFIF</div><p class="ksub">${HC[lang].hk}</p><p class="khp">${h("hp")}</p></section>
  <div class="stage"><canvas id="hv" role="img" aria-label="${HC[lang].hv}"></canvas>${cards}<div class="hchip" id="hchip"></div></div>`;
}
function initHero() {
  const cv = document.getElementById("hv"); if (!cv) return;
  const reduce = matchMedia("(prefers-reduced-motion:reduce)").matches;
  let raf = 0;
  if (!window.THREE) return;
  let ren; try { ren = new THREE.WebGLRenderer({ canvas: cv, antialias: true, alpha: true }); } catch (e) { return; }
  ren.setPixelRatio(Math.min(devicePixelRatio, 2));
  const sc = new THREE.Scene(), cam = new THREE.PerspectiveCamera(30, 1, 1, 600), root = new THREE.Group(), M = c => new THREE.MeshLambertMaterial({ color: c });
  cam.position.set(0, 115, 150); cam.lookAt(0, 0, 0);
  sc.add(new THREE.AmbientLight(0xffffff, .8)); const dl = new THREE.DirectionalLight(0xffffff, .8); dl.position.set(30, 60, 40); sc.add(dl); sc.add(root);
  const top = new THREE.Mesh(new THREE.CylinderGeometry(44, 44, 1.2, 64), M(0xf4f9fc)); top.position.y = -.6; root.add(top);
  const low = new THREE.Mesh(new THREE.CylinderGeometry(42, 38, 6, 64), M(0x5B9AC4)); low.position.y = -4.2; root.add(low);
  [16, 24, 32].forEach(r => { const rd = new THREE.Mesh(new THREE.RingGeometry(r - .6, r + .6, 64), M(0xa9c4d6)); rd.rotation.x = -Math.PI / 2; rd.position.y = .05; root.add(rd); });
  let sd = 20261127, cnt = 0; const R = () => (sd = sd * 16807 % 2147483647) / 2147483647, meshes = [], BL = [0x7DB6DC, 0x5B9AC4, 0x9FD0EC, 0x6AA9C8];
  [12, 20, 28, 36].forEach((r, k) => { const n = Math.round(2 * Math.PI * r / 7.4); for (let i = 0; i < n; i++) {
    const a = i / n * Math.PI * 2, x = R(), s = x < .5 ? "vendu" : x < .78 ? "dispo" : x < .92 ? "resa" : "dech", area = Math.round(1500 + R() * 4500);
    const hh = s === "vendu" ? 3 + R() * 7 + (3 - k) * .6 : s === "resa" ? 1.4 : .7, col = s === "vendu" ? BL[Math.floor(R() * 4)] : COL[s];
    const m = new THREE.Mesh(new THREE.BoxGeometry(5.6, hh, 5), M(col)); m.position.set(Math.cos(a) * r, hh / 2, Math.sin(a) * r); m.rotation.y = -a - Math.PI / 2;
    m.userData = { id: "AFI-" + (++cnt), s, area }; root.add(m); meshes.push(m); } });
  const chip = document.getElementById("hchip"), ray = new THREE.Raycaster(), v = new THREE.Vector2(); let drag = null, moved = 0;
  const pick = e => { const r = cv.getBoundingClientRect(); v.set((e.clientX - r.left) / r.width * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1); ray.setFromCamera(v, cam); const hit = ray.intersectObjects(meshes)[0], l = hit && hit.object.userData; meshes.forEach(m => m.material.emissive.setHex(0)); if (hit) hit.object.material.emissive.setHex(0x444444); chip.innerHTML = l ? `<i class="dot" style="background:${hex(l.s)}"></i><b>${l.id}</b>${t("s_" + l.s)}, ${num(l.area)} m²<button class="btn p" data-ask="${l.id}">${t("ana")}</button>` : ""; };
  cv.addEventListener("pointerdown", e => { drag = e.clientX; moved = 0; cv.setPointerCapture(e.pointerId); });
  cv.addEventListener("pointermove", e => { if (drag === null) return; const dx = e.clientX - drag; moved += Math.abs(dx); root.rotation.y += dx * .008; drag = e.clientX; });
  cv.addEventListener("pointerup", e => { if (drag !== null && moved < 5) pick(e); drag = null; });
  const size = () => { const w = cv.clientWidth, hh = cv.clientHeight; ren.setSize(w, hh, false); cam.aspect = w / hh; cam.updateProjectionMatrix(); };
  const tick = () => { if (drag === null && !reduce) root.rotation.y += .0025; ren.render(sc, cam); raf = requestAnimationFrame(tick); };
  window.addEventListener("resize", size); size(); tick();
  stop3D = () => { cancelAnimationFrame(raf); window.removeEventListener("resize", size); ren.dispose(); };
}

/* ---------- Accueil ---------- */
function renderHome() {
  const flow = h("flow").map(([a, b], i) => `<div class="fl"><b>${i + 1}</b><div><strong>${a}</strong><p>${b}</p></div></div>`).join("");
  const ag = Object.entries(ASSIST).map(([id, a]) => `<div class="pn ac"><h2>${t(a.k)}</h2><p>${h("d_" + id)}</p><button class="btn p" data-v="${id}">${h("open")}</button></div>`).join("");
  const gv = h("gv").map(([a, b]) => `<div><strong>${a}</strong><p>${b}</p></div>`).join("");
  return `<div class="home-controls">${renderLangControl()}${renderThemeControl()}</div>${kvHero()}<section class="band"><div class="fls">${flow}</div></section><section class="band"><h2 class="bh">${h("agt")}</h2><div class="acs">${ag}</div></section><section class="band gv">${gv}</section>`;
}

/* ---------- Rendu DG (chat seulement) et Tableau de bord (tous les dashboards + maquette 3D) ---------- */
function natBar(k) { return `<div class="natbar"><span class="lbl">${t("tn")} :</span>${NATS[k].map(n => `<span class="tag">${NAT[lang][n]}</span>`).join("")}</div>`; }
function renderDG() { return natBar("chat") + renderChat("dg"); }
function renderBoard() {
  const tabs = [["port", "tp"], ["fin", "tfi"], ["plan", "tpl"], ["ris", "tr"], ["conf", "cf"], ["maq", "maq"]].map(([k, l]) => `<button data-t="${k}" aria-pressed="${tab === k}">${t(l)}</button>`).join("");
  return `<div class="tabs" role="group" aria-label="${t("board")}">${tabs}</div>${natBar(tab)}` + ({ port: renderPort, fin: renderFin, plan: renderPlan, ris: renderRis, conf: renderConf, maq: renderMaq }[tab])();
}

/* ---------- Rendu global ---------- */
function render() {
  document.documentElement.lang = lang === "tnh" ? "aeb-Latn" : lang; document.documentElement.dir = lang === "ar" ? "rtl" : "ltr";
  renderPill();
  const m = document.getElementById("main");
  if (stop3D) { stop3D(); stop3D = null; }
  m.innerHTML = view === "home" ? renderHome() : view === "dg" ? `<div class="wrap">${renderDG()}</div>` : view === "board" ? `<div class="wrap">${renderBoard()}</div>` : `<div class="wrap">${renderChat(view)}</div>`;
  if (view === "home") initHero();
  if (view === "board" && tab === "maq") init3D();
  if (view === "board" && tab === "ris") simCalc();
  if (view === "board" && tab === "conf") penCalc();
  if (["passation", "execution", "dg"].includes(view)) initChat();
  requestAnimationFrame(() => m.querySelectorAll(".tr i[data-w],.stk i[data-w]").forEach((el, i) => setTimeout(() => { el.style.width = el.dataset.w + "%"; }, 60 + i * 60)));
  const box = document.getElementById("msgs"); if (box) box.scrollTop = box.scrollHeight;
  renderPendingFiles();
}

/* ---------- Robot AFIF (synthèse et dictée) ---------- */
function robotSVG(u) {
  const g = "rbG" + u, s = "rbS" + u, hl = "rbH" + u, f = "rbF" + u;
  return `<svg class="rb" viewBox="0 0 150 190" role="img" aria-label="AFIF Bot" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <radialGradient id="${hl}" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#FFFFFF" stop-opacity=".80"/><stop offset=".62" stop-color="#FFFFFF" stop-opacity=".30"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></radialGradient>
    <linearGradient id="${g}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"/><stop offset="1" stop-color="#EEF5FA"/></linearGradient>
    <linearGradient id="${s}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1D3345"/><stop offset="1" stop-color="#0C1A26"/></linearGradient>
    <filter id="${f}" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="1.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  </defs>
  <ellipse cx="75" cy="102" rx="74" ry="88" fill="url(#${hl})"/>
  <line id="rbAnt" x1="75" y1="22" x2="75" y2="10" stroke="#A9C3D6" stroke-width="4" stroke-linecap="round"/>
  <circle cx="75" cy="8" r="5" fill="#8FE3FF" stroke="#FFFFFF" stroke-width="1.5"/>
  <circle cx="34" cy="56" r="7" fill="#6F8DA4" stroke="#FFFFFF" stroke-width="1.5"/><circle cx="116" cy="56" r="7" fill="#6F8DA4" stroke="#FFFFFF" stroke-width="1.5"/>
  <rect x="36" y="22" width="78" height="66" rx="32" fill="url(#${g})" stroke="#C5DCEC" stroke-width="2"/>
  <rect x="47" y="34" width="56" height="42" rx="14" fill="url(#${s})"/>
  <rect x="52" y="38" width="20" height="8" rx="4" fill="#FFFFFF" opacity=".14"/>
  <g class="eyes" fill="#8FE3FF" filter="url(#${f})"><rect x="60" y="46" width="6" height="16" rx="3"/><rect x="84" y="46" width="6" height="16" rx="3"/></g>
  <path class="smile" d="M67 68c3 3.4 13 3.4 16 0" stroke="#8FE3FF" stroke-width="3" fill="none" stroke-linecap="round"/>
  <g class="bars" fill="#8FE3FF"><rect x="63" y="62" width="4.5" height="10" rx="2"/><rect x="70" y="62" width="4.5" height="10" rx="2"/><rect x="77" y="62" width="4.5" height="10" rx="2"/><rect x="84" y="62" width="4.5" height="10" rx="2"/></g>
  <g class="armL"><rect x="18" y="104" width="26" height="12" rx="6" fill="url(#${g})" stroke="#C5DCEC" stroke-width="1.6" transform="rotate(28 18 104)"/><circle cx="20" cy="130" r="6" fill="#FFFFFF" stroke="#C5DCEC" stroke-width="1.6"/></g>
  <g class="armR"><rect x="106" y="76" width="26" height="12" rx="6" fill="url(#${g})" stroke="#C5DCEC" stroke-width="1.6" transform="rotate(-52 106 76)"/><circle cx="128" cy="68" r="6" fill="#FFFFFF" stroke="#C5DCEC" stroke-width="1.6"/><path d="M132 58v6M137 60l-3 5M124 59l2 6" stroke="#6F8DA4" stroke-width="2.4" stroke-linecap="round"/></g>
  <path d="M46 96h58c6 0 10 5 10 11v22c0 16-14 26-39 26s-39-10-39-26v-22c0-6 4-11 10-11z" fill="url(#${g})" stroke="#C5DCEC" stroke-width="2"/>
  <ellipse cx="75" cy="120" rx="20" ry="14" fill="#FFFFFF" stroke="#DCEAF4" stroke-width="1.6"/>
  <rect x="60" y="150" width="12" height="10" rx="4" fill="#C5DCEC"/><rect x="78" y="150" width="12" height="10" rx="4" fill="#C5DCEC"/>
  </svg>`;
}
const BOT = { open: false, tts: false, rec: null, listening: false, log: [{ role: "a", text: "" }] };
const $id = id => document.getElementById(id);
const voiceLang = () => ({ fr: "fr-FR", ar: "ar-TN", en: "en-US", tnh: "ar-TN" }[lang] || "fr-FR");
const botAsst = () => ["passation", "execution", "dg"].includes(view) ? view : hAs;
function setSpeaking(on) { document.querySelectorAll("svg.rb").forEach(s => s.classList.toggle("speaking", on)); }
function botSpeak(text) {
  if (!("speechSynthesis" in window)) { toast(t("noTts")); return; }
  speechSynthesis.cancel();
  const u = new SpeechSynthesisUtterance(text.replace(/https?:\S+/g, "")); u.lang = voiceLang(); u.rate = 1.02;
  u.onstart = () => setSpeaking(true); u.onend = u.onerror = () => setSpeaking(false);
  speechSynthesis.speak(u);
}
function botMsg(text, mine) {
  BOT.log.push({ role: mine ? "u" : "a", text });
  pushChat(mine ? "u" : "a", { role: mine ? "u" : "a", text });
  if (["passation", "execution", "dg"].includes(view)) render();
}
function botMsgHTML(m) {
  if (m.role === "u") return `<div class="m u">${m.text ? `<div>${esc(m.text)}</div>` : ""}</div>`;
  return `<div class="m">${esc(m.text)}<div class="tags"><button class="tag" data-botsay="${esc(m.text)}" title="${t("listen")}">${IC.spk} ${t("listen")}</button></div></div>`;
}
function botRenderLog() { const log = $id("botlog"); if (log) { log.innerHTML = BOT.log.map(botMsgHTML).join(""); log.scrollTop = log.scrollHeight; } }
async function botSend() {
  const inp = $id("inp"); if (!inp) return;
  const v = inp.value.trim(); if (!v) return;
  inp.value = ""; ask(botAsst(), v);
}
/* dictée : la voix devient du texte envoyé au robot */
function botMic() {
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition, btn = $id("cMic"); if (!btn) return;
  if (!SR) { toast(t("noStt")); return; }
  if (BOT.listening) { BOT.rec.stop(); return; }
  BOT.rec = new SR(); BOT.rec.lang = voiceLang(); BOT.rec.interimResults = false;
  BOT.rec.onstart = () => { BOT.listening = true; btn.classList.add("rec"); btn.setAttribute("aria-pressed", "true"); toast(t("micOn")); };
  BOT.rec.onend = () => { BOT.listening = false; btn.classList.remove("rec"); btn.setAttribute("aria-pressed", "false"); };
  BOT.rec.onerror = () => { BOT.listening = false; btn.classList.remove("rec"); btn.setAttribute("aria-pressed", "false"); };
  BOT.rec.onresult = e => { const txt = e.results[0][0].transcript; const inp = $id("inp"); if (inp) { inp.value = txt; botSend(); } };
  BOT.rec.start();
}
function pushChat(role, m) { const a = botAsst(); if (hist[a]) { hist[a].push(m); } }
function botToggle(open) {
  BOT.open = open === undefined ? !BOT.open : open;
  const panel = $id("botpanel");
  panel.classList.toggle("open", BOT.open);
  panel.setAttribute("aria-hidden", !BOT.open);
  $id("botBtn").setAttribute("aria-expanded", BOT.open);
}
function initBot() {
  $id("botBtn").innerHTML = robotSVG("b");
  $id("botMenuTitle").textContent = t("botChoose");
  $id("botChoices").innerHTML = Object.entries(ASSIST).map(([id, assistant]) => `<button type="button" data-bot-assistant="${id}"><strong>${esc(t(assistant.k))}</strong><span>${esc(h("d_" + id))}</span></button>`).join("");
  if (BOT.log.length === 1) BOT.log[0] = { role: "a", text: t("bot_hello") };
}
$id("botBtn").addEventListener("click", () => botToggle());
document.addEventListener("click", e => { const s = e.target.closest("[data-botsay]"); if (s) botSpeak(s.dataset.botsay); });

/* ---------- Événements ---------- */
function setTheme(mode) {
  if (mode === "toggle") mode = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
  document.documentElement.dataset.theme = mode;
  try { localStorage.setItem("afif-theme", mode); } catch (e) {}
  document.querySelectorAll("[data-th]").forEach(button => {
    button.innerHTML = mode === "dark" ? IC.sun : IC.moon;
    button.setAttribute("aria-label", t("theme"));
    button.title = t("theme");
  });
}
document.addEventListener("click", e => {
  const n = e.target.closest("[data-v]"), l = e.target.closest("[data-l]"), d = e.target.closest("[data-d]"), p = e.target.closest("[data-p]"), x = e.target.closest("[data-x]"), th = e.target.closest("[data-th]"), botAssistant = e.target.closest("[data-bot-assistant]"), removeFile = e.target.closest("[data-remove-file]"), attachButton = e.target.closest("#attachBtn"), sendButton = e.target.closest("#go");
  if (botAssistant) { hAs = botAssistant.dataset.botAssistant; if (view !== hAs) pendingFiles = []; view = hAs; botToggle(false); render(); return; }
  if (removeFile) { pendingFiles.splice(Number(removeFile.dataset.removeFile), 1); renderPendingFiles(); return; }
  if (th) { setTheme(th.dataset.th); return; }
  if (x) { e.target.closest("[data-x]").dataset.x === "pdf" ? expPdf() : expCsv(e.target.closest("[data-x]").dataset.sec); return; }
  if (n) { if (view !== n.dataset.v) pendingFiles = []; view = n.dataset.v; if (n.dataset.tab) tab = n.dataset.tab; render(); }
  else if (l) setLang(l.dataset.l);
  else if (d) { dec[d.dataset.d] = d.dataset.a; toast(dec[d.dataset.d] === "done" ? t("done") : t("back")); render(); }
  else if (p) ask(view, p.dataset.p);
  else if (e.target.closest("[data-t]")) { tab = e.target.closest("[data-t]").dataset.t; render(); }
  else if (e.target.closest("[data-z]")) { zone = e.target.closest("[data-z]").dataset.z; sel = null; render(); }
  else if (e.target.closest("[data-f]")) { const b = e.target.closest("[data-f]"); flt[b.dataset.f] = !flt[b.dataset.f]; b.setAttribute("aria-pressed", !!flt[b.dataset.f]); if (apply3D) apply3D(); }
  else if (e.target.closest("[data-ask]")) { view = "dg"; ask("dg", t("askLot") + e.target.closest("[data-ask]").dataset.ask); }
  else if (attachButton) { $id("attachmentsInput").click(); }
  else if (sendButton) {
    const i = $id("inp"), files = pendingFiles.slice(), text = i.value;
    if (!text.trim() && !files.length) return;
    i.value = ""; pendingFiles = []; renderPendingFiles(); ask(view, text, files);
  }
});
document.addEventListener("change", async e => {
  if (e.target.id === "annualPlanFile") {
    const file = e.target.files && e.target.files[0];
    if (!file) return;
    try { PLAN = importAnnualPlan(await file.text()); render(); toast(t("cfPlanImported")); }
    catch (error) { console.error("Annual plan CSV import failed", error); toast(t("cfBadPlan")); }
    finally { e.target.value = ""; }
    return;
  }
  if (e.target.id !== "attachmentsInput") return;
  const maxBytes = 10 * 1024 * 1024;
  Array.from(e.target.files || []).forEach(file => {
    const total = pendingFiles.reduce((sum, item) => sum + item.size, 0);
    if (file.size > maxBytes || total + file.size > maxBytes) { toast(t("fileTooLarge")); return; }
    pendingFiles.push(file);
  });
  e.target.value = ""; renderPendingFiles();
});
document.addEventListener("keydown", e => { if (e.key === "Enter" && e.target.id === "inp") {
  const i = e.target, files = pendingFiles.slice(), text = i.value;
  if (!text.trim() && !files.length) return;
  i.value = ""; pendingFiles = []; renderPendingFiles(); ask(view, text, files);
} });
document.addEventListener("input", e => { if (e.target.id === "sim") { simDays = +e.target.value; simCalc(); } if (e.target.id === "penAmt" || e.target.id === "penDays") penCalc(); });
try { const q = new URLSearchParams(location.search); const v = q.get("v"), tt = q.get("t"), lg = q.get("lang");
  if (lg && ["fr", "ar", "en", "tnh"].includes(lg)) lang = lg;
  if (v && ["home", "passation", "execution", "dg", "board"].includes(v)) { view = v; if (v === "board" && tt && ["port", "fin", "plan", "ris", "conf", "maq"].includes(tt)) tab = tt; } } catch (e) {}
render();
initBot();
