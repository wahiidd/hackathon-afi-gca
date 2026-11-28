import { Injectable, effect, inject, signal } from '@angular/core';
import { Title } from '@angular/platform-browser';
import { RouterStateSnapshot, TitleStrategy } from '@angular/router';
import { I18n } from './i18n.service';

/** Titre d'onglet traduit : la route fournit la clé française, suffixe « — AFIF ». Mis à jour au changement de langue. */
@Injectable({ providedIn: 'root' })
export class AfifTitle extends TitleStrategy {
  private i = inject(I18n); private title = inject(Title);
  private key = signal<string | undefined>(undefined);
  constructor() {
    super();
    effect(() => { const k = this.key(); this.title.setTitle(k ? `${this.i.tx(k)} — AFIF` : 'AFIF'); });
  }
  override updateTitle(snapshot: RouterStateSnapshot): void { this.key.set(this.buildTitle(snapshot)); }
}
