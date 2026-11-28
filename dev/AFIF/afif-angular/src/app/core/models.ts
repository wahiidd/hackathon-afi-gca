export type Lang = 'fr' | 'ar' | 'en' | 'tnh';
export interface Localized { fr: string; ar: string; en: string; tnh: string }
export type Status = 'late' | 'risk' | 'ok';
export type Tab = 'port' | 'fin' | 'plan' | 'ris' | 'conf' | 'suivi';
export interface Market extends Localized { id: string; mt: number; phase: 'exec' | 'pass'; phys: number; fin: number; delay: number; echeance: string }
export interface Decision extends Localized { id: string }
export type ProcId = 'appOffre' | 'consult' | 'appelOffres';
export interface Threshold { id: ProcId; max: number; label: Record<string, string> }
export interface Conf {
  seuilsValidated: boolean; seuils: Threshold[]; seuilsHT: Threshold[] | null;
  delais: Record<string, { j: number; label: string }>;
  penalite: { tauxJournalierPct: number; plafondPct: number };
}
export interface PlanItem extends Localized { id: string; mt?: number; htDT?: number | null; ttcDT?: number | null; prev: ProcId; j0: string; imported?: boolean }
export type Risk = [string, number, number, Record<string, string>, Record<string, string>];
export interface Source { label: string; version?: string; date?: string }
export interface Attachment { name: string; type: string; data: string }
export interface AfifResponse {
  answer: string; categories?: string[]; sources?: Source[];
  conflicts?: (string | { description?: string; summary?: string })[]; contact?: string; needsValidation?: boolean;
}
export interface ChatMsg extends Partial<Omit<AfifResponse, 'answer'>> { role: 'u' | 'a'; text: string; attachments?: Attachment[] }
export interface HomeText { hp: string; c1: string; flow: [string, string][]; agt: string; open: string; d_passation: string; d_execution: string; d_dg: string; gv: [string, string][] }
export interface HeroText { hk: string; hv: string; q: string[]; cards: [string, string, string, string, string][] }
export interface Assistant { k: string; s: string; p: Record<string, string[]> }
export interface MockEntry { answer: Record<string, string>; cats: Record<string, string[]>; src: [Record<string, string>, string | Record<string, string>][]; nv: boolean }
