/* =====================================================================
   Référentiel de règles FIXES (aucun calcul par IA) — d'après le cahier des charges AFI,
   décret n° 2014-1039 du 13 mars 2014 modifié notamment par le décret n° 2018-416.
   Toutes les valeurs sont à valider par l'administrateur juridique AFI avant mise en production.
   ===================================================================== */
import { addDays } from './rules';

export type SourceKind = 'reglementaire' | 'contractuel' | 'interne';
export const KIND_LABEL: Record<SourceKind, string> = { reglementaire: 'Réglementaire', contractuel: 'Contractuel', interne: 'Interne AFI' };
export type DayMode = 'calendaires' | 'ouvrables';

export interface DeadlineRule {
  id: string; article: string; phase: string; title: string;
  trigger: string;            // événement déclencheur
  days: number; altDays?: number; altLabel?: string;
  direction: 'apres' | 'avant'; // échéance après ou avant l'événement
  mode: DayMode; modeSure: boolean;
  kind: SourceKind; owner: string; note?: string;
}

export const DEADLINES: DeadlineRule[] = [
  { id: 'a51', article: 'Art. 51', phase: 'Passation', title: 'Invitation des membres de la commission d’achats spécifique', trigger: 'Date d’ouverture des offres', days: 3, direction: 'avant', mode: 'ouvrables', modeSure: true, kind: 'reglementaire', owner: 'Président de la commission d’achats spécifique', note: 'Au moins trois jours ouvrables avant l’ouverture. La séance d’ouverture se tient le jour de la date limite de réception des offres.' },
  { id: 'a58', article: 'Art. 58', phase: 'Passation', title: 'Convocation des membres de la commission d’ouverture des offres', trigger: 'Date d’ouverture des offres', days: 3, direction: 'avant', mode: 'calendaires', modeSure: false, kind: 'reglementaire', owner: 'Représentant de l’acheteur public', note: 'Au moins trois jours avant la date fixée pour l’ouverture.' },
  { id: 'a72', article: 'Art. 72', phase: 'Contrôle', title: 'Avis de la commission de contrôle sur le rapport d’évaluation', trigger: 'Réception d’un dossier COMPLET', days: 20, direction: 'apres', mode: 'calendaires', modeSure: false, kind: 'reglementaire', owner: 'Commission de contrôle des marchés compétente', note: 'Le délai court à partir d’un dossier complet, et non de la réception initiale.' },
  { id: 'eval', article: 'Note interne (à identifier)', phase: 'Passation', title: 'Rapport d’évaluation des offres', trigger: 'Date d’ouverture des offres', days: 15, direction: 'apres', mode: 'calendaires', modeSure: false, kind: 'interne', owner: 'Commission d’évaluation des offres', note: 'Délai INTERNE — ne doit pas être présenté comme un délai légal du décret tant que sa référence n’est pas confirmée.' },
  { id: 'a101t', article: 'Art. 101', phase: 'Exécution', title: 'Constatation et acceptation des décomptes provisoires de travaux', trigger: 'Remise du décompte provisoire', days: 8, direction: 'apres', mode: 'calendaires', modeSure: false, kind: 'reglementaire', owner: 'Direction technique / chef de projet' },
  { id: 'a101f', article: 'Art. 101', phase: 'Exécution', title: 'Constatation des prestations de fournitures et services', trigger: 'Date de livraison', days: 15, direction: 'apres', mode: 'calendaires', modeSure: false, kind: 'reglementaire', owner: 'Direction technique / service bénéficiaire' },
  { id: 'a102', article: 'Art. 102', phase: 'Paiement', title: 'Notification des motifs empêchant l’acompte ou le paiement pour solde', trigger: 'Date de constatation', days: 15, direction: 'apres', mode: 'calendaires', modeSure: false, kind: 'reglementaire', owner: 'Direction financière' },
  { id: 'a103m', article: 'Art. 103', phase: 'Paiement', title: 'Mandatement / émission de l’acte équivalent', trigger: 'Constatation des droits ou régularisation du dossier', days: 30, altDays: 45, altLabel: 'Cas particulier prévu par le texte (45 j)', direction: 'apres', mode: 'calendaires', modeSure: false, kind: 'reglementaire', owner: 'Ordonnateur / direction financière' },
  { id: 'a103p', article: 'Art. 103', phase: 'Paiement', title: 'Paiement par le comptable public ou l’agent habilité', trigger: 'Réception de l’ordre de paiement', days: 15, direction: 'apres', mode: 'calendaires', modeSure: false, kind: 'reglementaire', owner: 'Comptable public', note: 'Sous réserve de la présentation de toutes les pièces justificatives.' },
  { id: 'a104s', article: 'Art. 104', phase: 'Clôture', title: 'Soumission du règlement définitif à la commission de contrôle', trigger: 'Date de réception définitive', days: 90, direction: 'apres', mode: 'calendaires', modeSure: false, kind: 'reglementaire', owner: 'Service des marchés' },
  { id: 'a104e', article: 'Art. 104', phase: 'Clôture', title: 'Examen du règlement définitif par la commission', trigger: 'Réception de toutes les pièces et éclaircissements', days: 20, direction: 'apres', mode: 'calendaires', modeSure: false, kind: 'reglementaire', owner: 'Commission de contrôle compétente' },
];

/** Ajoute (ou retire) n jours, calendaires ou ouvrables (samedi/dimanche exclus ; jours fériés non intégrés). */
export function shiftDays(from: Date, n: number, mode: DayMode, dir: 'apres' | 'avant'): Date {
  const sign = dir === 'apres' ? 1 : -1;
  if (mode === 'calendaires') return addDays(from, sign * n);
  let d = new Date(from), left = n;
  while (left > 0) { d = addDays(d, sign); const w = d.getDay(); if (w !== 0 && w !== 6) left--; }
  return d;
}

/* ---------- Article 50 : fourchettes de la procédure simplifiée (valeur estimée TTC) ---------- */
export interface Art50Cat { id: string; label: string; min: number; max: number }
export const ART50: Art50Cat[] = [
  { id: 'travaux', label: 'Travaux', min: 200_000, max: 500_000 },
  { id: 'info', label: 'Études et fournitures de biens ou services — secteur informatique et TIC', min: 100_000, max: 200_000 },
  { id: 'fourn', label: 'Fournitures de biens ou services — autres secteurs', min: 100_000, max: 300_000 },
  { id: 'etudes', label: 'Études — autres secteurs', min: 50_000, max: 100_000 },
];
export type Art50Verdict = { level: 'below' | 'simplified' | 'above'; title: string; organ: string; articles: string; detail: string };
export function checkArt50(cat: Art50Cat, ttc: number): Art50Verdict {
  if (ttc < cat.min) return { level: 'below', title: 'En dessous de la fourchette de l’article 50', organ: 'À déterminer selon les règles des seuils inférieurs', articles: 'Art. 50 (seuil inférieur)', detail: 'Le montant est inférieur au seuil bas de la procédure simplifiée pour cette nature : vérifier les règles en vigueur pour les seuils inférieurs (version consolidée).' };
  if (ttc <= cat.max) return { level: 'simplified', title: 'Dans la fourchette de la procédure simplifiée', organ: 'Commission d’achats spécifique aux marchés à procédure simplifiée', articles: 'Art. 50 et 51', detail: 'Modalités fixées par l’acheteur public (art. 51), procédure écrite prévue par le manuel de procédures AFI, publicité selon l’art. 51 et délai raisonnable fixé par l’acheteur public.' };
  return { level: 'above', title: 'Au-dessus du plafond de la procédure simplifiée', organ: 'Commission d’ouverture des offres puis commission d’évaluation des offres', articles: 'Art. 52 et suivants (notamment art. 53)', detail: 'Appel à la concurrence : étapes et publicité selon l’art. 53 ; avis de la commission de contrôle compétente (art. 72).' };
}

/* ---------- Pénalités de retard : taux × montant × jours, plafonnées ---------- */
export interface PenaltyResult { brut: number; plafond: number; appliquee: number; plafonne: boolean; ratio: number }
export function computePenalty(amountDT: number, ratePctPerDay: number, days: number, capPct: number): PenaltyResult {
  const a = Math.max(0, amountDT || 0), r = Math.max(0, ratePctPerDay || 0), d = Math.max(0, Math.floor(days || 0)), c = Math.min(5, Math.max(0, capPct || 0));
  const brut = a * (r / 100) * d, plafond = a * c / 100, appliquee = Math.min(brut, plafond);
  return { brut, plafond, appliquee, plafonne: brut > plafond, ratio: plafond ? Math.min(100, brut / plafond * 100) : 0 };
}

/* ---------- Annuaire : le bon interlocuteur ---------- */
export interface Contact { id: string; domain: string; service: string; role: string; topics: string[]; phone: string; email: string }
export const CONTACTS: Contact[] = [
  { id: 'marches', domain: 'Passation', service: 'Service des marchés', role: 'Responsable du service des marchés', topics: ['Plan annuel de passation', 'Choix de la procédure', 'Dossiers d’appel d’offres', 'Publicité et TUNEPS'], phone: 'Poste 210', email: 'marches@afi.nat.tn' },
  { id: 'juridique', domain: 'Juridique', service: 'Service juridique', role: 'Administrateur juridique AFI', topics: ['Interprétation du décret 2014-1039', 'Conflits entre sources', 'Avenants et litiges', 'Mise à jour du référentiel'], phone: 'Poste 230', email: 'juridique@afi.nat.tn' },
  { id: 'commission', domain: 'Contrôle', service: 'Secrétariat permanent de la commission interne', role: 'Secrétaire permanent', topics: ['Transmission des dossiers', 'Réserves et avis', 'Calendrier des commissions'], phone: 'Poste 245', email: 'commission@afi.nat.tn' },
  { id: 'technique', domain: 'Exécution', service: 'Direction technique', role: 'Chef de projet / ingénieur de suivi', topics: ['Ordres de service', 'Avancement physique', 'Réceptions provisoire et définitive', 'Constatation des prestations'], phone: 'Poste 310', email: 'technique@afi.nat.tn' },
  { id: 'finance', domain: 'Paiement', service: 'Direction financière', role: 'Responsable des engagements et paiements', topics: ['Décomptes et mandatement', 'Garanties et cautions', 'Intérêts moratoires', 'Pénalités appliquées'], phone: 'Poste 410', email: 'finance@afi.nat.tn' },
  { id: 'dg', domain: 'Pilotage', service: 'Direction générale', role: 'Cellule de pilotage des projets', topics: ['Tableau de bord', 'Arbitrages', 'Décisions attendues'], phone: 'Poste 100', email: 'pilotage@afi.nat.tn' },
  { id: 'dsi', domain: 'Support', service: 'Direction informatique', role: 'Support applicatif AFIF', topics: ['Accès et habilitations', 'Connecteur TUNEPS (lecture seule)', 'Signaler une réponse erronée'], phone: 'Poste 500', email: 'support.afif@afi.nat.tn' },
];

