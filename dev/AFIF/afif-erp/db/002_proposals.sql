-- Afif (the LLM agent) reads the ERP through its MCP server (src/mcp.js) and may only PROPOSE.
-- A person applies or rejects each proposal in the ERP (A-BF18: Afif never decides).
CREATE TABLE IF NOT EXISTS erp.proposals (
  id          serial PRIMARY KEY,
  user_id     int NOT NULL REFERENCES erp.users(id),
  kind        text NOT NULL CHECK (kind IN ('update','alert_decision','declaration','task_done')),
  payload     jsonb NOT NULL,
  label       text NOT NULL,
  rationale   text,
  sources     jsonb NOT NULL DEFAULT '[]',
  status      text NOT NULL DEFAULT 'proposed' CHECK (status IN ('proposed','applied','rejected')),
  decided_at  timestamptz,
  created_at  timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS proposals_open ON erp.proposals (user_id) WHERE status = 'proposed';

-- Audit log (A-SEC): every MCP tool call Afif makes, for whom, and how big the answer was.
CREATE TABLE IF NOT EXISTS erp.afif_log (
  id          bigserial PRIMARY KEY,
  user_id     int REFERENCES erp.users(id),
  tool        text NOT NULL,
  arguments   jsonb,
  ok          boolean NOT NULL,
  result_size int,
  error       text,
  created_at  timestamptz NOT NULL DEFAULT now()
);
