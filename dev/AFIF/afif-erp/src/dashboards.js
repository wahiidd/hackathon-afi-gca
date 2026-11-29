// The 5 admin dashboards. Data: the ERP's own records + the data pool (annual plan, legal rules).
// Every figure comes from a fixed rule in rules.js; nothing is guessed.
import { q } from './db.js';
import {
  daysBetween, isoDate, addDays, penalty, categoryOf, requiredProcedure, conformity, marketStatus, riskScore,
  scoreCandidatures, QUALITY_DANGER_THRESHOLD,
} from './rules.js';

const pad3 = (n) => String(n).padStart(3, '0');
export const marketRef = (p) => `M-${String(p.start_date).slice(0, 4)}-${pad3(p.id)}`;
const aoRef = (a) => `AO-${String(a.created_at.toISOString?.() || a.created_at).slice(0, 4)}-${pad3(a.id)}`;
const r1 = (x) => Math.round(x * 10) / 10;

async function penaltyRule() {
  const [r] = await q(`SELECT id, params, summary FROM legal.rules WHERE id = 'penalty-late'`);
  const ex = r?.params?.daily_rate_examples || [];
  const rate = ex.includes('1/1000') ? 1 / 1000 : 1 / 1000;
  return { id: r?.id || 'penalty-late', summary: r?.summary, dailyRate: rate, rateLabel: '1/1000',
    capPct: Number(r?.params?.cap_pct ?? 5), examples: ex };
}

/** One row per project with its latest update, next deadline and derived indicators. */
async function loadProjects(rule) {
  const today = isoDate(new Date());
  const rows = await q(`
    SELECT p.*, u.display_name AS agent_name,
           x.quality, x.scope_index, x.cost_index, x.duration_index, x.actual_scope_pct, x.actual_cost_tnd,
           x.predicted_end, x.report_date,
           nc.due_date AS next_due, nc.label AS next_label,
           (SELECT count(*)::int FROM erp.checkpoints c WHERE c.project_id = p.id AND c.due_date < $1
              AND NOT EXISTS (SELECT 1 FROM erp.updates z WHERE z.checkpoint_id = c.id)) AS missed
    FROM erp.projects p LEFT JOIN erp.users u ON u.id = p.agent_id
    LEFT JOIN LATERAL (SELECT * FROM erp.updates z WHERE z.project_id = p.id ORDER BY z.report_date DESC, z.id DESC LIMIT 1) x ON true
    LEFT JOIN LATERAL (SELECT c.* FROM erp.checkpoints c WHERE c.project_id = p.id
                         AND NOT EXISTS (SELECT 1 FROM erp.updates z WHERE z.checkpoint_id = c.id)
                       ORDER BY c.seq LIMIT 1) nc ON true
    ORDER BY p.id`, [today]);
  return rows.map((p) => {
    const phys = p.actual_scope_pct ?? 0;
    const fin = p.actual_cost_tnd != null ? r1((p.actual_cost_tnd / p.budget_tnd) * 100) : 0;
    const lateDays = p.predicted_end ? Math.max(0, daysBetween(p.planned_end, p.predicted_end)) : 0;
    const gap = r1(fin - phys);
    const deadline = p.next_due || p.planned_end;
    const pen = penalty({ amountTnd: p.budget_tnd, daysLate: lateDays, dailyRate: rule.dailyRate, capPct: rule.capPct });
    return {
      ...p, ref: marketRef(p), phys, fin, gap, lateDays, paid: p.actual_cost_tnd ?? 0,
      deadline, deadlineLabel: p.next_due ? p.next_label : 'Fin prévue', daysToDeadline: daysBetween(today, deadline),
      stale: p.missed > 0, penalty: p.type === 'contractor' ? pen.applied : 0,
      state: marketStatus({ status: p.status, lateDays, quality: p.quality, stale: p.missed > 0, gapPts: gap }),
    };
  });
}

async function loadOpenAos() {
  const aos = await q(`SELECT * FROM erp.appels_offres WHERE status = 'open' ORDER BY id`);
  const cands = await q(`SELECT * FROM erp.candidatures WHERE ao_id = ANY($1)`, [aos.map((a) => a.id)]);
  return aos.map((a) => ({ ...a, ref: aoRef(a), candidatures: scoreCandidatures(cands.filter((c) => c.ao_id === a.id)) }));
}

// ---------------------------------------------------------------------------------------------
export async function portfolio() {
  const [rule, aos] = await Promise.all([penaltyRule(), loadOpenAos()]);
  const all = await loadProjects(rule);
  const markets = all.filter((p) => p.type === 'contractor');
  const decisions = aos.filter((a) => a.candidatures.length).map((a) => ({
    ao_id: a.id, ref: a.ref, title: a.title, candidatures: a.candidatures.length,
    best: a.candidatures[0] && { name: a.candidatures[0].contractor_name, score: a.candidatures[0].score },
  }));
  const active = markets.filter((m) => m.status !== 'finished');
  return {
    kpis: {
      markets: markets.length,
      amount_mdt: r1(markets.reduce((s, m) => s + m.budget_tnd, 0) / 1e6),
      late: markets.filter((m) => m.state === 'late').length,
      decisions: decisions.length,
    },
    progress: active.map((m) => ({ id: m.id, ref: m.ref, title: m.title, phys: m.phys, fin: m.fin })),
    deadlines: active.map((m) => ({ id: m.id, ref: m.ref, title: m.title, date: m.deadline, label: m.deadlineLabel, days: m.daysToDeadline }))
      .sort((a, b) => a.days - b.days).slice(0, 6),
    decisions,
    rows: [
      ...markets.map((m) => ({ kind: 'market', id: m.id, ref: m.ref, title: m.title, party: m.party_name,
        phase: m.status === 'finished' ? 'Réception' : 'Exécution', amount_mdt: +(m.budget_tnd / 1e6).toFixed(2),
        amount_tnd: m.budget_tnd, phys: m.phys, fin: m.fin, deadline: m.planned_end, state: m.state })),
      ...aos.map((a) => ({ kind: 'ao', id: a.id, ref: a.ref, title: a.title, party: `${a.candidatures.length} candidature(s)`,
        phase: 'Passation', amount_tnd: a.budget_tnd, phys: null, fin: null, deadline: null, state: 'tender' })),
    ],
    sources: ['erp.projects', 'erp.updates', 'erp.appels_offres', 'procurement.plan_2026'],
  };
}

export async function finances() {
  const rule = await penaltyRule();
  const markets = (await loadProjects(rule)).filter((p) => p.type === 'contractor');
  const engaged = markets.reduce((s, m) => s + m.budget_tnd, 0);
  const paid = markets.reduce((s, m) => s + m.paid, 0);
  return {
    kpis: {
      engaged_mdt: r1(engaged / 1e6), paid_mdt: r1(paid / 1e6), rest_mdt: r1((engaged - paid) / 1e6),
      penalties_kdt: r1(markets.reduce((s, m) => s + m.penalty, 0) / 1000),
    },
    rows: markets.map((m) => ({
      id: m.id, ref: m.ref, title: m.title, party: m.party_name, engaged_tnd: m.budget_tnd, paid_tnd: m.paid,
      rest_tnd: m.budget_tnd - m.paid, phys: m.phys, fin: m.fin, gap: m.gap, late_days: m.lateDays, penalty_tnd: m.penalty,
    })),
    rule: { id: rule.id, summary: rule.summary, rate: rule.rateLabel, cap_pct: rule.capPct },
    note: 'Payé = coût déclaré au dernier checkpoint. Pénalité estimée sur le retard projeté, au taux 1/1000 par jour (exemple de la règle), plafonnée à 5 % ; le taux réel est fixé par chaque marché.',
  };
}

export async function planning() {
  const rule = await penaltyRule();
  const active = (await loadProjects(rule)).filter((p) => p.status !== 'finished');
  const late = active.filter((p) => p.lateDays > 0);
  const future = active.map((p) => p.daysToDeadline).filter((d) => d >= 0);
  return {
    kpis: {
      late: late.length,
      avg_delay: late.length ? Math.round(late.reduce((s, p) => s + p.lateDays, 0) / late.length) : 0,
      due_14: active.filter((p) => p.daysToDeadline >= 0 && p.daysToDeadline <= 14).length,
      overdue: active.filter((p) => p.daysToDeadline < 0).length,
      next_days: future.length ? Math.min(...future) : null,
    },
    delays: late.map((p) => ({ id: p.id, ref: p.ref, title: p.title, days: p.lateDays })).sort((a, b) => b.days - a.days),
    deadlines: active.map((p) => ({ id: p.id, ref: p.ref, title: p.title, type: p.type, label: p.deadlineLabel,
      date: p.deadline, days: p.daysToDeadline, planned_end: p.planned_end, predicted_end: p.predicted_end }))
      .sort((a, b) => a.days - b.days),
    note: 'Retard = fin projetée au rythme actuel − fin prévue. Échéance = prochain checkpoint sans mise à jour, sinon la fin prévue.',
  };
}

export async function risks() {
  const [rule, aos] = await Promise.all([penaltyRule(), loadOpenAos()]);
  const active = (await loadProjects(rule)).filter((p) => p.status !== 'finished');
  const list = [];
  for (const p of active) {
    if (p.lateDays > 0) {
      list.push({ kind: 'delay', project_id: p.id, title: `Retard projeté de ${p.lateDays} j sur ${p.ref}`, tags: ['Planification', 'Contractuelle'],
        ...riskScore('delay', { scopeIndex: p.scope_index ?? 100, lateDays: p.lateDays }),
        reco: `Examiner une prorogation ou l'application de pénalités sur ${p.ref} (${p.party_name}) : ${p.lateDays} jours de retard projeté${p.type === 'contractor' ? `, environ ${Math.round(p.penalty / 1000)} k DT de pénalités estimées` : ''}. Source : règle ${rule.id}.` });
    }
    if (p.type === 'contractor' && p.gap > 5) {
      list.push({ kind: 'payments', project_id: p.id, title: `Paiements en avance sur l'avancement physique (${p.ref})`, tags: ['Financière', 'Technique'],
        ...riskScore('payments', { gapPts: p.gap }),
        reco: `Rééquilibrer les paiements de ${p.ref} : l'avancement financier (${p.fin} %) dépasse l'avancement physique (${p.phys} %).` });
    }
    if (p.stale) {
      list.push({ kind: 'stale', project_id: p.id, title: `Checkpoint dépassé sans mise à jour (${p.ref})`, tags: ['Suivi', 'Procédurale'],
        ...riskScore('stale'),
        reco: `Demander à ${p.party_name} les données du checkpoint en retard de ${p.ref} (agent : ${p.agent_name}).` });
    }
    if (p.quality != null && p.quality < QUALITY_DANGER_THRESHOLD) {
      list.push({ kind: 'quality', project_id: p.id, title: `Qualité ${p.quality}/100 sous le seuil (${p.ref})`, tags: ['Qualité'],
        ...riskScore('quality'), reco: `Analyser les causes de la baisse de qualité sur ${p.ref} avec l'agent ${p.agent_name}.` });
    }
  }
  for (const a of aos.filter((x) => x.candidatures.length < 2)) {
    list.push({ kind: 'competition', ao_id: a.id, title: `Concurrence faible : ${a.candidatures.length} candidature sur ${a.ref}`, tags: ['Procédurale', 'Juridique'],
      ...riskScore('competition'), reco: `Vérifier la publicité de ${a.ref} avant de choisir l'attributaire : une seule candidature reçue.` });
  }
  list.sort((a, b) => b.score - a.score);
  list.forEach((r, i) => { r.code = `R${i + 1}`; });
  const lateOnes = active.filter((p) => p.lateDays > 0 && p.type === 'contractor')
    .map((p) => ({ id: p.id, ref: p.ref, title: p.title, late_days: p.lateDays, amount_tnd: p.budget_tnd }));
  return {
    risks: list,
    simulation: { rule: { id: rule.id, rate: rule.dailyRate, rate_label: rule.rateLabel, cap_pct: rule.capPct }, markets: lateOnes },
    scale: 'Score = probabilité (1–3) × impact (1–3). Barèmes fixes : retard (indice de périmètre, jours de retard), paiements (écart financier − physique), checkpoint dépassé, qualité sous 70, concurrence < 2 candidatures.',
  };
}

const PROC_LABEL = { ordinary: "Appel d'offres", simplified: 'Procédure simplifiée', consultation: 'Consultation', below_range: 'Consultation (sous le seuil)', unknown: 'À déterminer' };

export async function compliance() {
  const [plan, rules, conflicts] = await Promise.all([
    q(`SELECT id, sheet, row_no, subject, cost_kdt, procedure, planned, issues FROM procurement.plan_2026 ORDER BY sheet, row_no`),
    q(`SELECT r.id, r.kind, r.params, r.summary, r.verified, a.number AS article, t.title AS text_title
       FROM legal.rules r LEFT JOIN legal.articles a ON a.id = r.article_id LEFT JOIN legal.texts t ON t.id = r.text_id
       WHERE r.kind IN ('threshold','penalty') OR r.id LIKE 'tracker-%' OR r.id LIKE 'deadline-art%' ORDER BY r.kind, r.id`),
    q(`SELECT id, subject, side_a, side_b, status FROM legal.conflicts WHERE status = 'open' AND id LIKE 'plan%'`),
  ]);
  const ranges = Object.fromEntries(rules.filter((r) => r.kind === 'threshold').map((r) => [r.params.category, { ...r.params, rule: r.id }]));
  const bid = rules.find((r) => r.id === 'tracker-bid-validity');
  const j0Offset = Number(bid?.params?.j0_offset ?? 1);
  const rows = plan.map((p) => {
    const amount = Number(p.cost_kdt) * 1000;
    const category = categoryOf(p.subject);
    const range = category && ranges[category];
    const required = requiredProcedure(amount, range);
    const declared = p.sheet === 'ao' ? p.procedure : 'consultation';
    const opening = p.planned?.opening?.month || null;
    const notif = p.planned?.notification?.month || null;
    const j0 = opening ? addDays(opening, j0Offset) : null;
    const j120 = j0 ? addDays(j0, 120) : null;
    return {
      id: p.id, subject: p.subject, amount_tnd: amount, category, rule: range?.rule || null,
      declared, declared_label: PROC_LABEL[declared] || declared || '—', required, required_label: PROC_LABEL[required],
      conformity: conformity(declared, required),
      j0, j120, notification: notif, notif_after_j120: !!(notif && j120 && notif > j120),
      tax_open: (p.issues || []).some((s) => /tax/i.test(s)),
    };
  });
  return {
    kpis: {
      lines: rows.length,
      conform: rows.filter((r) => r.conformity === 'conform').length,
      not_conform: rows.filter((r) => r.conformity === 'not_conform').length,
      to_check: rows.filter((r) => r.conformity === 'to_check').length,
      late_notif: rows.filter((r) => r.notif_after_j120).length,
    },
    rows,
    thresholds: rules.filter((r) => r.kind === 'threshold'),
    deadlines: rules.filter((r) => r.kind === 'deadline'),
    penalty: rules.find((r) => r.kind === 'penalty'),
    conflicts,
    note: "Procédure requise : seuils de l'art. 50 par catégorie (montant > plafond : appel d'offres ; dans la fourchette : procédure simplifiée). Catégorie déduite de l'objet ; à confirmer par le juriste. J0 = ouverture prévue + 1 jour ; J120 = J0 + 120 jours (validité des offres).",
  };
}

export const DASHBOARDS = { portfolio, finances, planning, risks, compliance };
