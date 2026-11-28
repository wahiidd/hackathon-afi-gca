import type { Lang, AfifResponse, MockEntry } from './models';
import { LOC } from './i18n.data';

const GUARD = /\b(sign(e|er|i)?|approuv(e|er|i)?|pa(ie|yer|ye)|notifi(e|er|i)?|attribu(e|er|i)?|approve|pay|notify|award|decide)\b|امض|صادق على|اخلص|ادفع|أعلم|اسند/i;
const GUARD_TXT: Record<Lang, string> = {
  fr: 'Je ne peux pas signer, approuver, notifier, attribuer ni payer : ces actes relèvent des personnes habilitées. Je peux préparer un projet de document, marqué « PROJET À VALIDER », que vous relirez et approuverez.',
  ar: 'لا يمكنني الإمضاء ولا المصادقة ولا الإعلام ولا الإسناد ولا الدفع: هذه الأفعال من اختصاص الأشخاص المخوّلين. يمكنني إعداد مشروع وثيقة موسوم «مشروع للمصادقة» لتراجعوه وتصادقوا عليه.',
  en: 'I cannot sign, approve, notify, award or pay: those acts belong to authorised people. I can prepare a draft document marked “DRAFT TO VALIDATE” for you to review and approve.',
  tnh: 'Ma najemch nemdhi, nvalidi, nnotifi, nattribui wala nkhalles : el a3mel hedhouma lel nass el moxawla. Nnajem njahhez projet mta3 document « PROJET LAZEM YETVALIDA » w enti traje3ou w tvalidih.' };

/** Un seul assistant : le domaine de la réponse est déduit de la question (juridique/procédural, exécution, pilotage). */
const DG_RE = /portefeuille|portfolio|risque|risk|indicateur|kpi|tableau|dashboard|d[ée]cision|محفظة|مخاطر|المحفظة/i;
const EXE_RE = /p[ée]nalit|retard|d[ée]compte|paiement|ordre de service|avenant|garantie|r[ée]ception|delay|late|statement|payment|service order|تأخير|خطي|كشف|دفع/i;
const route = (a: string, m: string): string => a in { passation: 1, execution: 1, dg: 1 } ? a : DG_RE.test(m) ? 'dg' : EXE_RE.test(m) ? 'execution' : 'passation';
export function mock(a: string, lang: Lang, message = ''): AfifResponse {
  if (GUARD.test(message)) return { answer: GUARD_TXT[lang], categories: [], sources: [{ label: 'A-BF18', version: lang === 'fr' ? 'refus avant tout calcul' : 'refused before any processing' }], needsValidation: true };
  const day = new Date().toLocaleDateString(LOC[lang]), P = (o: Record<string, string>) => o[lang];
  const MK: Record<string, MockEntry> = {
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
  }, r = route(a, message), m = MK[r];
  const CONTACT: Record<string, string> = { passation: 'Service des marchés — poste 210 (marches@afi.nat.tn)', execution: 'Direction technique — poste 310 ; pénalités : Direction financière — poste 410', dg: 'Cellule de pilotage, Direction générale — poste 100' };
  return { answer: P(m.answer), categories: m.cats[lang], sources: m.src.map(([l, v]) => ({ label: P(l), version: typeof v === "string" ? v : P(v) })), needsValidation: m.nv, contact: CONTACT[r] };
}

