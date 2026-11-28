import { CONF } from './data';
import type { PlanItem, ProcId, Threshold } from './models';

/* Règles fixes : calcul 100 % déterministe, jamais par IA. Seuils et taux = paramétrage de démonstration à valider par le juriste. */
export function procedureRequise(amount: number | null | undefined, base: 'HT' | 'TTC' = 'TTC'): Threshold | null {
  const seuils = base === 'HT' ? CONF.seuilsHT : CONF.seuils;
  return typeof amount === 'number' && Number.isFinite(amount) && seuils ? seuils.find(s => amount <= s.max) ?? seuils[seuils.length - 1] : null;
}
export function parseDateDMY(value: unknown): Date | null {
  const s = String(value ?? '').trim();
  const iso = /^(\d{4})-(\d{2})-(\d{2})$/.exec(s), dmy = /^(\d{1,2})\/(\d{1,2})\/(\d{4})$/.exec(s);
  if (!iso && !dmy) return null;
  const [y, m, d] = iso ? [+iso[1], +iso[2], +iso[3]] : [+dmy![3], +dmy![2], +dmy![1]];
  const date = new Date(y, m - 1, d);
  return date.getFullYear() === y && date.getMonth() === m - 1 && date.getDate() === d ? date : null;
}
export const addDays = (d: Date, n: number): Date => { const r = new Date(d); r.setDate(r.getDate() + n); return r; };
export function daysFromToday(date: Date): number {
  const t = new Date(); t.setHours(0, 0, 0, 0);
  return Math.round((Date.UTC(date.getFullYear(), date.getMonth(), date.getDate()) - Date.UTC(t.getFullYear(), t.getMonth(), t.getDate())) / 864e5);
}
export interface Jalons { J0: string; ouverture: string; attribution: string; definitive: string; notification: string; evaluation: string; alertDate: Date; notificationDate: Date }
export function jalons(j0: string, fmt: (d: Date) => string): Jalons | null {
  const J0 = parseDateDMY(j0); if (!J0) return null;
  const D = CONF.delais, plus = (n: number) => fmt(addDays(J0, n));
  return { J0: fmt(J0), ouverture: plus(D['ouverture'].j), attribution: plus(D['attribution'].j), definitive: plus(D['definitive'].j), notification: plus(D['notification'].j), evaluation: plus(D['evaluation'].j),
    alertDate: addDays(J0, D['notification'].j - 45), notificationDate: addDays(J0, D['notification'].j) };
}
/* Pénalité = taux × montant × jours, plafonnée (règle fixe, non-IA) */
export function penalite(montantMDT: number, jours: number) {
  const { tauxJournalierPct, plafondPct } = CONF.penalite;
  const brut = montantMDT * 1e6 * (tauxJournalierPct / 100) * jours, plafond = montantMDT * 1e6 * plafondPct / 100;
  return { brut: brut / 1e3, plafond: plafond / 1e3, appliquee: Math.min(brut, plafond) / 1e3, plafonne: brut > plafond };
}

/* ---------- Import CSV du plan annuel ---------- */
export function csvTable(input: string): string[][] {
  const text = input.replace(/^\uFEFF/, '');
  const first = text.split(/\r?\n/, 1)[0] || '';
  const delimiter = (first.match(/;/g) || []).length >= (first.match(/,/g) || []).length ? ';' : ',';
  const rows: string[][] = []; let row: string[] = [], field = '', quoted = false;
  for (let i = 0; i < text.length; i++) {
    const ch = text[i];
    if (quoted && ch === '"' && text[i + 1] === '"') { field += '"'; i++; }
    else if (ch === '"') quoted = !quoted;
    else if (!quoted && ch === delimiter) { row.push(field.trim()); field = ''; }
    else if (!quoted && (ch === '\n' || ch === '\r')) {
      if (ch === '\r' && text[i + 1] === '\n') i++;
      row.push(field.trim()); field = '';
      if (row.some(c => c)) rows.push(row);
      row = [];
    } else field += ch;
  }
  row.push(field.trim());
  if (row.some(c => c)) rows.push(row);
  if (quoted) throw new Error('Unclosed quoted CSV field');
  return rows;
}
const normHeader = (v: string) => String(v).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '_').replace(/^_|_$/g, '');
function normProcedure(v: string): ProcId | null {
  const map: Record<string, ProcId> = { appoffre: 'appOffre', offredeprix: 'appOffre', consult: 'consult', consultation: 'consult', appeloffres: 'appelOffres', appeldoffres: 'appelOffres' };
  return map[normHeader(v).replace(/_/g, '')] ?? null;
}
function parseAmount(v: string): number | null {
  if (!String(v || '').trim()) return null;
  const n = Number(String(v).replace(/[\s\u00a0]/g, '').replace(',', '.'));
  return Number.isFinite(n) && n >= 0 ? n : null;
}
function normDate(v: string): string | null {
  const d = parseDateDMY(v);
  return d ? [String(d.getDate()).padStart(2, '0'), String(d.getMonth() + 1).padStart(2, '0'), d.getFullYear()].join('/') : null;
}
export function importAnnualPlan(text: string): PlanItem[] {
  const rows = csvTable(text);
  if (rows.length < 2) throw new Error('CSV contains no procurement rows');
  const h = rows[0].map(normHeader), col = (n: string) => h.indexOf(n);
  const idC = col('id'), subC = col('objet') >= 0 ? col('objet') : col('subject'), htC = col('montant_ht_dt'), ttcC = col('montant_ttc_dt');
  const prC = col('procedure_declaree') >= 0 ? col('procedure_declaree') : col('procedure'), dtC = col('date_j0') >= 0 ? col('date_j0') : col('j0');
  if ([idC, subC, prC, dtC, htC, ttcC].some(c => c < 0)) throw new Error('CSV is missing required columns');
  return rows.slice(1).map((cells, n) => {
    const rd = (c: number) => cells[c] || '';
    const id = rd(idC), subject = rd(subC), prev = normProcedure(rd(prC)), j0 = normDate(rd(dtC)), htDT = parseAmount(rd(htC)), ttcDT = parseAmount(rd(ttcC));
    if (!id || !subject || !prev || !j0 || (htDT === null && ttcDT === null)) throw new Error('Invalid required value on CSV row ' + (n + 2));
    return { id, fr: subject, ar: subject, en: subject, tnh: subject, htDT, ttcDT, prev, j0, imported: true };
  });
}
export function evaluateProcedure(p: PlanItem, t: (k: string) => string) {
  const hasHT = Number.isFinite(p.htDT), hasTTC = Number.isFinite(p.ttcDT);
  const ht = hasHT ? procedureRequise(p.htDT, 'HT') : null, ttc = hasTTC ? procedureRequise(p.ttcDT, 'TTC') : null;
  const notices: string[] = [];
  if (!hasHT || !hasTTC) notices.push(t('cfMissingBase'));
  else {
    if (!ht) notices.push(t('cfHTRuleMissing'));
    if (!ttc || (ht && ht.id !== ttc.id)) notices.push(t('cfReview'));
    if (!CONF.seuilsValidated) notices.push(t('cfRulesUnvalidated'));
    if (!notices.length && ht && p.prev !== ht.id) notices.push(t('cfKo'));
  }
  const result = notices.length ? notices.join(' · ') : t('cfOk');
  const status = result === t('cfOk') ? 'ok' : result === t('cfKo') ? 'late' : 'risk';
  return { hasHT, hasTTC, ht, ttc, result, status };
}

/** Étapes d'un marché à partir de J0 : ouverture, évaluation (+15 j après l'ouverture), J60, J90, J120. Calcul calendaire indicatif. */
export interface Etape { k: string; offset: number; date: Date }
export function etapes(j0: string): Etape[] | null {
  const J0 = parseDateDMY(j0); if (!J0) return null;
  const D = CONF.delais, ouv = D['ouverture'].j;
  return [['st0', 0], ['stOuv', ouv], ['stEval', ouv + D['evaluation'].j], ['stAttr', D['attribution'].j], ['stDef', D['definitive'].j], ['stNotif', D['notification'].j]]
    .map(([k, offset]) => ({ k: k as string, offset: offset as number, date: addDays(J0, offset as number) }));
}
