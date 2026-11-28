import { Injectable, inject, signal } from '@angular/core';
import { I18n } from './i18n.service';
import { Ui } from './ui.service';

interface SpeechRec {
  lang: string; interimResults: boolean; onstart: () => void; onend: () => void; onerror: () => void;
  onresult: (e: { results: ArrayLike<ArrayLike<{ transcript: string }>> }) => void; start(): void; stop(): void;
}
type SpeechRecCtor = new () => SpeechRec;

/* Synthèse vocale (lecture des réponses) et dictée (voix → texte) */
@Injectable({ providedIn: 'root' })
export class Voice {
  private i = inject(I18n); private ui = inject(Ui);
  readonly tts = signal(false);
  readonly listening = signal(false);
  readonly speaking = signal(false);
  private rec: SpeechRec | null = null;

  speak(text: string): void {
    if (!('speechSynthesis' in window)) { this.ui.toast(this.i.t('noTts')); return; }
    speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance(text.replace(/https?:\S+/g, ''));
    u.lang = this.i.voiceLang(); u.rate = 1.02;
    u.onstart = () => this.speaking.set(true); u.onend = u.onerror = () => this.speaking.set(false);
    speechSynthesis.speak(u);
  }
  toggleTts(): void {
    this.tts.update(v => !v);
    this.ui.toast(this.i.t(this.tts() ? 'ttsOn' : 'ttsOff'));
    if (this.tts()) this.speak(this.i.t('ttsOn'));
    else if ('speechSynthesis' in window) { speechSynthesis.cancel(); this.speaking.set(false); }
  }
  mic(onText: (text: string) => void): void {
    const w = window as unknown as { SpeechRecognition?: SpeechRecCtor; webkitSpeechRecognition?: SpeechRecCtor };
    const SR = w.SpeechRecognition ?? w.webkitSpeechRecognition;
    if (!SR) { this.ui.toast(this.i.t('noStt')); return; }
    if (this.listening()) { this.rec?.stop(); return; }
    const r = (this.rec = new SR());
    r.lang = this.i.voiceLang(); r.interimResults = false;
    r.onstart = () => { this.listening.set(true); this.ui.toast(this.i.t('micOn')); };
    r.onend = r.onerror = () => this.listening.set(false);
    r.onresult = e => onText(e.results[0][0].transcript);
    r.start();
  }
}
