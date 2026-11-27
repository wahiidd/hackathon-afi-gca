/** Structure brute du fichier inventaire_afi_partiel.json (champs utilisés). */
export interface RawAmenity { nom?: string; valeur?: string | number | null; unite?: string | null }
export interface RawProximity { type?: string; distance?: number | null; unite?: string | null; lieu?: string | null; texte_distance?: string | null }
export interface ZoneDocument { titre?: string; url?: string | null; statut?: string }
export interface RawCurrentLot { numero?: string; details_fiche?: string | null }
export interface Measure { valeur?: number | null; unite?: string | null }
export interface HistoricLot { numero?: string; superficie?: Measure; prix_unitaire?: Measure }
export interface RawZone {
  code?: string; nom?: string; fiche_statut?: string; commodites?: RawAmenity[]; proximite?: RawProximity[];
  documents?: ZoneDocument[]; lots?: RawCurrentLot[]; correspondance_liste_ancienne_par_nom?: string | null;
}
export interface RawGovernorate<Z> { nom?: string; code?: string | null; zones?: Z[] }
export interface RawInventory {
  carte_actuelle: { gouvernorats: RawGovernorate<RawZone>[] };
  ancienne_liste?: { gouvernorats: RawGovernorate<{ nom?: string; lots?: HistoricLot[] }>[] };
}

export type FinancialZone = 0 | 1 | 2;
export type SaleType = 'all' | 'direct' | 'auction';

export interface RawZoneMapEntry {
  id: string;
  coordinates: [number, number];
  financialZone: FinancialZone;
  totalLots: number;
  availableLots: number;
  auctionLots: number;
}

export interface RawZoneMapData {
  source: string;
  retrievedAt: string;
  zones: RawZoneMapEntry[];
}

/** Modèle normalisé utilisé par l'application. */
export interface ZoneRecord {
  code: string;
  name: string;
  governorate: string;
  recordStatus: string;
  amenities: RawAmenity[];
  proximities: RawProximity[];
  documents: ZoneDocument[];
  currentLots: RawCurrentLot[];
  historicLots: HistoricLot[];
  mapData: RawZoneMapEntry;
}
