-- Live sources connected on 2026-11-26: BCT exchange rates, INS regional indicators (OSM services reuse territory.services)

-- Exchange rates published by the Central Bank of Tunisia (BCT), one row per day, kind and currency.
-- kind: interbank_avg = "cours moyens des devises cotées" (interbank market);
--       manual_change = "cours moyens pour le change manuel" (what a bank counter uses).
CREATE TABLE IF NOT EXISTS knowledge.fx_rates (
  rate_date   date    NOT NULL,
  kind        text    NOT NULL,
  currency    text    NOT NULL,          -- ISO code (USD, EUR ...)
  name        text,
  unit        int     NOT NULL,          -- the rate is for this many units of the currency
  rate_tnd    numeric NOT NULL,          -- TND for `unit` units
  source_id   text,
  fetched_at  timestamptz DEFAULT now(),
  PRIMARY KEY (rate_date, kind, currency)
);
COMMENT ON TABLE knowledge.fx_rates IS 'BCT average exchange rates (TND for `unit` units). Informative only, never a promise of a price.';

-- Regional indicators per governorate from the INS data portal (dataportal.ins.tn, base C_NSO).
CREATE TABLE IF NOT EXISTS territory.region_indicators (
  gouv_id     int     NOT NULL,          -- AFI's governorate id (territory.places.afi_gouv_id)
  governorate text    NOT NULL,          -- INS name, e.g. "Gouvernorat de Sfax"
  ins_region  text    NOT NULL,          -- INS region key (11 = Tunis ...)
  code        text    NOT NULL,          -- our indicator code: population, active_population, employed_population, unemployment_rate
  label       text    NOT NULL,          -- INS label (FR)
  period      text    NOT NULL,          -- year
  value       numeric NOT NULL,
  unit        text,
  derived     boolean NOT NULL DEFAULT false,   -- computed by us from other INS values (formula in `note`)
  note        text,
  source_id   text,
  fetched_at  timestamptz DEFAULT now(),
  PRIMARY KEY (gouv_id, code, period)
);
COMMENT ON TABLE territory.region_indicators IS 'INS indicators per governorate. derived = computed by us (see note), not published as such by INS.';

-- Latest value of each indicator per governorate (what the agents show)
CREATE OR REPLACE VIEW territory.region_indicators_latest AS
SELECT DISTINCT ON (gouv_id, code) * FROM territory.region_indicators ORDER BY gouv_id, code, period DESC;

CREATE OR REPLACE VIEW knowledge.fx_rates_latest AS
SELECT DISTINCT ON (kind, currency) * FROM knowledge.fx_rates ORDER BY kind, currency, rate_date DESC;

GRANT SELECT ON knowledge.fx_rates, knowledge.fx_rates_latest, territory.region_indicators,
                territory.region_indicators_latest TO afifa_ro;
GRANT SELECT ON knowledge.fx_rates, knowledge.fx_rates_latest TO afif_ro;

-- A zone centre is plausible if it lies in Tunisia's bounding box and is not a placeholder (lon = lat, or round
-- whole degrees). Two of AFI's zones fail it (Nov 2026): 930904 Menzel Bourguiba 2 (lon = lat = 37.1468) and
-- 931303 Bounamcha Tataouine (10.0, 32.0). Their distances and map position are wrong until AFI corrects them.
CREATE OR REPLACE FUNCTION territory.zone_location_ok(g geometry) RETURNS boolean
LANGUAGE sql IMMUTABLE PARALLEL SAFE AS $$
  SELECT g IS NOT NULL AND ST_X(g) BETWEEN 7.5 AND 11.6 AND ST_Y(g) BETWEEN 30.2 AND 37.6
     AND ST_X(g) <> ST_Y(g) AND NOT (ST_X(g) = round(ST_X(g)) AND ST_Y(g) = round(ST_Y(g))) $$;
GRANT EXECUTE ON FUNCTION territory.zone_location_ok(geometry) TO afifa_ro, afif_ro;
