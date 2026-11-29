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
const RETRY_CHIP = 'Réessayer';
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
  protected async sendToAfifa(text: string): Promise<void> {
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
    } catch (e) {
      // Plus aucune réponse écrite d'avance (demande de Wahid, 29/11) : on le dit, et on propose de réessayer.
      this.isTyping.set(false);
      this.lastFailed = text;
      const err = e as { status?: number; headers?: { get(n: string): string | null } };
      const attente = err?.status === 429 ? Number(err.headers?.get('Retry-After') ?? 0) || 0 : 0;
      const texte = err?.status === 429                                  // D-SEC : limite de messages par minute
        ? this.i18n.tr('Vous avez envoyé beaucoup de messages en peu de temps. Réessayez dans quelques secondes.') + (attente ? ` (${attente} s)` : '')
        : this.i18n.tr('Afifa ne répond pas pour le moment (service gca-agents, port 8810). Réessayez dans un instant.');
      this.messages.update((list) => [...list, { id: `afifa-err-${Date.now()}`, sender: 'afifa', timestamp: new Date(),
        texts: [texte], chips: [RETRY_CHIP] }]);
      this.scrollToBottom();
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

  /** D-BNF8 : les enregistrements vocaux ne vivent qu'en mémoire, le temps de la conversation ; on les libère en la
   *  quittant (ils ne sont jamais envoyés ailleurs qu'au service local, ni gardés dans l'historique). */
  private oublierLesEnregistrements(): void {
    this.voiceAudio?.pause();
    this.playingVoice.set(null);
    for (const m of this.messages()) if (m.voice?.url) URL.revokeObjectURL(m.voice.url);
  }

  protected loadConversation(id: string): void {
    const c = this.history$.get(id);
    if (!c) return;
    this.oublierLesEnregistrements();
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
    this.oublierLesEnregistrements();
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
    // La question part dans la langue de l'interface : Afifa répond dans cette langue.
    void this.sendToAfifa(this.i18n.tr(AfifaChat.QUICK[promptKey]));
  }

  /** Dernière question qu'Afifa n'a pas pu traiter (bouton « Réessayer »). */
  private lastFailed: string | null = null;

  protected selectChip(chip: string): void {
    if (chip === OPEN_FORM_CHIP) { this.openForm(); return; }
    if (chip === ACQUIRE_CHIP) { void this.startAcquisition(); return; }
    if (chip === RETRY_CHIP && this.lastFailed) { const q = this.lastFailed; this.lastFailed = null; void this.afifa.check(true); void this.sendToAfifa(q); return; }
    if (this.assistant.active()) { void this.toAssistant(chip); return; }
    void this.sendToAfifa(chip);
  }

  protected onSubmit(): void {
    const text = this.userInput().trim();
    if (!text) return;
    this.openChat();
    this.userInput.set('');
    if (this.assistant.active()) { void this.toAssistant(text); return; }
    if (this.assistant.wantsToAcquire(text)) { this.pushUser(text); this.isTyping.set(true); void this.assistant.start().then((r) => this.pushAssistant(r)); return; }
    void this.sendToAfifa(text);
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

  private scrollToBottom(): void {
    setTimeout(() => {
      this.chatEnd()?.nativeElement?.scrollIntoView({ behavior: 'smooth' });
    }, 50);
  }
}
