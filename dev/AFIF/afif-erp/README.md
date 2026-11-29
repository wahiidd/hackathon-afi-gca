# AFIF

Web ERP for AFI, built from *General concept*: appels d'offres, project follow-up and the admin dashboards.
It runs on top of the **AFI data pool** (`afi-data-platform/` at the root of the monorepo): it reads the pool and writes only to its own `erp` schema.

## Run

The data pool must be up (`docker compose up -d` in `afi-data-platform/`).

**With Docker (recommended).** Two containers join the pool's Docker network: the ERP (`afif-erp`), which reaches the database as `db:5432` and the pipelines as `scheduler:8800`, and Afif, its chat agent (`afif-agent`, built from `../../../gca-agents`):

```powershell
docker compose up -d --build
```

Open **http://127.0.0.1:3300**. Avoid `http://localhost:3300`: Windows tries IPv6 first, which the container doesn't listen on, and every request then waits about 0.2 s.

On first start the ERP creates the `erp` schema (`db/001_erp.sql`), the accounts and a small demo set.

Compose settings, all optional:
- `PG_ADMIN_PASSWORD`: the pool's password (default `change-me-local`).
- `READ_CACHE_MS`: read cache (default 10 s).
- `AFI_POOL_NETWORK`: the pool's network (default `afi-data-platform_default`).
- `AFIF_URL`: where the ERP reaches Afif (default `http://afif-agent:8820`, the container). Afif run on the host instead: `http://host.docker.internal:8820`.
- `OLLAMA_URL`: where Afif reaches Ollama (default `http://ollama.local:11434`, the host). On Linux, Ollama must listen beyond 127.0.0.1 (`OLLAMA_HOST=0.0.0.0`).
- `GCA_AGENTS_DIR`: the `gca-agents/` folder Afif is built from (default `../../../gca-agents`, the monorepo).

**Without Docker (development).**

```powershell
npm install
npm start
```

Settings: `.env` (see `.env.example`): `DATABASE_URL`, `PIPELINES_URL`, `PORT`, `READ_CACHE_MS`, `AFIF_URL` (default `http://127.0.0.1:8820` outside Docker).

**Speed.** From the host, every database call goes through Docker Desktop's port proxy on Windows. Each round trip then costs from a few ms to about 2 s, and new connections often time out. Inside the pool's network a round trip takes about 0.3 ms, and every page loads in 7–15 ms.

For runs outside Docker, the ERP also:
- keeps 6 connections open;
- caches reads for `READ_CACHE_MS` (60 s by default outside Docker; `0` turns it off). After that it answers from the last result and refreshes it in the background;
- clears the cache on every write;
- rebuilds the 5 dashboards in the background at start and after each write.

**Undo.** Every action that changes data (award, candidature, update, alert, declaration, task, agent, pipeline run) waits 5 s behind a toast with an *Annuler* button before it is sent. Cancelling sends nothing. Pending actions are sent right away on sign-out or when the page closes.

Tests: `npm test` (fixed rules, and the MCP server: token, tools per role, proposals). The MCP test that needs the database is skipped when the pool is not reachable from the host.

## Accounts (password = role name)

| Role | Usernames | Emails |
|---|---|---|
| Super admin (PDG / State) | `superadmin`, `superadmin2`, `superadmin3` | `superadmin@afi.test` … |
| Admin (DG) | `admin`, `admin2`, `admin3` | `admin@afi.test` … |
| Agent (employee) | `agent`, `agent2`, `agent3` | `agent@afi.test` … |

You can sign in with the username or the email.

## What each role does

**Super admin**
- *Data pipelines*: manual trigger of the dedicated pipelines, *Offers and approvals* (`annual_plan`, `tender_tracker`) and the legal data (`legal_seed`), through the pool's scheduler (`POST /run/{source}` on :8800).
- *Offers and approvals* (العروض و المصادقات; « Offres et approbations » in French): shows the annual plan 2026 and the tender tracker.
- *Legal data*: procurement rules (thresholds, deadlines, penalties) with their text and article.
- *Declarations*: declarations passed on by agents; *Apply to data pool* updates the project (finished, or back to active).

**Admin**
- *Tableaux de bord* (admin only), 5 dashboards in French, each with **Rapport PDF** (print to PDF, A4 layout) and **Export CSV** (`;` separator, UTF-8 BOM for Excel) at the top:
  1. **Portefeuille des marchés**: markets followed, amount, late markets, decisions waiting; physical vs financial progress; nearest deadlines; awards to decide (*Valider* opens the appel d'offres); all markets with phase and status.
  2. **Finances**: engaged, paid, rest to pay, estimated penalties; paid vs engaged; financial − physical gap per market.
  3. **Planification**: late markets, average delay, deadlines within 14 days, next deadline; cumulative delay per market; deadlines as J+n.
  4. **Risques et décisions**: risk register (score = probability × impact, out of 9), 3×3 matrix, recommendations for the DG, extension simulator (residual delay and penalty; granting it stays with the authorised person).
  5. **Plan de passation – conformité**: each line of the 2026 annual plan, declared vs required procedure (art. 50 thresholds), J0 → notification → J120; thresholds, deadlines, and a penalty calculator.
- *Appels d'offres*: the ERP scores the candidatures, the admin picks the winner and a follow-up agent. This creates the contractor project with 4 planned checkpoints.
- *Distribute work* (demo): task 1 (analyse lots, create an appel d'offre) or task 2 (follow a project).
- *Agents* (demo): add or remove agents.

**Agent**
- *My tasks*: the work given by the admin.
- *Opportunities* (task 1): available lots per zone from the pool, then create an appel d'offre (optionally linked to an annual-plan line).
- *Appels d'offres*: enter the candidatures received (contractor, price, delay, technical mark).
- *Follow-up* (task 2), the three watches, all entered by the agent from what the contractor or investor reports:
  1. **Update**: checkpoint information (scope done, cost spent). The ERP computes the quality.
  2. **Alert**: when a checkpoint shows deadline danger, the ERP proposes an alert and the agent confirms (sends) or dismisses it.
  3. **Declaration**: finished or not finished, with a comment, sent to the super admin.
- *New project libre*: an investor contacted AFI about a lot.

Everything ends up on the admin dashboard.

## Afif, the chat agent (MCP)

The chat panel on the right talks to **Afif**, the LLM agent of `gca-agents/afif/` (Python, local Ollama model). Afif reads the ERP through the ERP's own **MCP server** and can only **propose**: it never decides (requirement A-BF18, decision Q98).

```
chat panel ─POST /api/chat─▶ ERP ─(message + 10-min token)─▶ Afif :8820 ─MCP, Bearer token─▶ ERP /mcp
```

- **`/mcp`** (`src/mcp.js`): MCP over Streamable HTTP, stateless. Afif calls it with a token the ERP mints for the signed-in user when it forwards a chat message (valid 10 minutes, in memory). No token: 401.
- **Tools by role.** Agents and admins can read: `my_tasks`, `my_projects`, `project_detail`, `due_checkpoints`, `alerts_to_confirm`, `my_open_aos`, `available_lots`, and compute `simulate_update` (no side effect). Only agents get the proposal tools: `propose_update`, `propose_alert_decision`, `propose_declaration`, `propose_task_done`. The super admin gets no tool. No tool awards, approves, signs, notifies or pays.
- **Proposals** (`db/002_proposals.sql`, table `erp.proposals`): a proposal tool checks its input exactly like the real action and stores it; it changes nothing else. The chat shows each proposal as a card. **Appliquer** runs the real action (behind the 5 s undo toast); **Ignorer** rejects it. Routes: `GET /api/proposals`, `POST /api/proposals/:id/apply`, `POST /api/proposals/:id/reject`.
- **Same rules as the screens**: the REST routes, the MCP tools and the proposals all call `src/actions.js`, so they cannot drift.
- **Results with sources**: each tool returns `{tool, data, sources, notes}` (the `EnveloppeOutil` of `gca-agents/commun/contrats.py`), so Afif's verifier checks every figure.
- **Audit** (`erp.afif_log`): every tool call, for whom, ok or not, and the size of the answer.
- **Afif not running**: the chat answers « Afif est indisponible » and the rest of the ERP works as usual.

**Afif in Docker** (default): `docker compose up -d --build` starts it with the ERP, as the `afif-agent` container
(`afif-agent.Dockerfile`: the dependencies of `gca-agents/pyproject.toml`, then `commun/`, `afif/` and `config/` as they
are, nothing changed in `gca-agents/`). No port is published: only the ERP calls it. Afif reaches the ERP's MCP server at
`http://afif-erp.local:3300/mcp` and Ollama on the host at `http://ollama.local:11434`: Afif accepts local addresses
only (D-BNF9), so both names end in `.local`. Ollama stays on the host for the GPU; the models are those of
`gca-agents/config/moteurs.yaml` (`ollama pull` them on the host). Without Ollama or the models, Afif still answers
without AI. Check: `docker exec afif-agent python -c "import urllib.request; print(urllib.request.urlopen('http://127.0.0.1:8820/sante').read())"`.

**Afif on the host** instead (see `gca-agents/afif/README.md`), with `AFIF_URL=http://host.docker.internal:8820`:

```powershell
cd ..\..\gca-agents
python -m afif.api
```

## Fixed rules (`src/rules.js`, no AI)

- **Quality** at a checkpoint = average of 3 indices (0–100):
  - scope = actual scope % / target scope %;
  - cost = earned value (budget × scope %) / cost spent;
  - duration = planned days to the checkpoint / days actually taken.
- **Deadline danger** = quality below 70, or a projected end (pace so far) after the planned end, or no progress.
- **Candidature score** = average of price (lowest price / price), delay (shortest delay / delay) and the technical mark (0–100).
- **Checkpoints**: 4 by default, evenly spaced, with targets proportional to time.
- **Penalty** = amount × daily rate × days late, capped at 5 % of the amount (rule `penalty-late`; 1/1000 by default, 1/600 and 1/400 in the calculator).
- **Required procedure (art. 50)**: category from the subject's leading noun (works, studies, supplies, IT); above the category's maximum = appel d'offres, within the range = simplified procedure, below = consultation. Thresholds come from `legal.rules` and are marked *to check* until the lawyer confirms them.
- **Market status**: late = projected end after the planned end; to watch = quality below 85, a checkpoint passed without update, or financial − physical gap above 10 points.
- **Risk score**: fixed scales per risk kind (delay, payments ahead of work, stale checkpoint, quality below 70, fewer than 2 candidatures).

## Layout

VS Code-style, with the AFIF space theme (light and dark): feature list and projects on the left, tabbed content in the middle, chat with Afif on the right, status bar with the data pool's freshness. The profile menu (top right) has the theme switch and sign-out. Mixed Arabic / French text is shown with automatic direction per line.

## Files

```
db/002_proposals.sql  Afif's proposals and audit log (erp.proposals, erp.afif_log)
db/001_erp.sql     erp schema (users, tasks, appels_offres, candidatures, projects, checkpoints, updates, alerts, declarations, pipeline_runs)
src/server.js      API + role checks, chat proxy to Afif
src/actions.js     business actions shared by the REST routes, the MCP tools and the proposals
src/mcp.js         MCP server for Afif (/mcp): token, tools per role, audit log
src/db.js          connection (retries for Docker port forwarding), accounts, demo seed
src/rules.js       quality, scores, checkpoints, penalty, art. 50, statuses, risk scores
src/dashboards.js  the 5 admin dashboards (GET /api/dash/:name)
Dockerfile, docker-compose.yml   containers on the data pool's network (the ERP and Afif)
afif-agent.Dockerfile            Afif's image, built from gca-agents/
public/            the front end (no build step)
test/              rule tests, MCP server tests
```
