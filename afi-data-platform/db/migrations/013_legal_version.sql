-- A-BF02 / Q15: the legal version of a text, kept apart from the platform's own copy counter.
-- legal.articles.version / valid_from / valid_to only count OUR reloads of the text (bumped when the stored body
-- changes, dated with the load day). They are not the law's version. legal_version stays NULL until a real
-- source gives it (e.g. "rédaction d'origine" or "consolidé au 2022-...", read on the JORT original).
ALTER TABLE legal.texts ADD COLUMN IF NOT EXISTS legal_version text;
COMMENT ON COLUMN legal.texts.legal_version IS
  'Version of the legal text as published (origin or consolidation). NULL = unknown: say so, never guess.';
COMMENT ON COLUMN legal.articles.version IS
  'Platform copy counter: +1 each time the stored body changes. Not a legal version.';
COMMENT ON COLUMN legal.articles.valid_from IS 'Day the platform loaded this copy (not an entry-into-force date).';
COMMENT ON COLUMN legal.articles.valid_to IS 'Day the platform replaced this copy (not a repeal date).';
