import { Injectable, effect, signal } from '@angular/core';
import { DICTIONARY, I18nKey, Lang } from '../i18n/dictionary';

const LANG_KEY = 'afi-carte-lang';

@Injectable({ providedIn: 'root' })
export class I18nService {
  readonly lang = signal<Lang>(this.load());
  /** Traductions EN/AR, chargées à part au premier passage en anglais ou en arabe (le français n'en a pas besoin). */
  private readonly table = signal<Record<'en' | 'ar', Record<string, string>> | null>(null);

  constructor() {
    effect(() => {
      const lang = this.lang();
      document.documentElement.lang = lang;
      document.documentElement.dir = lang === 'ar' ? 'rtl' : 'ltr';
      try { localStorage.setItem(LANG_KEY, lang); } catch { /* ignoré */ }
      if (lang !== 'fr' && !this.table()) void import('../i18n/translations').then((m) => this.table.set(m.TRANSLATIONS));
    });
  }

  t(key: I18nKey): string {
    return DICTIONARY[this.lang()][key] ?? DICTIONARY.fr[key];
  }

  /**
   * Traduit un texte de l'interface écrit en français (voir core/i18n/translations.ts).
   * Les paramètres {nom} sont remplacés après traduction. Texte inconnu = renvoyé en français.
   */
  tr(fr: string | null | undefined, params?: Record<string, string | number | null | undefined>): string {
    if (fr == null) return '';
    const lang = this.lang();
    let out = lang === 'fr' ? fr : (this.table()?.[lang][fr] ?? fr);
    if (params) for (const [k, v] of Object.entries(params)) out = out.split(`{${k}}`).join(String(v ?? ''));
    return out;
  }

  setLang(value: string): void {
    if (value === 'fr' || value === 'en' || value === 'ar') this.lang.set(value);
  }

  private load(): Lang {
    try {
      const saved = localStorage.getItem(LANG_KEY);
      return saved === 'en' || saved === 'ar' ? saved : 'fr';
    } catch {
      return 'fr';
    }
  }
}
