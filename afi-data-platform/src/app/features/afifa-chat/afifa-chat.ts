import { I18nService } from '../../core/services/i18n.service';
import { VoiceLang, VoiceService } from '../../core/services/voice.service';
import { Component, ElementRef, computed, effect, inject, signal, untracked, viewChild } from '@angular/core';
import { ChatHistoryService } from '../../core/services/chat-history.service';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { UiStateService } from '../../core/services/ui-state.service';
import { ZoneFilterService } from '../../core/services/zone-filter.service';
import { InventoryService } from '../../core/services/inventory.service';
import { AcquisitionAssistantService, AssistantReply } from '../acquisition/services/acquisition-assistant.service';
import { AcquisitionService } from '../acquisition/services/acquisition.service';
import { AfifaHistory, AfifaReply, AfifaService } from '../../core/services/afifa.service';
import { AfifaTourService } from '../../core/services/afifa-tour.service';
import { AfifaAnswer } from '../afifa/afifa-answer';
import { MapActionsService } from '../../core/services/map-actions.service';

const ACQUIRE_CHIP = 'Je souhaite acquérir un terrain industriel';
const OPEN_FORM_CHIP = 'Ouvrir le formulaire';
/** Dernière demande « aide d’Afifa » venue du formulaire déjà traitée. */
let handledAssistantRequest = 0;

export interface ChatMessage {
  id: string;
  sender: 'user' | 'afifa';
  text?: string;
  texts?: string[];
  chips?: string[];
  highlight?: string;
  timestamp: Date;
  feedback?: 'like' | 'dislike' | null;
  /** Réponse du back d'Afifa (affichage riche). */
  afifa?: AfifaReply;
  /** Message vocal : l'enregistrement (réécoute, non gardé après rechargement) et sa durée ; `text` est la transcription. */
  voice?: { url?: string; seconds: number };
}

@Component({
  selector: 'app-afifa-chat',
  imports: [CommonModule, FormsModule, AfifaAnswer],
  templateUrl: './afifa-chat.html',
})
export class AfifaChat {
  protected readonly i18n = inject(I18nService);
  protected readonly voice = inject(VoiceService);
  protected readonly ui = inject(UiStateService);
  protected readonly filters = inject(ZoneFilterService);
  protected readonly inventory = inject(InventoryService);
  protected readonly assistant = inject(AcquisitionAssistantService);
  private readonly acquisition = inject(AcquisitionService);
  protected readonly afifa = inject(AfifaService);
  private readonly tour = inject(AfifaTourService);
  private readonly mapActions = inject(MapActionsService);
  private sessionId = crypto.randomUUID().replace(/-/g, '').slice(0, 24);

  /** Questions rapides envoyées à Afifa quand elle est en ligne (sinon : réponses par défaut d’Afifa). */
  private static readonly QUICK: Record<string, string> = {
    zones: 'Quelles zones industrielles ont des lots disponibles ?',
    lots: 'Quels lots sont disponibles en ce moment ?',
    procedure: 'Quelle est la procédure pour acquérir un lot industriel ?',
    prix: 'Quels sont les prix des lots au m² ?',
  };

  protected readonly messages = signal<ChatMessage[]>([]);
  protected readonly history$ = inject(ChatHistoryService);
  private convId = this.history$.newId();
  /** Vrai juste après l'ouverture d'une conversation : on ne la remonte pas en tête sans nouveau message. */
  private justLoaded = false;
  protected readonly userInput = signal('');
  protected readonly isTyping = signal(false);
  /** Le chat est déplié sur l'onglet Afifa ; sur la carte il ne reste que la barre de saisie. */
  protected readonly open = computed(() => this.ui.tab() === 'afifa');
  protected readonly showHistory = signal(false);

  protected openChat(): void {
    if (!this.open()) this.ui.tab.set('afifa');
  }

  private readonly chatEnd = viewChild<ElementRef<HTMLElement>>('chatEnd');

  constructor() {
    // Reprend la dernière conversation ouverte, puis enregistre chaque changement dans l'historique.
    const cur = this.history$.currentId() ? this.history$.get(this.history$.currentId()!) : undefined;
    if (cur) this.loadConversation(cur.id);
    effect(() => {
      const msgs = this.messages();
      untracked(() => {
        if (!msgs.length || this.justLoaded) { this.justLoaded = false; return; }
        const first = msgs.find((m) => m.sender === 'user')?.text ?? '';
        this.history$.save({ id: this.convId, sessionId: this.sessionId, updatedAt: new Date().toISOString(),
          title: first.length > 48 ? first.slice(0, 47) + '…' : first || this.i18n.tr('Nouvelle conversation'),
          messages: msgs.map(({ feedback, ...m }) => (m.voice ? { ...m, voice: { seconds: m.voice.seconds } } : m)) });
      });
    });
    void this.afifa.check();
    // Ouvert depuis le formulaire (« Me faire aider par Afifa ») : on reprend le dossier en cours.
    const req = this.ui.assistantRequest();
    if (req > handledAssistantRequest) {
      handledAssistantRequest = req;
      void this.startAcquisition(false);
    } else if (this.assistant.active()) {
      void this.startAcquisition(false);
    }
  }

  /** Parcours guidé de demande d'acquisition (même dossier que le formulaire). */
  protected async startAcquisition(echo = true): Promise<void> {
    if (echo) this.pushUser(ACQUIRE_CHIP);
    this.isTyping.set(true);
    const r = await this.assistant.start();
    this.pushAssistant(r);
  }

  private async toAssistant(text: string): Promise<void> {
    this.pushUser(text);
    this.isTyping.set(true);
    const r = await this.assistant.reply(text);
    this.pushAssistant(r);
  }

  /** Le prochain message envoyé vient du micro : il s'affiche comme un message vocal avec sa transcription. */
  private pendingVoice: ChatMessage['voice'] | null = null;
  /** La réponse qui suit une question dictée est lue à voix haute (conversation vocale). */
  private replyByVoice = false;
  protected readonly playingVoice = signal<string | null>(null);
  private voiceAudio: HTMLAudioElement | null = null;

  private pushUser(text: string): void {
    const voice = this.pendingVoice ?? undefined;
    this.pendingVoice = null;
    this.messages.update((list) => [...list, { id: `user-${Date.now()}-${list.length}`, sender: 'user', text, voice, timestamp: new Date() }]);
  }

  private pushAssistant(r: AssistantReply): void {
    this.isTyping.set(false);
    this.replyByVoice = false;
    this.messages.update((list) => [...list, { id: `afifa-${Date.now()}-${list.length}`, sender: 'afifa', texts: r.texts, chips: r.chips, timestamp: new Date() }]);
    this.scrollToBottom();
  }

  private openForm(): void {
    this.acquisition.open(this.acquisition.firstIncompleteStep());
  }

  // ------------------------------------------------------------------ back d'Afifa
  /** Envoie au back d'Afifa ; si elle ne répond pas, on garde les réponses par défaut d’Afifa. */
  protected async sendToAfifa(text: string, fallback?: () => void): Promise<void> {
    const history = this.history();
    this.pushUser(text);
    this.isTyping.set(true);
    this.scrollToBottom();
    try {
      const reply = await this.afifa.chat(text, history, this.sessionId, {
        zone_ouverte: this.filters.selected()?.code ?? null,
        gouvernorat: this.filters.selected()?.governorate ?? null,
        langue_interface: this.i18n.lang(),
      });
      this.isTyping.set(false);
      const msg: ChatMessage = { id: `afifa-${reply.log_id}-${this.messages().length}`, sender: 'afifa', afifa: reply, timestamp: new Date() };
      this.messages.update((list) => [...list, msg]);
      this.scrollToBottom();
      if (this.voice.autoRead() || this.replyByVoice) this.speakMessage(msg);
      this.replyByVoice = false;
    } catch {
      this.isTyping.set(false);
      this.messages.update((list) => list.slice(0, -1)); // le message sera rejoué par la réponse par défaut
      if (fallback) fallback(); else this.processUserMessage(text);
    }
  }

  /** Historique au format d'Afifa (20 derniers messages). */
  private history(): AfifaHistory[] {
    return this.messages().flatMap((m): AfifaHistory[] => {
      if (m.sender === 'user') return m.text ? [{ role: 'user', content: m.text }] : [];
      const content = m.afifa?.message ?? (m.texts ?? []).join(String.fromCharCode(10));
      return content ? [{ role: 'assistant', content }] : [];
    }).slice(-20);
  }

  protected openZone(code: string): void { void this.tour.openZone(code); }
  protected playTour(r: AfifaReply): void { void this.tour.play(r.etapes); }

  protected loadConversation(id: string): void {
    const c = this.history$.get(id);
    if (!c) return;
    this.assistant.stop();
    this.convId = c.id;
    this.sessionId = c.sessionId;
    this.history$.currentId.set(c.id);
    this.justLoaded = true;
    this.messages.set((c.messages as ChatMessage[]).map((m) => ({ ...m, timestamp: new Date(m.timestamp) })));
    this.scrollToBottom();
  }

  protected deleteConversation(id: string, e: Event): void {
    e.stopPropagation();
    this.history$.remove(id);
    if (id === this.convId) this.startNewConversation();
  }

  protected startNewConversation(): void {
    this.convId = this.history$.newId();
    this.history$.currentId.set(null);
    this.sessionId = crypto.randomUUID().replace(/-/g, '').slice(0, 24);
    this.assistant.stop();
    this.messages.set([]);
    this.userInput.set('');
  }

  protected goToMap(): void {
    this.ui.tab.set('zones');
  }

  protected sendQuickPrompt(promptKey: 'zones' | 'lots' | 'procedure' | 'prix' | 'acquisition'): void {
    if (promptKey === 'acquisition') { void this.startAcquisition(); return; }
    if (this.afifa.online()) {
      void this.sendToAfifa(AfifaChat.QUICK[promptKey], () => this.sendQuickPrompt(promptKey));
      return;
    }
    switch (promptKey) {
      case 'zones':
        this.askQuestion('Zones disponibles ?', [
          "Bonjour, je suis Afifa, l'assistante de l'AFI. Pour vous orienter vers la zone qui correspond le mieux à votre projet, j'ai besoin de préciser votre recherche.",
          'Quel est le gouvernorat ou la région qui vous intéresse en priorité ?',
        ], ['Grand Tunis', 'Sfax', 'Kairouan', 'Bizerte', 'Autres régions']);
        break;

      case 'lots':
        this.askQuestion('Lots disponibles ?', [
          "Bonjour, je suis Afifa, l'assistante de l'AFI. Pour vous orienter vers les zones industrielles qui correspondent le mieux à votre projet, j'ai besoin de préciser un peu votre recherche.",
          'Dans quelle région ou gouvernorat souhaiteriez-vous implanter votre projet ?',
        ], ['Grand Tunis', 'Cote Centrale', 'Cote Littorale', 'Peu importe']);
        break;

      case 'procedure':
        this.askQuestion("Procédure d'acquisition ?", [
          "La procédure d'acquisition d'un lot industriel se déroule en plusieurs étapes clés :",
          "1. Dépôt de la demande : Vous devez déposer un dossier complet au gouvernorat compétent (au nom du président du comité régional de suivi des zones industrielles).\n\nLe formulaire de demande est disponible sur le site officiel de l'AFI (www.afi.nat.tn/fr/nos-services/).",
          "2. Examen : Le comité régional examine votre projet technique et financier puis émet un avis.",
          "3. Décision d'attribution : Si le dossier est favorable et le lot disponible, l'attribution est validée par le conseil d'administration de l'AFI.",
          "4. Signature du contrat : Établissement du contrat de vente avec engagement de mise en valeur dans les délais impartis.",
          'Je peux vous aider à préparer votre demande dès maintenant.',
        ], [ACQUIRE_CHIP]);
        break;

      case 'prix':
        this.askQuestion('Prix des lots ?', [
          'Les prix varient selon la localisation et les caractéristiques de chaque zone industrielle.',
          "Ils s'échelonnent actuellement de 20 DT/m² (dans certaines zones de développement régional comme Hajeb Laayoun ou Gaafour) jusqu'à 100 DT/m² dans les zones du Grand Tunis ou à forte demande.",
          'Pour vous orienter plus précisément, quel gouvernorat ou région privilégiez-vous pour votre projet ?',
        ], ['Grand Tunis', 'Cote Centrale', 'Cote Littorale', 'Peu importe'], 'Hajeb Laayoun');
        break;
    }
  }

  protected selectChip(chip: string): void {
    if (chip === OPEN_FORM_CHIP) { this.openForm(); return; }
    if (chip === ACQUIRE_CHIP) { void this.startAcquisition(); return; }
    if (this.assistant.active()) { void this.toAssistant(chip); return; }
    this.askFollowUp(chip);
  }

  protected onSubmit(): void {
    const text = this.userInput().trim();
    if (!text) return;
    this.openChat();
    this.userInput.set('');
    if (this.assistant.active()) { void this.toAssistant(text); return; }
    if (this.assistant.wantsToAcquire(text)) { this.pushUser(text); this.isTyping.set(true); void this.assistant.start().then((r) => this.pushAssistant(r)); return; }
    if (this.afifa.online() !== false) { void this.sendToAfifa(text); return; }
    this.processUserMessage(text);
  }

  protected setFeedback(msg: ChatMessage, type: 'like' | 'dislike'): void {
    msg.feedback = type;
  }

  protected speakMessage(msg: ChatMessage): void {
    // Afifa prépare le texte à lire (unités en toutes lettres, sans balises ni tableau) et la voix de sa langue (D-BF8).
    const v = msg.afifa?.voix;
    if (v?.texte) {
      if (v.note && this.voice.speakingId() !== msg.id) this.flash(v.note);
      void this.voice.toggleSpeak(msg.id, v.texte, v.langue);
      return;
    }
    // Ancien back (sans champ voix) : on lit le texte sans les balises ni le tableau Markdown (les noms de zones restent).
    const afifaText = msg.afifa?.message
      .split(String.fromCharCode(10)).filter((l) => !/^\s*\|/.test(l)).join(' ')
      .replace(/\[\[(?:ZONE|LOT|PDF):[^:\]]*:?([^\]]*)\]\]/g, '$1').replace(/\[\[CHOIX:[^\]]*\]\]/g, '');
    const text = afifaText ?? (msg.texts ?? []).map((t) => this.i18n.tr(t)).join(' ');
    // Afifa peut répondre dans une autre langue que l'interface : on lit avec la voix de la langue détectée.
    const l = msg.afifa?.langue;
    const lang = !l ? this.i18n.lang() : l.ecriture === 'arabe' || l.code === 'ar' ? 'ar' : l.code === 'en' ? 'en' : 'fr';
    void this.voice.toggleSpeak(msg.id, text, lang);
  }

  protected onMicClick(): void {
    void this.voice.toggleRecording(this.micLang(), (transcript, audio, seconds) => {
      this.pendingVoice = { url: audio ? URL.createObjectURL(audio) : undefined, seconds: seconds ?? 0 };
      this.replyByVoice = true;
      this.userInput.set(transcript);
      this.onSubmit();
    });
  }

  /** Langue de la dictée : celle de la conversation en cours (dernière réponse d'Afifa), sinon celle de l'interface. */
  private micLang(): VoiceLang {
    const last = [...this.messages()].reverse().find((m) => m.afifa)?.afifa?.voix?.langue;
    return (['fr', 'en', 'ar', 'de', 'tr'] as const).find((l) => l === last) ?? this.i18n.lang();
  }

  /** Réécouter son propre message vocal. */
  protected playVoice(msg: ChatMessage): void {
    this.voiceAudio?.pause();
    if (this.playingVoice() === msg.id || !msg.voice?.url) { this.playingVoice.set(null); return; }
    this.voiceAudio = new Audio(msg.voice.url);
    this.voiceAudio.onended = () => this.playingVoice.set(null);
    this.playingVoice.set(msg.id);
    void this.voiceAudio.play().catch(() => this.playingVoice.set(null));
  }

  /** Barres de l'onde du message vocal (forme stable, tirée du texte transcrit). */
  protected wave(msg: ChatMessage): number[] {
    let h = 7;
    return Array.from({ length: 22 }, (_, i) => { h = (h * 31 + (msg.text ?? '').charCodeAt(i % Math.max(1, (msg.text ?? '').length)) + i) % 97; return 25 + (h % 75); });
  }

  protected duree(s: number): string { return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`; }

  /** Message court dans la bannière (repli de voix annoncé), effacé après 5 s. */
  private flash(text: string): void {
    this.voice.statusMessage.set(text);
    setTimeout(() => { if (this.voice.statusMessage() === text) this.voice.statusMessage.set(''); }, 5000);
  }

  private askQuestion(questionText: string, afifaReplies: string[], chips?: string[], highlight?: string): void {
    const userMsg: ChatMessage = {
      id: `user-${Date.now()}`,
      sender: 'user',
      text: questionText,
      timestamp: new Date(),
    };

    const afifaMsg: ChatMessage = {
      id: `afifa-${Date.now() + 1}`,
      sender: 'afifa',
      texts: afifaReplies,
      chips: chips,
      highlight: highlight,
      timestamp: new Date(),
    };

    this.messages.update((list) => [...list, userMsg, afifaMsg]);
    this.scrollToBottom();
  }

  private askFollowUp(chip: string): void {
    const userMsg: ChatMessage = {
      id: `user-${Date.now()}`,
      sender: 'user',
      text: chip,
      timestamp: new Date(),
    };

    let replyTexts: string[] = [];
    let nextChips: string[] | undefined;

    switch (chip) {
      case 'Grand Tunis':
        replyTexts = [
          "Dans le Grand Tunis, l'AFI dispose de plusieurs zones industrielles stratégiques :",
          "• Ariana Aéroport (Ariana) : Proximité immédiate de l'aéroport Tunis-Carthage (3.5 km), prix indicatif 100 DT/m², 128 lots.\n• El Agba (Tunis) : Lots de 11 000 m² à 12 000 m², idéal pour logistique et industrie légère.\n• Kalaat El Andalous (Ariana) : Lots disponibles de 1 380 m² à 2 600 m².\n• Mghira 1, 2 et 3 (Ben Arous) : Pôle industriel majeur du sud de Tunis.",
          "Souhaitez-vous voir ces zones sur la carte ou consulter un lot précis ?",
        ];
        nextChips = ['Voir sur la carte', 'Ariana Aéroport', 'Kalaat El Andalous', 'El Agba'];
        break;

      case 'Kairouan':
        replyTexts = [
          "Dans le gouvernorat de Kairouan, bénéficiant des avantages de la Zone de développement régional (Zone 1 - 65% d'avantages) :",
          "• Kairouan II : Superficie totale aménagée avec lots de 3 500 m² disponibles.\n• Sbikha 1 : Pôle agro-alimentaire et mécanique avec accès direct aux voies rapides.",
          "Les prix y sont très compétitifs (dès 35 DT/m² avec déductions fiscales).",
        ];
        nextChips = ['Voir sur la carte', 'Détails des incitations'];
        break;

      case 'Bizerte':
        replyTexts = [
          "Dans le gouvernorat de Bizerte :",
          "• Utique : Zone industrielle moderne à 25 minutes de Tunis, accès autoroute A4, lots jusqu'à 12 000 m².\n• Menzel Bourguiba : Pôle sidérurgique et naval de premier plan.",
        ];
        nextChips = ['Voir Utique sur la carte', 'Lots disponibles'];
        break;

      case 'Sfax':
        replyTexts = [
          "À Sfax, métropole économique du centre-sud :",
          "• Sfax Poudrière & Agareb : Espaces industriels pour mécanique, emballage et transformation agro-alimentaire.",
        ];
        nextChips = ['Voir sur la carte'];
        break;

      case 'Voir sur la carte':
      case 'Voir Utique sur la carte':
        this.goToMap();
        return;

      default:
        replyTexts = [
          `Merci pour cette précision (${chip}). Nos équipes de l'AFI vous recommandent de consulter les fiches détaillées correspondantes sur la carte interactive pour visualiser les plans de lotissement et les commodités disponibles.`,
        ];
        break;
    }

    const afifaMsg: ChatMessage = {
      id: `afifa-${Date.now() + 1}`,
      sender: 'afifa',
      texts: replyTexts,
      chips: nextChips,
      timestamp: new Date(),
    };

    this.messages.update((list) => [...list, userMsg, afifaMsg]);
    this.scrollToBottom();
  }

  private processUserMessage(text: string): void {
    const lower = text.toLowerCase();
    const voice = this.pendingVoice ?? undefined;
    this.pendingVoice = null;
    this.replyByVoice = false;
    const userMsg: ChatMessage = {
      id: `user-${Date.now()}`,
      sender: 'user',
      text: text,
      voice,
      timestamp: new Date(),
    };

    this.messages.update((list) => [...list, userMsg]);
    this.isTyping.set(true);

    setTimeout(() => {
      let reply: string[] = [];
      let chips: string[] | undefined;

      if (lower.includes('zone') && (lower.includes('disponible') || lower.includes('liste'))) {
        reply = [
          "L'AFI gère 50 zones industrielles réparties sur les 24 gouvernorats tunisiens.",
          "Quel gouvernorat vous intéresse en particulier ?",
        ];
        chips = ['Grand Tunis', 'Kairouan', 'Bizerte', 'Sfax', 'Zaghouan'];
      } else if (lower.includes('prix') || lower.includes('cout') || lower.includes('tarif')) {
        reply = [
          "Les prix au m² sont fixés par l'AFI et homologués par le ministère. Ils varient de 20 DT/m² dans les zones d'aménagement régional jusqu'à 100 DT/m² dans le Grand Tunis.",
        ];
        chips = ['Grand Tunis', 'Cote Centrale', 'Cote Littorale'];
      } else if (lower.includes('lot')) {
        reply = [
          "326 lots sont actuellement répertoriés dans l'inventaire actif de l'AFI, allant de 1 000 m² à plus de 25 000 m² pour les grands projets industriels.",
        ];
        chips = ['Grand Tunis', 'Voir les enchères'];
      } else if (lower.includes('procédure') || lower.includes('achat') || lower.includes('dossier')) {
        reply = [
          "Pour acquérir un lot AFI :",
          "1. Déposez un dossier complet auprès du gouvernorat concerné (Commission régionale d'attribution).",
          "2. Étude du projet par la commission technique.",
          "3. Décision d'attribution et contractualisation avec l'AFI.",
        ];
      } else {
        reply = [
          `Je prends note de votre demande concernant "${text}".`,
          "En tant que conseillère virtuelle de l'AFI, je peux vous guider sur les disponibilités de lots, les prix au m², les commodités (eau, électricité, gaz, assainissement) et les avantages fiscaux régionaux.",
          "Souhaitez-vous préciser votre secteur d'activité ou la région cible ?",
        ];
        chips = ['Zones disponibles', 'Prix des lots', 'Procédure d\'acquisition'];
      }

      const afifaMsg: ChatMessage = {
        id: `afifa-${Date.now() + 1}`,
        sender: 'afifa',
        texts: reply,
        chips: chips,
        timestamp: new Date(),
      };

      this.isTyping.set(false);
      this.messages.update((list) => [...list, afifaMsg]);
      this.scrollToBottom();
    }, 400);
  }

  private scrollToBottom(): void {
    setTimeout(() => {
      this.chatEnd()?.nativeElement?.scrollIntoView({ behavior: 'smooth' });
    }, 50);
  }
}
