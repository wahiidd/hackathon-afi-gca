import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import pg from 'pg';
import { planCheckpoints, computeQuality, addDays, isoDate } from './rules.js';

// dates come back as plain 'YYYY-MM-DD' strings, numerics as numbers
pg.types.setTypeParser(1082, (v) => v);
pg.types.setTypeParser(1700, (v) => (v === null ? null : Number(v)));
pg.types.setTypeParser(20, (v) => Number(v));

// Docker Desktop's port forwarding can drop new connections: open them with a short timeout and retry,
// then keep them open (no idle timeout) so most queries reuse a live connection.
export const pool = new pg.Pool({
  connectionString: process.env.DATABASE_URL || 'postgresql://afi_admin:change-me-local@127.0.0.1:5433/afi',
  max: 6,
  idleTimeoutMillis: 0,
  connectionTimeoutMillis: 4000,
  keepAlive: true,
});
pool.on('error', (e) => console.error('db pool:', e.code || e.message));

const CONNECT_ERRORS = new Set(['ETIMEDOUT', 'ECONNREFUSED', 'ECONNRESET', 'EPIPE', '57P01']);
const isConnectError = (e) => CONNECT_ERRORS.has(e.code) || /timeout exceeded when trying to connect|Connection terminated/i.test(e.message || '');

async function connect(tries = 6) {
  for (let i = 1; ; i++) {
    try {
      const c = await pool.connect();
      // a connection dropped while checked out must not crash the process; the query itself rejects
      if (!c.erpHandled) { c.on('error', (e) => console.error('db client:', e.code || e.message)); c.erpHandled = true; }
      return c;
    } catch (e) { if (i >= tries || !isConnectError(e)) throw e; }
  }
}

const isRead = (text) => /^\s*(SELECT|WITH)\b/i.test(text);

// Read cache. Docker Desktop's port proxy on Windows makes each round trip cost from a few ms to 2 s,
// so identical reads are served from memory for a short while. Any write through the ERP clears it.
const CACHE_TTL_MS = Number(process.env.READ_CACHE_MS ?? 60000);
const cache = new Map();                            // key -> { at, promise }
export function clearCache() { cache.clear(); }

export async function q(text, params, attempt = 1) {
  if (!isRead(text)) { clearCache(); return run(text, params, attempt); }
  if (!CACHE_TTL_MS) return run(text, params, attempt);
  const key = text + '|' + JSON.stringify(params ?? []);
  const hit = cache.get(key);
  if (hit) {
    // expired: answer with the last result now and refresh it in the background (stale-while-revalidate)
    if (Date.now() - hit.at >= CACHE_TTL_MS && !hit.refreshing) {
      hit.refreshing = true;
      const fresh = run(text, params);
      fresh.then(() => cache.get(key) === hit && cache.set(key, { at: Date.now(), promise: fresh }), () => { hit.refreshing = false; });
    }
    return structuredClone(await hit.promise);
  }
  const promise = run(text, params, attempt);
  cache.set(key, { at: Date.now(), promise });       // identical reads in flight share one query
  promise.catch(() => cache.delete(key));
  return structuredClone(await promise);
}

async function run(text, params, attempt = 1) {
  const c = await connect();
  try {
    const rows = (await c.query(text, params)).rows;
    c.release();
    return rows;
  } catch (e) {
    const broken = isConnectError(e);
    c.release(broken ? e : undefined);              // a broken connection is destroyed, not reused
    if (broken && isRead(text) && attempt < 3) return run(text, params, attempt + 1);  // reads are safe to retry
    throw e;
  }
}
export const one = (text, params) => q(text, params).then((r) => r[0] || null);

/** Opens a few connections up front so the first requests do not wait for them. */
export async function warmUp(n = 6) {
  const cs = await Promise.all(Array.from({ length: n }, () => connect(10).catch(() => null)));
  cs.forEach((c) => c?.release());
  return cs.filter(Boolean).length;
}

export async function tx(fn) {
  clearCache();
  const c = await connect();
  try {
    await c.query('BEGIN');
    const out = await fn({ q: (t, p) => c.query(t, p).then((r) => r.rows), one: (t, p) => c.query(t, p).then((r) => r.rows[0] || null) });
    await c.query('COMMIT');
    c.release();
    return out;
  } catch (e) {
    await c.query('ROLLBACK').catch(() => {});
    c.release(isConnectError(e) ? e : undefined);
    throw e;
  }
}

export function hashPassword(pw) {
  const salt = crypto.randomBytes(16).toString('hex');
  return `${salt}:${crypto.scryptSync(pw, salt, 32).toString('hex')}`;
}
export function checkPassword(pw, stored) {
  const [salt, hash] = stored.split(':');
  const got = crypto.scryptSync(pw, salt, 32);
  return crypto.timingSafeEqual(got, Buffer.from(hash, 'hex'));
}

export async function migrate() {
  const dir = path.join(import.meta.dirname, '..', 'db');
  for (const f of fs.readdirSync(dir).filter((f) => f.endsWith('.sql')).sort()) {
    await q(fs.readFileSync(path.join(dir, f), 'utf8'));
  }
}

// 3 dummy accounts per role. Password = role name.
const ROLES = [
  ['superadmin', 'Super admin (PDG)'],
  ['admin', 'Admin (DG)'],
  ['agent', 'Agent'],
];

export async function seedUsers() {
  for (const [role, label] of ROLES) {
    for (let i = 1; i <= 3; i++) {
      const username = i === 1 ? role : `${role}${i}`;
      await q(
        `INSERT INTO erp.users (username, email, display_name, role, password_hash)
         VALUES ($1, $2, $3, $4, $5) ON CONFLICT (username) DO NOTHING`,
        [username, `${username}@afi.test`, `${label} ${i}`, role, hashPassword(role)]
      );
    }
  }
}

// Demo set so every screen and dashboard has something to show. Built from real pool rows (annual plan + lots).
// Scenarios: one marché late with payments ahead of works, two on track, one with a missed checkpoint,
// two appels d'offres waiting for the admin's pick, one with a single candidature, one project libre.
const CONTRACTORS = ['Entreprise El Amel', 'Société Bâtir Sud', 'Groupe Medina Travaux', 'Sotrav Centre',
  'Entreprise Oasis BTP', 'Bureau Études Nour', 'Société Hydro Sud', 'Tunisie Réseaux SA'];
const SCENARIOS = [
  { award: true, elapsed: 0.55, agent: 'agent', updates: [[0, 3, 24, 25], [1, 12, 38, 47]] },          // late, paid ahead
  { award: true, elapsed: 0.75, agent: 'agent', updates: [[0, 0, 26, 22], [1, 2, 51, 43], [2, -5, 72, 58]] }, // on track
  { award: true, elapsed: 0.9, agent: 'agent2', updates: [[0, 0, 25, 21], [1, 0, 50, 46], [2, 0, 88, 80]] },  // near the end
  { award: true, elapsed: 0.62, agent: 'agent3', updates: [[0, 1, 25, 20]] },                              // checkpoint 2 missed
  { award: false, cands: 3 },
  { award: false, cands: 3 },
  { award: false, cands: 1 },
];

export async function seedDemo() {
  const { n } = await one('SELECT count(*)::int AS n FROM erp.appels_offres');
  if (n > 0) return;
  const users = Object.fromEntries((await q('SELECT username, id FROM erp.users')).map((u) => [u.username, u.id]));
  const plan = await q(`SELECT id, subject, cost_kdt, duration_days, code_zone FROM procurement.plan_2026
                        WHERE sheet = 'ao' AND cost_kdt >= 100 AND duration_days > 0 ORDER BY row_no LIMIT $1`, [SCENARIOS.length]);
  const lot = await one(`SELECT lot_id, code_zone, lot_num, area_lotted_m2 FROM territory.public_lots
                         WHERE available AND area_lotted_m2 > 0 ORDER BY lot_id LIMIT 1`);
  const today = isoDate(new Date());

  await tx(async (t) => {
    for (const [i, p] of plan.entries()) {
      const sc = SCENARIOS[i];
      const budget = Number(p.cost_kdt) * 1000;
      const ao = await t.one(
        `INSERT INTO erp.appels_offres (title, analysis, code_zone, plan_ref, budget_tnd, duration_days, created_by)
         VALUES ($1,$2,$3,$4,$5,$6,$7) RETURNING *`,
        [p.subject, 'Démo : opportunité reprise du plan annuel 2026 (العروض و المصادقات).', p.code_zone, p.id,
          budget, p.duration_days, users.agent]
      );
      const offers = [[0.97, 1.0, 78], [1.05, 0.85, 84], [0.92, 1.1, 66]].slice(0, sc.cands || 3);
      const cands = [];
      for (const [k, [pf, df, mark]] of offers.entries()) {
        cands.push(await t.one(
          `INSERT INTO erp.candidatures (ao_id, contractor_name, price_tnd, delay_days, technical_mark, entered_by)
           VALUES ($1,$2,$3,$4,$5,$6) RETURNING *`,
          [ao.id, CONTRACTORS[(i + k) % CONTRACTORS.length], Math.round(budget * pf), Math.round(p.duration_days * df), mark, users.agent]
        ));
      }
      if (!sc.award) continue;
      const win = cands[1];
      const agentId = users[sc.agent];
      const start = addDays(today, -Math.round(win.delay_days * sc.elapsed));
      const proj = await t.one(
        `INSERT INTO erp.projects (type, title, party_name, code_zone, ao_id, budget_tnd, start_date, planned_end, agent_id)
         VALUES ('contractor',$1,$2,$3,$4,$5,$6,$7,$8) RETURNING *`,
        [ao.title, win.contractor_name, ao.code_zone, ao.id, win.price_tnd, start, addDays(start, win.delay_days), agentId]
      );
      await t.q(`UPDATE erp.appels_offres SET status='awarded', awarded_candidature_id=$1, awarded_by=$2, awarded_at=now() WHERE id=$3`,
        [win.id, users.admin, ao.id]);
      const cps = await insertCheckpoints(t, proj);
      for (const [cp, lateBy, scope, costPct] of sc.updates) {
        await insertUpdate(t, proj, cps[cp], { reportDate: addDays(cps[cp].due_date, lateBy), scope, cost: Math.round(proj.budget_tnd * costPct / 100) }, agentId);
      }
      await t.q(`INSERT INTO erp.tasks (kind, title, agent_id, project_id, note, created_by)
                 VALUES ('follow_up', $1, $2, $3, 'Démo', $4)`,
      [`Suivre ${win.contractor_name}`, agentId, proj.id, users.admin]);
    }
    if (lot) {
      const start = addDays(today, -120);
      const proj = await t.one(
        `INSERT INTO erp.projects (type, title, party_name, code_zone, lot_id, budget_tnd, start_date, planned_end, agent_id)
         VALUES ('libre',$1,$2,$3,$4,$5,$6,$7,$8) RETURNING *`,
        [`Unité de production, lot ${lot.lot_num}`, 'Investisseur démo SARL', lot.code_zone, lot.lot_id, 2400000, start,
          addDays(start, 360), users.agent2]
      );
      const cps = await insertCheckpoints(t, proj);
      await insertUpdate(t, proj, cps[0], { reportDate: cps[0].due_date, scope: 26, cost: 600000 }, users.agent2);
    }
    await t.q(`INSERT INTO erp.tasks (kind, title, agent_id, code_zone, note, created_by)
               VALUES ('opportunity', 'Analyser les lots disponibles et proposer un appel d''offre', $1, $2, 'Démo', $3)`,
    [users.agent3, lot?.code_zone || null, users.admin]);
  });
}

export async function insertCheckpoints(t, proj, n = 4) {
  const out = [];
  for (const c of planCheckpoints(proj, n)) {
    out.push(await t.one(
      `INSERT INTO erp.checkpoints (project_id, seq, label, due_date, target_scope_pct, target_cost_tnd)
       VALUES ($1,$2,$3,$4,$5,$6) RETURNING *`,
      [proj.id, c.seq, c.label, c.due_date, c.target_scope_pct, c.target_cost_tnd]
    ));
  }
  return out;
}

/** Records an update, computes quality, and proposes an alert when the checkpoint is in danger. */
export async function insertUpdate(t, proj, cp, { reportDate, scope, cost, comment }, userId) {
  const r = computeQuality({ project: proj, checkpoint: cp, reportDate, actualScopePct: scope, actualCostTnd: cost });
  const up = await t.one(
    `INSERT INTO erp.updates (project_id, checkpoint_id, report_date, actual_scope_pct, actual_cost_tnd,
       scope_index, cost_index, duration_index, quality, predicted_end, comment, entered_by)
     VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9,$10,$11,$12) RETURNING *`,
    [proj.id, cp.id, reportDate, scope, cost, r.scope_index, r.cost_index, r.duration_index, r.quality,
      r.predicted_end, comment || null, userId]
  );
  let alert = null;
  if (r.danger) {
    const parts = [`${cp.label}: quality ${r.quality}/100 (scope ${r.scope_index}, cost ${r.cost_index}, duration ${r.duration_index}).`];
    if (r.late_by_days > 0) parts.push(`At this pace the project ends on ${r.predicted_end}, ${r.late_by_days} days after the planned end (${proj.planned_end}).`);
    else if (r.predicted_end === null) parts.push('No progress reported: the end date cannot be projected.');
    parts.push('Deadline danger: please act to catch up.');
    alert = await t.one(`INSERT INTO erp.alerts (project_id, update_id, message) VALUES ($1,$2,$3) RETURNING *`,
      [proj.id, up.id, parts.join(' ')]);
  }
  return { update: up, alert, result: r };
}
