// Business actions shared by the REST routes, the MCP server (src/mcp.js) and the proposals Afif makes.
// One place for each rule, so the screens and Afif can never drift apart.
import { q, one, tx, insertUpdate } from './db.js';
import { computeQuality, scoreCandidatures, isoDate, addDays, QUALITY_DANGER_THRESHOLD } from './rules.js';

/** A refusal the user should see (HTTP 400/404), not a server error. */
export class ActionError extends Error {
  constructor(message, status = 400) { super(message); this.status = status; }
}
const num = (v) => (v === '' || v === null || v === undefined ? NaN : Number(v));

// ---------- reads ----------
export async function projectFor(user, id) {
  const p = await one(`SELECT p.*, u.display_name AS agent_name FROM erp.projects p LEFT JOIN erp.users u ON u.id = p.agent_id WHERE p.id = $1`, [id]);
  if (!p || (user.role === 'agent' && p.agent_id !== user.id)) return null;
  return p;
}

export function listProjects(user) {
  const agent = user.role === 'agent';
  return q(`SELECT p.*, u.display_name AS agent_name,
                   lu.quality AS last_quality, lu.report_date AS last_report, lu.actual_scope_pct AS last_scope, lu.predicted_end,
                   (SELECT count(*)::int FROM erp.alerts a WHERE a.project_id = p.id AND a.status = 'proposed') AS alerts_proposed
            FROM erp.projects p LEFT JOIN erp.users u ON u.id = p.agent_id
            LEFT JOIN LATERAL (SELECT * FROM erp.updates x WHERE x.project_id = p.id ORDER BY x.report_date DESC, x.id DESC LIMIT 1) lu ON true
            ${agent ? 'WHERE p.agent_id = $1' : ''} ORDER BY p.id DESC`, agent ? [user.id] : []);
}

export async function projectDetail(user, id) {
  const p = await projectFor(user, id);
  if (!p) return null;
  const [checkpoints, updates, alerts, declarations] = await Promise.all([
    q('SELECT * FROM erp.checkpoints WHERE project_id = $1 ORDER BY seq', [p.id]),
    q(`SELECT x.*, c.label, c.seq FROM erp.updates x JOIN erp.checkpoints c ON c.id = x.checkpoint_id WHERE x.project_id = $1 ORDER BY x.report_date, x.id`, [p.id]),
    q('SELECT * FROM erp.alerts WHERE project_id = $1 ORDER BY id DESC', [p.id]),
    q('SELECT * FROM erp.declarations WHERE project_id = $1 ORDER BY id DESC', [p.id]),
  ]);
  return { ...p, checkpoints, updates, alerts, declarations, danger_threshold: QUALITY_DANGER_THRESHOLD };
}

export function listTasks(user) {
  const agent = user.role === 'agent';
  return q(`SELECT t.*, u.display_name AS agent_name, z.name_fr AS zone_name, p.title AS project_title
            FROM erp.tasks t JOIN erp.users u ON u.id = t.agent_id
            LEFT JOIN territory.zones z ON z.code_zone = t.code_zone LEFT JOIN erp.projects p ON p.id = t.project_id
            ${agent ? 'WHERE t.agent_id = $1' : ''} ORDER BY t.status, t.id DESC`, agent ? [user.id] : []);
}

/** Checkpoints of the user's active projects with no update yet, due before today + days (overdue ones included). */
export function dueCheckpoints(user, days = 7) {
  const agent = user.role === 'agent';
  const until = addDays(isoDate(new Date()), Math.max(0, Math.min(90, Math.round(Number(days) || 0))));
  return q(`SELECT c.id AS checkpoint_id, c.seq, c.label, c.due_date, c.target_scope_pct, c.target_cost_tnd,
                   p.id AS project_id, p.title, p.party_name, (current_date - c.due_date)::int AS days_overdue
            FROM erp.checkpoints c JOIN erp.projects p ON p.id = c.project_id
            WHERE p.status = 'active' AND c.due_date <= $1
              AND NOT EXISTS (SELECT 1 FROM erp.updates z WHERE z.checkpoint_id = c.id)
              ${agent ? 'AND p.agent_id = $2' : ''}
            ORDER BY c.due_date, p.id`, agent ? [until, user.id] : [until]);
}

export function alertsToConfirm(user) {
  const agent = user.role === 'agent';
  return q(`SELECT a.id AS alert_id, a.message, a.created_at, p.id AS project_id, p.title, p.party_name
            FROM erp.alerts a JOIN erp.projects p ON p.id = a.project_id
            WHERE a.status = 'proposed' ${agent ? 'AND p.agent_id = $1' : ''} ORDER BY a.id`, agent ? [user.id] : []);
}

export async function aoDetail(id) {
  const ao = await one(`SELECT a.*, u.display_name AS created_by_name, w.display_name AS awarded_by_name
                        FROM erp.appels_offres a LEFT JOIN erp.users u ON u.id = a.created_by LEFT JOIN erp.users w ON w.id = a.awarded_by
                        WHERE a.id = $1`, [id]);
  if (!ao) return null;
  const cands = scoreCandidatures(await q('SELECT * FROM erp.candidatures WHERE ao_id = $1', [id]));
  const project = await one('SELECT id, title, status FROM erp.projects WHERE ao_id = $1', [id]);
  return { ...ao, candidatures: cands, project };
}

export async function openAos(user) {
  const rows = await q(`SELECT id FROM erp.appels_offres WHERE status = 'open' ${user.role === 'agent' ? 'AND created_by = $1' : ''} ORDER BY id`,
    user.role === 'agent' ? [user.id] : []);
  return Promise.all(rows.map((r) => aoDetail(r.id)));
}

export function availableLots(code) {
  return q(`SELECT lot_id, lot_num, area_lotted_m2, project_sector, available_rule, fetched_at
            FROM territory.public_lots WHERE code_zone = $1 AND available ORDER BY lot_num LIMIT 200`, [code]);
}

// ---------- writes: each has a check (no side effect) and an apply ----------
/** 3rd watch: an update at a checkpoint. */
export async function checkUpdate(user, projectId, body = {}) {
  const p = await projectFor(user, projectId);
  if (!p) throw new ActionError('Not found', 404);
  if (p.status === 'finished') throw new ActionError('Project is finished');
  const cp = await one('SELECT * FROM erp.checkpoints WHERE id = $1 AND project_id = $2', [body.checkpoint_id, p.id]);
  if (!cp) throw new ActionError('Pick a checkpoint of this project');
  const scope = num(body.actual_scope_pct), cost = num(body.actual_cost_tnd);
  const reportDate = body.report_date || isoDate(new Date());
  if (!(scope >= 0 && scope <= 100)) throw new ActionError('Scope must be between 0 and 100 %');
  if (!(cost >= 0)) throw new ActionError('Cost spent must be 0 or more');
  if (!/^\d{4}-\d{2}-\d{2}$/.test(reportDate)) throw new ActionError('Report date must be YYYY-MM-DD');
  if (reportDate < isoDate(p.start_date)) throw new ActionError('Report date is before the project start');
  const values = { reportDate, scope, cost, comment: body.comment };
  const result = computeQuality({ project: p, checkpoint: cp, reportDate, actualScopePct: scope, actualCostTnd: cost });
  return { p, cp, values, result };
}
export async function applyUpdate(user, projectId, body) {
  const { p, cp, values } = await checkUpdate(user, projectId, body);
  return tx((t) => insertUpdate(t, p, cp, values, user.id));
}

/** 2nd watch: the agent confirms (send) or dismisses an alert the ERP proposed. */
export async function checkAlertDecision(user, alertId, action) {
  if (!['send', 'dismiss'].includes(action)) throw new ActionError('action must be send or dismiss');
  const a = await one(`SELECT a.*, p.title FROM erp.alerts a JOIN erp.projects p ON p.id = a.project_id
                       WHERE a.id = $1 AND p.agent_id = $2 AND a.status = 'proposed'`, [alertId, user.id]);
  if (!a) throw new ActionError('Alert not found or already decided');
  return a;
}
export async function decideAlert(user, alertId, action) {
  if (!['send', 'dismiss'].includes(action)) throw new ActionError('action must be send or dismiss');
  const a = await one(`UPDATE erp.alerts a SET status=$1, decided_by=$2, decided_at=now()
                       FROM erp.projects p WHERE a.id=$3 AND p.id=a.project_id AND p.agent_id=$2 AND a.status='proposed'
                       RETURNING a.*`, [action === 'send' ? 'sent' : 'dismissed', user.id, alertId]);
  if (!a) throw new ActionError('Alert not found or already decided');
  return a;
}

/** 1st watch: a declaration (status + comment), sent on to the super admin. */
export async function checkDeclaration(user, projectId, { status } = {}) {
  const p = await projectFor(user, projectId);
  if (!p) throw new ActionError('Not found', 404);
  if (!['finished', 'not_finished'].includes(status)) throw new ActionError('Status must be finished or not_finished');
  return p;
}
export async function declare(user, projectId, body = {}) {
  const p = await checkDeclaration(user, projectId, body);
  const { status, comment } = body;
  return tx(async (t) => {
    const d = await t.one(`INSERT INTO erp.declarations (project_id, status, comment, entered_by) VALUES ($1,$2,$3,$4) RETURNING *`,
      [p.id, status, comment || null, user.id]);
    if (status === 'finished' && p.status === 'active') await t.q(`UPDATE erp.projects SET status='declared_finished' WHERE id=$1`, [p.id]);
    return d;
  });
}

export async function checkTaskDone(user, taskId) {
  const t = await one(`SELECT * FROM erp.tasks WHERE id = $1 AND agent_id = $2 AND status = 'open'`, [taskId, user.id]);
  if (!t) throw new ActionError('Task not found');
  return t;
}
export async function taskDone(user, taskId) {
  const t = await one(`UPDATE erp.tasks SET status='done' WHERE id=$1 AND agent_id=$2 RETURNING *`, [taskId, user.id]);
  if (!t) throw new ActionError('Task not found');
  return t;
}

// ---------- proposals: what Afif suggests; a person applies or rejects each one (A-BF18) ----------
export const PROPOSAL_KINDS = {
  update: {
    check: (u, a) => checkUpdate(u, a.project_id, a),
    apply: (u, a) => applyUpdate(u, a.project_id, a),
  },
  alert_decision: {
    check: (u, a) => checkAlertDecision(u, a.alert_id, a.action),
    apply: (u, a) => decideAlert(u, a.alert_id, a.action),
  },
  declaration: {
    check: (u, a) => checkDeclaration(u, a.project_id, a),
    apply: (u, a) => declare(u, a.project_id, a),
  },
  task_done: {
    check: (u, a) => checkTaskDone(u, a.task_id),
    apply: (u, a) => taskDone(u, a.task_id),
  },
};

/** Validates the proposal like the real action would, then stores it. Writes nothing else. */
export async function propose(user, kind, payload, { label, rationale, sources } = {}) {
  const k = PROPOSAL_KINDS[kind];
  if (!k) throw new ActionError(`Unknown proposal kind: ${kind}`);
  const ctx = await k.check(user, payload);
  if (typeof label === 'function') label = label(ctx);
  // the same open proposal is not stored twice (asking « what should I do today? » again)
  const same = await one(`SELECT id, kind, payload, label, rationale, status, created_at FROM erp.proposals
                          WHERE user_id = $1 AND kind = $2 AND payload = $3::jsonb AND status = 'proposed'`,
  [user.id, kind, JSON.stringify(payload)]);
  if (same) return same;
  return one(`INSERT INTO erp.proposals (user_id, kind, payload, label, rationale, sources)
              VALUES ($1,$2,$3,$4,$5,$6) RETURNING id, kind, payload, label, rationale, status, created_at`,
  [user.id, kind, payload, String(label || kind).slice(0, 300), rationale || null, JSON.stringify(sources || [])]);
}

export function listProposals(user) {
  return q(`SELECT id, kind, payload, label, rationale, sources, status, created_at FROM erp.proposals
            WHERE user_id = $1 AND status = 'proposed' ORDER BY id DESC LIMIT 50`, [user.id]);
}

export async function applyProposal(user, id) {
  const pr = await one(`SELECT * FROM erp.proposals WHERE id = $1 AND user_id = $2 AND status = 'proposed'`, [id, user.id]);
  if (!pr) throw new ActionError('Proposal not found or already handled', 404);
  const result = await PROPOSAL_KINDS[pr.kind].apply(user, pr.payload);
  await q(`UPDATE erp.proposals SET status='applied', decided_at=now() WHERE id=$1`, [pr.id]);
  return { proposal: pr.id, result };
}

export async function rejectProposal(user, id) {
  const pr = await one(`UPDATE erp.proposals SET status='rejected', decided_at=now() WHERE id=$1 AND user_id=$2 AND status='proposed' RETURNING id`,
    [id, user.id]);
  if (!pr) throw new ActionError('Proposal not found or already handled', 404);
  return pr;
}
