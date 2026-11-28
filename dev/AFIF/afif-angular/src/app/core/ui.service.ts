import { Injectable, effect, inject, signal } from '@angular/core';
import { Router } from '@angular/router';

type Theme = 'light' | 'dark';
@Injectable({ providedIn: 'root' })
export class Ui {
  readonly theme = signal<Theme>(this.initialTheme());
  private router = inject(Router);
  readonly toastMsg = signal('');
  readonly toastOn = signal(false);
  private timer?: ReturnType<typeof setTimeout>;
  constructor() {
    effect(() => { document.documentElement.dataset['theme'] = this.theme(); });
  }
  /** Va au tableau de bord de la direction (espace employé). */
  goBoard(): void { this.router.navigateByUrl('/espace/pilotage'); }
  private initialTheme(): Theme {
    try { const t = localStorage.getItem('afif-theme'); if (t === 'light' || t === 'dark') return t; } catch { /* ignoré */ }
    return 'light';
  }
  toggleTheme(): void {
    const m: Theme = this.theme() === 'dark' ? 'light' : 'dark';
    this.theme.set(m);
    try { localStorage.setItem('afif-theme', m); } catch { /* ignoré */ }
  }
  toast(msg: string): void {
    this.toastMsg.set(msg); this.toastOn.set(true);
    clearTimeout(this.timer); this.timer = setTimeout(() => this.toastOn.set(false), 3800);
  }
}
