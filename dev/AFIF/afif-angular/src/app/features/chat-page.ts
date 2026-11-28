import { Component, ElementRef, OnDestroy, computed, effect, inject, viewChild } from '@angular/core';
import { Ui } from '../core/ui.service';
import { Chat } from '../core/chat.service';
import { I18n } from '../core/i18n.service';
import { robotSVG } from '../core/icons';
import type { ChatMsg } from '../core/models';
import { Voice } from '../core/voice.service';
import { Icon, NatBar, SafePipe } from '../shared/shared';

@Component({
  selector: 'app-chat-page', imports: [Icon, NatBar, SafePipe],
  template: `
<div class="shell">
  <aside class="side">
    <div class="card">
      <div class="who"><span class="avatar s" [innerHTML]="robotA | safe"></span><b>{{ i.t('asstName') }}<small>{{ i.t('asstSub') }}</small></b></div>
      <button class="newc" (click)="chat.clear(id())"><app-icon name="pen" /> {{ i.t('newConv') }}</button>
      <h3><app-icon name="bolt" /> {{ i.t('quick') }}</h3>
      <div class="qlist">@for (p of i.prompts(id()); track p) {<button (click)="chat.ask(id(), p)"><app-icon name="chat" /> {{ p }}</button>}</div>
      <h3><app-icon name="clock" /> {{ i.t('convs') }}</h3>
      <p class="empty">{{ i.t('convsNote') }}</p>
    </div>
    <button class="backcard" (click)="ui.goBoard()"><app-icon name="map" /><span><b>{{ i.t('backBoard') }}</b><small>{{ i.t('backBoardSub') }}</small></span><span class="go"><app-icon name="chev" /></span></button>
  </aside>
  <section class="chatmain">
    <app-nat-bar k="chat" />
    <div class="msgs" id="msgs" #box aria-live="polite">
      @for (m of msgs(); track $index) {
        @if (m.role === 'u') {
          <div class="m u">@if (m.text) {<div>{{ m.text }}</div>}
            @for (f of m.attachments; track $index) {<a class="message-attachment" [href]="f.data" [download]="f.name">
              @if (f.type.startsWith('image/')) {<img [src]="f.data" [alt]="f.name">} @else {<app-icon name="doc" />}<span>{{ f.name }}</span></a>}</div>
        } @else {
          <div class="m">{{ m.text }}
            @if (m.categories?.length) {<div class="tags" [attr.aria-label]="i.t('nat')">@for (c of m.categories; track $index) {<span class="tag">{{ c }}</span>}</div>}
            @if (src(m); as s) {<div class="src">{{ i.t('src') }} : {{ s }}</div>} @else {<div class="val">{{ i.t('cfNoSource') }}</div>}
            @if (conflicts(m); as c) {<div class="val"><b>{{ i.t('cfConflict') }} :</b> {{ c }}</div>}
            @if (m.contact) {<div class="src"><b>{{ i.t('cfContact') }} :</b> {{ m.contact }}</div>}
            @if (m.needsValidation) {<div class="val">{{ i.t('needs') }}</div>}
          </div>
        }
      } @empty {
        <div class="welcome">
          <span class="avatar l" [innerHTML]="robotB | safe"></span>
          <h1>{{ i.t('howHelp') }}</h1>
          <p>{{ i.t('hi') }}</p>
          <p class="sub">{{ i.t('asstSub') }}</p>
          <div class="gov" style="justify-content:center;margin-top:16px;text-align:start"><app-icon name="scale" /><span>{{ i.t('gov') }}</span></div>
          <div class="sugs">@for (p of i.prompts(id()); track p) {<button (click)="chat.ask(id(), p)"><app-icon name="chat" /> {{ p }}</button>}</div>
        </div>
      }
      @if (chat.typing() === id()) {<div class="m"><span class="typ"><span></span><span></span><span></span></span></div>}
    </div>
    <div class="composer"><div class="in">
      <input id="inp" #inp [placeholder]="i.t('ph1')" [attr.aria-label]="i.t('ph1')" autocomplete="off" (keydown.enter)="send()">
      <button class="icb d" [attr.aria-pressed]="voice.tts()" [title]="i.t('ttsTip')" [attr.aria-label]="i.t('ttsTip')" (click)="voice.toggleTts()"><app-icon name="spk" /></button>
      <button class="icb d" type="button" [attr.aria-label]="i.t('attach')" [title]="i.t('attach')" (click)="file.click()"><app-icon name="attach" /></button>
      @if (voice.sttEnabled) {<button class="icb d" [class.rec]="voice.listening()" [attr.aria-pressed]="voice.listening()" [title]="i.t('micTip')" [attr.aria-label]="i.t('micTip')" (click)="dictate()"><app-icon name="mic" /></button>}
      <input #file type="file" accept="image/*,.pdf,.doc,.docx,.xls,.xlsx,.txt,.csv" multiple hidden (change)="chat.addFiles(file.files); file.value = ''">
      <button class="btn p" id="go" [attr.aria-label]="i.t('send')" (click)="send()"><app-icon name="up" /></button>
    </div>
    <div class="pending-attachments">@for (f of chat.pending(); track $index) {<span class="attachment-chip">{{ f.name }}<button type="button" [attr.aria-label]="i.t('removeAttachment')" (click)="chat.removeFile($index)">×</button></span>}</div>
    <p class="disc">{{ i.t('disclaimer') }}</p></div>
  </section>
</div>`,
})
export class ChatPage implements OnDestroy {
  i = inject(I18n); chat = inject(Chat); voice = inject(Voice); ui = inject(Ui);
  robotA = robotSVG('a'); robotB = robotSVG('c');
  id = computed(() => this.chat.id);
  msgs = computed(() => this.chat.hist()[this.id()] ?? []);
  private box = viewChild.required<ElementRef<HTMLElement>>('box');
  private inp = viewChild.required<ElementRef<HTMLInputElement>>('inp');
  constructor() {
    effect(() => { this.msgs(); this.chat.typing(); setTimeout(() => { const b = this.box().nativeElement; b.scrollTop = b.scrollHeight; }); });
  }
  dictate(): void { this.voice.mic(txt => this.chat.ask(this.id(), txt)); }
  send(): void {
    const el = this.inp().nativeElement, text = el.value, files = this.chat.pending();
    if (!text.trim() && !files.length) return;
    el.value = ''; this.chat.pending.set([]); this.chat.ask(this.id(), text, files);
  }
  src(m: ChatMsg): string { return (m.sources ?? []).map(s => `${s.label} (${s.version || '—'}; ${s.date || this.i.t('cfSourceDateMissing')})`).join(' ; '); }
  conflicts(m: ChatMsg): string { return (m.conflicts ?? []).map(c => typeof c === 'string' ? c : c.description || c.summary || '').filter(Boolean).join(' ; '); }
  ngOnDestroy(): void { this.chat.pending.set([]); }
}
