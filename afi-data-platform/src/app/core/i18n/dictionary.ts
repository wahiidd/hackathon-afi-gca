export type Lang = 'fr' | 'en' | 'ar';

const fr = {
  back: '← Retour', home: 'Accueil', auctions: 'Enchères', login: 'Connexion',
  tabZones: 'Zones industrielles', tabFavorites: 'Favoris', myFavorites: 'Mes favoris', searchTitle: 'Recherche zone industrielle',
  governorate: 'Gouvernorat', industrialZone: 'Zone industrielle', reset: 'Réinitialiser', filter: 'Filtrer',
  zoneFound: 'zone trouvée', zonesFound: 'zones trouvées', loading: 'Chargement des zones…',
  advanced: 'Filtres avancés', refine: 'Affinez votre recherche', price: 'Prix (DT/m²)', area: 'Superficie (m²)', financial: 'Avantages financiers',
  saleType: 'Type de vente :', saleAll: 'Tout', saleDirect: 'Vente directe', saleAuction: 'Enchères', amenities: 'Commodités', transport: 'Transport',
  seeMore: 'Voir plus', hideFilters: 'Masquer les filtres', legend: 'Légende',
  rights: 'Tous droits réservés.', legalNotice: 'Mentions légales', contact: 'Contact',
};

export type I18nKey = keyof typeof fr;

const en: Record<I18nKey, string> = {
  back: '← Back', home: 'Home', auctions: 'Auctions', login: 'Log in',
  tabZones: 'Industrial zones', tabFavorites: 'Favourites', myFavorites: 'My favourites', searchTitle: 'Industrial zone search',
  governorate: 'Governorate', industrialZone: 'Industrial zone', reset: 'Reset', filter: 'Filter',
  zoneFound: 'zone found', zonesFound: 'zones found', loading: 'Loading zones…',
  advanced: 'Advanced filters', refine: 'Refine your search', price: 'Price (TND/m²)', area: 'Area (m²)', financial: 'Financial incentives',
  saleType: 'Type of sale:', saleAll: 'All', saleDirect: 'Direct sale', saleAuction: 'Auctions', amenities: 'Amenities', transport: 'Transport',
  seeMore: 'See more', hideFilters: 'Hide filters', legend: 'Legend',
  rights: 'All rights reserved.', legalNotice: 'Legal notice', contact: 'Contact',
};

const ar: Record<I18nKey, string> = {
  back: 'رجوع ←', home: 'الرئيسية', auctions: 'المزادات', login: 'تسجيل الدخول',
  tabZones: 'المناطق الصناعية', tabFavorites: 'المفضلة', myFavorites: 'مفضلتي', searchTitle: 'البحث عن منطقة صناعية',
  governorate: 'الولاية', industrialZone: 'المنطقة الصناعية', reset: 'إعادة تعيين', filter: 'تصفية',
  zoneFound: 'منطقة', zonesFound: 'مناطق', loading: 'جارٍ تحميل المناطق…',
  advanced: 'مرشحات متقدمة', refine: 'دقّق بحثك', price: 'السعر (د.ت/م²)', area: 'المساحة (م²)', financial: 'الامتيازات المالية',
  saleType: 'نوع البيع :', saleAll: 'الكل', saleDirect: 'بيع مباشر', saleAuction: 'مزايدة', amenities: 'المرافق', transport: 'النقل',
  seeMore: 'المزيد', hideFilters: 'إخفاء المرشحات', legend: 'دليل الخريطة',
  rights: 'جميع الحقوق محفوظة.', legalNotice: 'إشعار قانوني', contact: 'اتصل بنا',
};

export const DICTIONARY: Record<Lang, Record<I18nKey, string>> = { fr, en, ar };
