import { Injectable, inject, signal } from '@angular/core';
import { I18nService } from '../../../core/services/i18n.service';
import { normalize } from '../../../core/utils/text';
import { AcquisitionDraft, NATURE_LABELS, ProjectNature } from '../models/acquisition.model';
import { isEmail, isPhone } from '../models/acquisition.validators';
import { AcquisitionService, ZoneData, ZoneLot, ZoneOption } from './acquisition.service';

/**
 * Parcours conversationnel de la demande d'acquisition (sans modèle de langage : dialogue guidé).
 * Il ne garde AUCUNE donnée à lui : chaque réponse est écrite dans le dossier partagé (AcquisitionService),
 * le même que celui du formulaire. La question suivante est toujours la première information encore manquante,
 * donc une information déjà donnée (ici ou dans le formulaire) n'est jamais redemandée.
 */
export interface AssistantReply { texts: string[]; chips?: string[]; openForm?: boolean }

interface Question {
  key: string;
  done: (d: AcquisitionDraft) => boolean;
  ask: () => AssistantReply | Promise<AssistantReply>;
  /** Renvoie un message d'erreur si la réponse n'est pas comprise, sinon null. */
  answer: (text: string) => string | null | Promise<string | null>;
  clear: () => void;
  why: string;
}

const YES = ['oui', 'yes', 'ok', 'd accord', 'daccord', 'nعم', 'نعم', 'ouais', 'continuer', 'je continue', 'valider', 'c est bon'];
const GLOSSARY: Array<[RegExp, string]> = [
  [/\brne\b|registre/, 'Le RNE (Registre national des entreprises) attribue à chaque société un identifiant unique. Un extrait récent du RNE prouve l’existence légale de l’entreprise.'],
  [/\bcin\b|carte d.identite/, 'La CIN est la carte d’identité nationale (8 chiffres). Pour une entreprise, on demande celle du représentant légal.'],
  [/fiscal|matricule/, 'Le matricule fiscal identifie l’entreprise auprès de l’administration fiscale. Il est facultatif ici si le RNE suffit.'],
  [/forme juridique|sarl|suarl/, 'La forme juridique est le statut de la société : SARL, SUARL, SA, SAS…'],
  [/faisabilit/, 'L’étude de faisabilité décrit le marché, le procédé, les investissements et la rentabilité du projet. Elle peut être demandée par la commission.'],
  [/developpement regional|avantage/, 'Certaines zones sont classées de développement régional : des avantages peuvent s’appliquer. Les taux et conditions sont confirmés par l’AFI, je ne les applique pas moi-même.'],
  [/enchere/, 'Certains lots sont vendus aux enchères par l’AFI : il faut déposer une garantie avant la date limite. Les lots concernés sont signalés « Aux enchères ».'],
  [/prix|cout|tarif/, 'Je n’affiche que le prix au m² publié pour la zone. Le prix total est une estimation (prix de la zone × surface) ; seul l’AFI fixe le prix de vente.'],
];

@Injectable({ providedIn: 'root' })
export class AcquisitionAssistantService {
  private readonly acq = inject(AcquisitionService);
  private readonly i18n = inject(I18nService);

  readonly active = signal(false);
  /** Terrain en cours de choix (pas encore dans le dossier tant que le lot n'est pas confirmé). */
  private gov = '';
  private zone: ZoneOption | null = null;
  private zoneData: ZoneData | null = null;
  private candidate: ZoneLot | null = null;
  private current: Question | null = null;
  private answered: Question[] = [];

  private readonly tr = (t: string, p?: Record<string, string | number | null | undefined>) => this.i18n.tr(t, p);

  /** Détection d'une demande d'acquisition dans un message libre. */
  wantsToAcquire(text: string): boolean {
    const t = normalize(text);
    return /acqu|acheter|achat|demande d.?acquisition|obtenir un (terrain|lot)|buy|purchase|اقتناء|شراء/.test(t)
      && !/procedure|comment se deroule/.test(t)
      // une question (« Comment acheter un lot ? », « Quel prix pour acquérir… ? ») va à Afifa, pas au formulaire
      && !/\?|؟|\bcomment\b|\bquel(le)?s?\b|\bcombien\b|\bhow\b|\bwhat\b|كيف|kifech|kifach/.test(t);
  }

  async start(): Promise<AssistantReply> {
    this.active.set(true);
    const d = this.acq.draft();
    const intro: string[] = this.acq.started()
      ? [this.tr('Je reprends votre demande en cours. Voici ce que je sais déjà :'), this.summary(d)]
      : [this.tr('Avec plaisir ! Je vais vous aider à préparer votre demande d’acquisition, étape par étape.'),
         this.tr('Vous pouvez à tout moment écrire « retour » pour corriger, « pourquoi » pour comprendre une question, ou ouvrir le formulaire complet.')];
    const next = await this.next();
    return { ...next, texts: [...intro, ...next.texts] };
  }

  stop(): void { this.active.set(false); this.current = null; }

  async reply(text: string): Promise<AssistantReply> {
    const t = normalize(text);
    if (/^(stop|annuler|quitter|cancel)\b/.test(t)) {
      this.stop();
      return { texts: [this.tr('D’accord, j’arrête ici. Votre brouillon est conservé : vous pourrez le reprendre dans le formulaire ou avec moi.')], chips: ['Ouvrir le formulaire'] };
    }
    const short = t.length < 40;
    if (short && /formulaire|form\b|استمارة/.test(t)) return this.handOff();
    if (/^(retour|corriger|modifier|revenir|back)\b/.test(t)) return this.back();
    if (short && /pourquoi|why|لماذا/.test(t) && this.current) {
      const again = await this.current.ask();
      return { texts: [this.tr(this.current.why), ...again.texts], chips: again.chips };
    }
    const term = t.length < 80 && GLOSSARY.find(([re]) => re.test(t) && /(c.est quoi|qu.est.ce|explique|signifie|what is|\?)/.test(t));
    if (term) {
      const again = this.current ? await this.current.ask() : { texts: [] as string[] };
      return { texts: [this.tr(term[1]), ...again.texts], chips: again.chips };
    }

    // La réponse va toujours à la première information manquante : l'état du dossier fait foi.
    const q = this.pending()[0];
    if (!q) return this.handOff();
    const err = await q.answer(text);
    if (err) {
      const again = await this.next();
      return { texts: [this.tr(err), ...again.texts], chips: again.chips };
    }
    if (q.done(this.acq.draft())) this.answered.push(q);
    return this.next();
  }

  // ------------------------------------------------------------------ enchaînement
  private async next(): Promise<AssistantReply> {
    const q = this.pending()[0];
    this.current = q ?? null;
    if (!q) return this.handOff();
    return q.ask();
  }

  private pending(): Question[] {
    const d = this.acq.draft();
    return this.questions().filter((q) => !q.done(d));
  }

  private async back(): Promise<AssistantReply> {
    const last = this.answered.pop();
    if (!last) {
      const again = this.current ? await this.current.ask() : await this.next();
      return { texts: [this.tr('Il n’y a rien à corriger pour l’instant.'), ...again.texts], chips: again.chips };
    }
    last.clear();
    this.current = last;
    const again = await last.ask();
    return { texts: [this.tr('Pas de souci, corrigeons cela.'), ...again.texts], chips: again.chips };
  }

  private handOff(): AssistantReply {
    const step = this.acq.firstIncompleteStep();
    const missing = [0, 1, 2, 3, 4].flatMap((s) => this.acq.errors(s)).slice(0, 6).map((e) => this.tr(e));
    return {
      texts: [
        this.tr('Votre dossier est prérempli avec tout ce que vous m’avez dit :'),
        this.summary(this.acq.draft()),
        missing.length
          ? this.tr('Il reste à compléter dans le formulaire : {m}. Les pièces justificatives se déposent uniquement dans le formulaire.', { m: missing.join(', ') })
          : this.tr('Tout est prêt : il ne reste qu’à vérifier et envoyer la demande.'),
      ],
      chips: ['Ouvrir le formulaire'],
      openForm: step >= 0,
    };
  }

  private summary(d: AcquisitionDraft): string {
    const a = d.applicant;
    const lines: string[] = [];
    if (a.type) lines.push('• ' + this.tr(a.type === 'morale' ? 'Entreprise' : 'Personne physique') + (a.companyName ? ` : ${a.companyName}` : a.lastName ? ` : ${a.firstName} ${a.lastName}` : ''));
    if (d.lot) lines.push('• ' + this.tr('Lot {n}', { n: d.lot.lotNum }) + ` · ${d.lot.zoneName} (${d.lot.governorate})` + (d.lot.areaM2 ? ` · ${this.num(d.lot.areaM2)} m²` : ''));
    if (d.project.name) lines.push('• ' + this.tr('Projet') + ` : ${d.project.name}` + (d.project.sector ? ` (${d.project.sector})` : ''));
    if (d.project.directJobs != null) lines.push('• ' + this.tr('{n} emplois directs', { n: d.project.directJobs }));
    return lines.join('\n') || this.tr('(rien pour l’instant)');
  }

  private topGovernorates(): string[] {
    return this.acq.governorates()
      .map((g) => ({ g, n: this.acq.zonesOf(g).reduce((s, z) => s + z.available, 0) }))
      .filter((x) => x.n > 0).sort((a, b) => b.n - a.n).slice(0, 8).map((x) => x.g);
  }

  private num(n: number): string { return new Intl.NumberFormat('fr-FR').format(n); }

  private lotLine(l: ZoneLot): string {
    const price = l.indicativePrice ? `≈ ${this.num(l.indicativePrice)} ${this.tr('TND')}` : this.tr('prix non publié');
    const st = l.atAuction ? ` · ${this.tr('aux enchères')}` : '';
    return `• ${this.tr('Lot {n}', { n: l.lotNum })} — ${l.areaM2 ? this.num(l.areaM2) + ' m²' : '—'} — ${price}${st}`;
  }

  // ------------------------------------------------------------------ questions
  private questions(): Question[] {
    const acq = this.acq;
    const text = (key: string, label: string, get: (d: AcquisitionDraft) => string, set: (v: string) => void, why: string,
      check?: (v: string) => string | null, chips?: string[]): Question => ({
      key, why, done: (d) => !!get(d).trim(),
      ask: () => ({ texts: [this.tr(label)], chips }),
      answer: (v) => { const e = check?.(v.trim()) ?? null; if (!e) set(v.trim()); return e; },
      clear: () => set(''),
    });

    const q: Question[] = [
      {
        key: 'type', why: 'Les pièces demandées ne sont pas les mêmes pour un particulier et pour une société.',
        done: (d) => !!d.applicant.type,
        ask: () => ({ texts: [this.tr('Êtes-vous une personne physique ou représentez-vous une entreprise ?')], chips: ['Personne physique', 'Entreprise'] }),
        answer: (v) => {
          const t = normalize(v);
          if (/entreprise|societe|morale|company|sarl|suarl|\bsa\b|شركة|مؤسسة/.test(t)) { acq.patchApplicant({ type: 'morale' }); return null; }
          if (/physique|particulier|personne|moi|individu|individual|person|شخص/.test(t)) { acq.patchApplicant({ type: 'physique' }); return null; }
          return 'Je n’ai pas compris : personne physique ou entreprise ?';
        },
        clear: () => acq.patchApplicant({ type: '' }),
      },
      {
        key: 'governorate', why: 'Chaque zone industrielle de l’AFI est rattachée à un gouvernorat.',
        done: (d) => !!d.lot || !!this.gov,
        ask: () => ({ texts: [this.tr('Dans quel gouvernorat souhaitez-vous acquérir votre terrain ? (les 24 sont possibles, voici ceux qui ont le plus de lots disponibles)')], chips: this.topGovernorates() }),
        answer: (v) => {
          const g = acq.findGovernorate(v);
          if (!g) return 'Je ne reconnais pas ce gouvernorat. Écrivez par exemple « Ben Arous » ou « Sfax ».';
          this.gov = g; this.zone = null; this.zoneData = null; this.candidate = null;
          return null;
        },
        clear: () => { this.gov = ''; this.zone = null; this.candidate = null; acq.selectLot(null); },
      },
      {
        key: 'zone', why: 'Le prix au m² et les lots disponibles dépendent de la zone industrielle.',
        done: (d) => !!d.lot || !!this.zone,
        ask: () => {
          const zones = acq.zonesOf(this.gov);
          if (!zones.length) { this.gov = ''; return { texts: [this.tr('L’AFI ne publie aucune zone dans ce gouvernorat. Choisissez-en un autre.')], chips: this.topGovernorates() }; }
          if (!zones.some((z) => z.available > 0)) {
            const g = this.gov;
            this.gov = '';
            const lines = zones.slice(0, 10).map((z) => `• ${z.name} — ${this.tr('{n} lot(s) disponible(s) sur {t}', { n: z.available, t: z.total })}`);
            return { texts: [this.tr('Zones industrielles de {g}', { g }) + ' :', lines.join('\n'),
              this.tr('Aucun lot n’y est disponible actuellement selon la carte de l’AFI. Voici les gouvernorats qui ont le plus de lots disponibles :')], chips: this.topGovernorates() };
          }
          const lines = zones.slice(0, 10).map((z) => `• ${z.name} — ${this.tr('{n} lot(s) disponible(s) sur {t}', { n: z.available, t: z.total })}`);
          return {
            texts: [this.tr('Voici les zones industrielles de {g} (données de la carte AFI) :', { g: this.gov }), lines.join('\n'), this.tr('Laquelle vous intéresse ?')],
            chips: zones.filter((z) => z.available > 0).slice(0, 8).map((z) => z.name),
          };
        },
        answer: async (v) => {
          const z = acq.findZone(this.gov, v);
          if (!z) return 'Je ne trouve pas cette zone dans ce gouvernorat.';
          this.zone = z;
          try { this.zoneData = await acq.loadZone(z.code); } catch { this.zone = null; return 'Les lots de cette zone sont indisponibles pour le moment (plateforme de données injoignable).'; }
          return null;
        },
        clear: () => { this.zone = null; this.zoneData = null; this.candidate = null; acq.selectLot(null); },
      },
      {
        key: 'lot', why: 'La demande porte sur un lot précis : sa référence, sa surface et son statut.',
        done: (d) => !!d.lot || !!this.candidate,
        ask: () => {
          const open = (this.zoneData?.lots ?? []).filter((l) => l.available || l.atAuction);
          if (!open.length) {
            this.zone = null;
            return { texts: [this.tr('Aucun lot n’est disponible dans cette zone actuellement. Choisissez une autre zone :')], chips: acq.zonesOf(this.gov).filter((z) => z.available > 0).slice(0, 8).map((z) => z.name) };
          }
          return {
            texts: [this.tr('{n} lot(s) disponible(s) dans {z} :', { n: open.length, z: this.zone?.name ?? '' }), open.slice(0, 8).map((l) => this.lotLine(l)).join('\n'),
              this.tr('Quel lot souhaitez-vous ? (écrivez son numéro)')],
            chips: open.slice(0, 8).map((l) => `Lot ${l.lotNum}`),
          };
        },
        answer: (v) => {
          const lots = this.zoneData?.lots ?? [];
          const raw = v.replace(/^\s*(lot|n°|no|numero|numéro|المقسم)\s*/i, '').trim();
          const l = lots.find((x) => normalize(x.lotNum) === normalize(raw)) ?? lots.find((x) => new RegExp(`\\b${raw.replace(/[^\w]/g, '')}\\b`, 'i').test(x.lotNum));
          if (!l) return 'Ce numéro de lot n’existe pas dans cette zone.';
          if (!l.available && !l.atAuction) return 'Ce lot n’est pas disponible. Choisissez-en un autre dans la liste.';
          this.candidate = l;
          return null;
        },
        clear: () => { this.candidate = null; acq.selectLot(null); },
      },
      {
        key: 'confirmLot', why: 'Je vérifie avec vous avant d’associer le lot à votre dossier.',
        done: (d) => !!d.lot,
        ask: () => {
          const l = this.candidate!;
          const regional = this.zoneData?.details?.regional_dev ? [this.tr('Zone de développement régional : des avantages peuvent s’appliquer, à confirmer par l’AFI.')] : [];
          return {
            texts: [this.tr('Voici les caractéristiques du lot sélectionné :'),
              [this.lotLine(l), `• ${this.tr('Zone')} : ${this.zone?.name} (${this.gov})`,
               `• ${this.tr('Prix de la zone')} : ${l.priceM2 ? this.num(l.priceM2) + ' ' + this.tr('TND/m²') : this.tr('Non publié')}`,
               `• ${this.tr('Procédure')} : ${this.tr(l.atAuction ? 'Participation à une vente aux enchères' : 'Acquisition par vente directe')}`].join('\n'),
              ...regional, this.tr('Souhaitez-vous continuer avec ce terrain ?')],
            chips: ['Oui, je continue', 'Choisir un autre lot'],
          };
        },
        answer: (v) => {
          const t = normalize(v);
          if (YES.some((y) => t.startsWith(y))) {
            acq.selectLot(acq.toSelected(this.zone!, this.zoneData!, this.candidate!));
            return null;
          }
          this.candidate = null;
          return 'D’accord, choisissons un autre lot.';
        },
        clear: () => { acq.selectLot(null); },
      },
      text('projectName', 'Parlez-moi maintenant de votre projet industriel. Comment s’appelle-t-il ?', (d) => d.project.name, (v) => acq.patchProject({ name: v }),
        'Le nom permet d’identifier votre projet dans le suivi de la demande.'),
      {
        key: 'nature', why: 'La nature du projet oriente l’étude du dossier par la commission.',
        done: (d) => !!d.project.nature,
        ask: () => ({ texts: [this.tr('Quelle est la nature du projet ?')], chips: Object.values(NATURE_LABELS) }),
        answer: (v) => {
          const t = normalize(v);
          const hit = (Object.entries(NATURE_LABELS) as Array<[ProjectNature, string]>).find(([k, l]) => t.includes(normalize(l)) || t.includes(k.replace('_', ' ')));
          const nature: ProjectNature = hit?.[0] ?? (/usine|fabri|industri/.test(t) ? 'industriel' : /artisan/.test(t) ? 'artisanal' : '');
          if (!nature) return 'Choisissez parmi les propositions.';
          acq.patchProject({ nature });
          return null;
        },
        clear: () => acq.patchProject({ nature: '' }),
      },
      text('sector', 'Dans quel secteur d’activité ?', (d) => d.project.sector, (v) => acq.patchProject({ sector: v }),
        'Le secteur permet de vérifier que l’activité est autorisée dans la zone (cahier des charges).', undefined,
        ['Agroalimentaire', 'Textile', 'Mécanique', 'Plasturgie', 'Matériaux de construction', 'Logistique']),
      text('mainActivity', 'Quelle sera l’activité principale sur le terrain ? (ex. fabrication d’emballages)', (d) => d.project.mainActivity, (v) => acq.patchProject({ mainActivity: v }),
        'L’activité précise sert à contrôler les activités interdites de la zone.'),
      text('description', 'Décrivez votre projet en quelques phrases : produits, procédé, clients visés.', (d) => d.project.description, (v) => acq.patchProject({ description: v }),
        'La description est lue par la commission régionale qui étudie la demande.',
        (v) => v.length < 30 ? 'Pouvez-vous en dire un peu plus ? (30 caractères minimum)' : null),
      {
        key: 'jobs', why: 'Les emplois prévus font partie des critères d’étude du projet.',
        done: (d) => d.project.directJobs != null,
        ask: () => ({ texts: [this.tr('Combien d’emplois directs prévoyez-vous ?')], chips: ['5', '10', '20', '50'] }),
        answer: (v) => {
          const n = Number(v.match(/\d+/)?.[0]);
          if (!Number.isFinite(n)) return 'Indiquez un nombre, par exemple 12.';
          acq.patchProject({ directJobs: n });
          return null;
        },
        clear: () => acq.patchProject({ directJobs: null }),
      },
      {
        key: 'startDate', why: 'La date de démarrage aide à planifier la mise en valeur du lot (délais de construction).',
        done: (d) => !!d.project.startDate,
        ask: () => ({ texts: [this.tr('Quand prévoyez-vous de démarrer ? (mois et année, par exemple « mars 2027 »)')] }),
        answer: (v) => {
          const months = ['janv', 'fevr', 'mars', 'avr', 'mai', 'juin', 'juil', 'aout', 'sept', 'oct', 'nov', 'dec'];
          const t = normalize(v);
          const y = Number(t.match(/20\d{2}/)?.[0]);
          if (!y) return 'Indiquez au moins l’année, par exemple « 2027 ».';
          const mi = months.findIndex((m) => t.includes(m));
          const mNum = Number(t.match(/\b(0?[1-9]|1[0-2])[/.-]20\d{2}/)?.[1]);
          const m = mi >= 0 ? mi + 1 : mNum || 1;
          acq.patchProject({ startDate: `${y}-${String(m).padStart(2, '0')}-01` });
          return null;
        },
        clear: () => acq.patchProject({ startDate: '' }),
      },
    ];

    const a = acq.draft().applicant;
    if (a.type === 'morale') {
      q.push(
        text('companyName', 'Quelle est la raison sociale de l’entreprise ?', (d) => d.applicant.companyName, (v) => acq.patchApplicant({ companyName: v }),
          'C’est le nom officiel inscrit au RNE.'),
        text('companyEmail', 'À quelle adresse e-mail professionnelle l’AFI peut-elle vous écrire ?', (d) => d.applicant.companyEmail, (v) => acq.patchApplicant({ companyEmail: v }),
          'L’AFI vous informe par e-mail de l’avancement de la demande.', (v) => isEmail(v) ? null : 'Adresse e-mail invalide.'),
        text('companyPhone', 'Et le téléphone de l’entreprise ?', (d) => d.applicant.companyPhone, (v) => acq.patchApplicant({ companyPhone: v }),
          'Pour vous joindre si un document manque.', (v) => isPhone(v) ? null : 'Numéro de téléphone invalide (8 chiffres, +216 facultatif).'),
      );
    } else if (a.type === 'physique') {
      q.push(
        text('lastName', 'Quel est votre nom de famille ?', (d) => d.applicant.lastName, (v) => acq.patchApplicant({ lastName: v }), 'Il doit correspondre à votre CIN.'),
        text('firstName', 'Et votre prénom ?', (d) => d.applicant.firstName, (v) => acq.patchApplicant({ firstName: v }), 'Il doit correspondre à votre CIN.'),
        text('email', 'À quelle adresse e-mail l’AFI peut-elle vous écrire ?', (d) => d.applicant.email, (v) => acq.patchApplicant({ email: v }),
          'L’AFI vous informe par e-mail de l’avancement de la demande.', (v) => isEmail(v) ? null : 'Adresse e-mail invalide.'),
        text('phone', 'Votre numéro de téléphone ?', (d) => d.applicant.phone, (v) => acq.patchApplicant({ phone: v }),
          'Pour vous joindre si un document manque.', (v) => isPhone(v) ? null : 'Numéro de téléphone invalide (8 chiffres, +216 facultatif).'),
      );
    }
    return q;
  }
}
