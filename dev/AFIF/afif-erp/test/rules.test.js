import { test } from 'node:test';
import assert from 'node:assert/strict';
import { computeQuality, scoreCandidatures, planCheckpoints } from '../src/rules.js';

const project = { budget_tnd: 1000000, start_date: '2026-01-01', planned_end: '2026-12-27' };

test('on-plan checkpoint gives quality 100 and no danger', () => {
  const q = computeQuality({
    project,
    checkpoint: { target_scope_pct: 25, due_date: '2026-04-01' },
    reportDate: '2026-04-01', actualScopePct: 25, actualCostTnd: 250000,
  });
  assert.equal(q.scope_index, 100);
  assert.equal(q.cost_index, 100);
  assert.equal(q.duration_index, 100);
  assert.equal(q.quality, 100);
  assert.equal(q.danger, false);
});

test('behind schedule and over budget is flagged as danger', () => {
  const q = computeQuality({
    project,
    checkpoint: { target_scope_pct: 50, due_date: '2026-07-01' },
    reportDate: '2026-07-31', actualScopePct: 30, actualCostTnd: 450000,
  });
  assert.equal(q.scope_index, 60);           // 30 / 50
  assert.equal(q.cost_index, 66.7);          // 300k earned / 450k spent
  assert.equal(q.duration_index, 85.8);      // 181 / 211 days
  assert.equal(q.quality, 70.8);
  assert.ok(q.late_by_days > 0);
  assert.equal(q.danger, true);
});

test('candidatures: cheapest + fastest + best mark ranks first', () => {
  const s = scoreCandidatures([
    { contractor_name: 'A', price_tnd: 100, delay_days: 100, technical_mark: 90 },
    { contractor_name: 'B', price_tnd: 200, delay_days: 50, technical_mark: 60 },
  ]);
  assert.equal(s[0].contractor_name, 'A');
  assert.equal(s[0].score, 80);    // (100 + 50 + 90) / 3
  assert.equal(s[1].score, 70);    // (50 + 100 + 60) / 3
  assert.equal(s[1].rank, 2);
});

test('checkpoints end on the planned end with full scope and budget', () => {
  const cps = planCheckpoints(project, 4);
  assert.equal(cps.length, 4);
  assert.equal(cps[3].due_date, '2026-12-27');
  assert.equal(cps[3].target_scope_pct, 100);
  assert.equal(cps[3].target_cost_tnd, 1000000);
});

import { penalty, categoryOf, requiredProcedure, conformity, marketStatus, riskScore } from '../src/rules.js';

test('penalty: 1/1000 x 6.2 M x 34 days, capped at 5 %', () => {
  const p = penalty({ amountTnd: 6200000, daysLate: 34 });
  assert.equal(p.applied, 210800);
  assert.equal(penalty({ amountTnd: 1000000, daysLate: 80 }).applied, 50000);   // 80 000 capped to 50 000
  assert.equal(penalty({ amountTnd: 1000000, daysLate: 80 }).capped, true);
});

test('art. 50: category and required procedure', () => {
  assert.equal(categoryOf('أشغال تهيئة المنطقة الصناعية'), 'works');
  assert.equal(categoryOf('مهمة إدارة و تنسيق و مراقبة'), 'studies_other');
  assert.equal(categoryOf('quelque chose'), null);
  const works = { min: 200000, max: 500000 };
  assert.equal(requiredProcedure(11500000, works), 'ordinary');
  assert.equal(requiredProcedure(400000, works), 'simplified');
  assert.equal(requiredProcedure(70000, works), 'below_range');
  assert.equal(conformity('simplified', 'ordinary'), 'not_conform');
  assert.equal(conformity('ordinary', 'simplified'), 'conform');
  assert.equal(conformity('simplified', 'unknown'), 'to_check');
});

test('status and risk scores', () => {
  assert.equal(marketStatus({ status: 'active', lateDays: 12, quality: 90 }), 'late');
  assert.equal(marketStatus({ status: 'active', lateDays: 0, quality: 80 }), 'watch');
  assert.equal(marketStatus({ status: 'active', lateDays: 0, quality: 95, gapPts: 3 }), 'on_time');
  assert.deepEqual(riskScore('delay', { scopeIndex: 60, lateDays: 34 }), { p: 3, i: 3, score: 9 });
  assert.equal(riskScore('payments', { gapPts: 14 }).score, 4);
});

test('art. 50: a supervision mission on works is a study, not works', () => {
  assert.equal(categoryOf('مهمة إدارة و تنسيق و مراقبة أشغال تكملة تهيئة المنطقة الصناعية'), 'studies_other');
  assert.equal(categoryOf('أشغال تركيز شبكة الهندسة المدنية'), 'works');
});
