-- procurement: what AFI buys and where each tender stands (Afif only)

CREATE TABLE IF NOT EXISTS procurement.plan_2026 (
  id             text PRIMARY KEY,  -- ao-<n> | cs-<n>
  sheet          text NOT NULL,     -- ao (calls for tenders) | consultation
  row_no         int,
  subject        text,              -- Arabic, as is
  cost_kdt       numeric,           -- thousands of TND; excl./incl. tax NOT stated (open question)
  duration_days  int,
  method         text,              -- call_for_tenders
  procedure      text,              -- ordinary | simplified | null (consultation)
  funding        text,              -- afi | state | afi_foreign
  raw            jsonb,             -- original cells as is
  planned        jsonb,             -- step -> {"text": "...", "month": "2026-02-01"}
  code_zone      text,              -- via territory.zone_aliases (null if not a zone)
  issues         text[],            -- data-quality flags found on import
  source_id text, fetched_at timestamptz DEFAULT now(), hash text
);

CREATE TABLE IF NOT EXISTS procurement.tenders (
  row_no          int PRIMARY KEY,
  ref             text,
  subject         text,
  procedure       text,
  contract_days   int,
  plan_date       date,
  tuneps_date     date,
  opening_at      timestamp,
  sent_eval_date  date,
  report_date     date,
  committee_no    text,
  committee_date  date,
  committee_note  text,
  awardee         text,             -- internal only
  board_no        text,
  board_date      date,
  board_note      text,
  signed_date     date,
  registered_date date,
  amount_tnd      numeric,
  unsuccessful    boolean DEFAULT false,
  code_zone       text,
  raw             jsonb,
  source_id text, fetched_at timestamptz DEFAULT now(), hash text
);

-- Deadlines recomputed from the rules (same formulas as AFI's sheet), not read from Excel
CREATE OR REPLACE VIEW procurement.tender_deadlines AS
SELECT t.row_no, t.ref, t.subject,
       (t.opening_at::date + 1)            AS j0,
       (t.opening_at::date + 1 + 60)       AS j60,
       (t.opening_at::date + 1 + 90)       AS j90,
       (t.opening_at::date + 1 + 120)      AS j120,
       (t.opening_at::date + 1 + 120 - 45) AS j120_alert,
       (t.sent_eval_date + 15)             AS eval_due_calendar,      -- AFI sheet
       legal.add_working_days(t.sent_eval_date, 15) AS eval_due_working, -- spec [06] / DG note
       CASE WHEN t.sent_eval_date IS NULL THEN NULL
            ELSE coalesce(t.report_date, current_date) - t.sent_eval_date END AS eval_days,
       CASE WHEN t.sent_eval_date IS NULL THEN NULL
            ELSE (coalesce(t.report_date, current_date) - t.sent_eval_date) > 15 END AS needs_dg_authorisation,
       (t.opening_at::date - t.tuneps_date) AS publication_days,
       (t.tuneps_date - t.plan_date)        AS plan_slip_days,
       CASE
         WHEN t.unsuccessful THEN 'unsuccessful'
         WHEN t.signed_date IS NOT NULL THEN 'signed'
         WHEN t.awardee IS NOT NULL THEN 'awarded_awaiting_contract'
         WHEN t.committee_date IS NOT NULL THEN 'before_committee'
         WHEN t.sent_eval_date IS NOT NULL THEN 'under_evaluation'
         WHEN t.tuneps_date IS NOT NULL THEN 'published'
         ELSE 'not_started' END AS status,
       t.code_zone, t.procedure
FROM procurement.tenders t;

CREATE TABLE IF NOT EXISTS procurement.alerts (
  id          bigserial PRIMARY KEY,
  tender_row  int REFERENCES procurement.tenders(row_no),
  kind        text NOT NULL,        -- j120_alert | eval_overdue | ...
  due_date    date,
  rule_id     text,
  message     text,
  status      text NOT NULL DEFAULT 'open',
  created_at  timestamptz NOT NULL DEFAULT now(),
  UNIQUE (tender_row, kind, due_date)
);

CREATE TABLE IF NOT EXISTS procurement.penalty_cases (
  id               bigserial PRIMARY KEY,
  contract_ref     text,
  amount_ht        numeric NOT NULL,   -- contract amount excl. VAT
  final_amount_ht  numeric NOT NULL,   -- final amount excl. VAT (for the 5 % cap)
  daily_rate       numeric NOT NULL,   -- set by the contract, e.g. 0.001 = 1/1000 per day
  days_late        int NOT NULL,
  penalty          numeric GENERATED ALWAYS AS
                   (least(daily_rate * amount_ht * days_late, 0.05 * final_amount_ht)) STORED,
  validated_by     text,              -- a person must validate
  created_at       timestamptz NOT NULL DEFAULT now()
);
