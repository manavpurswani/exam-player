import { useEffect, useState } from 'react';
import type { Pack } from '../pack/types';
import { listPacks } from '../store/db';

export interface CatalogEntry {
  id: string;
  title: string;
  subject: string;
  level: string;
  language: string;
  description?: string;
  minutes: number;
  questions: number;
  sections: number;
  authors: string[];
  license: string;
  tags: string[];
  types: string[];
  /** where the full pack lives: library path or "local" */
  source: 'library' | 'local';
  path?: string;
}

export function summarise(pack: Pack, source: 'library' | 'local', path?: string): CatalogEntry {
  const qs = pack.sections.flatMap((s) => s.questions);
  return {
    id: pack.id,
    title: pack.title,
    subject: pack.subject,
    level: pack.level,
    language: pack.language,
    description: pack.description,
    minutes: pack.sections.reduce((a, s) => a + s.minutes, 0),
    questions: qs.length,
    sections: pack.sections.length,
    authors: pack.authors.map((a) => a.name),
    license: pack.license,
    tags: pack.tags ?? [],
    types: [...new Set(qs.map((q) => q.type))],
    source,
    path,
  };
}

export async function loadLibrary(): Promise<CatalogEntry[]> {
  const res = await fetch('./library/index.json', { cache: 'no-cache' }).catch(() => null);
  const lib: CatalogEntry[] = res?.ok ? (await res.json()).packs : [];
  const local = (await listPacks()).map((p) => summarise(p.pack, 'local'));
  const localIds = new Set(local.map((l) => l.id));
  return [...local, ...lib.filter((l) => !localIds.has(l.id))];
}

export async function loadPack(id: string): Promise<Pack | null> {
  const local = (await listPacks()).find((p) => p.pack.id === id);
  if (local) return local.pack;
  const res = await fetch(`./library/packs/${encodeURIComponent(id)}.json`).catch(() => null);
  return res?.ok ? res.json() : null;
}

export function useCatalog() {
  const [entries, setEntries] = useState<CatalogEntry[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const reload = () => loadLibrary().then(setEntries, (e) => setError(String(e)));
  useEffect(() => {
    reload();
  }, []);
  return { entries, error, reload };
}

export const LANGUAGE_NAMES: Record<string, string> = {
  en: 'English', es: 'Español', pt: 'Português', 'pt-BR': 'Português (Brasil)', fr: 'Français', de: 'Deutsch', it: 'Italiano', zh: '中文', ja: '日本語', ko: '한국어', ar: 'العربية', hi: 'हिन्दी',
};

export function languageName(tag: string) {
  return LANGUAGE_NAMES[tag] ?? LANGUAGE_NAMES[tag.split('-')[0]] ?? tag;
}
