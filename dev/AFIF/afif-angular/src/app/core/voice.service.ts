import { Injectable, inject, signal } from '@angular/core';
import { I18n } from './i18n.service';
import { Ui } from './ui.service';

interface SpeechRec {
  lang: string; interimResults: boolean; onstart: () => void; onend: () => void; onerror: () => void;
  onresult: (e: { results: ArrayLike<ArrayLike<{ transcript: string }>> }) => void; start(): void; stop(): void;
}
type SpeechRecCtor = new () => SpeechRec;

/* Drapeau de configuration de la dictée (reconnaissance vocale du navigateur).
   Désactivée par défaut : Chrome envoie alors l'audio à un service en ligne, ce qui va à l'encontre
   de la règle « tout tourne en local » (../../../../../../CLAUDE.md, contrainte n° 1 : aucune API externe).
   Le micro est masqué tant que ce drapeau vaut false. La synthèse vocale (lecture) reste active.
   À remplacer par une reconnaissance locale (faster-whisper / whisper.cpp) dans une issue séparée. */
export const DICTEE_NAVIGATEUR_ACTIVEE = false;

/* Synthèse vocale (lecture des réponses) et dictée (voix → texte) */
@Injectable({ providedIn: 'root' })
export class Voice {
  private i = inject(I18n); private ui = inject(Ui);
  /* Dictée visible et utilisable seulement si le drapeau est activé */
  readonly sttEnabled = DICTEE_NAVIGATEUR_ACTIVEE;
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
    if (!this.sttEnabled) return; /* voir DICTEE_NAVIGATEUR_ACTIVEE : aucun audio envoyé à un service en ligne */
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
