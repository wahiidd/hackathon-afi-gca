import { Injectable, signal } from '@angular/core';

/** Conversation enregistrée dans ce navigateur (rien n'est envoyé ailleurs). */
export interface SavedConversation<M = unknown> {
  id: string;
  title: string;
  updatedAt: string;
  sessionId: string;
  messages: M[];
}

const KEY = 'afi-dalila-historique-v1';
const MAX = 30;

/** Historique des conversations avec Afifa : 30 au plus, la plus récente en premier. */
@Injectable({ providedIn: 'root' })
export class ChatHistoryService {
  readonly list = signal<SavedConversation[]>(this.load());
  /** Conversation ouverte : retrouvée quand on rouvre le panneau d’Afifa. */
  readonly currentId = signal<string | null>(this.list()[0]?.id ?? null);

  get(id: string): SavedConversation | undefined { return this.list().find((c) => c.id === id); }

  save(conv: SavedConversation): void {
    if (!conv.messages.length) return;
    this.list.update((l) => [conv, ...l.filter((c) => c.id !== conv.id)].slice(0, MAX));
    this.currentId.set(conv.id);
    this.persist();
  }

  remove(id: string): void {
    this.list.update((l) => l.filter((c) => c.id !== id));
    if (this.currentId() === id) this.currentId.set(null);
    this.persist();
  }

  newId(): string { return `conv-${Date.now().toString(36)}`; }

  private persist(): void {
    try { localStorage.setItem(KEY, JSON.stringify(this.list())); }
    catch { this.list.update((l) => l.slice(0, Math.max(1, l.length - 5))); } // stockage plein : on oublie les plus anciennes
  }

  private load(): SavedConversation[] {
    try {
      // L'assistante s'appelait Dalila : les anciens messages portent encore sender 'dalila'.
      const list = JSON.parse(localStorage.getItem(KEY) ?? '[]') as SavedConversation<{ sender?: string }>[];
      return list.map((c) => ({ ...c, messages: c.messages.map((m) => (m.sender === 'dalila' ? { ...m, sender: 'afifa' } : m)) }));
    } catch { return []; }
  }
}
