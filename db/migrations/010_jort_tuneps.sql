-- JORT legal watch and TUNEPS public notices (connected on 2026-11-26)

-- Every text listed in each Journal Officiel (lois, décrets, arrêtés et avis) we have read.
-- relevant = matches our topics (procurement, industrial land, investment ...); only those are downloaded in full
-- into legal.texts / legal.articles (text_id) so both agents can cite them.
CREATE TABLE IF NOT EXISTS legal.jort_texts (
  id          serial PRIMARY KEY,
  issue_year  int     NOT NULL,
  issue_no    int     NOT NULL,
  issue_date  date    NOT NULL,
  row_no      int     NOT NULL,          -- position in the issue's list (IORT looper row)
  ministry    text,
  title       text    NOT NULL,
  doc_kind    text,                      -- loi | decret | arrete | avis | other
  topics      text[]  NOT NULL DEFAULT '{}',
  relevant    boolean NOT NULL DEFAULT false,
  text_id     text REFERENCES legal.texts(id),   -- full text loaded (relevant texts only)
  source_id   text,
  fetched_at  timestamptz DEFAULT now(),
  UNIQUE (issue_year, issue_no, row_no)
);
CREATE INDEX IF NOT EXISTS jort_texts_relevant_idx ON legal.jort_texts (relevant, issue_date DESC);
COMMENT ON TABLE legal.jort_texts IS 'Texts of each JORT issue read from iort.gov.tn; relevant ones are loaded in full into legal.texts.';

-- Public notices of TUNEPS (www.tuneps.tn public portal), filtered on AFI as the buyer. Read-only copy.
-- No personal data: staff names returned by TUNEPS are not stored.
CREATE TABLE IF NOT EXISTS procurement.tuneps_notices (
  kind              text NOT NULL,       -- bid (appel d'offres) | consultation
  ref               text NOT NULL,       -- TUNEPS number (bidNo / shopNo)
  mod_seq           text NOT NULL DEFAULT '00',
  tuneps_id         bigint,
  title_fr          text,
  title_ar          text,
  buyer             text,
  department        text,
  published_at      timestamptz,
  receipt_start     timestamptz,
  receipt_end       timestamptz,         -- deadline to submit offers
  opening_at        timestamptz,         -- opening of offers (J0 - 1 in AFI's tracker)
  procedure_type    text,
  business_kind     text,
  execution_place   text,
  financing         text,
  eval_method       text,
  bid_validity_days int,
  international     boolean,
  source_id         text,
  fetched_at        timestamptz DEFAULT now(),
  hash              text,
  PRIMARY KEY (kind, ref, mod_seq)
);
COMMENT ON TABLE procurement.tuneps_notices IS 'AFI notices published on TUNEPS (public portal API, read-only). Staff names are never stored.';

GRANT SELECT ON legal.jort_texts TO afifa_ro, afif_ro;
GRANT SELECT ON procurement.tuneps_notices TO afif_ro;
