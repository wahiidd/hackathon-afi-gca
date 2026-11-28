-- 015 (A-BF02): where a legal text's original can be read, and where its legal_version / in_force_from were read.
-- Additive and idempotent. legal.texts.location keeps its meaning (where OUR copy or summary comes from).
ALTER TABLE legal.texts ADD COLUMN IF NOT EXISTS url text;
ALTER TABLE legal.texts ADD COLUMN IF NOT EXISTS version_source text;
COMMENT ON COLUMN legal.texts.url IS 'Official original of the text (JORT PDF on an official portal). NULL = none known.';
COMMENT ON COLUMN legal.texts.version_source IS
  'Where legal_version and in_force_from were read (official page, JORT issue and article). NULL with them.';
