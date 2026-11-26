-- 008: what the agents' fixed tools need, and zone/page filters on the search chunks

-- AFI's governorate number (zones.gouv_id) on the governorate places, so tools can say "Sfax" for gouv_id 20
ALTER TABLE territory.places ADD COLUMN IF NOT EXISTS afi_gouv_id int;

-- page of the original PDF where an article starts (zone specs, from the OCR page markers)
ALTER TABLE legal.articles ADD COLUMN IF NOT EXISTS page int;

-- chunks: filter by zone before searching, cite the page, and point to the tool that gives the exact numbers
ALTER TABLE knowledge.chunks ADD COLUMN IF NOT EXISTS code_zone text;
ALTER TABLE knowledge.chunks ADD COLUMN IF NOT EXISTS page int;
ALTER TABLE knowledge.chunks ADD COLUMN IF NOT EXISTS tool text;   -- e.g. "zone_rules?code_zone=931804": numbers come from there
CREATE INDEX IF NOT EXISTS chunks_zone_idx ON knowledge.chunks (code_zone);

-- one row per zone with its governorate name (used by the search_zones tool)
CREATE OR REPLACE VIEW territory.zone_governorates AS
SELECT z.code_zone, z.gouv_id, p.name_fr AS governorate_fr, p.name_ar AS governorate_ar, p.name_en AS governorate_en
FROM territory.zones z LEFT JOIN territory.places p ON p.kind = 'governorate' AND p.afi_gouv_id = z.gouv_id;

GRANT SELECT ON territory.zone_governorates, territory.places TO afifa_ro, afif_ro;
