import { useReducedMotion } from 'framer-motion';
import { useSyncExternalStore } from 'react';

/**
 * Display and reading preferences. They belong to the person, not to one exam,
 * so they live in localStorage and apply to every page. index.html applies the
 * dataset attributes before first paint so nothing flashes.
 */
export interface Prefs {
  theme: 'system' | 'light' | 'dark' | 'contrast' | 'contrast-dark';
  text: 'normal' | 'large' | 'xl' | 'xxl';
  font: 'default' | 'sans' | 'hyperlegible' | 'dyslexic';
  spacing: 'normal' | 'wide';
  overlay: 'none' | 'cream' | 'blue' | 'magenta' | 'green' | 'yellow' | 'grey';
  motion: 'system' | 'reduce';
  lineFocus: boolean;
  lineFocusSize: 'sm' | 'md' | 'lg';
  readAloud: boolean;
}

export const DEFAULT_PREFS: Prefs = {
  theme: 'system',
  text: 'normal',
  font: 'default',
  spacing: 'normal',
  overlay: 'none',
  motion: 'system',
  lineFocus: false,
  lineFocusSize: 'md',
  readAloud: false,
};

const KEY = 'ep-prefs';
const DATASET: (keyof Prefs)[] = ['theme', 'text', 'font', 'spacing', 'overlay', 'motion'];

function read(): Prefs {
  try {
    const raw = localStorage.getItem(KEY);
    const saved = raw ? JSON.parse(raw) : {};
    // Older versions stored theme and text size on their own.
    const legacyTheme = localStorage.getItem('ep-theme');
    const legacyText = localStorage.getItem('ep-text');
    const out: Prefs = { ...DEFAULT_PREFS, ...(legacyTheme ? { theme: legacyTheme } : {}), ...(legacyText ? { text: legacyText } : {}), ...saved };
    return sanitise(out);
  } catch {
    return DEFAULT_PREFS;
  }
}

const ALLOWED: { [K in keyof Prefs]?: readonly string[] } = {
  theme: ['system', 'light', 'dark', 'contrast', 'contrast-dark'],
  text: ['normal', 'large', 'xl', 'xxl'],
  font: ['default', 'sans', 'hyperlegible', 'dyslexic'],
  spacing: ['normal', 'wide'],
  overlay: ['none', 'cream', 'blue', 'magenta', 'green', 'yellow', 'grey'],
  motion: ['system', 'reduce'],
  lineFocusSize: ['sm', 'md', 'lg'],
};

function sanitise(p: Prefs): Prefs {
  const out = { ...p } as Record<string, unknown>;
  for (const [k, allowed] of Object.entries(ALLOWED)) {
    if (!allowed!.includes(out[k] as string)) out[k] = DEFAULT_PREFS[k as keyof Prefs];
  }
  out.lineFocus = out.lineFocus === true;
  out.readAloud = out.readAloud === true;
  return out as unknown as Prefs;
}

let current: Prefs = typeof window === 'undefined' ? DEFAULT_PREFS : read();
const listeners = new Set<() => void>();

const FONT_LOADERS: Record<string, () => Promise<unknown>> = {
  hyperlegible: () => Promise.all([import('@fontsource/atkinson-hyperlegible/400.css'), import('@fontsource/atkinson-hyperlegible/700.css')]),
  dyslexic: () => Promise.all([import('@fontsource/opendyslexic/400.css'), import('@fontsource/opendyslexic/700.css')]),
};

export function applyPrefs(p: Prefs = current) {
  const root = document.documentElement;
  for (const k of DATASET) {
    const v = String(p[k]);
    if (v === String(DEFAULT_PREFS[k])) delete root.dataset[k];
    else root.dataset[k] = v;
  }
  // Fonts for reading support load only for the people who choose them.
  FONT_LOADERS[p.font]?.().catch(() => undefined);
}

export function getPrefs(): Prefs {
  return current;
}

export function setPrefs(patch: Partial<Prefs>) {
  current = sanitise({ ...current, ...patch });
  try {
    localStorage.setItem(KEY, JSON.stringify(current));
    localStorage.removeItem('ep-theme');
    localStorage.removeItem('ep-text');
  } catch {
    /* private mode: the choice still applies to this visit */
  }
  applyPrefs(current);
  listeners.forEach((l) => l());
}

export function resetPrefs() {
  setPrefs(DEFAULT_PREFS);
}

function subscribe(l: () => void) {
  listeners.add(l);
  return () => listeners.delete(l);
}

export function usePrefs(): Prefs {
  return useSyncExternalStore(subscribe, getPrefs, () => DEFAULT_PREFS);
}

/** Reduced motion from the device or from the student's own setting. */
export function useReduce(): boolean {
  const os = useReducedMotion();
  const p = usePrefs();
  return !!os || p.motion === 'reduce';
}

export function prefsChanged(p: Prefs): number {
  return (Object.keys(DEFAULT_PREFS) as (keyof Prefs)[]).filter((k) => p[k] !== DEFAULT_PREFS[k]).length;
}
