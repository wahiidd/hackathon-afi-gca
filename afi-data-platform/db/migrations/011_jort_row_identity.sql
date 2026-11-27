-- Upgrade the earlier title-keyed development database without dropping its data.
-- The WinDev list position distinguishes multiple texts sharing a title.
DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conrelid = 'legal.jort_texts'::regclass
                 AND conname = 'jort_texts_issue_row_key') THEN
    ALTER TABLE legal.jort_texts ADD CONSTRAINT jort_texts_issue_row_key UNIQUE (issue_year, issue_no, row_no);
  END IF;
  ALTER TABLE legal.jort_texts DROP CONSTRAINT IF EXISTS jort_texts_issue_year_issue_no_title_key;
END $$;

CREATE TABLE IF NOT EXISTS legal.jort_issues (
  issue_year integer NOT NULL,
  issue_no integer NOT NULL,
  issue_date date NOT NULL,
  item_count integer NOT NULL CHECK (item_count > 0),
  fetched_at timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (issue_year, issue_no)
);
GRANT SELECT ON legal.jort_issues TO afifa_ro, afif_ro;
