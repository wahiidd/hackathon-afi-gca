-- Données publiques de la carte officielle de l'AFI (https://carte.afi.nat.tn), lues sans connexion.
-- kind = 'markers' (marqueurs des zones visibles), 'indicators' (indicateurs d'une zone), 'lot_photos' (photos d'un lot).
-- On garde la réponse telle quelle (jsonb) avec sa date : l'API la renvoie en citant la source et la date.

CREATE TABLE IF NOT EXISTS territory.afi_carte_cache (
  kind        text NOT NULL,
  key         text NOT NULL,
  data        jsonb NOT NULL,
  source_id   text NOT NULL DEFAULT 'afi_carte',
  fetched_at  timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (kind, key)
);
COMMENT ON TABLE territory.afi_carte_cache IS
  'Réponses publiques de carte.afi.nat.tn (marqueurs, indicateurs de zone, photos de lot), sans champ propre à un compte connecté.';

GRANT SELECT ON territory.afi_carte_cache TO afifa_ro;
