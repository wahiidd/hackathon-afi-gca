import { Injectable, computed, inject, signal } from '@angular/core';
import { FavoritesService } from './favorites.service';
import { normalize } from '../utils/text';
import { AuctionRow, DataPlatformService } from './data-platform.service';

export interface AuctionLot {
  id: string;
  lotNum: string;
  zoneName: string;
  governorate: string;
  zoneCode?: string;
  areaM2: number;
  status: 'Programmé' | 'En cours' | 'Terminé' | 'Annulé';
  startingPrice?: number | null;
  deadlineDate?: string | null;
  auctionDate?: string | null;
  photoUrl?: string | null;
  /** Champs des vraies enchères de l'AFI (flux public). */
  deposit?: number | null;
  pricePerM2?: number | null;
  endDate?: string | null;
}

export type SortOption = 'recent' | 'deadline' | 'area_asc' | 'area_desc' | 'price_asc';
export type DisplayCols = 3 | 4 | 6;
export type ViewMode = 'grid' | 'list';

@Injectable({ providedIn: 'root' })
export class AuctionsService {
  private readonly favoritesService = inject(FavoritesService);
  private readonly api = inject(DataPlatformService);

  /** 'afi' = vraies enchères (flux public de l'AFI via notre API) ; 'demo' = données d'exemple si l'API ne répond pas. */
  readonly source = signal<'loading' | 'afi' | 'demo'>('loading');
  readonly asOf = signal<string | null>(null);
  readonly filterTermine = signal(false);

  readonly searchTerm = signal('');
  readonly selectedGov = signal('');
  readonly selectedZone = signal('');
  readonly filterProgramme = signal(true);
  readonly filterEnCours = signal(true);

  readonly displayCols = signal<DisplayCols>(4);
  readonly sortBy = signal<SortOption>('recent');
  readonly viewMode = signal<ViewMode>('grid');

  readonly lots = signal<AuctionLot[]>([]);

  constructor() {
    this.api.auctions({ limit: 500 }).subscribe({
      next: (res) => {
        if (!res.data.length) { this.useDemo(); return; }
        this.lots.set(res.data.map(toLot));
        this.asOf.set(res.sources[0]?.last_success ?? null);
        this.source.set('afi');
      },
      error: () => this.useDemo(),
    });
  }

  private useDemo(): void {
    this.lots.set(this.generateInitialLots());
    this.source.set('demo');
  }

  readonly favoriteLotIds = signal<Set<string>>(new Set());

  readonly governorates = computed(() => {
    const set = new Set<string>();
    for (const lot of this.lots()) {
      if (lot.governorate) set.add(lot.governorate);
    }
    return Array.from(set).sort((a, b) => a.localeCompare(b, 'fr'));
  });

  readonly availableZones = computed(() => {
    const gov = this.selectedGov();
    const set = new Set<string>();
    for (const lot of this.lots()) {
      if (!gov || lot.governorate.toLowerCase() === gov.toLowerCase()) {
        set.add(lot.zoneName);
      }
    }
    return Array.from(set).sort((a, b) => a.localeCompare(b, 'fr'));
  });

  readonly filteredLots = computed(() => {
    const term = normalize(this.searchTerm());
    const gov = this.selectedGov().toLowerCase();
    const zone = this.selectedZone().toLowerCase();
    const prog = this.filterProgramme();
    const enc = this.filterEnCours();
    const term2 = this.filterTermine();
    const sort = this.sortBy();

    const result = this.lots().filter((lot) => {
      if (term) {
        const matchesLot = normalize(lot.lotNum).includes(term);
        const matchesZone = normalize(lot.zoneName).includes(term);
        const matchesGov = normalize(lot.governorate).includes(term);
        if (!matchesLot && !matchesZone && !matchesGov) return false;
      }
      if (gov && lot.governorate.toLowerCase() !== gov) return false;
      if (zone && lot.zoneName.toLowerCase() !== zone) return false;
      if (!prog && lot.status === 'Programmé') return false;
      if (!enc && lot.status === 'En cours') return false;
      if (!term2 && (lot.status === 'Terminé' || lot.status === 'Annulé')) return false;
      return true;
    });

    return result.sort((a, b) => {
      switch (sort) {
        case 'area_asc':
          return a.areaM2 - b.areaM2;
        case 'area_desc':
          return b.areaM2 - a.areaM2;
        case 'price_asc':
          return (a.startingPrice ?? 0) - (b.startingPrice ?? 0);
        case 'deadline':
          return (a.deadlineDate ?? '').localeCompare(b.deadlineDate ?? '');
        case 'recent':
        default:
          return 0; // Natural order
      }
    });
  });

  toggleFavorite(id: string): void {
    const current = new Set(this.favoriteLotIds());
    if (current.has(id)) {
      current.delete(id);
    } else {
      current.add(id);
    }
    this.favoriteLotIds.set(current);
  }

  isFavorite(id: string): boolean {
    return this.favoriteLotIds().has(id);
  }

  resetFilters(): void {
    this.searchTerm.set('');
    this.selectedGov.set('');
    this.selectedZone.set('');
    this.filterProgramme.set(true);
    this.filterEnCours.set(true);
    this.filterTermine.set(false);
  }

  private generateInitialLots(): AuctionLot[] {
    const initial: AuctionLot[] = [
      {
        id: 'lot-1',
        lotNum: 'CENTRE DE VIE',
        zoneName: 'JAMMEL',
        governorate: 'Monastir',
        areaM2: 16026,
        status: 'Programmé',
        photoUrl: null,
      },
      {
        id: 'lot-2',
        lotNum: 'A4',
        zoneName: 'Zriba 4 1 Tranche',
        governorate: 'Zaghouan',
        areaM2: 1570,
        status: 'Programmé',
        photoUrl: 'https://images.unsplash.com/photo-1500382017468-9049fed747ef?w=600&auto=format&fit=crop&q=80',
      },
      {
        id: 'lot-3',
        lotNum: 'A17',
        zoneName: 'Zriba 4 1 Tranche',
        governorate: 'Zaghouan',
        areaM2: 1260,
        status: 'Programmé',
        photoUrl: 'https://images.unsplash.com/photo-1586528116311-ad8dd3c8310d?w=600&auto=format&fit=crop&q=80',
      },
      {
        id: 'lot-4',
        lotNum: '29',
        zoneName: 'KALAAT EL ANDALOUS',
        governorate: 'Ariana',
        zoneCode: '930302',
        areaM2: 1384,
        status: 'Programmé',
        photoUrl: 'https://images.unsplash.com/photo-1542601906990-b4d3fb778b09?w=600&auto=format&fit=crop&q=80',
      },
      {
        id: 'lot-5',
        lotNum: '15',
        zoneName: 'Enfidha',
        governorate: 'Sousse',
        areaM2: 2686,
        status: 'Programmé',
        photoUrl: 'https://images.unsplash.com/photo-1513836279014-a89f7a76ae86?w=600&auto=format&fit=crop&q=80',
      },
      {
        id: 'lot-6',
        lotNum: 'B01',
        zoneName: 'Ghazela',
        governorate: 'Ariana',
        zoneCode: '930902',
        areaM2: 0,
        status: 'En cours',
        photoUrl: null,
      },
      {
        id: 'lot-7',
        lotNum: 'B02',
        zoneName: 'Ghazela',
        governorate: 'Ariana',
        zoneCode: '930902',
        areaM2: 0,
        status: 'En cours',
        photoUrl: null,
      },
      {
        id: 'lot-8',
        lotNum: '4',
        zoneName: 'Utique',
        governorate: 'Bizerte',
        zoneCode: '930918',
        areaM2: 12355,
        status: 'Programmé',
        photoUrl: 'https://images.unsplash.com/photo-1508873696983-2df5293cb32f?w=600&auto=format&fit=crop&q=80',
      },
      {
        id: 'lot-9',
        lotNum: '32',
        zoneName: 'KAIROUAN II',
        governorate: 'Kairouan',
        zoneCode: '931402',
        areaM2: 3581,
        status: 'Programmé',
        photoUrl: 'https://images.unsplash.com/photo-1587293852726-70cdb56c2866?w=600&auto=format&fit=crop&q=80',
      },
      {
        id: 'lot-10',
        lotNum: '13',
        zoneName: 'EL AGBA',
        governorate: 'Tunis',
        areaM2: 11166,
        status: 'Programmé',
        photoUrl: 'https://images.unsplash.com/photo-1509316975850-ff9c5deb0cd9?w=600&auto=format&fit=crop&q=80',
      },
      {
        id: 'lot-11',
        lotNum: '12',
        zoneName: 'EL AGBA',
        governorate: 'Tunis',
        areaM2: 12021,
        status: 'Programmé',
        photoUrl: 'https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=600&auto=format&fit=crop&q=80',
      },
      {
        id: 'lot-12',
        lotNum: '49',
        zoneName: 'Tozeur Kastilia',
        governorate: 'Tozeur',
        zoneCode: '932114',
        areaM2: 1078,
        status: 'Programmé',
        photoUrl: 'https://images.unsplash.com/photo-1528722828814-77b9b83aafb2?w=600&auto=format&fit=crop&q=80',
      },
      {
        id: 'lot-13',
        lotNum: '21',
        zoneName: 'KALAAT EL ANDALOUS',
        governorate: 'Ariana',
        zoneCode: '930302',
        areaM2: 2595,
        status: 'Programmé',
        photoUrl: 'https://images.unsplash.com/photo-1469854523086-cc02fe5d8800?w=600&auto=format&fit=crop&q=80',
      },
      {
        id: 'lot-14',
        lotNum: '9',
        zoneName: 'El Golaa',
        governorate: 'Kebili',
        zoneCode: '932117',
        areaM2: 2510,
        status: 'Programmé',
        photoUrl: 'https://images.unsplash.com/photo-1509316975850-ff9c5deb0cd9?w=600&auto=format&fit=crop&q=80',
      },
      {
        id: 'lot-15',
        lotNum: '8',
        zoneName: 'El Golaa',
        governorate: 'Kebili',
        zoneCode: '932117',
        areaM2: 2510,
        status: 'Programmé',
        photoUrl: 'https://images.unsplash.com/photo-1500382017468-9049fed747ef?w=600&auto=format&fit=crop&q=80',
      },
      {
        id: 'lot-16',
        lotNum: '11',
        zoneName: 'El Golaa',
        governorate: 'Kebili',
        zoneCode: '932117',
        areaM2: 2555,
        status: 'Programmé',
        photoUrl: 'https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=600&auto=format&fit=crop&q=80',
      },
    ];

    const photosPool = [
      'https://images.unsplash.com/photo-1500382017468-9049fed747ef?w=600&auto=format&fit=crop&q=80',
      'https://images.unsplash.com/photo-1586528116311-ad8dd3c8310d?w=600&auto=format&fit=crop&q=80',
      'https://images.unsplash.com/photo-1542601906990-b4d3fb778b09?w=600&auto=format&fit=crop&q=80',
      'https://images.unsplash.com/photo-1513836279014-a89f7a76ae86?w=600&auto=format&fit=crop&q=80',
      'https://images.unsplash.com/photo-1508873696983-2df5293cb32f?w=600&auto=format&fit=crop&q=80',
      'https://images.unsplash.com/photo-1587293852726-70cdb56c2866?w=600&auto=format&fit=crop&q=80',
      'https://images.unsplash.com/photo-1509316975850-ff9c5deb0cd9?w=600&auto=format&fit=crop&q=80',
      'https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=600&auto=format&fit=crop&q=80',
      'https://images.unsplash.com/photo-1528722828814-77b9b83aafb2?w=600&auto=format&fit=crop&q=80',
      'https://images.unsplash.com/photo-1469854523086-cc02fe5d8800?w=600&auto=format&fit=crop&q=80',
      null,
    ];

    const zonesData = [
      { name: 'ARIANA AEROPORT', gov: 'Ariana', code: '930301' },
      { name: 'KALAAT EL ANDALOUS', gov: 'Ariana', code: '930302' },
      { name: 'Beja Bouteffaha', gov: 'Beja', code: '930501' },
      { name: 'BEJA NORD', gov: 'Beja', code: '930502' },
      { name: 'BEJA Route AMDOUNE', gov: 'Beja', code: '930503' },
      { name: 'BEJA Route TABARKA Extention', gov: 'Beja', code: '930504' },
      { name: 'Mghira 1', gov: 'Ben Arous', code: '930207' },
      { name: 'Mghira 2', gov: 'Ben Arous', code: '930208' },
      { name: 'Mghira 3', gov: 'Ben Arous', code: '930209' },
      { name: 'Utique', gov: 'Bizerte', code: '930918' },
      { name: 'Menzel Bourguiba', gov: 'Bizerte', code: '930919' },
      { name: 'Gabes Ouest', gov: 'Gabes', code: '931101' },
      { name: 'Gafsa Nord', gov: 'Gafsa', code: '931201' },
      { name: 'Jendouba Oued Zerga', gov: 'Jendouba', code: '931302' },
      { name: 'KAIROUAN II', gov: 'Kairouan', code: '931402' },
      { name: 'Sbikha 1', gov: 'Kairouan', code: '932107' },
      { name: 'Kasserine', gov: 'Kasserine', code: '931301' },
      { name: 'Sbeitla', gov: 'Kasserine', code: '932108' },
      { name: 'El Golaa', gov: 'Kebili', code: '932117' },
      { name: 'Staftimi', gov: 'Kebili', code: '932128' },
      { name: 'Le Kef Extension', gov: 'Le Kef', code: '931804' },
      { name: 'Oued Rmal', gov: 'Le Kef', code: '9318300' },
      { name: 'Mahdia Rejiche', gov: 'Mahdia', code: '931901' },
      { name: 'El Agba', gov: 'Tunis', code: '930101' },
      { name: 'Soliman', gov: 'Nabeul', code: '930506' },
      { name: 'Beni Khalled', gov: 'Nabeul', code: '931208' },
      { name: 'Korba', gov: 'Nabeul', code: '932112' },
      { name: 'Zriba 4 1 Tranche', gov: 'Zaghouan', code: '930201' },
      { name: 'JAMMEL', gov: 'Monastir', code: '931902' },
      { name: 'Tozeur Kastilia', gov: 'Tozeur', code: '932114' },
      { name: 'Sidi Bouzid Lassouda', gov: 'Sidi Bouzid', code: '931900' },
      { name: 'Jelma', gov: 'Sidi Bouzid', code: '931897' },
      { name: 'El Krib', gov: 'Siliana', code: '931803' },
    ];

    const areas = [1200, 1500, 1850, 2200, 2500, 3100, 3800, 4500, 5200, 6800, 8500, 10200, 14500, 18000, 0];

    // Total should be exactly 108 lots
    let count = initial.length;
    let idx = 0;
    while (count < 108) {
      const z = zonesData[idx % zonesData.length];
      const photo = photosPool[count % photosPool.length];
      const area = areas[count % areas.length];
      const status: 'Programmé' | 'En cours' = count % 5 === 0 ? 'En cours' : 'Programmé';
      const lotNum = count % 4 === 0 ? `Lot ${Math.floor(count / 2) + 1}` : `${count + 1}`;

      initial.push({
        id: `lot-${count + 1}`,
        lotNum: lotNum,
        zoneName: z.name,
        governorate: z.gov,
        zoneCode: z.code,
        areaM2: area,
        status: status,
        photoUrl: photo,
      });

      count++;
      idx++;
    }

    return initial;
  }
}


// ---------------------------------------------------------------------------------------------------------------
const STATUS: Record<string, AuctionLot['status']> = { a_venir: 'Programmé', en_cours: 'En cours', terminee: 'Terminé', annulee: 'Annulé' };

function toLot(r: AuctionRow): AuctionLot {
  return {
    id: `lot-${r.lot_id}`,
    lotNum: r.lot_num,
    zoneName: r.zone_name_fr ?? r.code_zone,
    governorate: r.governorate_fr ?? '',
    zoneCode: r.code_zone,
    areaM2: Number(r.area_m2) || 0,
    status: STATUS[r.status_display ?? ''] ?? 'Programmé',
    startingPrice: r.reserve_price != null ? Number(r.reserve_price) : null,
    pricePerM2: r.opening_price_m2 != null ? Number(r.opening_price_m2) : null,
    deposit: r.deposit != null ? Number(r.deposit) : null,
    deadlineDate: day(r.deposit_deadline),
    auctionDate: day(r.start_date),
    endDate: day(r.end_date),
    photoUrl: satelliteThumb(r.lat, r.lon),
  };
}

function day(iso: string | null): string | null {
  return iso ? new Date(iso).toLocaleDateString('fr-FR', { day: '2-digit', month: 'short', year: 'numeric' }) : null;
}

/** Vue satellite du vrai lot (tuile Esri au niveau 17, centrée sur le lot) à la place d'une photo d'illustration. */
function satelliteThumb(lat?: number | null, lon?: number | null): string | null {
  if (lat == null || lon == null) return null;
  const z = 17;
  const n = 2 ** z;
  const x = Math.floor(((lon + 180) / 360) * n);
  const r = (lat * Math.PI) / 180;
  const y = Math.floor(((1 - Math.log(Math.tan(r) + 1 / Math.cos(r)) / Math.PI) / 2) * n);
  return `https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/${z}/${y}/${x}`;
}
