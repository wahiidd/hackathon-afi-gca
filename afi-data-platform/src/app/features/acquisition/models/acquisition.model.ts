/**
 * Modèle de données unique de la demande d'acquisition.
 * Le formulaire en étapes ET l'assistant conversationnel (Afifa / Afifa) lisent et écrivent ce même dossier.
 */
export type ApplicantType = 'physique' | 'morale';

export interface Applicant {
  type: ApplicantType | '';
  // Personne physique
  lastName: string;
  firstName: string;
  cin: string;
  cinDate: string;
  address: string;
  governorate: string;
  phone: string;
  email: string;
  // Personne morale
  companyName: string;
  legalForm: string;
  taxId: string;
  rne: string;
  hqAddress: string;
  repLastName: string;
  repFirstName: string;
  repCin: string;
  repCinDate: string;
  companyPhone: string;
  companyEmail: string;
}

/** Lot retenu : toutes les valeurs viennent de la plateforme de données (export AFI + carte officielle). */
export interface SelectedLot {
  governorate: string;
  codeZone: string;
  zoneName: string;
  lotNum: string;
  areaM2: number | null;
  priceM2: number | null;
  /** Prix de la zone × surface : indicatif, jamais un prix officiel du lot. */
  indicativePrice: number | null;
  available: boolean;
  atAuction: boolean;
  regionalDev: boolean;
  lat: number | null;
  lon: number | null;
}

export type ProjectNature = 'industriel' | 'artisanal' | 'petits_metiers' | 'investissement' | 'autre' | '';
export type InfraNeed = 'eau' | 'electricite' | 'gaz' | 'assainissement' | 'internet' | 'route' | 'autre';

export interface ProjectInfo {
  name: string;
  nature: ProjectNature;
  sector: string;
  mainActivity: string;
  description: string;
  objectives: string;
  requiredArea: number | null;
  budget: number | null;
  fundingSource: string;
  directJobs: number | null;
  indirectJobs: number | null;
  startDate: string;
  infra: InfraNeed[];
  infraOther: string;
}

/** Procédure : déduite du lot (vente directe s'il est disponible, enchère s'il est publié aux enchères). */
export type AcquisitionType = 'directe' | 'enchere' | '';

export interface FinanceInfo {
  acquisitionBudget: number | null;
  fundingMode: string;
  financialCapacity: string;
  acquisitionType: AcquisitionType;
}

export type DocType = 'cin' | 'rne' | 'cin_rep' | 'description' | 'faisabilite' | 'financement' | 'complementaire';

export interface RequestDocument {
  type: DocType;
  fileName: string;
  size: number;
  mime: string;
  uploadedAt: string;
}

export type RequestStatus = 'brouillon' | 'soumise' | 'en_attente' | 'en_etude' | 'complements' | 'acceptee' | 'refusee' | 'cloturee';

export const STATUS_LABELS: Record<RequestStatus, string> = {
  brouillon: 'Brouillon',
  soumise: 'Soumise',
  en_attente: 'En attente de traitement',
  en_etude: 'En cours d’étude',
  complements: 'Documents complémentaires demandés',
  acceptee: 'Acceptée',
  refusee: 'Refusée',
  cloturee: 'Clôturée',
};

export interface AcquisitionDraft {
  id: string;
  step: number;
  applicant: Applicant;
  lot: SelectedLot | null;
  project: ProjectInfo;
  finance: FinanceInfo;
  documents: RequestDocument[];
  consentAccuracy: boolean;
  consentTerms: boolean;
  updatedAt: string;
}

/** Demande envoyée. Les pièces et les numéros d'identité ne sont jamais conservés dans le navigateur. */
export interface AcquisitionRequest {
  reference: string;
  submittedAt: string;
  status: RequestStatus;
  history: Array<{ status: RequestStatus; at: string }>;
  applicantName: string;
  applicantType: ApplicantType;
  lot: SelectedLot;
  projectName: string;
  acquisitionType: AcquisitionType;
  documents: Array<{ type: DocType; fileName: string }>;
  /** Motif communiqué par l’AFI (refus, compléments). */
  motif?: string | null;
}

export const STEPS = [
  'Demandeur',
  'Terrain',
  'Projet',
  'Financement',
  'Documents',
  'Vérification',
] as const;

export const DOC_LABELS: Record<DocType, string> = {
  cin: 'Copie de la CIN',
  rne: 'Extrait du RNE',
  cin_rep: 'Copie de la CIN du représentant légal',
  description: 'Description du projet',
  faisabilite: 'Étude de faisabilité',
  financement: 'Justificatif de financement',
  complementaire: 'Documents administratifs complémentaires',
};

export const NATURE_LABELS: Record<Exclude<ProjectNature, ''>, string> = {
  industriel: 'Projet industriel',
  artisanal: 'Projet artisanal',
  petits_metiers: 'Petits métiers',
  investissement: 'Projet d’investissement',
  autre: 'Autre',
};

export const INFRA_LABELS: Record<InfraNeed, string> = {
  eau: 'Eau potable',
  electricite: 'Électricité',
  gaz: 'Gaz',
  assainissement: 'Assainissement',
  internet: 'Connexion Internet',
  route: 'Accès routier',
  autre: 'Autres besoins',
};

export const LEGAL_FORMS = ['SARL', 'SUARL', 'SA', 'SAS', 'SNC', 'Autre'];

export function emptyDraft(): AcquisitionDraft {
  return {
    id: `BR-${Date.now().toString(36).toUpperCase()}`,
    step: 0,
    applicant: {
      type: '', lastName: '', firstName: '', cin: '', cinDate: '', address: '', governorate: '', phone: '', email: '',
      companyName: '', legalForm: '', taxId: '', rne: '', hqAddress: '', repLastName: '', repFirstName: '', repCin: '',
      repCinDate: '', companyPhone: '', companyEmail: '',
    },
    lot: null,
    project: {
      name: '', nature: '', sector: '', mainActivity: '', description: '', objectives: '', requiredArea: null, budget: null,
      fundingSource: '', directJobs: null, indirectJobs: null, startDate: '', infra: [], infraOther: '',
    },
    finance: { acquisitionBudget: null, fundingMode: '', financialCapacity: '', acquisitionType: '' },
    documents: [],
    consentAccuracy: false,
    consentTerms: false,
    updatedAt: new Date().toISOString(),
  };
}
