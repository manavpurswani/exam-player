/**
 * Everything Exam Player keeps in localStorage (as opposed to IndexedDB), so
 * "Download everything" and "Erase everything" on the Your data page really
 * cover everything. Add any new key here.
 */
export const LOCAL_KEYS = [
  'ep-name', // student's name as typed on the start screen
  'ep-teacher', // teacher's name on the Teach page
  'ep-sitting', // last sitting choices: timed or practice, extra time, breaks
  'ep-prefs', // display settings
  'ep-theme', // legacy display setting
  'ep-text', // legacy display setting
] as const;

const JSON_KEYS = new Set<string>(['ep-sitting', 'ep-prefs']);

type Store = Pick<Storage, 'getItem' | 'removeItem'>;

function storage(): Store | null {
  try {
    return globalThis.localStorage ?? null;
  } catch {
    return null; // blocked storage
  }
}

export function exportLocal(store: Store | null = storage()): Record<string, unknown> {
  const out: Record<string, unknown> = {};
  if (!store) return out;
  for (const k of LOCAL_KEYS) {
    const v = store.getItem(k);
    if (v === null) continue;
    // Names are plain strings ("1e3" is a name, not 1000); only settings are JSON.
    if (!JSON_KEYS.has(k)) {
      out[k] = v;
      continue;
    }
    try {
      out[k] = JSON.parse(v);
    } catch {
      out[k] = v;
    }
  }
  return out;
}

export function eraseLocal(store: Store | null = storage()) {
  if (!store) return;
  for (const k of LOCAL_KEYS) {
    try {
      store.removeItem(k);
    } catch {
      /* ignore */
    }
  }
}
