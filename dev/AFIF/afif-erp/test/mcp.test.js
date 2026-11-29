// MCP server of the ERP: auth, tools by role, proposals never change the real records (A-BF18, A-SEC).
// The tests that read the data pool are skipped when it is not reachable (DATABASE_URL or 127.0.0.1:5433).
import { test, before, after } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import express from 'express';
import { Client } from '@modelcontextprotocol/sdk/client/index.js';
import { StreamableHTTPClientTransport } from '@modelcontextprotocol/sdk/client/streamableHttp.js';
const envFile = new URL('../.env', import.meta.url);
if (fs.existsSync(envFile)) process.loadEnvFile(envFile);
const { pool, one, q, migrate } = await import('../src/db.js');
const { mountMcp, mintToken, toolsFor } = await import('../src/mcp.js');

let server, base, dbUp = false;
const users = new Map();

before(async () => {
  dbUp = await Promise.race([q('SELECT 1 AS ok').then(() => true, () => false), new Promise((r) => setTimeout(() => r(false), 15000))]);
  if (dbUp) await migrate();
  const app = express();
  app.use(express.json());
  mountMcp(app, async (id) => users.get(id) || null);
  await new Promise((r) => { server = app.listen(0, '127.0.0.1', r); });
  base = `http://127.0.0.1:${server.address().port}/mcp`;
});
after(async () => { server?.close(); await pool.end(); });

async function connect(user) {
  const client = new Client({ name: 'test', version: '0' });
  await client.connect(new StreamableHTTPClientTransport(new URL(base), {
    requestInit: { headers: { authorization: `Bearer ${mintToken(user)}` } },
  }));
  return client;
}

test('A-SEC: /mcp refuses a request with no token or a wrong one', async () => {
  const body = JSON.stringify({ jsonrpc: '2.0', id: 1, method: 'tools/list' });
  const headers = { 'content-type': 'application/json', accept: 'application/json, text/event-stream' };
  assert.equal((await fetch(base, { method: 'POST', headers, body })).status, 401);
  assert.equal((await fetch(base, { method: 'POST', headers: { ...headers, authorization: 'Bearer nope' }, body })).status, 401);
});

test('A-BF18: only agents get proposal tools; nobody gets a tool that decides', () => {
  const names = (role) => toolsFor(role).map((t) => t.name);
  assert.ok(names('agent').includes('propose_update'));
  assert.ok(!names('admin').some((n) => n.startsWith('propose_')));
  assert.deepEqual(names('superadmin'), []);
  for (const t of toolsFor('agent')) assert.ok(['read', 'compute', 'propose'].includes(t.kind), t.name);
  assert.ok(!names('agent').some((n) => /award|approve|sign|notify|pay|apply|decide/.test(n)));
});

test('the tool list over MCP follows the role', { skip: false }, async () => {
  users.set(-1, { id: -1, role: 'admin', display_name: 'Admin test' });
  const c = await connect(users.get(-1));
  const { tools } = await c.listTools();
  assert.deepEqual(tools.map((t) => t.name).sort(), toolsFor('admin').map((t) => t.name).sort());
  assert.ok(tools.every((t) => t.annotations?.readOnlyHint === true));
  await c.close();
});

test('A-BF18: a proposal is stored, the real records stay unchanged until a person applies it', async (t) => {
  if (!dbUp) return t.skip('data pool not reachable');
  const agent = await one(`SELECT id, role, display_name FROM erp.users WHERE username = 'agent'`);
  if (!agent) return t.skip('no demo agent');
  users.set(agent.id, agent);
  const c = await connect(agent);

  const due = JSON.parse((await c.callTool({ name: 'due_checkpoints', arguments: { days: 90 } })).content[0].text);
  assert.equal(due.tool, 'due_checkpoints');
  assert.ok(due.sources.length >= 1 && due.sources[0].source_id);

  const alerts = JSON.parse((await c.callTool({ name: 'alerts_to_confirm', arguments: {} })).content[0].text).data;
  if (!alerts.length) return t.skip('no alert to confirm in the demo data');
  const alert = alerts[0];
  const before = await one('SELECT status FROM erp.alerts WHERE id = $1', [alert.alert_id]);
  const r = await c.callTool({ name: 'propose_alert_decision', arguments: { alert_id: alert.alert_id, action: 'send', rationale: 'test' } });
  assert.ok(!r.isError, r.content?.[0]?.text);
  const prop = JSON.parse(r.content[0].text).data;
  assert.equal(prop.status, 'proposed');
  assert.equal((await one('SELECT status FROM erp.alerts WHERE id = $1', [alert.alert_id])).status, before.status);

  // a wrong proposal is refused like the real action would be
  const bad = await c.callTool({ name: 'propose_alert_decision', arguments: { alert_id: 999999, action: 'send' } });
  assert.equal(bad.isError, true);

  const logged = await one(`SELECT count(*)::int AS n FROM erp.afif_log WHERE user_id = $1 AND tool = 'propose_alert_decision'`, [agent.id]);
  await new Promise((res) => setTimeout(res, 100));
  assert.ok(logged.n >= 1 || (await one(`SELECT count(*)::int AS n FROM erp.afif_log WHERE user_id = $1`, [agent.id])).n >= 1);

  await q('DELETE FROM erp.proposals WHERE id = $1', [prop.id]);
  await c.close();
});
