import { Injectable, signal } from '@angular/core';
/** Langues des voix locales (service voix/ : Whisper et Piper) ; le tunisien est lu avec la voix arabe (repli annoncé). */
export type VoiceLang = 'fr' | 'en' | 'ar' | 'de' | 'tr';
/** Rappel de la dictée : texte transcrit, enregistrement (pour le réécouter) et durée en secondes. */
export type Transcript = (text: string, audio?: Blob, seconds?: number) => void;

function audioIsSilent(samples: Float32Array, threshold = 0.015): boolean {
  if (!samples.length) return true;
  let sum = 0;
  for (let i = 0; i < samples.length; i += 1) sum += samples[i] ** 2;
  return Math.sqrt(sum / samples.length) <= threshold;
}

/**
 * Règle de l'équipe (CLAUDE.md du dépôt, contrainte n° 1) : aucune reconnaissance vocale en ligne.
 * La reconnaissance du navigateur (Web Speech de Chrome ou Edge) envoie l'audio à Google ou Microsoft :
 * elle reste donc désactivée tant que l'équipe n'en décide pas autrement.
 */
const ALLOW_ONLINE_RECOGNITION = false;

@Injectable({ providedIn: 'root' })
export class VoiceService {
  readonly hasConsent = signal(false);
  readonly consentModalOpen = signal(false);
  readonly isRecording = signal(false);
  readonly isProcessing = signal(false);
  readonly speakingId = signal<string | null>(null);
  readonly statusMessage = signal<string>('');

  private currentAudio: HTMLAudioElement | null = null;
  private currentAudioUrl: string | null = null;
  private recorder: MediaRecorder | null = null;
  private stream: MediaStream | null = null;
  private audioCtx: AudioContext | null = null;
  private vadTimer: number | null = null;
  private maxTimer: number | null = null;
  private chunks: BlobPart[] = [];
  private onTranscriptCb: Transcript | null = null;
  private startedAt = 0;
  private pendingLang: VoiceLang = 'fr';
  private pendingTranscriptCb: Transcript | null = null;

  /** Lecture automatique des réponses d'Afifa (choix du visiteur, gardé dans ce navigateur). */
  readonly autoRead = signal<boolean>(this.loadAutoRead());

  setAutoRead(on: boolean): void {
    this.autoRead.set(on);
    try { localStorage.setItem('afifa-lecture-auto', on ? '1' : '0'); } catch { /* ignoré */ }
    if (!on) this.stopSpeaking();
  }

  private loadAutoRead(): boolean {
    try { return localStorage.getItem('afifa-lecture-auto') === '1'; } catch { return false; }
  }

  openConsent(lang: VoiceLang, onTranscript: Transcript): void {
    this.pendingLang = lang;
    this.pendingTranscriptCb = onTranscript;
    this.consentModalOpen.set(true);
  }

  cancelConsent(): void {
    this.consentModalOpen.set(false);
    this.pendingTranscriptCb = null;
  }

  acceptConsent(): void {
    this.hasConsent.set(true);
    this.consentModalOpen.set(false);
    if (this.pendingTranscriptCb) {
      const cb = this.pendingTranscriptCb;
      this.pendingTranscriptCb = null;
      void this.toggleRecording(this.pendingLang, cb);
    }
  }

  async toggleRecording(lang: VoiceLang, onTranscript: Transcript): Promise<void> {
    if (this.isRecording()) {
      this.stopRecording();
      return;
    }
    if (this.isProcessing()) return;

    if (!this.hasConsent()) {
      this.openConsent(lang, onTranscript);
      return;
    }

    this.onTranscriptCb = onTranscript;
    this.statusMessage.set('');

    if (!navigator.mediaDevices?.getUserMedia || typeof MediaRecorder !== 'function') {
      this.fallbackRecognition(lang, onTranscript);
      return;
    }

    let backendAvailable = false;
    try {
      const res = await fetch(`/api/voice/status?langue=${encodeURIComponent(lang)}`);
      if (res.ok) {
        const data = (await res.json()) as { recognition?: boolean };
        backendAvailable = Boolean(data?.recognition);
      }
    } catch {
      backendAvailable = false;
    }

    if (!backendAvailable) {
      this.fallbackRecognition(lang, onTranscript);
      return;
    }

    try {
      this.stream = await navigator.mediaDevices.getUserMedia({
        audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true },
      });
      const formats = ['audio/webm;codecs=opus', 'audio/ogg;codecs=opus', 'audio/mp4'];
      const mimeType = formats.find((f) => MediaRecorder.isTypeSupported(f));
      this.recorder = mimeType ? new MediaRecorder(this.stream, { mimeType }) : new MediaRecorder(this.stream);
      this.chunks = [];

      this.recorder.ondataavailable = (ev) => {
        if (ev.data.size) this.chunks.push(ev.data);
      };
      this.recorder.onerror = () => {
        this.cleanupRecording();
        this.statusMessage.set('Le traitement vocal a échoué. Vous pouvez saisir votre question.');
      };
      this.recorder.onstop = () => {
        const blob = new Blob(this.chunks, { type: this.recorder?.mimeType || 'audio/webm' });
        this.cleanupRecording();
        void this.transcribeLocally(blob, lang);
      };

      this.recorder.start();
      this.startedAt = performance.now();
      this.isRecording.set(true);
      this.statusMessage.set('Je vous écoute… une pause enverra votre message.');
      this.startVad(this.stream, this.recorder);
      this.maxTimer = window.setTimeout(() => {
        if (this.recorder?.state === 'recording') this.recorder.stop();
      }, 30000);
    } catch {
      this.cleanupRecording();
      this.statusMessage.set('Le traitement vocal a échoué. Vous pouvez saisir votre question.');
    }
  }

  stopRecording(): void {
    if (this.recorder?.state === 'recording') {
      this.recorder.stop();
    } else {
      this.cleanupRecording();
    }
  }

  private startVad(stream: MediaStream, recorder: MediaRecorder): void {
    const AudioCtx = window.AudioContext || (window as unknown as { webkitAudioContext?: typeof AudioContext }).webkitAudioContext;
    if (!AudioCtx) return;
    try {
      this.audioCtx = new AudioCtx();
      const analyser = this.audioCtx.createAnalyser();
      analyser.fftSize = 2048;
      const src = this.audioCtx.createMediaStreamSource(stream);
      src.connect(analyser);

      let speechDetected = false;
      let lastSignal = 0;
      const startedAt = performance.now();

      this.vadTimer = window.setInterval(() => {
        if (recorder.state !== 'recording') return;
        const samples = new Float32Array(analyser.fftSize);
        analyser.getFloatTimeDomainData(samples);
        const now = performance.now();
        if (!audioIsSilent(samples)) {
          speechDetected = true;
          lastSignal = now;
          return;
        }
        if ((speechDetected && now - lastSignal >= 1200) || (!speechDetected && now - startedAt >= 8000)) {
          recorder.stop();
        }
      }, 150);
    } catch {
      /* VAD optionnelle */
    }
  }

  private cleanupRecording(): void {
    this.isRecording.set(false);
    if (this.vadTimer != null) window.clearInterval(this.vadTimer);
    if (this.maxTimer != null) window.clearTimeout(this.maxTimer);
    this.vadTimer = null;
    this.maxTimer = null;
    if (this.audioCtx) {
      void this.audioCtx.close();
      this.audioCtx = null;
    }
    if (this.stream) {
      this.stream.getTracks().forEach((t) => t.stop());
      this.stream = null;
    }
    this.recorder = null;
    this.chunks = [];
  }

  private async transcribeLocally(audio: Blob, lang: VoiceLang): Promise<void> {
    if (!audio.size) return;
    this.isProcessing.set(true);
    this.statusMessage.set('Je traite votre message vocal localement…');
    try {
      const res = await fetch(`/api/voice/transcribe?langue=${encodeURIComponent(lang)}`, {
        method: 'POST',
        headers: { 'Content-Type': audio.type || 'audio/webm' },
        body: audio,
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = (await res.json()) as { text?: string };
      const text = data.text?.trim() || '';
      if (text && this.onTranscriptCb) {
        this.statusMessage.set('');
        this.onTranscriptCb(text, audio, Math.round((performance.now() - this.startedAt) / 1000));
      } else {
        this.statusMessage.set('Je n’ai rien entendu. Réessayez ou saisissez votre question.');
      }
    } catch {
      this.statusMessage.set('Le traitement vocal a échoué. Vous pouvez saisir votre question.');
    } finally {
      this.isProcessing.set(false);
    }
  }

  private fallbackRecognition(lang: VoiceLang, onTranscript: Transcript): void {
    if (ALLOW_ONLINE_RECOGNITION) { this.tryWebSpeechRecognition(lang, onTranscript); return; }
    this.statusMessage.set('La reconnaissance vocale locale n’est pas installée sur ce poste. Vous pouvez saisir votre question.');
  }

  private tryWebSpeechRecognition(lang: VoiceLang, onTranscript: Transcript): void {
    const win = window as unknown as {
      SpeechRecognition?: new () => {
        lang: string;
        interimResults: boolean;
        maxAlternatives: number;
        onresult: (ev: { results: ArrayLike<ArrayLike<{ transcript: string }>> }) => void;
        onerror: () => void;
        onend: () => void;
        start: () => void;
      };
      webkitSpeechRecognition?: new () => {
        lang: string;
        interimResults: boolean;
        maxAlternatives: number;
        onresult: (ev: { results: ArrayLike<ArrayLike<{ transcript: string }>> }) => void;
        onerror: () => void;
        onend: () => void;
        start: () => void;
      };
    };
    const SpeechRec = win.SpeechRecognition || win.webkitSpeechRecognition;
    if (!SpeechRec) {
      this.statusMessage.set('L’enregistrement audio n’est pas pris en charge dans ce navigateur.');
      return;
    }

    const rec = new SpeechRec();
    rec.lang = lang === 'ar' ? 'ar-TN' : lang === 'en' ? 'en-US' : 'fr-FR';
    rec.interimResults = false;
    rec.maxAlternatives = 1;
    this.isRecording.set(true);
    this.statusMessage.set('Je vous écoute…');

    rec.onresult = (ev) => {
      const transcript = ev.results?.[0]?.[0]?.transcript?.trim();
      if (transcript) {
        this.statusMessage.set('');
        onTranscript(transcript);
      }
    };
    rec.onerror = () => {
      this.isRecording.set(false);
      this.statusMessage.set('Le traitement vocal a échoué. Vous pouvez saisir votre question.');
    };
    rec.onend = () => {
      this.isRecording.set(false);
    };
    rec.start();
  }

  async toggleSpeak(messageId: string, text: string, lang: VoiceLang | string): Promise<void> {
    if (this.speakingId() === messageId) {
      this.stopSpeaking();
      return;
    }
    this.stopSpeaking();
    const cleanText = text.replace(/\*\*/g, '').trim();
    if (!cleanText) return;

    this.speakingId.set(messageId);
    try {
      const res = await fetch('/api/voice/speech', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: cleanText, langue: lang }),
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const url = URL.createObjectURL(await res.blob());
      this.currentAudioUrl = url;
      this.currentAudio = new Audio(url);
      this.currentAudio.onended = () => this.stopSpeaking();
      this.currentAudio.onerror = () => this.stopSpeaking();
      await this.currentAudio.play();
      return;
    } catch {
      /* Fallback vers la synthèse vocale du navigateur */
    }

    if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
      try {
        window.speechSynthesis.cancel();
        const utterance = new SpeechSynthesisUtterance(cleanText);
        utterance.lang = ({ ar: 'ar-SA', en: 'en-US', de: 'de-DE', tr: 'tr-TR' } as Record<string, string>)[lang] ?? 'fr-FR';
        // Voix installées sur le poste seulement (les voix « en ligne » du navigateur envoient le texte à l'extérieur).
        const prefix = utterance.lang.slice(0, 2);
        const local = (await this.loadVoices()).filter((v) => v.localService && v.lang.toLowerCase().startsWith(prefix));
        if (!local.length) {
          this.statusMessage.set('Aucune voix de synthèse locale n’est installée pour cette langue.');
          this.speakingId.set(null);
          return;
        }
        utterance.voice = local.find((v) => v.lang.toLowerCase() === utterance.lang.toLowerCase()) ?? local[0];
        utterance.onend = () => {
          if (this.speakingId() === messageId) this.speakingId.set(null);
        };
        utterance.onerror = () => {
          if (this.speakingId() === messageId) this.speakingId.set(null);
        };
        window.speechSynthesis.speak(utterance);
        return;
      } catch {
        /* Ignoré */
      }
    }
    this.speakingId.set(null);
  }

  /** Chrome charge la liste des voix en différé : on attend l'événement au plus 1 s. */
  private async loadVoices(): Promise<SpeechSynthesisVoice[]> {
    const now = window.speechSynthesis.getVoices();
    if (now.length) return now;
    await new Promise<void>((r) => {
      window.speechSynthesis.addEventListener('voiceschanged', () => r(), { once: true });
      setTimeout(r, 1000);
    });
    return window.speechSynthesis.getVoices();
  }

  stopSpeaking(): void {
    if (this.currentAudio) {
      this.currentAudio.pause();
      this.currentAudio.src = '';
      this.currentAudio = null;
    }
    if (this.currentAudioUrl) {
      URL.revokeObjectURL(this.currentAudioUrl);
      this.currentAudioUrl = null;
    }
    if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
      window.speechSynthesis.cancel();
    }
    this.speakingId.set(null);
  }
}
