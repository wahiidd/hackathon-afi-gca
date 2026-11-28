import { Injectable, computed, inject, signal } from '@angular/core';
import { DATA, PLAN_DEMO, RISKS, status } from './data';
import { I18n } from './i18n.service';
import type { PlanItem, Tab } from './models';
import { daysFromToday, etapes, evaluateProcedure, importAnnualPlan, jalons, parseDateDMY, penalite, addDays } from './rules';
import { Ui } from './ui.service';

type Row = (string | number)[];
const head = (r: Row): Row[] => [r];
export const TABS: Tab[] = ['port', 'fin', 'plan', 'ris', 'conf', 'suivi'];

/* État partagé du tableau de bord (portefeuille, décisions, plan annuel) + exports */
@Injectable({ providedIn: 'root' })
export class Portfolio {
  private i = inject(I18n); private ui = inject(Ui);
  readonly tab = signal<Tab>(this.initialTab());
  readonly dec = signal<Record<string, 'done' | 'back'>>({});
  readonly plan = signal<PlanItem[]>(PLAN_DEMO.map(p => ({ ...p })));
  readonly simDays = signal(0);
  readonly pendingDecisions = computed(() => DATA.decisions.filter(d => !this.dec()[d.id]).length);

  private initialTab(): Tab {
    const t = new URLSearchParams(location.search).get('t') as Tab | null;
    return t && TABS.includes(t) ? t : 'port';
  }
  decide(id: string, a: 'done' | 'back'): void { this.dec.update(d => ({ ...d, [id]: a })); this.ui.toast(this.i.t(a)); }
  daysTo = (d: Date): number => daysFromToday(d);
  dl = (echeance: string): number | null => { const d = parseDateDMY(echeance); return d ? daysFromToday(d) : null; };
  jal = (j0: string) => jalons(j0, this.i.fmt);
  evaluate = (p: PlanItem) => evaluateProcedure(p, this.i.t);

  /** Échéances de notification proches (alerte J120−45) */
  readonly alerts = computed(() => {
    const today = new Date(); today.setHours(0, 0, 0, 0);
    const latest = addDays(today, 45);
    return this.plan().flatMap(p => {
      const d = jalons(p.j0, this.i.fmt);
      if (!d || d.alertDate > latest || d.notificationDate < today) return [];
      return [{ id: p.id, subject: this.i.nm(p), alertDate: d.alertDate, notificationDate: d.notificationDate, due: d.alertDate <= today }];
    }).sort((a, b) => +a.alertDate - +b.alertDate);
  });

  async importPlan(file: File | undefined): Promise<void> {
    if (!file) return;
    try { this.plan.set(importAnnualPlan(await file.text())); this.ui.toast(this.i.t('cfPlanImported')); }
    catch (e) { console.error('Annual plan CSV import failed', e); this.ui.toast(this.i.t('cfBadPlan')); }
  }

  exportPdf(): void { this.ui.toast(this.i.t('tPdf')); setTimeout(() => window.print(), 450); }
  exportCsv(sec: string): void {
    const { t, nm } = this.i, lang = this.i.lang(), M = DATA.marches;
    let rows: Row[], name: string;
    if (sec === 'port') {
      name = 'rapport_portefeuille';
      rows = head(['ID', t('obj'), t('ph'), t('k2'), t('phys') + ' %', t('fin') + ' %', t('dlay'), t('ech'), t('stt')])
        .concat(M.map(m => [m.id, nm(m), t(m.phase === 'exec' ? 'ee' : 'pp'), m.mt, m.phys, m.fin, m.delay, m.echeance, t(status(m))]));
    } else if (sec === 'fin') {
      name = 'rapport_finances';
      rows = head(['ID', t('ik1'), t('ik2'), t('ik3'), t('ik4')]).concat(M.filter(m => m.phase === 'exec').map(m => {
        const paid = m.mt * m.fin / 100; return [m.id, m.mt, paid.toFixed(2), (m.mt - paid).toFixed(2), Math.round(penalite(m.mt, m.delay).appliquee * 1000)];
      }));
    } else if (sec === 'plan') {
      name = 'rapport_planification';
      rows = head(['ID', t('obj'), t('ech'), t('jr') + ' ' + t('remain'), t('dlay')]).concat(M.map(m => [m.id, nm(m), m.echeance, this.dl(m.echeance) ?? '', m.delay]));
    } else if (sec === 'suivi') {
      name = 'rapport_suivi';
      rows = head(['ID', t('obj'), ...['st0', 'stOuv', 'stEval', 'stAttr', 'stDef', 'stNotif'].map(k => t(k))]).concat(this.plan().map(p => {
        const es = etapes(p.j0); return [p.id, nm(p), ...(es ? es.map(e => this.i.fmt(e.date)) : Array(6).fill('-'))];
      }));
    } else if (sec === 'conf') {
      name = 'rapport_conformite';
      rows = head(['ID', t('cfObj'), t('cfHT'), t('cfTTC'), t('cfPrev'), t('cfReqHT'), t('cfReqTTC'), t('cfConf'), t('cfJ0'), t('cfAlert')]).concat(this.plan().map(p => {
        const ev = this.evaluate(p), d = this.jal(p.j0);
        return [p.id, nm(p), ev.hasHT ? p.htDT as number : '', ev.hasTTC ? p.ttcDT as number : '', p.prev, ev.ht ? ev.ht.label[lang] : ev.hasHT ? t('cfHTRuleMissing') : '-', ev.ttc ? ev.ttc.label[lang] : '-', ev.result, p.j0, d ? this.i.fmt(d.alertDate) : '-'];
      }));
    } else {
      name = 'rapport_risques';
      rows = head(['ID', t('hRisk'), t('hProb'), t('hImp'), t('hCrit')]).concat(RISKS_ROWS(lang));
    }
    const csv = '\uFEFF' + rows.map(r => r.map(c => `"${String(c).replace(/"/g, '""')}"`).join(';')).join('\r\n');
    const a = Object.assign(document.createElement('a'), { href: URL.createObjectURL(new Blob([csv], { type: 'text/csv;charset=utf-8' })), download: name + '_' + new Date().toISOString().slice(0, 10) + '.csv' });
    document.body.appendChild(a); a.click(); a.remove();
    this.ui.toast(this.i.t('tCsv'));
  }
}
const RISKS_ROWS = (lang: string): (string | number)[][] => RISKS.map(r => [r[0], r[3][lang], r[1], r[2], r[1] * r[2]]);
