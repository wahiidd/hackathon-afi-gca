# AFIF

Web ERP for AFI, built from *General concept*: appels d'offres, project follow-up and the admin dashboards.
It runs on top of the **AFI data pool** (`afi-data-platform/` at the root of the monorepo): it reads the pool and writes only to its own `erp` schema.

## Run

The data pool must be up (`docker compose up -d` in `afi-data-platform/`).

**With Docker (recommended).** AFIF joins the pool's Docker network and reaches the database as `db:5432` and the pipelines as `scheduler:8800`:

```powershell
docker compose up -d --build
```

Open **http://127.0.0.1:3300**. Avoid `http://localhost:3300`: Windows tries IPv6 first, which the container doesn't listen on, and every request then waits about 0.2 s.

On first start the ERP creates the `erp` schema (`db/001_erp.sql`), the accounts and a small demo set.

Compose settings, all optional:
- `PG_ADMIN_PASSWORD`: the pool's password (default `change-me-local`).
- `READ_CACHE_MS`: read cache (default 10 s).
- `AFI_POOL_NETWORK`: the pool's network (default `afi-data-platform_default`).

**Without Docker (development).**

```powershell
npm install
npm start
```

Settings: `.env` (see `.env.example`): `DATABASE_URL`, `PIPELINES_URL`, `PORT`, `READ_CACHE_MS`.

**Speed.** From the host, every database call goes through Docker Desktop's port proxy on Windows. Each round trip then costs from a few ms to about 2 s, and new connections often time out. Inside the pool's network a round trip takes about 0.3 ms, and every page loads in 7–15 ms.

For runs outside Docker, the ERP also:
- keeps 6 connections open;
- caches reads for `READ_CACHE_MS` (60 s by default outside Docker; `0` turns it off). After that it answers from the last result and refreshes it in the background;
- clears the cache on every write;
- rebuilds the 5 dashboards in the background at start and after each write.

**Undo.** Every action that changes data (award, candidature, update, alert, declaration, task, agent, pipeline run) waits 5 s behind a toast with an *Annuler* button before it is sent. Cancelling sends nothing. Pending actions are sent right away on sign-out or when the page closes.

Tests of the fixed rules: `npm test`.

## Accounts (password = role name)

| Role | Usernames | Emails |
|---|---|---|
| Super admin (PDG / State) | `superadmin`, `superadmin2`, `superadmin3` | `superadmin@afi.test` … |
| Admin (DG) | `admin`, `admin2`, `admin3` | `admin@afi.test` … |
| Agent (employee) | `agent`, `agent2`, `agent3` | `agent@afi.test` … |

You can sign in with the username or the email.

## What each role does

**Super admin**
- *Data pipelines*: manual trigger of the dedicated pipelines, العروض و المصادقات (`annual_plan`, `tender_tracker`) and the legal data (`legal_seed`), through the pool's scheduler (`POST /run/{source}` on :8800).
- *العروض و المصادقات*: shows the annual plan 2026 and the tender tracker.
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

VS Code-style, with the AFIF space theme (light and dark): feature list and projects on the left, tabbed content in the middle, chat on the right (empty shell, to be connected later), status bar with the data pool's freshness. The profile menu (top right) has the theme switch and sign-out. Mixed Arabic / French text is shown with automatic direction per line.

## Files

```
db/001_erp.sql     erp schema (users, tasks, appels_offres, candidatures, projects, checkpoints, updates, alerts, declarations, pipeline_runs)
src/server.js      API + role checks
src/db.js          connection (retries for Docker port forwarding), accounts, demo seed
src/rules.js       quality, scores, checkpoints, penalty, art. 50, statuses, risk scores
src/dashboards.js  the 5 admin dashboards (GET /api/dash/:name)
Dockerfile, docker-compose.yml   container on the data pool's network
public/            the front end (no build step)
test/              rule tests
```
