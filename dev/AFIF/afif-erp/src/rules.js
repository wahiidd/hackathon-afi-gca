// Fixed rules of the ERP: no AI, plain arithmetic. Every index is 0-100.

export const QUALITY_DANGER_THRESHOLD = 70;
const DAY = 86400000;

const clamp100 = (x) => Math.max(0, Math.min(100, x));
const round1 = (x) => Math.round(x * 10) / 10;
export const toDate = (d) => (d instanceof Date ? d : new Date(`${String(d).slice(0, 10)}T00:00:00Z`));
export const isoDate = (d) => toDate(d).toISOString().slice(0, 10);
export const daysBetween = (a, b) => Math.round((toDate(b) - toDate(a)) / DAY);
export const addDays = (d, n) => isoDate(new Date(toDate(d).getTime() + n * DAY));

/**
 * Quality at a checkpoint = average of 3 indices (planned vs actual):
 *  - scope:    actual scope % / target scope % of the checkpoint
 *  - cost:     earned value (budget x actual scope %) / actual cost spent
 *  - duration: planned days to the checkpoint / days actually taken to report it
 */
export function computeQuality({ project, checkpoint, reportDate, actualScopePct, actualCostTnd }) {
  const scope = Number(actualScopePct);
  const cost = Number(actualCostTnd);
  const target = Number(checkpoint.target_scope_pct);

  const scopeIndex = target <= 0 ? 100 : clamp100((scope / target) * 100);

  const earned = Number(project.budget_tnd) * (scope / 100);
  const costIndex = cost <= 0 ? 100 : clamp100((earned / cost) * 100);

  const plannedDays = Math.max(1, daysBetween(project.start_date, checkpoint.due_date));
  const actualDays = Math.max(1, daysBetween(project.start_date, reportDate));
  const durationIndex = clamp100((plannedDays / actualDays) * 100);

  const quality = (scopeIndex + costIndex + durationIndex) / 3;

  // Linear projection of the end date from the pace so far
  const predictedEnd = scope > 0 ? addDays(project.start_date, Math.ceil(actualDays / (scope / 100))) : null;
  const lateByDays = predictedEnd ? daysBetween(project.planned_end, predictedEnd) : null;
  const danger = quality < QUALITY_DANGER_THRESHOLD || (lateByDays !== null && lateByDays > 0) || scope === 0;

  return {
    scope_index: round1(scopeIndex),
    cost_index: round1(costIndex),
    duration_index: round1(durationIndex),
    quality: round1(quality),
    predicted_end: predictedEnd,
    late_by_days: lateByDays,
    danger,
  };
}

/**
 * Candidature score = average of 3 marks (0-100):
 *  - price:     lowest price among the candidatures / this price
 *  - delay:     shortest delay among the candidatures / this delay
 *  - technical: the technical mark as given (0-100)
 */
export function scoreCandidatures(cands) {
  if (!cands.length) return [];
  const minPrice = Math.min(...cands.map((c) => Number(c.price_tnd)));
  const minDelay = Math.min(...cands.map((c) => Number(c.delay_days)));
  return cands
    .map((c) => {
      const price = (minPrice / Number(c.price_tnd)) * 100;
      const delay = (minDelay / Number(c.delay_days)) * 100;
      const tech = clamp100(Number(c.technical_mark));
      return {
        ...c,
        price_score: round1(price),
        delay_score: round1(delay),
        technical_score: round1(tech),
        score: round1((price + delay + tech) / 3),
      };
    })
    .sort((a, b) => b.score - a.score)
    .map((c, i) => ({ ...c, rank: i + 1 }));
}

/** Planned checkpoints: n evenly spaced, target scope and cost proportional to time. */
export function planCheckpoints({ start_date, planned_end, budget_tnd }, n = 4) {
  const total = Math.max(1, daysBetween(start_date, planned_end));
  return Array.from({ length: n }, (_, i) => {
    const frac = (i + 1) / n;
    return {
      seq: i + 1,
      label: `Checkpoint ${i + 1}`,
      due_date: i === n - 1 ? isoDate(planned_end) : addDays(start_date, Math.round(total * frac)),
      target_scope_pct: round1(frac * 100),
      target_cost_tnd: Math.round(Number(budget_tnd) * frac),
    };
  });
}

// ---------------------------------------------------------------------------------------------
// Dashboard rules (admin). Same fixed logic as the data pool's tools; every output names its rule.
// ---------------------------------------------------------------------------------------------

/** Late penalty (rule penalty-late): min(rate x amount x days, cap% x amount). */
export function penalty({ amountTnd, daysLate, dailyRate = 1 / 1000, capPct = 5 }) {
  const days = Math.max(0, Number(daysLate) || 0);
  const gross = dailyRate * Number(amountTnd) * days;
  const cap = (capPct / 100) * Number(amountTnd);
  return { gross: Math.round(gross), cap: Math.round(cap), applied: Math.round(Math.min(gross, cap)), capped: gross > cap };
}

/** Purchase category from the subject (Arabic or French). null = to be set by a person. */
export function categoryOf(subject = '') {
  const s = subject.toLowerCase();
  if (/إعلامي|informati|logiciel|réseau informatique/.test(s)) return 'it_studies_supplies';
  // The subject's leading noun decides: "مهمة ... مراقبة أشغال" is a study mission, not works.
  const cats = [
    ['works', /أشغال|travaux|aménagement|construction/],
    ['studies_other', /دراس|مهمة|étude|mission|contrôle|assistance/],
    ['supplies_other', /اقتناء|تزويد|توريد|fourniture|acquisition|تكوين|formation/],
  ];
  let best = null, at = Infinity;
  for (const [cat, re] of cats) { const i = s.search(re); if (i >= 0 && i < at) { at = i; best = cat; } }
  return best;
}

/** Art. 50: procedure required for an amount, from the category's [min, max] simplified range. */
export function requiredProcedure(amountTnd, range) {
  if (!range) return 'unknown';
  if (amountTnd > range.max) return 'ordinary';
  if (amountTnd >= range.min) return 'simplified';
  return 'below_range';
}

/** Rank of a procedure: a stricter procedure than required is conform, a lighter one is not. */
const PROC_RANK = { below_range: 0, consultation: 0, simplified: 1, ordinary: 2 };
export function conformity(declared, required) {
  if (required === 'unknown' || declared == null) return 'to_check';
  return (PROC_RANK[declared] ?? -1) >= (PROC_RANK[required] ?? 99) ? 'conform' : 'not_conform';
}

/** Status of a marché in the portfolio. */
export function marketStatus({ status, lateDays, quality, stale, gapPts }) {
  if (status === 'finished') return 'finished';
  if (lateDays > 0) return 'late';
  if ((quality != null && quality < 85) || stale || gapPts > 10) return 'watch';
  return 'on_time';
}

/**
 * Risk score = probability (1-3) x impact (1-3), out of 9. Each risk kind has a fixed scale:
 *  - delay:    P from the scope index (<70: 3, <90: 2, else 1); I from projected late days (>30: 3, >7: 2, else 1)
 *  - payments: P 2 (declared costs); I from the financial-physical gap (>15 pts: 3, >10: 2, else 1)
 *  - stale:    a checkpoint is past due without update: P 3, I 2
 *  - quality:  quality below the threshold: P 3, I 2
 *  - competition: an open appel d'offre has fewer than 2 candidatures: P 2, I 2
 */
export function riskScore(kind, v = {}) {
  let p = 1, i = 1;
  if (kind === 'delay') {
    p = v.scopeIndex < 70 ? 3 : v.scopeIndex < 90 ? 2 : 1;
    i = v.lateDays > 30 ? 3 : v.lateDays > 7 ? 2 : 1;
  } else if (kind === 'payments') {
    p = 2; i = v.gapPts > 15 ? 3 : v.gapPts > 10 ? 2 : 1;
  } else if (kind === 'stale' || kind === 'quality') {
    p = 3; i = 2;
  } else if (kind === 'competition') {
    p = 2; i = 2;
  }
  return { p, i, score: p * i };
}
