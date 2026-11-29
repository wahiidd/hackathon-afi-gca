export type Segment = { kind: 'text' | 'zone' | 'lot' | 'choix' | 'pdf'; text: string; id?: string };
const BALISE = /\[\[(ZONE|LOT|CHOIX|PDF):([^\]]*)\]\]/g;

/** Découpe un texte d'Afifa en segments (texte, lien de zone, bouton de choix…), sans jamais injecter de HTML. */
export function segments(text: string): Segment[] {
  const out: Segment[] = [];
  let last = 0;
  for (const m of text.matchAll(BALISE)) {
    if (m.index! > last) out.push({ kind: 'text', text: text.slice(last, m.index) });
    const [id, ...rest] = m[2].split(':');
    const kind = m[1].toLowerCase() as Segment['kind'];
    out.push(kind === 'choix' ? { kind, text: m[2] } : kind === 'pdf' ? { kind, text: rest.join(':') || id, id } : { kind, text: rest.join(':') || id, id });
    last = m.index! + m[0].length;
  }
  if (last < text.length) out.push({ kind: 'text', text: text.slice(last) });
  return out;
}
