import type { Lang, HomeText, HeroText, Assistant } from './models';

/* ---------- Textes ---------- */
export const T: Record<string, Record<string, string>> = {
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
export const H: Record<string, HomeText> = {
  fr: { hp: "Des assistants IA qui préparent l’action sur vos marchés : ils vérifient les textes, les clauses, les montants et les délais, et préparent les projets de documents. Vos équipes décident.", c1: "Tableau de bord",
    flow: [["Comprendre l’objectif", "Le besoin est reformulé et rattaché à un marché."], ["Coordonner les vérifications", "Textes, clauses, montants et délais sont contrôlés avec leurs sources et leurs versions."], ["Préparer l’action", "Un projet est proposé. La personne habilitée valide."]],
    agt: "Trois assistants, un même socle de données", open: "Ouvrir", d_passation: "Conformité, seuils, pièces, publicité et évaluation des offres.", d_execution: "Ordres de service, décomptes, pénalités, avenants et réceptions.", d_dg: "Portefeuille, retards, risques et décisions attendues.",
    gv: [["Traçable", "Chaque réponse cite ses sources et leur version."], ["Sous contrôle humain", "Attribution, approbation, signature et paiement restent aux personnes habilitées."], ["Prudent", "En cas de doute ou d’information manquante, l’assistant le signale."]] },
  ar: { hp: "مساعدون أذكياء يُعدّون الإجراء المناسب لصفقاتكم: يتحققون من النصوص والبنود والمبالغ والآجال، ويُعدّون مشاريع الوثائق. القرار يبقى لفرقكم.", c1: "لوحة القيادة",
    flow: [["فهم الهدف", "تتم إعادة صياغة الحاجة وربطها بصفقة."], ["تنسيق التحققات", "تُراقب النصوص والبنود والمبالغ والآجال مع مصادرها ونسخها."], ["إعداد الإجراء", "يُقترح مشروع، ويصادق عليه الشخص المخوّل."]],
    agt: "ثلاثة مساعدين على قاعدة بيانات واحدة", open: "فتح", d_passation: "المطابقة والعتبات والوثائق والإشهار وتقييم العروض.", d_execution: "أوامر الخدمة والكشوفات والخطايا والملاحق والاستلامات.", d_dg: "المحفظة والتأخيرات والمخاطر والقرارات المنتظرة.",
    gv: [["قابل للتتبع", "كل إجابة تذكر مصادرها ونسختها."], ["تحت رقابة بشرية", "الإسناد والمصادقة والإمضاء والدفع تبقى بيد الأشخاص المخوّلين."], ["حذر", "عند الشك أو نقص المعلومة، ينبّه المساعد إلى ذلك."]] }
};
export const HC: Record<string, HeroText> = {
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
export const NAT: Record<string, Record<string, string>> = { fr: { dec: "Décisionnelle", fin: "Financière", plan: "Planification", risk: "Analyse des risques", tech: "Technique", contr: "Contractuelle", admin: "Administrative" }, ar: { dec: "قرار", fin: "مالي", plan: "تخطيط", risk: "تحليل المخاطر", tech: "فني", contr: "تعاقدي", admin: "إداري" } };
export const NATS: Record<string, string[]> = { chat: ["dec", "fin", "plan", "risk", "tech", "contr", "admin"], port: ["dec", "contr", "plan"], fin: ["fin", "contr"], plan: ["plan", "tech"], ris: ["risk", "fin", "contr"], conf: ["dec", "contr", "admin"], maq: ["tech", "dec", "admin"] };
export const ASSIST: Record<string, Assistant> = {
  passation: { k: "pass", s: "passs", p: { fr: ["Quelle procédure pour un marché estimé à 420 000 DT TTC ?", "Quelles pièces manquent au dossier M-2026-044 ?"], ar: ["ما هي الإجراءات لصفقة مقدّرة بـ420 ألف د؟", "ما هي الوثائق الناقصة في ملف M-2026-044؟"] } },
  execution: { k: "exec", s: "execs", p: { fr: ["Calcule les pénalités de retard du marché M-2026-021", "Où en est le décompte n°3 de M-2026-033 ?"], ar: ["احسب خطايا التأخير للصفقة M-2026-021", "أين وصل الكشف عدد 3 للصفقة M-2026-033؟"] } },
  dg: { k: "dg", s: "dgs", p: { fr: ["Quels marchés sont en retard ?", "Résume les risques du portefeuille"], ar: ["ما هي الصفقات المتأخرة؟", "لخّص مخاطر المحفظة"] } }
};

/* Questions rapides de l'assistant unique : passation, exécution, pilotage. */
ASSIST.dg.p.fr = ["Quels marchés du portefeuille sont en retard ?", "Résume les risques du portefeuille"];
ASSIST.dg.p.ar = ["ما هي الصفقات المتأخرة في المحفظة؟", "لخّص مخاطر المحفظة"];
ASSIST.dg.p.en = ["Which contracts in the portfolio are late?", "Summarise the portfolio risks"];
ASSIST.dg.p.tnh = ["Chkoun el marchés fil retard fil portefeuille ?", "Lakhkhasli el risques mta3 el portefeuille"];
export const UNIQUE_PROMPTS: Record<string, string[]> = {};

/* ---------- Langues : 4 langues complètes (fr, ar, en, tnh) ---------- */
export const LANGS: Lang[] = ["fr", "ar", "en", "tnh"];
export const LOC: Record<string, string> = { fr: "fr-FR", ar: "ar-TN", en: "en-GB", tnh: "fr-FR" };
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


/* ---------- Libellés de l'interface v2 (bandeau, navigation, chat, pied de page) ---------- */
Object.assign(T['fr'], { back: 'Retour', home: 'Accueil', bTitle: 'Assistant IA AFIF', bSub: 'Passation, exécution et pilotage des marchés de l’AFI', newConv: 'Nouvelle conversation', quick: 'Questions rapides', convs: 'Conversations', convsNote: 'Historique de la session en cours.', howHelp: 'Comment puis-je vous aider ?', backBoard: 'Tableau de bord', backBoardSub: 'Indicateurs, suivi des marchés et conformité', disclaimer: 'L’assistant peut se tromper : vérifiez les informations importantes auprès de l’AFI.', footL: '© 2026 AFI – Agence Foncière Industrielle. Tous droits réservés.', legal: 'Mentions légales', contactL: 'Contact', agency: 'Agence foncière industrielle', rep: 'الجمهورية التونسية', dashSub: 'Pilotage du portefeuille' });
Object.assign(T['ar'], { back: 'رجوع', home: 'الرئيسية', bTitle: 'المساعد الذكي AFIF', bSub: 'إبرام الصفقات وتنفيذها وقيادتها بالوكالة', newConv: 'محادثة جديدة', quick: 'أسئلة سريعة', convs: 'المحادثات', convsNote: 'سجل الجلسة الحالية.', howHelp: 'كيف يمكنني مساعدتك؟', backBoard: 'لوحة القيادة', backBoardSub: 'المؤشرات ومتابعة الصفقات والمطابقة', disclaimer: 'قد يخطئ المساعد: تحقق من المعلومات المهمة لدى الوكالة.', footL: '© 2026 الوكالة العقارية الصناعية. جميع الحقوق محفوظة.', legal: 'إشعارات قانونية', contactL: 'اتصل بنا', agency: 'الوكالة العقارية الصناعية', rep: 'الجمهورية التونسية', dashSub: 'قيادة المحفظة' });
Object.assign(T['en'], { back: 'Back', home: 'Home', bTitle: 'AFIF AI Assistant', bSub: 'Procurement, execution and steering of AFI contracts', newConv: 'New conversation', quick: 'Quick questions', convs: 'Conversations', convsNote: 'History of the current session.', howHelp: 'How can I help you?', backBoard: 'Dashboard', backBoardSub: 'Indicators, tender tracking and compliance', disclaimer: 'The assistant can make mistakes: check important information with AFI.', footL: '© 2026 AFI – Industrial Land Agency. All rights reserved.', legal: 'Legal notice', contactL: 'Contact', agency: 'Industrial Land Agency', rep: 'الجمهورية التونسية', dashSub: 'Portfolio steering' });
Object.assign(T['tnh'], { back: 'Rajja3', home: 'Accueil', bTitle: 'Assistant IA AFIF', bSub: 'Passation, exécution w pilotage mta3 marchés AFI', newConv: 'Conversation jdida', quick: 'As2ila sari3a', convs: 'Conversations', convsNote: 'Historique mta3 el session.', howHelp: 'Kifech nnajem n3awnek ?', backBoard: 'Tableau de bord', backBoardSub: 'Indicateurs, suivi mta3 marchés w conformité', disclaimer: 'El assistant yoghlat : thabbet fil info mouhimma m3a el AFI.', footL: '© 2026 AFI – Agence Foncière Industrielle. Kol el 7o9ou9 mahfouda.', legal: 'Mentions légales', contactL: 'Contact', agency: 'Agence foncière industrielle', rep: 'الجمهورية التونسية', dashSub: 'Pilotage mta3 el portefeuille' });

/* ---------- Contenu v3 : objectifs de l'agent AFIF, suivi des marchés, barre de navigation ---------- */
export const X: Record<string, { capsH: string; caps: [string, string][]; rulesH: string; rules: [string, string][] }> = {
  fr: { capsH: 'Ce que fait AFIF', caps: [
    ['Plan annuel vérifié', 'Import du plan et contrôle ligne à ligne : procédure selon les seuils de l’art. 50 (HT et TTC) et dates.'],
    ['Suivi des marchés', 'Étapes suivies et délais calculés : J0, J60, J90, J120, évaluation +15 jours, délais des art. 51 à 104.'],
    ['Alertes et rappels', 'Une alerte part avant qu’un délai ne soit dépassé (J120 − 45 jours).'],
    ['Réponses juridiques citées', 'Chaque réponse cite l’article du décret et sa version.'],
    ['Pénalités de retard', 'Taux × montant × jours, plafonné à 5 %, calculé par règle fixe.'],
    ['Projets de documents', 'Documents et corrections préparés, à relire et approuver par une personne.'],
    ['Tableau de bord de direction', 'Taux d’achèvement, avancement, retards et alertes.'],
    ['Le bon interlocuteur', 'Quand l’assistant ne peut pas répondre, il indique la personne à contacter.']],
    rulesH: 'Toujours', rules: [
    ['Calculs par règles fixes', 'Seuils, délais et pénalités ne sont jamais des estimations de l’IA.'],
    ['Aucune décision autonome', 'L’assistant ne décide, n’approuve, ne signe, ne notifie et ne paie jamais : tout est un projet à valider.'],
    ['Sources citées, conflits signalés', 'L’article est cité ; si deux sources divergent, l’assistant les montre sans trancher.'],
    ['Données internes protégées', 'Aucune IA externe non autorisée ; accès en lecture seule à TUNEPS.']] },
  ar: { capsH: 'ماذا يفعل AFIF', caps: [
    ['خطة سنوية مراقَبة', 'استيراد الخطة والتحقق سطرا بسطر: الإجراء حسب عتبات الفصل 50 (دون أداءات ومع الأداءات) والتواريخ.'],
    ['متابعة الصفقات', 'تتبع المراحل وحساب الآجال: J0 وJ60 وJ90 وJ120 والتقييم +15 يوما وآجال الفصول 51 إلى 104.'],
    ['تنبيهات وتذكيرات', 'ينطلق التنبيه قبل فوات الأجل (J120 − 45 يوما).'],
    ['إجابات قانونية موثّقة', 'كل إجابة تذكر فصل الأمر ونسخته.'],
    ['خطايا التأخير', 'النسبة × المبلغ × الأيام بسقف 5%، بقاعدة ثابتة.'],
    ['مشاريع وثائق', 'وثائق وتصويبات يُعدّها المساعد ويراجعها ويصادق عليها شخص.'],
    ['لوحة قيادة للإدارة', 'نسب الإنجاز والتقدم والتأخيرات والتنبيهات.'],
    ['المحاور المناسب', 'عندما لا يستطيع المساعد الإجابة يدلّك على الشخص الذي يجب الاتصال به.']],
    rulesH: 'دائما', rules: [
    ['حسابات بقواعد ثابتة', 'العتبات والآجال والخطايا ليست تقديرات للذكاء الاصطناعي أبدا.'],
    ['لا قرار ذاتي', 'لا يقرّر المساعد ولا يصادق ولا يمضي ولا يُعلم ولا يدفع: كل شيء مشروع للمصادقة.'],
    ['مصادر موثّقة وتعارضات معلنة', 'يُذكر الفصل؛ وعند تعارض مصدرين يعرضهما دون ترجيح.'],
    ['حماية البيانات الداخلية', 'لا ذكاء اصطناعي خارجي غير مرخّص؛ نفاذ للقراءة فقط إلى TUNEPS.']] },
  en: { capsH: 'What AFIF does', caps: [
    ['Annual plan checked', 'Imports the plan and checks each row: procedure against the art. 50 thresholds (excl. and incl. VAT) and dates.'],
    ['Tender tracking', 'Tracks every step and computes deadlines: J0, J60, J90, J120, evaluation +15 days, art. 51–104 deadlines.'],
    ['Alerts and reminders', 'An alert goes out before a deadline is missed (J120 − 45 days).'],
    ['Cited legal answers', 'Every answer cites the decree article and its version.'],
    ['Late penalties', 'Rate × amount × days, capped at 5 %, computed by a fixed rule.'],
    ['Draft documents', 'Documents and corrections prepared for a person to check and approve.'],
    ['Management dashboard', 'Completion and progress rates, delays and alerts.'],
    ['The right contact', 'When the assistant cannot answer, it names the person to contact.']],
    rulesH: 'Always', rules: [
    ['Fixed-rule calculations', 'Thresholds, deadlines and penalties are never AI guesses.'],
    ['No autonomous decision', 'The assistant never decides, approves, signs, notifies or pays: everything is a draft to validate.'],
    ['Sources cited, conflicts flagged', 'The article is cited; if two sources disagree, both are shown without choosing.'],
    ['Internal data protected', 'No unauthorised external AI; read-only access to TUNEPS.']] },
  tnh: { capsH: 'Chnouwa ya3mel AFIF', caps: [
    ['El plan annuel mthabbet', 'Yimporti el plan w ychouf kol sa3r : el procédure 3la hasb seuils art. 50 (HT w TTC) w el dates.'],
    ['Suivi mta3 el marchés', 'Ytab3a el étapes w y7seb el délais : J0, J60, J90, J120, évaluation +15 jours, délais art. 51 l 104.'],
    ['Alertes w rappels', 'Alerte tjik 9bal ma yfout el délai (J120 − 45 jours).'],
    ['Jawabat juridiques m3aweneh', 'Koll jawab yedhkor el article mta3 el décret w version mta3ou.'],
    ['Pénalités mta3 el retard', 'Taux × montant × jours, plafond 5 %, bi 9a3da thabta.'],
    ['Projets mta3 documents', 'Documents w corrections yjahhezhom el assistant, w chakhs yraje3hom w yvalidihom.'],
    ['Tableau de bord lel Direction', 'Taux d’achèvement, avancement, retards w alertes.'],
    ['El interlocuteur el sa7i7', 'Ki el assistant ma yajemch yjaweb, ydhallek 3la el chakhs li tkallmou.']],
    rulesH: 'Dima', rules: [
    ['7sebet bi 9awa3id thabta', 'El seuils, el délais w el pénalités mouch ta9dirat mta3 el IA abadan.'],
    ['Ma famma 9arar wa7dou', 'El assistant ma y9arrerch, ma yvalidich, ma yamdhich, ma ynotifich w ma ykhalles : koll chay projet lazem yetvalida.'],
    ['Sources m3aweneh, conflits mbayna', 'El article yetdhkar ; ki sourcein mekhtalfin, yورrihom bidoun ma ykhayyer.'],
    ['Données internes mahmiya', 'Ma famma 7atta IA khéréjiya mouch mrakhkhsa ; accès lel 9raya bark lel TUNEPS.']] },
};
Object.assign(T['fr'], { bT1: 'ASSISTANT IA', bT2: 'AFIF', bSub: 'Passation des marchés : conformité, délais, alertes et pénalités', ro: 'TUNEPS · lecture seule', bell: 'Alertes de délais', tsuivi: 'Suivi des marchés', suiviSub: 'Étapes calculées à partir de J0 : ouverture, évaluation, J60, J90 et J120.', st0: 'J0 · lancement', stOuv: 'Ouverture des plis', stEval: 'Évaluation (+15 j)', stAttr: 'Attribution J60', stDef: 'Approbation J90', stNotif: 'Notification J120', stDone: 'Échue', stSoon: 'Proche', stNext: 'À venir', stToday: 'Aujourd’hui', sk1: 'Marchés suivis', sk2: 'Étapes sous 14 jours', sk3: 'Prochaine étape (jours)', sk4: 'Alertes J120−45', nextStep: 'Prochaine étape', allDone: 'Toutes les étapes sont échues', elapsed: 'Écoulé', draftTag: 'PROJET À VALIDER', guardSrc: 'Garde A-BF18' });
Object.assign(T['ar'], { bT1: 'المساعد الذكي', bT2: 'AFIF', bSub: 'إبرام الصفقات: المطابقة والآجال والتنبيهات والخطايا', ro: 'TUNEPS · للقراءة فقط', bell: 'تنبيهات الآجال', tsuivi: 'متابعة الصفقات', suiviSub: 'مراحل محسوبة انطلاقا من J0: الفتح والتقييم وJ60 وJ90 وJ120.', st0: 'J0 · الانطلاق', stOuv: 'فتح العروض', stEval: 'التقييم (+15 ي)', stAttr: 'الإسناد J60', stDef: 'المصادقة J90', stNotif: 'الإعلام J120', stDone: 'حلّ الأجل', stSoon: 'قريب', stNext: 'قادم', stToday: 'اليوم', sk1: 'الصفقات المتابَعة', sk2: 'مراحل خلال 14 يوما', sk3: 'المرحلة القادمة (أيام)', sk4: 'تنبيهات J120−45', nextStep: 'المرحلة القادمة', allDone: 'حلّت آجال كل المراحل', elapsed: 'المنقضي', draftTag: 'مشروع للمصادقة', guardSrc: 'حارس A-BF18' });
Object.assign(T['en'], { bT1: 'AI ASSISTANT', bT2: 'AFIF', bSub: 'Procurement: compliance, deadlines, alerts and penalties', ro: 'TUNEPS · read-only', bell: 'Deadline alerts', tsuivi: 'Tender tracking', suiviSub: 'Steps computed from J0: opening, evaluation, J60, J90 and J120.', st0: 'J0 · launch', stOuv: 'Bid opening', stEval: 'Evaluation (+15 d)', stAttr: 'Award J60', stDef: 'Approval J90', stNotif: 'Notification J120', stDone: 'Reached', stSoon: 'Soon', stNext: 'Upcoming', stToday: 'Today', sk1: 'Tenders tracked', sk2: 'Steps within 14 days', sk3: 'Next step (days)', sk4: 'J120−45 alerts', nextStep: 'Next step', allDone: 'All step dates reached', elapsed: 'Elapsed', draftTag: 'DRAFT TO VALIDATE', guardSrc: 'Guard A-BF18' });
Object.assign(T['tnh'], { bT1: 'ASSISTANT IA', bT2: 'AFIF', bSub: 'Passation : conformité, délais, alertes w pénalités', ro: 'TUNEPS · 9raya bark', bell: 'Alertes mta3 délais', tsuivi: 'Suivi mta3 el marchés', suiviSub: 'Étapes m7sooba men J0 : ouverture, évaluation, J60, J90 w J120.', st0: 'J0 · lancement', stOuv: 'Ouverture des plis', stEval: 'Évaluation (+15 j)', stAttr: 'Attribution J60', stDef: 'Approbation J90', stNotif: 'Notification J120', stDone: 'Fatet', stSoon: '9rib', stNext: 'Jey', stToday: 'Lyoum', sk1: 'Marchés mtab3in', sk2: 'Étapes fi 14 jour', sk3: 'El étape el jeya (jours)', sk4: 'Alertes J120−45', nextStep: 'El étape el jeya', allDone: 'Koll el étapes fatet', elapsed: 'Li fet', draftTag: 'PROJET LAZEM YETVALIDA', guardSrc: 'Garde A-BF18' });
NATS['suivi'] = ['plan', 'contr', 'admin'];

/* ---------- v4 : un seul assistant, trois modules ---------- */
Object.assign(T['fr'], { asstName: 'Assistant AFIF', modSel: 'Module de l’assistant', textSize: 'Taille du texte', botChoose: 'Choisissez un module' });
Object.assign(T['ar'], { asstName: 'مساعد AFIF', modSel: 'وحدة المساعد', textSize: 'حجم الخط', botChoose: 'اختر وحدة' });
Object.assign(T['en'], { asstName: 'AFIF Assistant', modSel: 'Assistant module', textSize: 'Text size', botChoose: 'Choose a module' });
Object.assign(T['tnh'], { asstName: 'Assistant AFIF', modSel: 'Module mta3 el assistant', textSize: 'Kobr el ktiba', botChoose: 'Ekhtar module' });
H['fr'].hp = 'Un assistant IA qui prépare l’action sur vos marchés : il vérifie les textes, les clauses, les montants et les délais, et prépare les projets de documents. Vos équipes décident.';
H['ar'].hp = 'مساعد ذكي يُعدّ الإجراء المناسب لصفقاتكم: يتحقق من النصوص والبنود والمبالغ والآجال، ويُعدّ مشاريع الوثائق. القرار يبقى لفرقكم.';
H['en'].hp = 'An AI assistant that prepares action on your contracts: it checks texts, clauses, amounts and deadlines, and prepares draft documents. Your teams decide.';
H['tnh'].hp = 'Assistant IA yjahhez el 3amal 3la marchéthom : ychouf el nosous, el clauses, el montants w el délais, w yjahhez projets mta3 documents. El équipes mta3kom hiya li t9arrer.';
H['fr'].agt = 'Un seul assistant, trois modules'; H['ar'].agt = 'مساعد واحد وثلاث وحدات'; H['en'].agt = 'One assistant, three modules'; H['tnh'].agt = 'Assistant wa7da, tlata modules';
HC['fr'].hk = 'Un assistant conçu pour la façon dont l’AFI travaille vraiment'; HC['ar'].hk = 'مساعد صُمّم لطريقة عمل الوكالة الفعلية';
HC['en'].hk = 'An assistant designed for the way AFI really works'; HC['tnh'].hk = 'Assistant msanna3 3la kifech el AFI tekhdem fil 7a9i9a';

for (const l of ['fr', 'ar', 'en', 'tnh']) UNIQUE_PROMPTS[l] = [...ASSIST.passation.p[l], ...ASSIST.execution.p[l], ...ASSIST.dg.p[l]];
Object.assign(T['fr'], { asstSub: 'Passation · Exécution · Direction Générale', bSub: 'Passation, exécution et pilotage des marchés : conformité, délais, alertes et pénalités', asstCard: 'Un seul assistant pour tout le cycle du marché', asstCardP: 'Conformité juridique et procédurale, seuils et pièces, suivi des ordres de service, décomptes, pénalités et garanties, indicateurs et risques pour la Direction Générale. Il prépare des projets ; vos équipes décident.', boardH: 'Tableau de bord' });
Object.assign(T['ar'], { asstSub: 'إبرام الصفقات · التنفيذ · الإدارة العامة', asstCard: 'مساعد واحد لكامل دورة الصفقة', asstCardP: 'المطابقة القانونية والإجرائية، العتبات والوثائق، متابعة أوامر الخدمة والكشوفات والخطايا والضمانات، ومؤشرات ومخاطر للإدارة العامة. يُعدّ المشاريع ويبقى القرار لفرقكم.', boardH: 'لوحة القيادة' });
Object.assign(T['en'], { asstSub: 'Procurement · Execution · Executive management', bSub: 'Procurement, execution and oversight: compliance, deadlines, alerts and penalties', asstCard: 'One assistant for the whole contract cycle', asstCardP: 'Legal and procedural compliance, thresholds and documents, follow-up of service orders, statements, penalties and guarantees, indicators and risks for senior management. It prepares drafts; your teams decide.', boardH: 'Dashboard' });
Object.assign(T['tnh'], { asstSub: 'Passation · Exécution · Direction Générale', bSub: 'Passation, exécution w pilotage : conformité, délais, alertes w pénalités', asstCard: 'Assistant wa7ed lel cycle kollou mta3 el marché', asstCardP: 'Conformité juridique w procédurale, seuils w pièces, suivi mta3 ordres de service, décomptes, pénalités w garanties, indicateurs w risques lel Direction Générale. Y7addher projets ; el équipes mta3kom ta9rar.', boardH: 'Tableau de bord' });
