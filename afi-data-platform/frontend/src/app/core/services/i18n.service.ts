import { Injectable, effect, signal } from '@angular/core';
import { DICTIONARY, I18nKey, Lang } from '../i18n/dictionary';

const LANG_KEY = 'afi-carte-lang';

@Injectable({ providedIn: 'root' })
export class I18nService {
  readonly lang = signal<Lang>(this.load());

  constructor() {
    effect(() => {
      const lang = this.lang();
      document.documentElement.lang = lang;
      document.documentElement.dir = lang === 'ar' ? 'rtl' : 'ltr';
      try { localStorage.setItem(LANG_KEY, lang); } catch { /* ignoré */ }
    });
  }

  t(key: I18nKey): string {
    return DICTIONARY[this.lang()][key] ?? DICTIONARY.fr[key];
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
