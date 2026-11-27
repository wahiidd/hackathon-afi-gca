-- legal: shared by both agents. text -> articles -> rules, every rule points to its article.

CREATE TABLE IF NOT EXISTS legal.texts (
  id          text PRIMARY KEY,   -- e.g. decree-2014-1039, zone-spec-931803, afi-penalty-rule
  title       text NOT NULL,
  kind        text NOT NULL,      -- law | decree | doctrine | internal_note | zone_spec | contract_rule
  rank        int  NOT NULL,      -- 1 JORT law/decree, 2 ONMP/HAICOP doctrine, 3 DG note, 4 contract / zone spec
  lang        text,
  location    text,               -- url or file path of the original
  in_force_from date,
  scope       text,               -- procurement | zone:<code_zone> | land
  source_id text, fetched_at timestamptz DEFAULT now(), hash text
);

CREATE TABLE IF NOT EXISTS legal.articles (
  id          serial PRIMARY KEY,
  text_id     text NOT NULL REFERENCES legal.texts(id) ON DELETE CASCADE,
  number      text NOT NULL,      -- "50", "1er", "Titre V art. 1"
  title       text,
  body        text,               -- original language, as is
  lang        text,
  version     int NOT NULL DEFAULT 1,
  valid_from  date,
  valid_to    date,               -- history kept only here (applicable version)
  verified    boolean NOT NULL DEFAULT false,  -- false = OCR / not checked on the original
  subzone     text,
  tags        text[] DEFAULT '{}',
  source_id text, fetched_at timestamptz DEFAULT now(), hash text,
  UNIQUE (text_id, number, subzone, version)
);

CREATE TABLE IF NOT EXISTS legal.rules (
  id          text PRIMARY KEY,   -- e.g. art50-works, deadline-art72, zone-931803-ban-oil-mill
  kind        text NOT NULL,      -- threshold | deadline | zone_ban | zone_urbanism | zone_obligation | penalty | procedure_step
  scope       text NOT NULL,      -- procurement | zone:<code_zone> | land
  params      jsonb NOT NULL,     -- machine values used by the rules engine
  summary     text,               -- one line, original language of the source
  text_id     text REFERENCES legal.texts(id),
  article_id  int  REFERENCES legal.articles(id),
  verified    boolean NOT NULL DEFAULT false,
  source_id text, fetched_at timestamptz DEFAULT now(), hash text
);
CREATE INDEX IF NOT EXISTS rules_kind_scope_idx ON legal.rules (kind, scope);

-- Places where two sources disagree: shown to the user, never resolved silently
CREATE TABLE IF NOT EXISTS legal.conflicts (
  id          text PRIMARY KEY,
  subject     text NOT NULL,
  side_a      text NOT NULL,
  side_b      text NOT NULL,
  rule_a      text REFERENCES legal.rules(id),
  rule_b      text REFERENCES legal.rules(id),
  status      text NOT NULL DEFAULT 'open',   -- open | resolved
  resolution  text,
  agents      text[] DEFAULT '{}'
);

-- Tunisian public holidays, for working-day deadlines
CREATE TABLE IF NOT EXISTS legal.holidays (
  day      date PRIMARY KEY,
  name_fr  text,
  name_ar  text,
  movable  boolean DEFAULT false  -- religious holidays move each year: check the official decree
);

-- add N working days (Mon-Fri, skipping legal.holidays)
CREATE OR REPLACE FUNCTION legal.add_working_days(start date, n int) RETURNS date
LANGUAGE plpgsql STABLE AS $$
DECLARE d date := start; k int := 0;
BEGIN
  IF start IS NULL OR n IS NULL THEN RETURN NULL; END IF;
  WHILE k < n LOOP
    d := d + 1;
    IF extract(isodow FROM d) < 6 AND NOT EXISTS (SELECT 1 FROM legal.holidays h WHERE h.day = d) THEN
      k := k + 1;
    END IF;
  END LOOP;
  RETURN d;
END $$;
