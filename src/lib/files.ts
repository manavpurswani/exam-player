import { compressToEncodedURIComponent, decompressFromEncodedURIComponent } from 'lz-string';
import type { Assignment, Pack, ResultFile } from '../pack/types';
import { validatePack } from '../pack/validate.js';

export function downloadJson(name: string, data: unknown) {
  const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = name.replace(/[\\/:*?"<>|]+/g, '-');
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

export function downloadText(name: string, text: string, type = 'text/csv') {
  const blob = new Blob([text], { type });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

export type Loaded =
  | { kind: 'pack'; pack: Pack }
  | { kind: 'assignment'; assignment: Assignment }
  | { kind: 'result'; result: ResultFile };

/** Parse anything a person might hand us: a pack, an assignment or a result. */
export function parseLoaded(data: unknown): Loaded {
  const d = data as { schema?: string };
  if (d?.schema === 'exam-assignment/1') {
    const a = data as Assignment;
    const errors = validatePack(a.pack);
    if (errors.length) throw new PackError(errors);
    return { kind: 'assignment', assignment: a };
  }
  if (d?.schema === 'exam-result/1') {
    const r = data as ResultFile;
    if (!r.attempt?.pack || !r.attempt.responses) throw new Error('This result file is incomplete.');
    return { kind: 'result', result: r };
  }
  const errors = validatePack(data);
  if (errors.length) throw new PackError(errors);
  return { kind: 'pack', pack: data as Pack };
}

export class PackError extends Error {
  constructor(public problems: string[]) {
    super(`This file isn't a valid exam pack (${problems.length} problem${problems.length === 1 ? '' : 's'}).`);
  }
}

export async function readFile(file: File): Promise<Loaded> {
  let json: unknown;
  try {
    json = JSON.parse(await file.text());
  } catch {
    throw new Error(`${file.name} isn't a JSON file.`);
  }
  return parseLoaded(json);
}

/** Packs and assignments travel inside the link itself, compressed. No server. */
export function shareCode(data: Pack | Assignment | ResultFile): string {
  return compressToEncodedURIComponent(JSON.stringify(data));
}

export function fromShareCode(code: string): Loaded {
  const json = decompressFromEncodedURIComponent(code.trim());
  if (!json) throw new Error("That code couldn't be read. Check it was copied in full.");
  return parseLoaded(JSON.parse(json));
}

export function shareLink(data: Pack | Assignment): string {
  const base = window.location.href.split('#')[0];
  return `${base}#/s/${shareCode(data)}`;
}

export function slug(s: string) {
  return s.toLowerCase().normalize('NFKD').replace(/[^\w\s-]/g, '').trim().replace(/[\s_]+/g, '-').slice(0, 60) || 'exam';
}
