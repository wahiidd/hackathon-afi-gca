-- freshness, agent-facing views, read-only roles

-- meta.freshness is defined in 007 (it needs the columns added there)

-- The ONE definition of "plot available for an investor". Everything (views, score, tools) calls this.
-- Rule: LOT_ETAPE = 1 (available) and LOT_NATURE = 1 (industrial plot). It reproduces AFI's public map exactly
-- on 14 zones checked (e.g. Oueslatia 17 of 19, Gabès I & II & III 159 of 336), but AFI has not documented
-- these codes: AWAITING AFI'S CONFIRMATION. It replaced the earlier approximation "sold area = 0", which
-- counted about twice too many plots (1,899 instead of 894).
CREATE OR REPLACE FUNCTION territory.lot_is_available(stage int, nature int) RETURNS boolean
LANGUAGE sql IMMUTABLE PARALLEL SAFE AS $$ SELECT coalesce($1 = 1 AND $2 = 1, false) $$;
COMMENT ON FUNCTION territory.lot_is_available(int, int) IS
  'Available industrial plot = LOT_ETAPE 1 and LOT_NATURE 1. Matches AFI public map on 14 zones; awaiting AFI confirmation.';

-- What Afifa may see about a plot: no owner, no contract, neighbours as sector only
CREATE OR REPLACE VIEW territory.public_lots AS
SELECT l.lot_id, l.code_zone, l.lot_num, l.area_lotted_m2, l.area_staked_m2,
       l.nature, l.state, l.stage, l.project_sector, l.fetched_at,
       territory.lot_is_available(l.stage, l.nature) AS available,
       'LOT_ETAPE=1 and LOT_NATURE=1 (matches AFI map; awaiting AFI confirmation)'::text AS available_rule
FROM territory.lots l;

CREATE OR REPLACE VIEW territory.public_zones AS
SELECT z.code_zone, z.name_ar, z.name_fr, z.gouv_id, z.area_total_m2, z.area_developed_m2,
       z.regional_dev, NULLIF(z.price_m2, 0) AS price_m2, z.shown_on_map, z.location, z.fetched_at,
       (SELECT count(*) FROM territory.lots l WHERE l.code_zone = z.code_zone) AS lot_count,
       EXISTS (SELECT 1 FROM legal.texts t WHERE t.scope = 'zone:' || z.code_zone) AS has_zone_spec,
       (SELECT count(*) FROM territory.lots l
         WHERE l.code_zone = z.code_zone AND territory.lot_is_available(l.stage, l.nature)) AS lots_available,
       (SELECT max(l.area_lotted_m2) FROM territory.lots l
         WHERE l.code_zone = z.code_zone AND territory.lot_is_available(l.stage, l.nature)) AS largest_available_m2
FROM territory.zones z;

-- Map helper: one row per zone with what the map needs (centre, extent)
CREATE OR REPLACE VIEW territory.map_zones AS
SELECT z.code_zone, z.name_fr, z.name_ar, z.location AS centre,
       (SELECT ST_Extent(s.geom) FROM territory.lot_shapes s WHERE s.code_zone = z.code_zone) AS extent
FROM territory.zones z;

-- Roles (passwords set by the CLI from .env)
DO $$ BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'afifa_ro') THEN CREATE ROLE afifa_ro LOGIN; END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'afif_ro')  THEN CREATE ROLE afif_ro  LOGIN; END IF;
END $$;

REVOKE ALL ON ALL TABLES IN SCHEMA territory, legal, knowledge, procurement, meta FROM afifa_ro, afif_ro;
GRANT USAGE ON SCHEMA territory, legal, knowledge, meta TO afifa_ro;
GRANT USAGE ON SCHEMA territory, legal, knowledge, procurement, meta TO afif_ro;

-- Afifa: public views + non-personal territory tables + legal + knowledge + meta
GRANT SELECT ON territory.public_lots, territory.public_zones, territory.map_zones,
                territory.lot_shapes, territory.amenities, territory.services, territory.zone_documents,
                territory.zone_aliases, territory.places, territory.activities, territory.labels
      TO afifa_ro;
GRANT SELECT ON ALL TABLES IN SCHEMA legal TO afifa_ro;
GRANT SELECT ON knowledge.kb_qa, knowledge.official_pages, knowledge.chunks, knowledge.synonyms TO afifa_ro;
GRANT SELECT ON ALL TABLES IN SCHEMA meta TO afifa_ro;

-- Afif: procurement + legal + meta + zone link (public zone data only)
GRANT SELECT ON ALL TABLES IN SCHEMA procurement TO afif_ro;
GRANT SELECT ON ALL TABLES IN SCHEMA legal TO afif_ro;
GRANT SELECT ON knowledge.chunks TO afif_ro;
GRANT SELECT ON ALL TABLES IN SCHEMA meta TO afif_ro;
GRANT SELECT ON territory.public_zones, territory.zone_aliases, territory.labels TO afif_ro;
GRANT EXECUTE ON FUNCTION legal.add_working_days(date, int) TO afifa_ro, afif_ro;
GRANT EXECUTE ON FUNCTION territory.lot_is_available(int, int) TO afifa_ro, afif_ro;
