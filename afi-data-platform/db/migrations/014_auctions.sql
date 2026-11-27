-- Ventes aux enchères publiées par l'AFI sur sa carte publique (https://carte.afi.nat.tn/encheres).
-- Source : le flux public /encheres-data, lu sans connexion (aucune donnée personnelle).
-- Chaque ligne est un lot annoncé en vente aux enchères, relié à nos lots par lot_id et (code_zone, lot_num).
-- Un lot « à venir » peut être annoncé sans vente programmée : auction_id, prix et dates sont alors vides.

CREATE TABLE IF NOT EXISTS territory.auctions (
  lot_id             integer PRIMARY KEY,           -- = territory.public_lots.lot_id
  auction_id         integer,                       -- identifiant de la vente chez l'AFI (vide si pas encore programmée)
  code_zone          text NOT NULL,
  lot_num            text NOT NULL,
  zone_name_fr       text,
  zone_name_ar       text,
  governorate_fr     text,
  governorate_ar     text,
  area_m2            numeric,
  opening_price_m2   numeric,                       -- prix d'ouverture au m² (TND)
  reserve_price      numeric,                       -- mise à prix (TND)
  deposit            numeric,                       -- garantie à déposer (TND)
  total_amount       numeric,                       -- montant total publié (TND), s'il existe
  deposit_required   boolean,
  start_date         timestamptz,
  end_date           timestamptz,
  deposit_deadline   timestamptz,
  bid_opening_date   timestamptz,                   -- « date_btte » du flux
  status             text,                          -- active / annulee
  status_display     text,                          -- a_venir / en_cours / terminee / annulee
  source_id          text NOT NULL DEFAULT 'afi_auctions',
  fetched_at         timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS auctions_zone_idx ON territory.auctions (code_zone, lot_num);
CREATE INDEX IF NOT EXISTS auctions_status_idx ON territory.auctions (status_display);

COMMENT ON TABLE territory.auctions IS
  'Lots mis aux enchères par l''AFI (flux public de carte.afi.nat.tn). Montants publiés par l''AFI : à citer avec la date, jamais à promettre.';

GRANT SELECT ON territory.auctions TO afifa_ro;
