export function normalize(value: unknown): string {
  return String(value ?? '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').trim().toLowerCase();
}

export function uniqueSorted(values: (string | undefined | null)[]): string[] {
  return [...new Set(values.map((v) => String(v ?? '').trim()).filter(Boolean))].sort((a, b) => a.localeCompare(b, 'fr'));
}

export function formatValue(value: unknown, unit?: string | null): string {
  if (value === null || value === undefined || value === '') return 'Non relevé';
  return `${value}${unit ? ` ${unit}` : ''}`;
}
