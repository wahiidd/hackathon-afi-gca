-- territory: where things are. Every row: source_id, fetched_at, hash.

CREATE TABLE IF NOT EXISTS territory.zones (
  code_zone        text PRIMARY KEY,
  name_ar          text,
  name_fr          text,
  gouv_id          int,            -- code not documented by AFI (data gap)
  dirreg_id        int,
  zone_type        int,            -- code not documented
  niveau_id        int,            -- code not documented
  area_total_m2    numeric,
  area_developed_m2 numeric,
  regional_dev     boolean,        -- zone_devReg: regional-development zone (more State aid)
  price_m2         numeric,        -- prixunitaire, DT/m2 (0 = unknown)
  price_private    numeric,
  price_rate       numeric,
  shown_on_map     boolean,
  sanitised        boolean,
  sanitised_year   int,
  created_label    text,
  location         geometry(Point, 4326),
  source_id text, fetched_at timestamptz DEFAULT now(), hash text
);
CREATE INDEX IF NOT EXISTS zones_loc_idx ON territory.zones USING gist (location);

-- Public plot data. Owner, contract and investor columns live in lots_private.
CREATE TABLE IF NOT EXISTS territory.lots (
  lot_id         int PRIMARY KEY,
  code_zone      text,
  lot_num        text,
  lot_count      int,
  file_ref       text,
  area_lotted_m2 numeric,
  area_staked_m2 numeric,
  area_sold_m2   numeric,
  nature         int,             -- LOT_NATURE: 1 = industrial plot (matches AFI map; awaiting AFI confirmation)
  state_init     int,
  state          int,             -- LOT_ETAT (code not documented)
  stage          int,             -- LOT_ETAPE: 1 = available (matches AFI map; awaiting AFI confirmation)
  valid          int,
  project_sector text,            -- LOT_PROJET: activity only, used for "neighbours: sector only"
  release_done   boolean,
  otc_num        text,
  otc_area_m2    numeric,
  source_id text, fetched_at timestamptz DEFAULT now(), hash text
);
CREATE INDEX IF NOT EXISTS lots_zone_idx ON territory.lots (code_zone);

-- PERSONAL / CONTRACT DATA. No agent role can read this table.
CREATE TABLE IF NOT EXISTS territory.lots_private (
  lot_id         int PRIMARY KEY REFERENCES territory.lots(lot_id) ON DELETE CASCADE,
  owner_name     text,            -- LOT_PROMOTEUR
  investor_id    text,            -- LOT_INV_ID
  contract_date  date,
  contract_ref   text,
  release_date   date,
  source_id text, fetched_at timestamptz DEFAULT now(), hash text
);

CREATE TABLE IF NOT EXISTS territory.lot_shapes (
  id         serial PRIMARY KEY,
  code_zone  text,
  lot_num    text,
  geom       geometry(Geometry, 4326),
  centroid   geometry(Point, 4326),
  bbox       box2d,
  area_m2    numeric,
  source_id text, fetched_at timestamptz DEFAULT now(), hash text
);
CREATE INDEX IF NOT EXISTS lot_shapes_geom_idx ON territory.lot_shapes USING gist (geom);
CREATE INDEX IF NOT EXISTS lot_shapes_zone_idx ON territory.lot_shapes (code_zone, lot_num);

CREATE TABLE IF NOT EXISTS territory.amenities (     -- zone_commodites: distance to port, motorway, ...
  id          int PRIMARY KEY,
  code_zone   text,
  com_id      int,                -- category code (meaning inferred, see resources/en/10)
  label_ar    text,
  label_fr    text,
  distance    numeric,
  unit        text,
  value_text  text,
  source_id text, fetched_at timestamptz DEFAULT now(), hash text
);

CREATE TABLE IF NOT EXISTS territory.services (      -- zone_services: OSM points near each zone
  id          int PRIMARY KEY,
  code_zone   text,
  category    text,
  name        text,
  location    geometry(Point, 4326),
  distance_km numeric,
  origin      text,               -- osm | manual
  source_id text, fetched_at timestamptz DEFAULT now(), hash text
);

CREATE TABLE IF NOT EXISTS territory.zone_documents (
  id            int PRIMARY KEY,
  code_zone     text,
  doc_type      text,             -- cahier_charges | plan_lotissement | ...
  file_path     text,
  original_name text,
  supplied      boolean DEFAULT false,  -- true when we actually hold the file
  source_id text, fetched_at timestamptz DEFAULT now(), hash text
);

-- Name bridge: free-text zone names (plan, tracker, questions) -> code_zone
CREATE TABLE IF NOT EXISTS territory.zone_aliases (
  alias      text NOT NULL,
  lang       text NOT NULL,       -- ar | fr | en | arabizi
  code_zone  text NOT NULL,
  note       text,
  PRIMARY KEY (alias, code_zone)
);

-- Gazetteer: governorates and towns, including places that are NOT AFI zones (e.g. Carthage)
CREATE TABLE IF NOT EXISTS territory.places (
  id          serial PRIMARY KEY,
  name_fr     text NOT NULL,
  name_ar     text,
  name_en     text,
  kind        text NOT NULL,      -- governorate | town | district
  governorate text,
  location    geometry(Point, 4326),
  industrial_ok boolean,          -- false for residential/heritage areas (e.g. Carthage)
  note        text
);
CREATE INDEX IF NOT EXISTS places_loc_idx ON territory.places USING gist (location);

-- Activity taxonomy: what the investor wants to do -> ban categories used in zone specs
CREATE TABLE IF NOT EXISTS territory.activities (
  code         text PRIMARY KEY,
  name_fr      text NOT NULL,
  name_ar      text,
  name_en      text,
  sector       text,
  ban_category text,              -- matches legal.rules params->>'category' for zone bans
  nuisance     text               -- low | medium | high (pollution / classified plant)
);

-- Multilingual vocabulary index (search keys, NOT translations of documents)
CREATE TABLE IF NOT EXISTS territory.labels (
  kind  text NOT NULL,            -- zone | place | activity | ban_category | lot_state | procedure_step | aid
  key   text NOT NULL,            -- code_zone, activity code, ...
  lang  text NOT NULL,            -- fr | ar | en | arabizi | tn
  text  text NOT NULL,
  PRIMARY KEY (kind, key, lang, text)
);
CREATE INDEX IF NOT EXISTS labels_trgm_idx ON territory.labels USING gin (lower(text) gin_trgm_ops);
