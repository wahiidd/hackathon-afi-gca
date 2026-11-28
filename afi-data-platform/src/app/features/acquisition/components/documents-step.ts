import { Component, OnDestroy, computed, inject, signal } from '@angular/core';
import { DecimalPipe } from '@angular/common';
import { I18nService } from '../../../core/services/i18n.service';
import { AcquisitionService } from '../services/acquisition.service';
import { DOC_LABELS, DocType } from '../models/acquisition.model';
import { optionalDocs, requiredDocs } from '../models/acquisition.validators';

const MAX_BYTES = 5 * 1024 * 1024;
const ACCEPT = '.pdf,.jpg,.jpeg,.png,application/pdf,image/jpeg,image/png';

/**
 * Étape 5 : pièces justificatives. Les fichiers sont lus et vérifiés dans le navigateur (type réel, taille)
 * et restent en mémoire : rien n'est envoyé ni enregistré dans cette démonstration.
 */
@Component({
  selector: 'app-acq-documents',
  imports: [DecimalPipe],
  template: `
    <p class="acq-hint">{{ i18n.tr('Formats acceptés : PDF, JPG, JPEG, PNG · 5 Mo maximum par fichier.') }}</p>
    <div class="acq-docs">
      @for (t of slots(); track t.type) {
        @let doc = docOf(t.type);
        <div class="acq-drop" [class.over]="over() === t.type" [class.done]="!!doc" [class.missing]="t.required && !doc && showAll()"
             (dragover)="$event.preventDefault(); over.set(t.type)" (dragleave)="over.set(null)" (drop)="drop($event, t.type)">
          <header>
            <b>{{ i18n.tr(labels[t.type]) }}</b>
            <span class="chip" [class.chip-taken]="!t.required">{{ i18n.tr(t.required ? 'Obligatoire' : 'Facultatif') }}</span>
          </header>
          @if (progress()[t.type] !== undefined && progress()[t.type]! < 100) {
            <div class="acq-progress"><i [style.width.%]="progress()[t.type]"></i></div>
          } @else if (doc) {
            <div class="acq-file">
              @if (previews()[t.type]; as url) {
                @if (doc.mime === 'application/pdf') { <a [href]="url" target="_blank" rel="noopener" class="acq-pdf">PDF</a> }
                @else { <img [src]="url" alt=""> }
              }
              <div><b>{{ doc.fileName }}</b><small>{{ doc.size / 1024 | number:'1.0-0' }} Ko</small></div>
              <label class="pill">{{ i18n.tr('Remplacer') }}<input type="file" hidden [accept]="accept" (change)="pick($event, t.type)"></label>
              <button class="pill" type="button" (click)="remove(t.type)">{{ i18n.tr('Supprimer') }}</button>
            </div>
          } @else {
            <label class="acq-drop-zone">
              <span>⬆︎ {{ i18n.tr('Glissez le fichier ici ou') }} <u>{{ i18n.tr('choisissez un fichier') }}</u></span>
              <input type="file" hidden [accept]="accept" (change)="pick($event, t.type)">
            </label>
          }
          @if (errors()[t.type]; as e) { <small class="acq-err">{{ i18n.tr(e) }}</small> }
        </div>
      }
    </div>
    <p class="fine">🔒 {{ i18n.tr('Démonstration : les pièces restent dans ce navigateur, elles ne sont ni envoyées ni conservées après fermeture de l’onglet.') }}</p>
  `,
})
export class DocumentsStep implements OnDestroy {
  protected readonly i18n = inject(I18nService);
  protected readonly acq = inject(AcquisitionService);
  protected readonly labels = DOC_LABELS;
  protected readonly accept = ACCEPT;
  protected readonly over = signal<DocType | null>(null);
  protected readonly progress = signal<Partial<Record<DocType, number>>>({});
  protected readonly errors = signal<Partial<Record<DocType, string>>>({});
  protected readonly previews = signal<Partial<Record<DocType, string>>>({});
  protected readonly showAll = computed(() => this.acq.attempted().has(4));

  protected readonly slots = computed(() => {
    const d = this.acq.draft();
    return [...requiredDocs(d).map((type) => ({ type, required: true })), ...optionalDocs(d).map((type) => ({ type, required: false }))];
  });

  constructor() {
    for (const [type, file] of this.acq.files) this.setPreview(type, file);
  }

  protected docOf(t: DocType) { return this.acq.draft().documents.find((d) => d.type === t) ?? null; }

  protected drop(e: DragEvent, t: DocType): void {
    e.preventDefault();
    this.over.set(null);
    const f = e.dataTransfer?.files?.[0];
    if (f) void this.load(f, t);
  }

  protected pick(e: Event, t: DocType): void {
    const input = e.target as HTMLInputElement;
    const f = input.files?.[0];
    input.value = '';
    if (f) void this.load(f, t);
  }

  protected remove(t: DocType): void {
    this.acq.detach(t);
    this.revoke(t);
  }

  private async load(file: File, t: DocType): Promise<void> {
    this.errors.update((x) => ({ ...x, [t]: undefined }));
    if (file.size > MAX_BYTES) return this.fail(t, 'Fichier trop volumineux (5 Mo maximum).');
    if (!/\.(pdf|jpe?g|png)$/i.test(file.name)) return this.fail(t, 'Format refusé : PDF, JPG ou PNG uniquement.');
    const buf = await this.read(file, t);
    if (!buf) return this.fail(t, 'Lecture du fichier impossible.');
    // Vérifie le contenu réel (signature du fichier), pas seulement l'extension.
    const b = new Uint8Array(buf.slice(0, 4));
    const isPdf = b[0] === 0x25 && b[1] === 0x50 && b[2] === 0x44 && b[3] === 0x46;
    const isPng = b[0] === 0x89 && b[1] === 0x50 && b[2] === 0x4e && b[3] === 0x47;
    const isJpg = b[0] === 0xff && b[1] === 0xd8 && b[2] === 0xff;
    if (!isPdf && !isPng && !isJpg) return this.fail(t, 'Le contenu du fichier ne correspond pas à un PDF, JPG ou PNG.');
    const typed = new File([buf], file.name, { type: isPdf ? 'application/pdf' : isPng ? 'image/png' : 'image/jpeg' });
    this.acq.attach(t, typed);
    this.setPreview(t, typed);
  }

  private read(file: File, t: DocType): Promise<ArrayBuffer | null> {
    return new Promise((resolve) => {
      const r = new FileReader();
      r.onprogress = (e) => { if (e.lengthComputable) this.progress.update((x) => ({ ...x, [t]: Math.round((e.loaded / e.total) * 100) })); };
      r.onload = () => { this.progress.update((x) => ({ ...x, [t]: 100 })); resolve(r.result as ArrayBuffer); };
      r.onerror = () => { this.progress.update((x) => ({ ...x, [t]: undefined })); resolve(null); };
      this.progress.update((x) => ({ ...x, [t]: 0 }));
      r.readAsArrayBuffer(file);
    });
  }

  private fail(t: DocType, msg: string): void {
    this.progress.update((x) => ({ ...x, [t]: undefined }));
    this.errors.update((x) => ({ ...x, [t]: msg }));
  }

  private setPreview(t: DocType, f: File): void {
    this.revoke(t);
    this.previews.update((x) => ({ ...x, [t]: URL.createObjectURL(f) }));
  }

  private revoke(t: DocType): void {
    const u = this.previews()[t];
    if (u) URL.revokeObjectURL(u);
    this.previews.update((x) => ({ ...x, [t]: undefined }));
  }

  ngOnDestroy(): void { for (const u of Object.values(this.previews())) if (u) URL.revokeObjectURL(u); }
}
