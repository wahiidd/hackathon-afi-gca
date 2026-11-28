import { Injectable, effect, signal } from '@angular/core';
import { ASSIST, UNIQUE_PROMPTS, H, HC, LANGS, LOC, X } from './i18n.data';
import { T } from './i18n.data';
import { TX } from './tx';
import type { Lang, Localized } from './models';

const TX_IDX: Record<string, number> = { ar: 0, en: 1, tnh: 2 };
const MISSING = new Set<string>();
const isLang = (x: unknown): x is Lang => LANGS.includes(x as Lang);
const stored = (): string | null => { try { return localStorage.getItem('afif-lang'); } catch { return null; } };

@Injectable({ providedIn: 'root' })
export class I18n {
  readonly langs = LANGS;
  readonly lang = signal<Lang>([new URLSearchParams(location.search).get('lang'), stored()].find(isLang) ?? 'fr');
  constructor() {
    effect(() => {
      const l = this.lang(), d = document.documentElement;
      d.lang = l === 'tnh' ? 'aeb-Latn' : l; d.dir = l === 'ar' ? 'rtl' : 'ltr';
    });
  }
  set(l: Lang): void { this.lang.set(l); try { localStorage.setItem('afif-lang', l); } catch { /* stockage indisponible */ } }
  readonly t = (k: string): string => T[this.lang()][k] ?? T['fr'][k] ?? k;
  /** Traduction des textes de l'espace employé : clé = texte français, paramètres {x}. */
  readonly tx = (fr: string, p?: Record<string, string | number>): string => {
    const l = this.lang();
    let s = fr;
    if (l !== 'fr' && fr) {
      const e = TX[fr];
      if (e) s = e[TX_IDX[l]] || fr;
      else if (!MISSING.has(fr)) { MISSING.add(fr); console.warn('[i18n] traduction manquante :', fr); }
    }
    if (p) for (const k of Object.keys(p)) s = s.split('{' + k + '}').join(String(p[k]));
    return s;
  };
  readonly loc = (): string => LOC[this.lang()];
  readonly nm = (m: Localized): string => m[this.lang()];
  readonly num = (n: number): string => n.toLocaleString(LOC[this.lang()]);
  readonly fmt = (d: Date): string => d.toLocaleDateString(LOC[this.lang()]);
  home = () => H[this.lang()];
  hero = () => HC[this.lang()];
  x = () => X[this.lang()];
  desc = (id: string): string => (H[this.lang()] as unknown as Record<string, string>)['d_' + id];
  prompts = (_id?: string): string[] => UNIQUE_PROMPTS[this.lang()];
  voiceLang = (): string => ({ fr: 'fr-FR', ar: 'ar-TN', en: 'en-US', tnh: 'ar-TN' })[this.lang()];
}
