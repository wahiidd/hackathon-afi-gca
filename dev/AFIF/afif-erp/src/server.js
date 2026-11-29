import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import express from 'express';

const envFile = path.join(import.meta.dirname, '..', '.env');
if (fs.existsSync(envFile)) process.loadEnvFile(envFile);

const { pool, q, clearCache, one, tx, warmUp, migrate, seedUsers, seedDemo, checkPassword, hashPassword, insertCheckpoints, insertUpdate } =
  await import('./db.js');
const { scoreCandidatures, QUALITY_DANGER_THRESHOLD, isoDate, addDays } = await import('./rules.js');
const { DASHBOARDS } = await import('./dashboards.js');

const PORT = Number(process.env.PORT || 3300);
const PIPELINES_URL = process.env.PIPELINES_URL || 'http://127.0.0.1:8800';
// Super admin's manual triggers: العروض و المصادقات (annual plan + tender tracker) and the legal data
const SA_PIPELINES = {
  annual_plan: 'العروض و المصادقات: annual plan 2026',
  tender_tracker: 'العروض و المصادقات: tender tracker',
  legal_seed: 'Legal data (thresholds, deadlines, penalties)',
};

const app = express();
app.use(express.json());
app.use(express.static(path.join(import.meta.dirname, '..', 'public')));

// ---------- auth: in-memory sessions, httpOnly cookie ----------
const sessions = new Map();
const cookieToken = (req) => (req.headers.cookie || '').split(';').map((s) => s.trim().split('='))
  .find(([k]) => k === 'erp_session')?.[1];

// The data pool's own pipelines write outside the ERP: clear the read cache after any write request too.
app.use('/api', (req, res, next) => { if (req.method !== 'GET' && !["/login", "/logout"].includes(req.path)) res.on('finish', () => { clearCache(); prewarm(); }); next(); });

// Build the admin dashboards in the background (at start and after each write) so they open from the cache.
let prewarmTimer = null;
function prewarm() {
  clearTimeout(prewarmTimer);
  prewarmTimer = setTimeout(() => {
    Promise.all(Object.values(DASHBOARDS).map((build) => build().catch(() => null))).catch(() => null);
  }, 300);
}

const sessionUser = (id) => one('SELECT id, username, email, display_name, role FROM erp.users WHERE id = $1 AND active', [id]);
app.use(async (req, _res, next) => {
  const s = sessions.get(cookieToken(req));
  if (s) req.user = await sessionUser(s);
  next();
});

const allow = (...roles) => (req, res, next) => {
  if (!req.user) return res.status(401).json({ error: 'Not signed in' });
  if (!roles.includes(req.user.role)) return res.status(403).json({ error: `Only ${roles.join(' / ')} can do this` });
  next();
};
const wrap = (fn) => (req, res, next) => fn(req, res, next).catch(next);
const bad = (res, msg) => res.status(400).json({ error: msg });
const num = (v) => (v === '' || v === null || v === undefined ? NaN : Number(v));

app.post('/api/login', wrap(async (req, res) => {
  const { login, password } = req.body || {};
  const u = await one('SELECT * FROM erp.users WHERE (username = $1 OR email = $1) AND active', [String(login || '').trim().toLowerCase()]);
  if (!u || !checkPassword(String(password || ''), u.password_hash)) return res.status(401).json({ error: 'Wrong username or password' });
  const token = crypto.randomBytes(24).toString('hex');
  sessions.set(token, u.id);
  await sessionUser(u.id);                           // warm the cache: the next requests skip this lookup
  res.setHeader('Set-Cookie', `erp_session=${token}; HttpOnly; SameSite=Strict; Path=/`);
  res.json({ id: u.id, username: u.username, email: u.email, display_name: u.display_name, role: u.role });
}));
app.post('/api/logout', (req, res) => {
  sessions.delete(cookieToken(req));
  res.setHeader('Set-Cookie', 'erp_session=; HttpOnly; Path=/; Max-Age=0');
  res.json({ ok: true });
});
app.get('/api/me', (req, res) => (req.user ? res.json(req.user) : res.status(401).json({ error: 'Not signed in' })));

// ---------- data pool (read) ----------
app.get('/api/freshness', allow('superadmin', 'admin', 'agent'), wrap(async (_req, res) => {
  res.json(await q(`SELECT source_id, category, trigger, last_success, data_as_of, state FROM meta.freshness
                    WHERE source_id IN ('annual_plan','tender_tracker','legal_seed','afi_dump') ORDER BY source_id`));
}));

app.get('/api/zones', allow('admin', 'agent'), wrap(async (_req, res) => {
  res.json(await q(`SELECT z.code_zone, z.name_fr, z.name_ar, z.regional_dev, count(l.*)::int AS available_lots,
                           coalesce(sum(l.area_lotted_m2),0) AS available_m2
                    FROM territory.zones z JOIN territory.public_lots l ON l.code_zone = z.code_zone AND l.available
                    GROUP BY 1,2,3,4 ORDER BY available_lots DESC`));
}));
app.get('/api/zones/:code/lots', allow('admin', 'agent'), wrap(async (req, res) => {
  res.json(await q(`SELECT lot_id, lot_num, area_lotted_m2, project_sector, available_rule, fetched_at
                    FROM territory.public_lots WHERE code_zone = $1 AND available ORDER BY lot_num LIMIT 500`, [req.params.code]));
}));

app.get('/api/plan', allow('superadmin', 'agent', 'admin'), wrap(async (_req, res) => {
  res.json(await q(`SELECT id, sheet, row_no, subject, cost_kdt, duration_days, procedure, funding, code_zone, planned, issues, fetched_at
                    FROM procurement.plan_2026 ORDER BY sheet, row_no`));
}));
app.get('/api/tenders', allow('superadmin'), wrap(async (_req, res) => {
  res.json(await q(`SELECT t.row_no, t.ref, t.subject, t.procedure, t.amount_tnd, t.tuneps_date, t.opening_at, t.signed_date,
                           d.status, d.j120, d.eval_due_working, d.needs_dg_authorisation, t.fetched_at
                    FROM procurement.tenders t JOIN procurement.tender_deadlines d USING (row_no) ORDER BY t.row_no`));
}));
app.get('/api/legal', allow('superadmin'), wrap(async (_req, res) => {
  res.json(await q(`SELECT r.id, r.kind, r.scope, r.summary, r.params, r.verified, t.title AS text_title, a.number AS article, r.fetched_at
                    FROM legal.rules r LEFT JOIN legal.texts t ON t.id = r.text_id LEFT JOIN legal.articles a ON a.id = r.article_id
                    WHERE r.scope = 'procurement' OR r.kind IN ('penalty','threshold','deadline','procedure_step')
                    ORDER BY r.kind, r.id`));
}));

// ---------- super admin: manual pipeline triggers ----------
app.get('/api/pipelines', allow('superadmin'), wrap(async (_req, res) => {
  const fresh = await q(`SELECT source_id, last_success, data_as_of, last_failure, last_error, state FROM meta.freshness WHERE source_id = ANY($1)`,
    [Object.keys(SA_PIPELINES)]);
  const runs = await q(`SELECT r.*, u.username FROM erp.pipeline_runs r LEFT JOIN erp.users u ON u.id = r.triggered_by
                        ORDER BY r.id DESC LIMIT 15`);
  res.json({ pipelines: Object.entries(SA_PIPELINES).map(([id, label]) => ({ id, label, ...fresh.find((f) => f.source_id === id) })), runs });
}));
app.post('/api/pipelines/:sid/run', allow('superadmin'), wrap(async (req, res) => {
  const sid = req.params.sid;
  if (!SA_PIPELINES[sid]) return bad(res, 'Unknown pipeline');
  let ok = false, result;
  try {
    const r = await fetch(`${PIPELINES_URL}/run/${sid}`, { method: 'POST', signal: AbortSignal.timeout(180000) });
    result = await r.json().catch(() => ({ http: r.status }));
    ok = r.ok && result.status === 'success';
  } catch (e) {
    result = { error: `Pipeline service unreachable at ${PIPELINES_URL}: ${e.message}` };
  }
  await q('INSERT INTO erp.pipeline_runs (source_id, triggered_by, ok, result) VALUES ($1,$2,$3,$4)', [sid, req.user.id, ok, result]);
  res.status(ok ? 200 : 502).json({ ok, result });
}));

// ---------- super admin: declarations to apply on the data pool ----------
app.get('/api/declarations', allow('superadmin'), wrap(async (_req, res) => {
  res.json(await q(`SELECT d.*, p.title, p.type, p.party_name, p.status AS project_status, u.display_name AS agent
                    FROM erp.declarations d JOIN erp.projects p ON p.id = d.project_id LEFT JOIN erp.users u ON u.id = d.entered_by
                    ORDER BY (d.sa_status = 'pending') DESC, d.id DESC`));
}));
app.post('/api/declarations/:id/apply', allow('superadmin'), wrap(async (req, res) => {
  const out = await tx(async (t) => {
    const d = await t.one(`UPDATE erp.declarations SET sa_status='applied', applied_by=$1, applied_at=now()
                           WHERE id=$2 AND sa_status='pending' RETURNING *`, [req.user.id, req.params.id]);
    if (!d) return null;
    await t.q('UPDATE erp.projects SET status=$1 WHERE id=$2', [d.status === 'finished' ? 'finished' : 'active', d.project_id]);
    return d;
  });
  out ? res.json(out) : bad(res, 'Declaration not found or already applied');
}));

// ---------- appels d'offres ----------
app.get('/api/aos', allow('admin', 'agent'), wrap(async (req, res) => {
  const mine = req.user.role === 'agent' && req.query.mine === '1';
  const aos = await q(`SELECT a.*, u.display_name AS created_by_name,
                              (SELECT count(*)::int FROM erp.candidatures c WHERE c.ao_id = a.id) AS candidatures
                       FROM erp.appels_offres a LEFT JOIN erp.users u ON u.id = a.created_by
                       ${mine ? 'WHERE a.created_by = $1' : ''} ORDER BY a.id DESC`, mine ? [req.user.id] : []);
  res.json(aos);
}));
app.post('/api/aos', allow('agent'), wrap(async (req, res) => {
  const { title, analysis, code_zone, lot_id, plan_ref } = req.body || {};
  const budget = num(req.body?.budget_tnd), days = num(req.body?.duration_days);
  if (!title?.trim()) return bad(res, 'Title is required');
  if (!(budget > 0) || !(days > 0)) return bad(res, 'Budget and duration must be positive numbers');
  res.json(await one(`INSERT INTO erp.appels_offres (title, analysis, code_zone, lot_id, plan_ref, budget_tnd, duration_days, created_by)
                      VALUES ($1,$2,$3,$4,$5,$6,$7,$8) RETURNING *`,
  [title.trim(), analysis || null, code_zone || null, lot_id || null, plan_ref || null, budget, Math.round(days), req.user.id]));
}));
async function aoDetail(id) {
  const ao = await one(`SELECT a.*, u.display_name AS created_by_name, w.display_name AS awarded_by_name
                        FROM erp.appels_offres a LEFT JOIN erp.users u ON u.id = a.created_by LEFT JOIN erp.users w ON w.id = a.awarded_by
                        WHERE a.id = $1`, [id]);
  if (!ao) return null;
  const cands = scoreCandidatures(await q('SELECT * FROM erp.candidatures WHERE ao_id = $1', [id]));
  const project = await one('SELECT id, title, status FROM erp.projects WHERE ao_id = $1', [id]);
  return { ...ao, candidatures: cands, project };
}
app.get('/api/aos/:id', allow('admin', 'agent'), wrap(async (req, res) => {
  const d = await aoDetail(req.params.id);
  d ? res.json(d) : res.status(404).json({ error: 'Not found' });
}));
app.post('/api/aos/:id/candidatures', allow('agent'), wrap(async (req, res) => {
  const ao = await one('SELECT * FROM erp.appels_offres WHERE id = $1', [req.params.id]);
  if (!ao) return res.status(404).json({ error: 'Not found' });
  if (ao.status !== 'open') return bad(res, 'This appel d\'offre is no longer open');
  const { contractor_name } = req.body || {};
  const price = num(req.body?.price_tnd), delay = num(req.body?.delay_days), mark = num(req.body?.technical_mark);
  if (!contractor_name?.trim()) return bad(res, 'Contractor name is required');
  if (!(price > 0) || !(delay > 0)) return bad(res, 'Price and delay must be positive numbers');
  if (!(mark >= 0 && mark <= 100)) return bad(res, 'Technical mark must be between 0 and 100');
  await q(`INSERT INTO erp.candidatures (ao_id, contractor_name, price_tnd, delay_days, technical_mark, entered_by)
           VALUES ($1,$2,$3,$4,$5,$6)`, [ao.id, contractor_name.trim(), price, Math.round(delay), mark, req.user.id]);
  res.json(await aoDetail(ao.id));
}));
// Admin picks the winner -> the contractor gets a project with planned checkpoints
app.post('/api/aos/:id/award', allow('admin'), wrap(async (req, res) => {
  const { candidature_id, agent_id } = req.body || {};
  const start = req.body?.start_date || isoDate(new Date());
  const out = await tx(async (t) => {
    const ao = await t.one('SELECT * FROM erp.appels_offres WHERE id = $1 FOR UPDATE', [req.params.id]);
    if (!ao || ao.status !== 'open') return { error: 'Appel d\'offre not found or not open' };
    const c = await t.one('SELECT * FROM erp.candidatures WHERE id = $1 AND ao_id = $2', [candidature_id, ao.id]);
    if (!c) return { error: 'Candidature not found' };
    const ag = await t.one(`SELECT id FROM erp.users WHERE id = $1 AND role = 'agent' AND active`, [agent_id]);
    if (!ag) return { error: 'Pick an active follow-up agent' };
    const proj = await t.one(
      `INSERT INTO erp.projects (type, title, party_name, code_zone, lot_id, ao_id, budget_tnd, start_date, planned_end, agent_id)
       VALUES ('contractor',$1,$2,$3,$4,$5,$6,$7,$8,$9) RETURNING *`,
      [ao.title, c.contractor_name, ao.code_zone, ao.lot_id, ao.id, c.price_tnd, start, addDays(start, c.delay_days), ag.id]
    );
    await insertCheckpoints(t, proj);
    await t.q(`UPDATE erp.appels_offres SET status='awarded', awarded_candidature_id=$1, awarded_by=$2, awarded_at=now() WHERE id=$3`,
      [c.id, req.user.id, ao.id]);
    await t.q(`INSERT INTO erp.tasks (kind, title, agent_id, project_id, note, created_by)
               VALUES ('follow_up', $1, $2, $3, 'Created when the appel d''offre was awarded', $4)`,
    [`Follow ${c.contractor_name}: ${ao.title}`.slice(0, 300), ag.id, proj.id, req.user.id]);
    return { project: proj };
  });
  out.error ? bad(res, out.error) : res.json(out);
}));

// ---------- projects & follow-up ----------
const projectScope = (req) => (req.user.role === 'agent' ? { where: 'WHERE p.agent_id = $1', params: [req.user.id] } : { where: '', params: [] });

app.get('/api/projects', allow('admin', 'agent'), wrap(async (req, res) => {
  const s = projectScope(req);
  res.json(await q(`SELECT p.*, u.display_name AS agent_name,
                           lu.quality AS last_quality, lu.report_date AS last_report, lu.actual_scope_pct AS last_scope, lu.predicted_end,
                           (SELECT count(*)::int FROM erp.alerts a WHERE a.project_id = p.id AND a.status = 'proposed') AS alerts_proposed
                    FROM erp.projects p LEFT JOIN erp.users u ON u.id = p.agent_id
                    LEFT JOIN LATERAL (SELECT * FROM erp.updates x WHERE x.project_id = p.id ORDER BY x.report_date DESC, x.id DESC LIMIT 1) lu ON true
                    ${s.where} ORDER BY p.id DESC`, s.params));
}));
app.post('/api/projects', allow('agent'), wrap(async (req, res) => {
  // project libre: an investor contacted AFI about a lot; the agent records it
  const { title, party_name, code_zone, lot_id } = req.body || {};
  const budget = num(req.body?.budget_tnd);
  const start = req.body?.start_date, end = req.body?.planned_end;
  if (!title?.trim() || !party_name?.trim()) return bad(res, 'Title and investor name are required');
  if (!(budget > 0)) return bad(res, 'Budget must be a positive number');
  if (!start || !end || end <= start) return bad(res, 'Planned end must be after the start date');
  const proj = await tx(async (t) => {
    const p = await t.one(`INSERT INTO erp.projects (type, title, party_name, code_zone, lot_id, budget_tnd, start_date, planned_end, agent_id)
                           VALUES ('libre',$1,$2,$3,$4,$5,$6,$7,$8) RETURNING *`,
    [title.trim(), party_name.trim(), code_zone || null, lot_id || null, budget, start, end, req.user.id]);
    await insertCheckpoints(t, p, Math.min(8, Math.max(1, Number(req.body?.checkpoints) || 4)));
    return p;
  });
  res.json(proj);
}));
async function projectFor(req, id) {
  const p = await one(`SELECT p.*, u.display_name AS agent_name FROM erp.projects p LEFT JOIN erp.users u ON u.id = p.agent_id WHERE p.id = $1`, [id]);
  if (!p || (req.user.role === 'agent' && p.agent_id !== req.user.id)) return null;
  return p;
}
app.get('/api/projects/:id', allow('admin', 'agent'), wrap(async (req, res) => {
  const p = await projectFor(req, req.params.id);
  if (!p) return res.status(404).json({ error: 'Not found' });
  const [checkpoints, updates, alerts, declarations] = await Promise.all([
    q('SELECT * FROM erp.checkpoints WHERE project_id = $1 ORDER BY seq', [p.id]),
    q(`SELECT x.*, c.label, c.seq FROM erp.updates x JOIN erp.checkpoints c ON c.id = x.checkpoint_id WHERE x.project_id = $1 ORDER BY x.report_date, x.id`, [p.id]),
    q('SELECT * FROM erp.alerts WHERE project_id = $1 ORDER BY id DESC', [p.id]),
    q('SELECT * FROM erp.declarations WHERE project_id = $1 ORDER BY id DESC', [p.id]),
  ]);
  res.json({ ...p, checkpoints, updates, alerts, declarations, danger_threshold: QUALITY_DANGER_THRESHOLD });
}));
// 3rd watch: update at a checkpoint (from contractor/investor, entered by the agent)
app.post('/api/projects/:id/updates', allow('agent'), wrap(async (req, res) => {
  const p = await projectFor(req, req.params.id);
  if (!p) return res.status(404).json({ error: 'Not found' });
  if (p.status === 'finished') return bad(res, 'Project is finished');
  const cp = await one('SELECT * FROM erp.checkpoints WHERE id = $1 AND project_id = $2', [req.body?.checkpoint_id, p.id]);
  if (!cp) return bad(res, 'Pick a checkpoint of this project');
  const scope = num(req.body?.actual_scope_pct), cost = num(req.body?.actual_cost_tnd);
  const reportDate = req.body?.report_date || isoDate(new Date());
  if (!(scope >= 0 && scope <= 100)) return bad(res, 'Scope must be between 0 and 100 %');
  if (!(cost >= 0)) return bad(res, 'Cost spent must be 0 or more');
  if (reportDate < p.start_date) return bad(res, 'Report date is before the project start');
  res.json(await tx((t) => insertUpdate(t, p, cp, { reportDate, scope, cost, comment: req.body?.comment }, req.user.id)));
}));
// 2nd watch: the ERP proposed an alert, the agent confirms (sends) or dismisses it
app.post('/api/alerts/:id/decide', allow('agent'), wrap(async (req, res) => {
  const action = req.body?.action;
  if (!['send', 'dismiss'].includes(action)) return bad(res, 'action must be send or dismiss');
  const a = await one(`UPDATE erp.alerts a SET status=$1, decided_by=$2, decided_at=now()
                       FROM erp.projects p WHERE a.id=$3 AND p.id=a.project_id AND p.agent_id=$2 AND a.status='proposed'
                       RETURNING a.*`, [action === 'send' ? 'sent' : 'dismissed', req.user.id, req.params.id]);
  a ? res.json(a) : bad(res, 'Alert not found or already decided');
}));
// 1st watch: declaration (status + comment) -> goes to the super admin
app.post('/api/projects/:id/declarations', allow('agent'), wrap(async (req, res) => {
  const p = await projectFor(req, req.params.id);
  if (!p) return res.status(404).json({ error: 'Not found' });
  const { status, comment } = req.body || {};
  if (!['finished', 'not_finished'].includes(status)) return bad(res, 'Status must be finished or not_finished');
  const d = await tx(async (t) => {
    const d = await t.one(`INSERT INTO erp.declarations (project_id, status, comment, entered_by) VALUES ($1,$2,$3,$4) RETURNING *`,
      [p.id, status, comment || null, req.user.id]);
    if (status === 'finished' && p.status === 'active') await t.q(`UPDATE erp.projects SET status='declared_finished' WHERE id=$1`, [p.id]);
    return d;
  });
  res.json(d);
}));

// ---------- tasks & team (admin distributes work; demo) ----------
app.get('/api/tasks', allow('admin', 'agent'), wrap(async (req, res) => {
  const agent = req.user.role === 'agent';
  res.json(await q(`SELECT t.*, u.display_name AS agent_name, z.name_fr AS zone_name, p.title AS project_title
                    FROM erp.tasks t JOIN erp.users u ON u.id = t.agent_id
                    LEFT JOIN territory.zones z ON z.code_zone = t.code_zone LEFT JOIN erp.projects p ON p.id = t.project_id
                    ${agent ? 'WHERE t.agent_id = $1' : ''} ORDER BY t.status, t.id DESC`, agent ? [req.user.id] : []));
}));
app.post('/api/tasks', allow('admin'), wrap(async (req, res) => {
  const { kind, title, agent_id, code_zone, project_id, note } = req.body || {};
  if (!['opportunity', 'follow_up'].includes(kind)) return bad(res, 'Pick a task kind');
  if (!title?.trim()) return bad(res, 'Title is required');
  const ag = await one(`SELECT id FROM erp.users WHERE id = $1 AND role='agent' AND active`, [agent_id]);
  if (!ag) return bad(res, 'Pick an active agent');
  if (kind === 'follow_up' && project_id) await q('UPDATE erp.projects SET agent_id = $1 WHERE id = $2', [ag.id, project_id]);
  res.json(await one(`INSERT INTO erp.tasks (kind, title, agent_id, code_zone, project_id, note, created_by)
                      VALUES ($1,$2,$3,$4,$5,$6,$7) RETURNING *`,
  [kind, title.trim(), ag.id, kind === 'opportunity' ? code_zone || null : null, kind === 'follow_up' ? project_id || null : null, note || null, req.user.id]));
}));
app.post('/api/tasks/:id/done', allow('agent'), wrap(async (req, res) => {
  const t = await one(`UPDATE erp.tasks SET status='done' WHERE id=$1 AND agent_id=$2 RETURNING *`, [req.params.id, req.user.id]);
  t ? res.json(t) : bad(res, 'Task not found');
}));

app.get('/api/agents', allow('admin'), wrap(async (_req, res) => {
  res.json(await q(`SELECT u.id, u.username, u.email, u.display_name, u.active,
                           (SELECT count(*)::int FROM erp.tasks t WHERE t.agent_id = u.id AND t.status='open') AS open_tasks,
                           (SELECT count(*)::int FROM erp.projects p WHERE p.agent_id = u.id AND p.status <> 'finished') AS projects
                    FROM erp.users u WHERE u.role = 'agent' ORDER BY u.active DESC, u.id`));
}));
app.post('/api/agents', allow('admin'), wrap(async (req, res) => {
  const username = String(req.body?.username || '').trim().toLowerCase();
  if (!/^[a-z0-9._-]{3,30}$/.test(username)) return bad(res, 'Username: 3-30 letters, digits, . _ -');
  const exists = await one('SELECT 1 FROM erp.users WHERE username = $1 OR email = $2', [username, `${username}@afi.test`]);
  if (exists) return bad(res, 'This username is taken');
  res.json(await one(`INSERT INTO erp.users (username, email, display_name, role, password_hash)
                      VALUES ($1,$2,$3,'agent',$4) RETURNING id, username, email, display_name, active`,
  [username, `${username}@afi.test`, req.body?.display_name?.trim() || username, hashPassword('agent')]));
}));
app.post('/api/agents/:id/active', allow('admin'), wrap(async (req, res) => {
  const u = await one(`UPDATE erp.users SET active = $1 WHERE id = $2 AND role = 'agent' RETURNING id, active`, [!!req.body?.active, req.params.id]);
  u ? res.json(u) : bad(res, 'Agent not found');
}));

// ---------- dashboard (admin only): everything ends up here ----------
app.get('/api/dashboard', allow('admin'), wrap(async (_req, res) => {
  const [kpi] = await q(`SELECT
      (SELECT count(*)::int FROM erp.projects WHERE status='active') AS active_projects,
      (SELECT count(*)::int FROM erp.projects WHERE status='declared_finished') AS declared_projects,
      (SELECT count(*)::int FROM erp.projects WHERE status='finished') AS finished_projects,
      (SELECT count(*)::int FROM erp.appels_offres WHERE status='open') AS open_aos,
      (SELECT count(*)::int FROM erp.alerts WHERE status IN ('proposed','sent')) AS alerts,
      (SELECT round(avg(quality),1) FROM (SELECT DISTINCT ON (project_id) quality FROM erp.updates ORDER BY project_id, report_date DESC, id DESC) l) AS avg_quality,
      (SELECT count(*)::int FROM erp.users WHERE role='agent' AND active) AS agents`);
  const quality = await q(`SELECT p.id, p.title, p.type, p.party_name, p.status, p.planned_end, x.quality, x.scope_index, x.cost_index,
                                  x.duration_index, x.predicted_end, x.actual_scope_pct, x.report_date
                           FROM erp.projects p LEFT JOIN LATERAL (SELECT * FROM erp.updates u WHERE u.project_id = p.id
                             ORDER BY u.report_date DESC, u.id DESC LIMIT 1) x ON true ORDER BY x.quality NULLS LAST`);
  const alerts = await q(`SELECT a.*, p.title, p.party_name, u.display_name AS agent FROM erp.alerts a JOIN erp.projects p ON p.id=a.project_id
                          LEFT JOIN erp.users u ON u.id = p.agent_id ORDER BY a.id DESC LIMIT 30`);
  const updates = await q(`SELECT x.*, c.label, p.title, u.display_name AS agent FROM erp.updates x JOIN erp.checkpoints c ON c.id=x.checkpoint_id
                           JOIN erp.projects p ON p.id=x.project_id LEFT JOIN erp.users u ON u.id=x.entered_by ORDER BY x.id DESC LIMIT 30`);
  const declarations = await q(`SELECT d.*, p.title, p.party_name, u.display_name AS agent FROM erp.declarations d
                                JOIN erp.projects p ON p.id=d.project_id LEFT JOIN erp.users u ON u.id=d.entered_by ORDER BY d.id DESC LIMIT 30`);
  const aoRows = await q('SELECT id FROM erp.appels_offres ORDER BY id DESC LIMIT 20');
  const aos = await Promise.all(aoRows.map((a) => aoDetail(a.id)));
  const agents = await q(`SELECT u.id, u.display_name, (SELECT count(*)::int FROM erp.tasks t WHERE t.agent_id=u.id AND t.status='open') AS open_tasks,
                                 (SELECT count(*)::int FROM erp.projects p WHERE p.agent_id=u.id AND p.status<>'finished') AS projects
                          FROM erp.users u WHERE u.role='agent' AND u.active ORDER BY u.id`);
  res.json({ kpi, quality, alerts, updates, declarations, aos, agents, danger_threshold: QUALITY_DANGER_THRESHOLD });
}));

// The 5 admin dashboards (portfolio, finances, planning, risks, compliance)
app.get('/api/dash/:name', allow('admin'), wrap(async (req, res) => {
  const build = DASHBOARDS[req.params.name];
  if (!build) return res.status(404).json({ error: 'Unknown dashboard' });
  res.json({ name: req.params.name, generated_at: new Date().toISOString(), ...(await build()) });
}));

app.use('/api', (_req, res) => res.status(404).json({ error: 'Not found' }));
app.use((err, _req, res, _next) => {
  console.error(err);
  res.status(500).json({ error: err.message || err.code || 'Server error' });
});

console.log(`db: ${await warmUp()} connections open`);
await migrate();
await seedUsers();
await seedDemo();
app.listen(PORT, () => { console.log(`AFIF on http://localhost:${PORT}`); prewarm(); });
process.on('SIGTERM', () => pool.end().then(() => process.exit(0)));
