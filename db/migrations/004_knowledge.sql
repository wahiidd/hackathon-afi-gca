-- knowledge: what Afifa knows and learns. Everything here is anonymised before insert.

CREATE TABLE IF NOT EXISTS knowledge.kb_qa (
  id            int PRIMARY KEY,
  question      text,
  answer        text,
  keywords      text,
  lang          text,
  direct_answer boolean,
  active        boolean,
  uses          int,
  source_log_id int,
  source_id text, fetched_at timestamptz DEFAULT now(), hash text
);

CREATE TABLE IF NOT EXISTS knowledge.official_pages (
  id          serial PRIMARY KEY,
  site        text,               -- sicad | tia | apia | apii | fipa | afi | onmp ...
  url         text UNIQUE NOT NULL,
  title       text,
  content     text,               -- as is, original language
  lang        text,
  hash        text,
  first_seen  timestamptz DEFAULT now(),
  changed_at  timestamptz DEFAULT now(),
  source_id text, fetched_at timestamptz DEFAULT now()
);

-- Search chunks for every long text (zone-spec articles, laws, official pages, KB, spec docs)
CREATE TABLE IF NOT EXISTS knowledge.chunks (
  id          bigserial PRIMARY KEY,
  doc_kind    text NOT NULL,      -- legal_article | official_page | kb_qa | spec_doc
  doc_ref     text NOT NULL,      -- id of the source row
  category    text NOT NULL,      -- legal | knowledge
  agents      text[] NOT NULL DEFAULT '{afifa,afif}',
  lang        text,
  text        text NOT NULL,      -- as is
  embedding   vector,             -- dimension depends on the model chosen later
  model_name  text,               -- which embedding model produced the vector
  tsv         tsvector GENERATED ALWAYS AS (to_tsvector('simple', coalesce(text, ''))) STORED,
  hash        text,
  source_id text, fetched_at timestamptz DEFAULT now(),
  UNIQUE (doc_kind, doc_ref, hash)
);
CREATE INDEX IF NOT EXISTS chunks_tsv_idx ON knowledge.chunks USING gin (tsv);
CREATE INDEX IF NOT EXISTS chunks_doc_idx ON knowledge.chunks (doc_kind, doc_ref);

CREATE TABLE IF NOT EXISTS knowledge.synonyms (
  term         text NOT NULL,
  lang         text NOT NULL,     -- fr | ar | en | arabizi | tn
  concept_kind text NOT NULL,     -- activity | place | zone | topic
  concept_key  text NOT NULL,
  PRIMARY KEY (term, concept_kind, concept_key)
);

-- Real questions (chatbot_logs), anonymised
CREATE TABLE IF NOT EXISTS knowledge.questions (
  id          int PRIMARY KEY,
  session_key text,               -- hashed session id
  question    text,
  answer      text,
  lang        text,
  provider    text,
  success     boolean,
  flagged_incomplete boolean,
  handled     boolean,
  rating      text,
  rating_comment text,
  asked_at    timestamptz,
  source_id text, fetched_at timestamptz DEFAULT now(), hash text
);

-- Investor need profiles (chatbot_besoins), anonymised
CREATE TABLE IF NOT EXISTS knowledge.needs (
  id          int PRIMARY KEY,
  session_key text,
  places      jsonb,
  area_m2     numeric,
  sectors     jsonb,
  budget      numeric,
  questions   jsonb,
  analysis    jsonb,
  lang        text,
  last_activity timestamptz,
  source_id text, fetched_at timestamptz DEFAULT now(), hash text
);

-- Learning loop: candidate -> checked -> published (or rejected / cancelled), versioned
CREATE TABLE IF NOT EXISTS knowledge.learned_additions (
  id           bigserial PRIMARY KEY,
  kind         text NOT NULL,     -- kb_qa | synonym | concept_link
  payload      jsonb NOT NULL,
  origin       text,              -- question id / page url it came from
  status       text NOT NULL DEFAULT 'candidate',  -- candidate | checked | published | rejected | cancelled
  check_result jsonb,
  version      int NOT NULL DEFAULT 1,
  created_at   timestamptz NOT NULL DEFAULT now(),
  decided_at   timestamptz,
  decided_by   text               -- 'auto' or AFI agent id
);
