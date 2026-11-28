import { Component, Directive, ElementRef, Pipe, PipeTransform, computed, effect, inject, input, signal } from '@angular/core';
import { DomSanitizer, SafeHtml } from '@angular/platform-browser';
import { IC } from '../core/icons';
import { NAT, NATS } from '../core/i18n.data';
import { I18n } from '../core/i18n.service';
import type { Lang } from '../core/models';
import { Portfolio } from '../core/portfolio.service';
import { Ui } from '../core/ui.service';

/** HTML statique de confiance (icônes SVG, contenu des données de démonstration). */
@Pipe({ name: 'safe' })
export class SafePipe implements PipeTransform {
  private s = inject(DomSanitizer);
  transform(html: string): SafeHtml { return this.s.bypassSecurityTrustHtml(html); }
}

@Component({ selector: 'app-icon', template: '', host: { style: 'display:contents', '[innerHTML]': 'html()', '[attr.data-i]': 'name()' } })
export class Icon {
  readonly name = input.required<string>();
  private s = inject(DomSanitizer);
  protected html = computed(() => this.s.bypassSecurityTrustHtml(IC[this.name()] ?? ''));
}

/** Anime la largeur d'une barre de progression (0 → valeur). */
@Directive({ selector: 'i[afW]' })
export class BarWidth {
  readonly w = input.required<number>({ alias: 'afW' });
  constructor() {
    const el = inject<ElementRef<HTMLElement>>(ElementRef).nativeElement;
    effect(() => { const v = this.w(); setTimeout(() => { el.style.width = v + '%'; }, 60); });
  }
}

const LN: Record<Lang, [string, string]> = { fr: ['FR', 'Français'], ar: ['AR', 'العربية'], en: ['EN', 'English'], tnh: ['TN', 'Tounsi'] };
@Component({
  selector: 'app-lang', imports: [Icon],
  host: { '(document:click)': 'close($event)', '(keydown.escape)': 'open.set(false)' },
  template: `<div class="lg2"><button class="lg2b" [attr.aria-expanded]="open()" aria-haspopup="listbox" [attr.aria-label]="i.t('langAria')" (click)="open.set(!open())">
    <app-icon name="globe" /><b>{{ LN[i.lang()][0] }}</b><app-icon name="chevd" /></button>
    @if (open()) {<ul class="lg2m" role="listbox">@for (x of i.langs; track x) {<li role="option" [attr.aria-selected]="i.lang() === x"><button (click)="pick(x)"><b>{{ LN[x][0] }}</b> {{ LN[x][1] }}@if (i.lang() === x) {<app-icon name="check" />}</button></li>}</ul>}</div>`,
})
export class LangSwitch {
  i = inject(I18n); LN = LN; open = signal(false); private el = inject<ElementRef<HTMLElement>>(ElementRef);
  pick(x: Lang): void { this.i.set(x); this.open.set(false); }
  close(e: Event): void { if (!this.el.nativeElement.contains(e.target as Node)) this.open.set(false); }
}

@Component({
  selector: 'app-theme', imports: [Icon],
  template: `<button class="thb" [attr.aria-label]="i.t('theme')" [title]="i.t('theme')" (click)="ui.toggleTheme()"><app-icon [name]="ui.theme() === 'dark' ? 'sun' : 'moon'" /></button>`,
})
export class ThemeSwitch { i = inject(I18n); ui = inject(Ui); }

@Component({
  selector: 'app-exp-bar', imports: [Icon],
  template: `<div class="expbar"><span class="ttl"><app-icon name="doc" /> {{ i.t('exp') }}</span>
    <button class="btn p" (click)="p.exportPdf()"><app-icon name="pdf" /> {{ i.t('expPdf') }}</button>
    <button class="btn" (click)="p.exportCsv(sec())"><app-icon name="csv" /> {{ i.t('expCsv') }}</button></div>`,
})
export class ExpBar { sec = input.required<string>(); i = inject(I18n); p = inject(Portfolio); }

@Component({
  selector: 'app-nat-bar',
  template: `<div class="natbar"><span class="lbl">{{ i.t('tn') }} :</span>@for (n of NATS[k()]; track n) {<span class="tag">{{ NAT[i.lang()][n] }}</span>}</div>`,
})
export class NatBar { k = input.required<string>(); i = inject(I18n); NATS = NATS; NAT = NAT; }

