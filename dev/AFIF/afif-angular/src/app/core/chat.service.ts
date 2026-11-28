import { HttpClient } from '@angular/common/http';
import { Injectable, inject, signal } from '@angular/core';
import { firstValueFrom } from 'rxjs';
import { CONFIG } from './config';
import { I18n } from './i18n.service';
import { mock } from './mock';
import type { AfifResponse, Attachment, ChatMsg } from './models';
import { Ui } from './ui.service';
import { Voice } from './voice.service';

const MAX_BYTES = 10 * 1024 * 1024;
const asDataURL = (file: File): Promise<Attachment> => new Promise((resolve, reject) => {
  const r = new FileReader();
  r.onload = () => typeof r.result === 'string' ? resolve({ name: file.name, type: file.type || 'application/octet-stream', data: r.result }) : reject(new Error('FileReader returned no data'));
  r.onerror = () => reject(r.error ?? new Error('FileReader failed'));
  r.readAsDataURL(file);
});

@Injectable({ providedIn: 'root' })
export class Chat {
  private http = inject(HttpClient); private i = inject(I18n); private ui = inject(Ui); private voice = inject(Voice);
  readonly hist = signal<Record<string, ChatMsg[]>>({ afif: [] });
  /** Identifiant de l'unique assistant. */
  readonly id = 'afif';
  readonly typing = signal<string | null>(null);
  readonly pending = signal<File[]>([]);

  private push(id: string, m: ChatMsg): void { this.hist.update(h => ({ ...h, [id]: [...h[id], m] })); }

  clear(id: string): void { this.hist.update(h => ({ ...h, [id]: [] })); this.pending.set([]); }
  addFiles(list: FileList | null): void {
    for (const f of Array.from(list ?? [])) {
      const total = this.pending().reduce((s, x) => s + x.size, 0);
      if (f.size > MAX_BYTES || total + f.size > MAX_BYTES) { this.ui.toast(this.i.t('fileTooLarge')); continue; }
      this.pending.update(p => [...p, f]);
    }
  }
  removeFile(n: number): void { this.pending.update(p => p.filter((_, k) => k !== n)); }

  async ask(id: string, text: string, files: File[] = []): Promise<void> {
    if (!text.trim() && !files.length) return;
    let attachments: Attachment[];
    try { attachments = await Promise.all(files.map(asDataURL)); }
    catch (e) { console.error('Unable to read selected attachment', e); this.pending.update(p => [...files, ...p]); this.ui.toast(this.i.t('fileReadError')); return; }
    this.push(id, { role: 'u', text, attachments });
    this.typing.set(id);
    let r: AfifResponse;
    try { r = await this.call(id, text, attachments); }
    catch (e) { console.error('AFIF request failed', e); r = { answer: this.i.t('err'), sources: [], categories: [], contact: this.i.t('cfContactFallback') }; }
    this.typing.set(null);
    this.push(id, { role: 'a', text: r.answer, categories: r.categories, sources: r.sources, conflicts: r.conflicts, contact: r.contact, needsValidation: r.needsValidation });
    if (this.voice.tts()) this.voice.speak(r.answer);
  }

  private async call(assistant: string, message: string, attachments: Attachment[]): Promise<AfifResponse> {
    if (!CONFIG.MOCK) {
      const body = { assistant, message, lang: this.i.lang(), ...(attachments.length ? { attachments } : {}) };
      const res = await firstValueFrom(this.http.post<AfifResponse>(CONFIG.AFIF_URL + '/chat', body));
      if (!res || typeof res.answer !== 'string') throw new Error('AFIF response is missing an answer');
      return res;
    }
    await new Promise(r => setTimeout(r, 650));
    return mock(assistant, this.i.lang(), message);
  }
}
