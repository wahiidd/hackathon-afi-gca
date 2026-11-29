-- AFIF: the ERP's own records, in schema `erp` of the AFI data pool.
-- Reads the pool (territory, procurement, legal, meta) but writes only here.
CREATE SCHEMA IF NOT EXISTS erp;

-- 3 roles: superadmin (PDG / State), admin (DG), agent (employee)
CREATE TABLE IF NOT EXISTS erp.users (
  id            serial PRIMARY KEY,
  username      text UNIQUE NOT NULL,
  email         text UNIQUE NOT NULL,
  display_name  text NOT NULL,
  role          text NOT NULL CHECK (role IN ('superadmin','admin','agent')),
  password_hash text NOT NULL,
  active        boolean NOT NULL DEFAULT true,
  created_at    timestamptz NOT NULL DEFAULT now()
);

-- Admin distributes work to agents (demo). kind: opportunity (task 1) | follow_up (task 2)
CREATE TABLE IF NOT EXISTS erp.tasks (
  id          serial PRIMARY KEY,
  kind        text NOT NULL CHECK (kind IN ('opportunity','follow_up')),
  title       text NOT NULL,
  agent_id    int NOT NULL REFERENCES erp.users(id),
  code_zone   text,                 -- task 1: zone to analyse
  project_id  int,                  -- task 2: project to follow
  note        text,
  status      text NOT NULL DEFAULT 'open' CHECK (status IN ('open','done')),
  created_by  int REFERENCES erp.users(id),
  created_at  timestamptz NOT NULL DEFAULT now()
);

-- Task 1: the agent analyses a lot and creates an appel d'offre (AFI prepares something to sell)
CREATE TABLE IF NOT EXISTS erp.appels_offres (
  id            serial PRIMARY KEY,
  title         text NOT NULL,
  analysis      text,               -- the opportunity analysis
  code_zone     text,
  lot_id        int,                -- territory.lots (public columns only)
  plan_ref      text,               -- procurement.plan_2026.id when it matches the annual plan
  budget_tnd    numeric NOT NULL CHECK (budget_tnd > 0),
  duration_days int NOT NULL CHECK (duration_days > 0),
  status        text NOT NULL DEFAULT 'open' CHECK (status IN ('open','awarded','cancelled')),
  created_by    int REFERENCES erp.users(id),
  created_at    timestamptz NOT NULL DEFAULT now(),
  awarded_candidature_id int,
  awarded_by    int REFERENCES erp.users(id),
  awarded_at    timestamptz
);

-- Candidatures, entered by the agent. Score computed by the ERP (price, delay, technical mark).
CREATE TABLE IF NOT EXISTS erp.candidatures (
  id              serial PRIMARY KEY,
  ao_id           int NOT NULL REFERENCES erp.appels_offres(id) ON DELETE CASCADE,
  contractor_name text NOT NULL,
  price_tnd       numeric NOT NULL CHECK (price_tnd > 0),
  delay_days      int NOT NULL CHECK (delay_days > 0),
  technical_mark  numeric NOT NULL CHECK (technical_mark BETWEEN 0 AND 100),
  entered_by      int REFERENCES erp.users(id),
  created_at      timestamptz NOT NULL DEFAULT now()
);

-- Two project types: libre (investor on a lot) | contractor (winner of an appel d'offre)
CREATE TABLE IF NOT EXISTS erp.projects (
  id            serial PRIMARY KEY,
  type          text NOT NULL CHECK (type IN ('libre','contractor')),
  title         text NOT NULL,
  party_name    text NOT NULL,      -- investor or contractor
  code_zone     text,
  lot_id        int,
  ao_id         int REFERENCES erp.appels_offres(id),
  budget_tnd    numeric NOT NULL CHECK (budget_tnd > 0),
  start_date    date NOT NULL,
  planned_end   date NOT NULL,
  agent_id      int REFERENCES erp.users(id),   -- follow-up agent
  status        text NOT NULL DEFAULT 'active'
                CHECK (status IN ('active','declared_finished','finished')),
  created_at    timestamptz NOT NULL DEFAULT now()
);

-- Planned checkpoints of each project (targets for scope and cost)
CREATE TABLE IF NOT EXISTS erp.checkpoints (
  id               serial PRIMARY KEY,
  project_id       int NOT NULL REFERENCES erp.projects(id) ON DELETE CASCADE,
  seq              int NOT NULL,
  label            text NOT NULL,
  due_date         date NOT NULL,
  target_scope_pct numeric NOT NULL CHECK (target_scope_pct BETWEEN 0 AND 100),
  target_cost_tnd  numeric NOT NULL CHECK (target_cost_tnd >= 0),
  UNIQUE (project_id, seq)
);

-- Update (3rd watch): checkpoint information + quality, from the contractor/investor, entered by the agent
-- Quality = average of 3 indices (0-100): cost, scope, duration
CREATE TABLE IF NOT EXISTS erp.updates (
  id              serial PRIMARY KEY,
  project_id      int NOT NULL REFERENCES erp.projects(id) ON DELETE CASCADE,
  checkpoint_id   int NOT NULL REFERENCES erp.checkpoints(id),
  report_date     date NOT NULL,
  actual_scope_pct numeric NOT NULL CHECK (actual_scope_pct BETWEEN 0 AND 100),
  actual_cost_tnd numeric NOT NULL CHECK (actual_cost_tnd >= 0),
  scope_index     numeric NOT NULL,
  cost_index      numeric NOT NULL,
  duration_index  numeric NOT NULL,
  quality         numeric NOT NULL,
  predicted_end   date,
  comment         text,
  entered_by      int REFERENCES erp.users(id),
  created_at      timestamptz NOT NULL DEFAULT now()
);

-- Alert (2nd watch): agent -> contractor/investor when a checkpoint is under target (deadline danger).
-- The ERP proposes it, the agent confirms (sent) or dismisses it.
CREATE TABLE IF NOT EXISTS erp.alerts (
  id           serial PRIMARY KEY,
  project_id   int NOT NULL REFERENCES erp.projects(id) ON DELETE CASCADE,
  update_id    int REFERENCES erp.updates(id) ON DELETE CASCADE,
  message      text NOT NULL,
  status       text NOT NULL DEFAULT 'proposed' CHECK (status IN ('proposed','sent','dismissed')),
  decided_by   int REFERENCES erp.users(id),
  decided_at   timestamptz,
  created_at   timestamptz NOT NULL DEFAULT now()
);

-- Declaration (1st watch): contractor/investor states the project is finished (status + comment).
-- Agent receives it -> sent to the super admin -> super admin updates the data pool.
CREATE TABLE IF NOT EXISTS erp.declarations (
  id           serial PRIMARY KEY,
  project_id   int NOT NULL REFERENCES erp.projects(id) ON DELETE CASCADE,
  status       text NOT NULL CHECK (status IN ('finished','not_finished')),
  comment      text,
  entered_by   int REFERENCES erp.users(id),
  sa_status    text NOT NULL DEFAULT 'pending' CHECK (sa_status IN ('pending','applied')),
  applied_by   int REFERENCES erp.users(id),
  applied_at   timestamptz,
  created_at   timestamptz NOT NULL DEFAULT now()
);

-- Super admin manual pipeline runs (trace)
CREATE TABLE IF NOT EXISTS erp.pipeline_runs (
  id          serial PRIMARY KEY,
  source_id   text NOT NULL,
  triggered_by int REFERENCES erp.users(id),
  ok          boolean,
  result      jsonb,
  created_at  timestamptz NOT NULL DEFAULT now()
);
