import { Component, inject } from '@angular/core';
import { Router } from '@angular/router';
import { robotSVG } from '../core/icons';
import { I18n } from '../core/i18n.service';
import { Voice } from '../core/voice.service';
import { SafePipe } from '../shared/shared';

/** Robot AFIF flottant : ouvre directement l'assistant unique ; animation pendant la lecture vocale. */
@Component({
  selector: 'app-bot', imports: [SafePipe],
  template: `<div class="bot">
  <button class="botbtn" id="botBtn" [class.speaking]="voice.speaking()" [attr.aria-label]="i.t('asstName')" [title]="i.t('asstName')" (click)="open()" [innerHTML]="robot | safe"></button>
</div>`,
})
export class Bot {
  i = inject(I18n); voice = inject(Voice); private router = inject(Router);
  robot = robotSVG('b');
  open(): void { this.router.navigateByUrl('/espace/assistant'); }
}
