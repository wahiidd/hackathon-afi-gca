// MCP server of the ERP: how Afif (the LLM agent, Python, gca-agents/afif) reads the ERP and makes proposals.
// - Streamable HTTP, stateless, at /mcp.
// - Auth: a short-lived Bearer token the ERP mints for the signed-in user when it forwards a chat message.
// - Tools are filtered by the user's role. Afif can read and PROPOSE; it never writes a decision (A-BF18).
// - Every result is an envelope {tool, data, sources, notes} like gca-agents/commun/contrats.py::EnveloppeOutil,
//   so Afif's verifier can check each figure against it.
// - Every call is logged in erp.afif_log (A-SEC).
import crypto from 'node:crypto';
import { z } from 'zod';
import { McpServer } from '@modelcontextprotocol/sdk/server/mcp.js';
import { StreamableHTTPServerTransport } from '@modelcontextprotocol/sdk/server/streamableHttp.js';
import { pool, one } from './db.js';
import * as A from './actions.js';
import { QUALITY_DANGER_THRESHOLD } from './rules.js';

// ---------- tokens ----------
const TOKEN_TTL_MS = 10 * 60 * 1000;
const tokens = new Map();                       // token -> { userId, exp }

/** A token Afif uses to act as this user on /mcp for 10 minutes. */
export function mintToken(user) {
  const now = Date.now();
  for (const [k, v] of tokens) if (v.exp < now) tokens.delete(k);
  const token = crypto.randomBytes(24).toString('hex');
  tokens.set(token, { userId: user.id, exp: now + TOKEN_TTL_MS });
  return token;
}
function tokenUser(req) {
  const m = /^Bearer\s+(\S+)$/i.exec(req.headers.authorization || '');
  const t = m && tokens.get(m[1]);
  if (!t || t.exp < Date.now()) return null;
  return t.userId;
}

// ---------- envelopes ----------
const ERP = 'afif_erp';                         // the ERP's own records, read live
const now = () => new Date().toISOString();
const erpSource = () => ({ source_id: ERP, last_success: now(), data_as_of: now(), state: 'ok' });
async function poolSource(id) {
  const f = await one(`SELECT source_id, last_success, data_as_of, state FROM meta.freshness WHERE source_id = $1`, [id]).catch(() => null);
  return f ? { ...f, last_success: f.last_success && new Date(f.last_success).toISOString(),
    data_as_of: f.data_as_of && new Date(f.data_as_of).toISOString() } : { source_id: id, last_success: null, data_as_of: null, state: 'unknown' };
}
const envelope = (tool, data, { sources = [erpSource()], notes = [], params = {} } = {}) =>
  ({ tool, data, sources, notes, params, recu_le: now() });

// ---------- tools ----------
// roles: who sees the tool. kind: read | compute | propose (propose tools only insert into erp.proposals).
const id = z.coerce.number().int().positive();
const TOOLS = [
  {
    name: 'my_tasks', roles: ['agent', 'admin'], kind: 'read',
    description: 'Tasks of the user (open first): opportunities to analyse and projects to follow.',
    input: {},
    run: async (u) => envelope('my_tasks', await A.listTasks(u)),
  },
  {
    name: 'my_projects', roles: ['agent', 'admin'], kind: 'read',
    description: 'Projects the user follows (all projects for an admin) with the last quality score (0-100), last report and proposed alerts.',
    input: {},
    run: async (u) => envelope('my_projects', await A.listProjects(u),
      { notes: [`Quality below ${QUALITY_DANGER_THRESHOLD}/100 means deadline danger.`] }),
  },
  {
    name: 'project_detail', roles: ['agent', 'admin'], kind: 'read',
    description: 'One project: its checkpoints (due date, target scope %, target cost), updates with quality, alerts and declarations.',
    input: { project_id: id.describe('Project id') },
    run: async (u, a) => {
      const d = await A.projectDetail(u, a.project_id);
      if (!d) throw new A.ActionError('Project not found or not yours', 404);
      return envelope('project_detail', d, { params: a });
    },
  },
  {
    name: 'due_checkpoints', roles: ['agent', 'admin'], kind: 'read',
    description: 'Checkpoints with no update yet that are overdue or due within the next N days, on the user\'s active projects.',
    input: { days: z.coerce.number().int().min(0).max(90).default(7).describe('Look-ahead in days (0-90, default 7)') },
    run: async (u, a) => envelope('due_checkpoints', await A.dueCheckpoints(u, a.days ?? 7), { params: a }),
  },
  {
    name: 'alerts_to_confirm', roles: ['agent', 'admin'], kind: 'read',
    description: 'Deadline-danger alerts the ERP proposed and that the agent still has to send or dismiss.',
    input: {},
    run: async (u) => envelope('alerts_to_confirm', await A.alertsToConfirm(u)),
  },
  {
    name: 'my_open_aos', roles: ['agent', 'admin'], kind: 'read',
    description: 'Open appels d\'offres (the agent\'s own; all for an admin) with their candidatures and ERP scores. Only the admin picks the winner.',
    input: {},
    run: async (u) => envelope('my_open_aos', await A.openAos(u),
      { notes: ['Scores are computed by the ERP (price, delay, technical mark). The admin picks the winner; Afif never does.'] }),
  },
  {
    name: 'available_lots', roles: ['agent', 'admin'], kind: 'read',
    description: 'Available lots of an industrial zone (from the AFI data pool).',
    input: { code_zone: z.string().min(1).max(40).describe('Zone code, e.g. from my_tasks') },
    run: async (u, a) => envelope('available_lots', await A.availableLots(a.code_zone),
      { sources: [await poolSource('afi_dump')], params: a }),
  },
  {
    name: 'simulate_update', roles: ['agent', 'admin'], kind: 'compute',
    description: 'Computes the quality an update would get (scope, cost and duration indices) without saving anything.',
    input: {
      project_id: id, checkpoint_id: id,
      actual_scope_pct: z.coerce.number().min(0).max(100),
      actual_cost_tnd: z.coerce.number().min(0),
      report_date: z.string().regex(/^\d{4}-\d{2}-\d{2}$/).optional(),
    },
    run: async (u, a) => {
      const { result } = await A.checkUpdate(u, a.project_id, a);
      return envelope('simulate_update', result, { params: a, notes: ['Simulation only: nothing was saved.'] });
    },
  },
  {
    name: 'propose_update', roles: ['agent'], kind: 'propose',
    description: 'Proposes to record an update at a checkpoint. Nothing is saved until the agent applies the proposal in the ERP.',
    input: {
      project_id: id, checkpoint_id: id,
      actual_scope_pct: z.coerce.number().min(0).max(100),
      actual_cost_tnd: z.coerce.number().min(0),
      report_date: z.string().regex(/^\d{4}-\d{2}-\d{2}$/).optional(),
      comment: z.string().max(1000).optional(),
      rationale: z.string().max(1000).optional(),
    },
    run: async (u, { rationale, ...a }) => proposal(u, 'update', a,
      (c) => `Mise à jour « ${c.p.title} », ${c.cp.label} : avancement ${a.actual_scope_pct} %, coût ${a.actual_cost_tnd} TND`, rationale),
  },
  {
    name: 'propose_alert_decision', roles: ['agent'], kind: 'propose',
    description: 'Proposes to send or dismiss an alert the ERP proposed. Nothing changes until the agent applies the proposal.',
    input: { alert_id: id, action: z.enum(['send', 'dismiss']), rationale: z.string().max(1000).optional() },
    run: async (u, { rationale, ...a }) => proposal(u, 'alert_decision', a,
      (c) => `${a.action === 'send' ? 'Envoyer' : 'Écarter'} l'alerte de « ${c.title} »`, rationale),
  },
  {
    name: 'propose_declaration', roles: ['agent'], kind: 'propose',
    description: 'Proposes to record a declaration (finished / not_finished) for a project. Nothing changes until the agent applies it.',
    input: {
      project_id: id, status: z.enum(['finished', 'not_finished']),
      comment: z.string().max(1000).optional(), rationale: z.string().max(1000).optional(),
    },
    run: async (u, { rationale, ...a }) => proposal(u, 'declaration', a,
      (c) => `Déclaration « ${a.status === 'finished' ? 'terminé' : 'non terminé'} » pour « ${c.title} »`, rationale),
  },
  {
    name: 'propose_task_done', roles: ['agent'], kind: 'propose',
    description: 'Proposes to mark one of the agent\'s tasks as done. Nothing changes until the agent applies it.',
    input: { task_id: id, rationale: z.string().max(1000).optional() },
    run: async (u, { rationale, ...a }) => proposal(u, 'task_done', a, (c) => `Marquer la tâche « ${c.title} » comme faite`, rationale),
  },
];

async function proposal(user, kind, payload, label, rationale) {
  const p = await A.propose(user, kind, payload, { label, rationale });
  return envelope(`propose_${kind}`, p, { params: payload, notes: ['Proposition à valider : rien n\'est appliqué tant que l\'agent ne clique pas sur « Appliquer ».'] });
}

export const toolsFor = (role) => TOOLS.filter((t) => t.roles.includes(role));

function log(user, tool, args, ok, size, error) {
  pool.query('INSERT INTO erp.afif_log (user_id, tool, arguments, ok, result_size, error) VALUES ($1,$2,$3,$4,$5,$6)',
    [user.id, tool, JSON.stringify(args ?? {}), ok, size ?? null, error ?? null]).catch((e) => console.error('afif_log:', e.message));
}

/** One MCP server per request, holding only the tools this user's role may use. */
export function buildServer(user) {
  const server = new McpServer({ name: 'afif-erp', version: '0.1.0' }, { capabilities: { tools: {} } });
  for (const t of toolsFor(user.role)) {
    server.registerTool(t.name, {
      title: t.name,
      description: t.description,
      inputSchema: t.input,
      annotations: { readOnlyHint: t.kind !== 'propose', destructiveHint: false, idempotentHint: t.kind !== 'propose', openWorldHint: false },
    }, async (args) => {
      try {
        const env = await t.run(user, args || {});
        const text = JSON.stringify(env);
        log(user, t.name, args, true, text.length);
        return { content: [{ type: 'text', text }], structuredContent: env };
      } catch (e) {
        const msg = e instanceof A.ActionError ? e.message : `ERP error: ${e.message}`;
        log(user, t.name, args, false, null, msg);
        return { isError: true, content: [{ type: 'text', text: msg }] };
      }
    });
  }
  return server;
}

/** Mounts /mcp on the Express app. sessionUser(id) resolves an active user. */
export function mountMcp(app, sessionUser) {
  const handler = async (req, res) => {
    const userId = tokenUser(req);
    const user = userId && (await sessionUser(userId));
    if (!user) {
      res.status(401).json({ jsonrpc: '2.0', error: { code: -32001, message: 'Missing or expired token' }, id: null });
      return;
    }
    const server = buildServer(user);
    const transport = new StreamableHTTPServerTransport({ sessionIdGenerator: undefined, enableJsonResponse: true });
    res.on('close', () => { transport.close(); server.close(); });
    await server.connect(transport);
    await transport.handleRequest(req, res, req.body);
  };
  app.post('/mcp', (req, res, next) => handler(req, res).catch(next));
  // stateless: no server-to-client stream, no session to delete
  const notAllowed = (_req, res) => res.status(405).set('Allow', 'POST')
    .json({ jsonrpc: '2.0', error: { code: -32000, message: 'Method not allowed' }, id: null });
  app.get('/mcp', notAllowed);
  app.delete('/mcp', notAllowed);
}

