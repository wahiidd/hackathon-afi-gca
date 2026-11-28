import { Injectable, computed, inject, signal } from '@angular/core';
import { DATA, CONF } from './data';
import { I18n } from './i18n.service';
import type { Market } from './models';
import { Portfolio } from './portfolio.service';
import { etapes, parseDateDMY, daysFromToday, penalite, procedureRequise } from './rules';

type Tx = (fr: string, p?: Record<string, string | number>) => string;
export type AlertLevel = 'rappel' | 'echeance' | 'depassement' | 'escalade';
/** Libellés en français = clés de traduction (I18n.tx). */
export const LEVEL_LABEL: Record<AlertLevel, string> = { rappel: 'Rappel', echeance: 'Échéance', depassement: 'Dépassement', escalade: 'Escalade' };
export interface AlertItem {
  key: string; level: AlertLevel; ref: string; subject: string; step: string;
  date: Date; days: number; basis: string; calc: string; owner: string;
}
export const STEP_LABEL: Record<string, string> = { st0: 'Lancement (J0)', stOuv: 'Ouverture des plis', stEval: 'Rapport d’évaluation', stAttr: 'Attribution provisoire (J60)', stDef: 'Approbation définitive (J90)', stNotif: 'Notification (J120)' };
const STEP_BASIS: Record<string, string> = { stOuv: 'Paramètre de gestion (calendrier du plan)', stEval: 'Délai interne AFI +15 j (référence à confirmer)', stAttr: 'Paramètre de gestion J60', stDef: 'Paramètre de gestion J90', stNotif: 'Paramètre de gestion J120' };
const K_SEEN = 'afif-alerts-seen';

/** Alertes calculées par règles fixes : rappel avant échéance, échéance, dépassement, escalade. */
@Injectable({ providedIn: 'root' })
export class Alerts {
  private p = inject(Portfolio); private i = inject(I18n);
  /** Seuil de rappel en jours (paramètre interne, ne crée pas de délai légal). */
  readonly reminderDays = signal(14);
  readonly seen = signal<string[]>((() => { try { return JSON.parse(localStorage.getItem(K_SEEN) || '[]'); } catch { return []; } })());

  readonly all = computed<AlertItem[]>(() => {
    const R = this.reminderDays(), out: AlertItem[] = [], t = this.i.tx;
    for (const p of this.p.plan()) {
      for (const e of etapes(p.j0) ?? []) {
        if (e.k === 'st0') continue;
        const d = daysFromToday(e.date);
        if (d < 0 || d > R) continue;
        out.push({ key: p.id + e.k, level: d === 0 ? 'echeance' : 'rappel', ref: p.id, subject: this.i.nm(p), step: t(STEP_LABEL[e.k]), date: e.date, days: d,
          basis: STEP_BASIS[e.k] ? t(STEP_BASIS[e.k]) : '—', calc: t('J0 {j0} + {n} j = {d} (jours calendaires)', { j0: p.j0, n: e.offset, d: this.i.fmt(e.date) }),
          owner: t(e.k === 'stEval' ? 'Commission d’évaluation des offres' : 'Service des marchés') });
      }
    }
    for (const m of DATA.marches) {
      const ech = parseDateDMY(m.echeance); if (!ech) continue;
      const d = daysFromToday(ech), exec = m.phase === 'exec';
      if (m.delay > 0) out.push({ key: m.id + 'delay', level: m.delay > 20 ? 'escalade' : 'depassement', ref: m.id, subject: this.i.nm(m), step: t(exec ? 'Délai contractuel d’exécution' : 'Étape de passation'), date: ech, days: -m.delay,
        basis: t(exec ? 'Art. 83 et CCAP du marché (délai contractuel)' : 'Calendrier de passation (paramètre de gestion)'),
        calc: t('Retard constaté : {n} j', { n: m.delay }) + (m.delay > 20 ? t(' — au-delà de 20 j : escalade vers la direction') : ''), owner: t(exec ? 'Direction technique' : 'Service des marchés') });
      else if (d >= 0 && d <= R) out.push({ key: m.id + 'ech', level: d === 0 ? 'echeance' : 'rappel', ref: m.id, subject: this.i.nm(m), step: t('Échéance du marché'), date: ech, days: d,
        basis: t('Échéance contractuelle (pièces du marché)'), calc: t('Échéance {e} — dans {n} j', { e: this.i.fmt(ech), n: d }), owner: t(exec ? 'Direction technique' : 'Service des marchés') });
    }
    const rank: Record<AlertLevel, number> = { escalade: 0, depassement: 1, echeance: 2, rappel: 3 };
    return out.sort((a, b) => rank[a.level] - rank[b.level] || a.days - b.days);
  });
  readonly unseen = computed(() => this.all().filter(a => !this.seen().includes(a.key)));
  markSeen(key: string): void { this.seen.update(s => s.includes(key) ? s : [...s, key]); this.save(); }
  markAll(): void { this.seen.set(this.all().map(a => a.key)); this.save(); }
  private save(): void { try { localStorage.setItem(K_SEEN, JSON.stringify(this.seen())); } catch { /* ignoré */ } }
}

/* ---------- Indicateurs de pilotage (définis, traçables) ---------- */
export type PhaseFilter = 'all' | 'pass' | 'exec';
export interface Indicator { key: string; label: string; value: number; display: string; hint: string; tone: 'pri' | 'ok' | 'warn' | 'bad' }
export function indicators(phase: PhaseFilter, planSteps: { done: number; total: number }, planConform: { ok: number; total: number }, t: Tx): Indicator[] {
  const M: Market[] = DATA.marches.filter(m => phase === 'all' || m.phase === phase);
  const ex = M.filter(m => m.phase === 'exec');
  const avg = (xs: number[]) => xs.length ? Math.round(xs.reduce((s, x) => s + x, 0) / xs.length) : 0;
  const onTimeN = M.filter(m => m.delay === 0).length;
  const onTime = M.length ? Math.round(onTimeN / M.length * 100) : 0;
  const plan = planSteps.total ? Math.round(planSteps.done / planSteps.total * 100) : 0;
  const conf = planConform.total ? Math.round(planConform.ok / planConform.total * 100) : 0;
  const tone = (v: number): Indicator['tone'] => v >= 75 ? 'ok' : v >= 50 ? 'pri' : v >= 30 ? 'warn' : 'bad';
  const phys = avg(ex.map(m => m.phys)), fin = avg(ex.map(m => m.fin));
  const list: Indicator[] = [
    { key: 'plan', label: t('Taux de réalisation du plan annuel'), value: plan, display: plan + ' %', hint: t('{a} étapes franchies sur {b} (J0 → J120)', { a: planSteps.done, b: planSteps.total }), tone: tone(plan) },
    { key: 'phys', label: t('Avancement physique moyen'), value: phys, display: ex.length ? phys + ' %' : t('n/a'), hint: ex.length ? t('Moyenne sur {n} marchés en exécution', { n: ex.length }) : t('Aucun marché en exécution dans ce filtre'), tone: 'pri' },
    { key: 'fin', label: t('Avancement financier moyen'), value: fin, display: ex.length ? fin + ' %' : t('n/a'), hint: t('Montants payés / montant des marchés'), tone: 'warn' },
    { key: 'delai', label: t('Échéances respectées'), value: onTime, display: onTime + ' %', hint: t('{a} marchés sans retard sur {b}', { a: onTimeN, b: M.length }), tone: tone(onTime) },
    { key: 'conf', label: t('Procédure conforme aux seuils'), value: conf, display: conf + ' %', hint: t('{a}/{b} lignes du plan — seuils indicatifs à valider', { a: planConform.ok, b: planConform.total }), tone: tone(conf) },
  ];
  return phase === 'pass' ? list.filter(x => x.key !== 'phys' && x.key !== 'fin') : list;
}
export function planStats(plan: { j0: string; mt?: number; ttcDT?: number | null; prev: string }[]) {
  let done = 0, total = 0, ok = 0, n = 0;
  for (const p of plan) {
    for (const e of etapes(p.j0) ?? []) { total++; if (daysFromToday(e.date) < 0) done++; }
    const amount = Number.isFinite(p.ttcDT) ? p.ttcDT as number : p.mt !== undefined ? p.mt * 1e6 : null;
    const req = procedureRequise(amount); if (req) { n++; if (req.id === p.prev) ok++; }
  }
  return { steps: { done, total }, conform: { ok, total: n } };
}
export const lateMarkets = () => DATA.marches.filter(m => m.delay > 0);
export const estimatedPenaltiesK = () => Math.round(DATA.marches.filter(m => m.phase === 'exec').reduce((s, m) => s + penalite(m.mt, m.delay).appliquee, 0));
export const CAP_PCT = CONF.penalite.plafondPct;
