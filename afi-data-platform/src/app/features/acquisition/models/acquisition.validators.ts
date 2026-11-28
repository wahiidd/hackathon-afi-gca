import { AbstractControl, ValidationErrors, ValidatorFn } from '@angular/forms';
import { AcquisitionDraft, DOC_LABELS, DocType } from './acquisition.model';

/**
 * Règles de validation partagées : les mêmes fonctions servent aux Reactive Forms du formulaire
 * et à l'assistant conversationnel, pour qu'une réponse acceptée par l'un le soit aussi par l'autre.
 */
export const isEmail = (v: string) => /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v.trim());
/** CIN tunisienne : 8 chiffres. */
export const isCin = (v: string) => /^\d{8}$/.test(v.trim());
/** Téléphone tunisien : 8 chiffres, avec ou sans +216 / 00216. */
export const isPhone = (v: string) => /^(\+?216|00216)?\s?[2-9]\d(\s?\d{3}){2}$/.test(v.trim().replace(/[.-]/g, ' ').replace(/\s+/g, ' '));
/** RNE : identifiant unique (7 chiffres + lettre, ex. 1234567A) ; on accepte aussi l'ancien format alphanumérique. */
export const isRne = (v: string) => /^[0-9A-Za-z]{7,12}$/.test(v.trim().replace(/[\s/-]/g, ''));
export const isPastDate = (v: string) => !!v && !Number.isNaN(Date.parse(v)) && Date.parse(v) <= Date.now();

export function fieldValidator(test: (v: string) => boolean, key: string): ValidatorFn {
  return (c: AbstractControl): ValidationErrors | null => {
    const v = String(c.value ?? '');
    return !v.trim() || test(v) ? null : { [key]: true };
  };
}

export const ERROR_MESSAGES: Record<string, string> = {
  required: 'Champ obligatoire.',
  email: 'Adresse e-mail invalide.',
  cin: 'La CIN doit contenir 8 chiffres.',
  phone: 'Numéro de téléphone invalide (8 chiffres, +216 facultatif).',
  rne: 'Identifiant RNE invalide.',
  pastDate: 'Date invalide (pas dans le futur).',
  min: 'Valeur trop petite.',
};

/** Pièces obligatoires selon le type de demandeur. */
export function requiredDocs(d: AcquisitionDraft): DocType[] {
  return d.applicant.type === 'morale' ? ['rne', 'cin_rep', 'description'] : ['cin', 'description'];
}

export function optionalDocs(d: AcquisitionDraft): DocType[] {
  return d.applicant.type === 'morale' ? ['faisabilite', 'financement', 'complementaire'] : ['faisabilite', 'financement'];
}

/** Liste des champs manquants ou invalides d'une étape (libellés français, traduits à l'affichage). */
export function stepErrors(d: AcquisitionDraft, step: number): string[] {
  const e: string[] = [];
  const need = (ok: boolean, label: string) => { if (!ok) e.push(label); };
  const a = d.applicant;
  switch (step) {
    case 0:
      need(!!a.type, 'Type de demandeur');
      if (a.type === 'physique') {
        need(!!a.lastName.trim(), 'Nom');
        need(!!a.firstName.trim(), 'Prénom');
        need(isCin(a.cin), 'Numéro de CIN');
        need(isPastDate(a.cinDate), 'Date de délivrance de la CIN');
        need(!!a.address.trim(), 'Adresse personnelle');
        need(!!a.governorate, 'Gouvernorat de résidence');
        need(isPhone(a.phone), 'Téléphone');
        need(isEmail(a.email), 'Adresse e-mail');
      } else if (a.type === 'morale') {
        need(!!a.companyName.trim(), 'Raison sociale');
        need(!!a.legalForm, 'Forme juridique');
        need(isRne(a.rne), 'Numéro RNE');
        need(!!a.hqAddress.trim(), 'Adresse du siège social');
        need(!!a.repLastName.trim() && !!a.repFirstName.trim(), 'Représentant légal');
        need(isCin(a.repCin), 'CIN du représentant légal');
        need(isPastDate(a.repCinDate), 'Date de délivrance de la CIN');
        need(isPhone(a.companyPhone), 'Téléphone de l’entreprise');
        need(isEmail(a.companyEmail), 'E-mail professionnel');
      }
      break;
    case 1:
      need(!!d.lot, 'Lot');
      if (d.lot) need(d.lot.available || d.lot.atAuction, 'Lot disponible');
      break;
    case 2: {
      const p = d.project;
      need(!!p.name.trim(), 'Nom du projet');
      need(!!p.nature, 'Nature du projet');
      need(!!p.sector.trim(), 'Secteur d’activité');
      need(!!p.mainActivity.trim(), 'Activité principale');
      need(p.description.trim().length >= 30, 'Description détaillée (30 caractères minimum)');
      need((p.directJobs ?? -1) >= 0, 'Emplois directs prévus');
      need(!!p.startDate, 'Date prévisionnelle de démarrage');
      break;
    }
    case 3:
      need((d.finance.acquisitionBudget ?? 0) > 0, 'Budget total prévu pour l’acquisition');
      need(!!d.finance.fundingMode, 'Mode de financement');
      need(!!d.finance.acquisitionType, 'Type d’acquisition');
      break;
    case 4:
      for (const t of requiredDocs(d)) need(d.documents.some((x) => x.type === t), DOC_LABELS[t]);
      break;
    case 5:
      need(d.consentAccuracy, 'Confirmation de l’exactitude des informations');
      need(d.consentTerms, 'Acceptation des conditions');
      break;
  }
  return e;
}
