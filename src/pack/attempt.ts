// (no import from marking: keeps the maths engine out of the start-screen bundle)
import type { Assignment, Attempt, AssignmentMeta, AttemptSettings, LogType, Pack, Question, Response, Section } from './types';

export const DEFAULT_SETTINGS: AttemptSettings = { mode: 'exam', timeMultiplier: 1, breaks: false };
export const TIME_MULTIPLIERS = [1, 1.25, 1.5, 2] as const;

export function settingsOf(a: Pick<Attempt, 'settings'>): AttemptSettings {
  return a.settings ?? DEFAULT_SETTINGS;
}

/** The time a section allows in this attempt, extra time included. */
export function sectionMs(a: Pick<Attempt, 'settings' | 'pack'>, index: number): number {
  return Math.round(a.pack.sections[index].minutes * 60_000 * settingsOf(a).timeMultiplier);
}

/** Time warnings that make sense for a section of this length: a 5-minute
 * warning in a 5-minute section would fire the moment it starts. */
export function warningTimes(totalMs: number): number[] {
  return [5 * 60_000, 60_000].filter((w) => totalMs >= 2 * w);
}

/** When the clock turns red and can no longer be hidden. */
export function lowTimeAt(totalMs: number): number {
  return totalMs >= 10 * 60_000 ? 5 * 60_000 : Math.min(60_000, totalMs / 2);
}

export function isPractice(a: Pick<Attempt, 'settings'>): boolean {
  return settingsOf(a).mode === 'practice';
}

export function newId(prefix = ''): string {
  const r = crypto.getRandomValues(new Uint8Array(8));
  return prefix + Array.from(r, (b) => b.toString(36).padStart(2, '0')).join('').slice(0, 12);
}

export function createAttempt(pack: Pack, studentName: string, assignment?: AssignmentMeta, now = Date.now(), settings: AttemptSettings = DEFAULT_SETTINGS): Attempt {
  const first = pack.sections[0].questions[0];
  // Assignments are exams: practice mode would show the mark scheme before submitting.
  const s: AttemptSettings = {
    mode: assignment ? 'exam' : settings.mode,
    timeMultiplier: (TIME_MULTIPLIERS as readonly number[]).includes(settings.timeMultiplier) ? settings.timeMultiplier : 1,
    breaks: settings.breaks,
  };
  const a: Attempt = {
    id: newId('a-'),
    settings: s,
    pack,
    studentName,
    assignment,
    startedAt: now,
    status: 'in-progress',
    sectionIndex: 0,
    sections: pack.sections.map((sec) => ({ id: sec.id, remainingMs: Math.round(sec.minutes * 60_000 * s.timeMultiplier) })),
    current: first.id,
    responses: {},
    flags: {},
    eliminated: {},
    highlights: {},
    timeMs: {},
    clockMs: 0,
    log: [],
    marks: {},
  };
  log(a, 'start', undefined, now);
  log(a, 'section-start', undefined, now, pack.sections[0].id);
  log(a, 'visit', first.id, now);
  return a;
}

/** Mutates. Callers clone first (see useAttempt). */
export function log(a: Attempt, type: LogType, q?: string, at = Date.now(), section?: string, detail?: string) {
  a.log.push({ t: a.clockMs, at, type, q, section, detail });
}

export function currentSection(a: Attempt): Section {
  return a.pack.sections[a.sectionIndex];
}

export function findQuestion(pack: Pack, id: string): Question | undefined {
  return pack.sections.flatMap((s) => s.questions).find((q) => q.id === id);
}

export function summariseResponse(r: Response): string {
  switch (r.kind) {
    case 'choice':
      return r.selected.join(',');
    case 'math':
      return r.latex.slice(0, 80);
    case 'code':
      return `${r.source.length} chars`;
    default:
      return r.value.slice(0, 80);
  }
}

export type AttemptAction =
  | { type: 'tick'; ms: number }
  | { type: 'go'; q: string }
  | { type: 'respond'; q: string; response: Response | null }
  | { type: 'flag'; q: string }
  | { type: 'eliminate'; q: string; option: string }
  | { type: 'highlight'; key: string; ranges: [number, number][] }
  | { type: 'end-section'; by: 'timer' | 'student' }
  | { type: 'pause' }
  | { type: 'resume' }
  | { type: 'break-start' }
  | { type: 'break-end' }
  | { type: 'begin-section' }
  | { type: 'check'; q: string }
  | { type: 'notes'; value: string }
  | { type: 'code-tests'; q: string; tests: NonNullable<Extract<Response, { kind: 'code' }>['tests']> }
  | { type: 'submit' };

export function reduceAttempt(prev: Attempt, action: AttemptAction, now = Date.now()): Attempt {
  if (prev.status === 'submitted' && action.type !== 'code-tests') return prev;
  // The pack never changes during an attempt, so it's shared rather than copied on every tick.
  const { pack, ...rest } = prev;
  const a: Attempt = { ...structuredClone(rest), pack };
  const section = currentSection(a);
  switch (action.type) {
    case 'tick': {
      // Breaks and the screen between sections stop the exam clock.
      if (a.breakSince || a.between) return prev;
      const s = a.sections[a.sectionIndex];
      if (isPractice(a)) {
        // Practice is untimed: the clock counts up and never ends a section.
        a.clockMs += action.ms;
        a.timeMs[a.current] = (a.timeMs[a.current] ?? 0) + action.ms;
        return a;
      }
      const ms = Math.min(action.ms, s.remainingMs);
      a.clockMs += ms;
      s.remainingMs -= ms;
      a.timeMs[a.current] = (a.timeMs[a.current] ?? 0) + ms;
      if (s.remainingMs <= 0) return reduceAttempt(a, { type: 'end-section', by: 'timer' }, now);
      return a;
    }
    case 'go': {
      if (!section.questions.some((q) => q.id === action.q) || action.q === a.current) return prev;
      a.current = action.q;
      log(a, 'visit', action.q, now);
      return a;
    }
    case 'respond': {
      if (a.checked?.[action.q]) return prev;
      if (action.response === null) {
        delete a.responses[action.q];
        log(a, 'clear', action.q, now);
      } else {
        a.responses[action.q] = action.response;
        log(a, 'answer', action.q, now, undefined, summariseResponse(action.response));
      }
      return a;
    }
    case 'flag': {
      const on = !a.flags[action.q];
      if (on) a.flags[action.q] = true;
      else delete a.flags[action.q];
      log(a, on ? 'flag' : 'unflag', action.q, now);
      return a;
    }
    case 'eliminate': {
      const list = new Set(a.eliminated[action.q] ?? []);
      if (list.has(action.option)) list.delete(action.option);
      else list.add(action.option);
      a.eliminated[action.q] = [...list];
      return a;
    }
    case 'highlight':
      a.highlights[action.key] = action.ranges;
      return a;
    case 'end-section': {
      a.sections[a.sectionIndex].endedBy = action.by;
      log(a, 'section-end', undefined, now, section.id, action.by);
      if (a.sectionIndex + 1 >= a.pack.sections.length) {
        a.status = 'submitted';
        a.submittedAt = now;
        log(a, 'submit', undefined, now);
        return a;
      }
      a.sectionIndex += 1;
      a.current = currentSection(a).questions[0].id;
      delete a.breakSince;
      a.between = true;
      return a;
    }
    case 'begin-section': {
      if (!a.between) return prev;
      delete a.between;
      log(a, 'section-start', undefined, now, section.id);
      log(a, 'visit', a.current, now);
      return a;
    }
    case 'break-start': {
      if (a.breakSince || a.between) return prev;
      a.breakSince = now;
      log(a, 'break-start', a.current, now);
      return a;
    }
    case 'break-end': {
      if (!a.breakSince) return prev;
      a.breakMs = (a.breakMs ?? 0) + Math.max(0, now - a.breakSince);
      delete a.breakSince;
      log(a, 'break-end', a.current, now);
      return a;
    }
    case 'check': {
      if (!isPractice(a) || !a.responses[action.q] || a.checked?.[action.q]) return prev;
      a.checked = { ...a.checked, [action.q]: true };
      log(a, 'check', action.q, now);
      return a;
    }
    case 'notes':
      a.notes = action.value;
      return a;
    case 'pause':
      log(a, 'pause', undefined, now);
      return a;
    case 'resume':
      log(a, 'resume', undefined, now);
      return a;
    case 'code-tests': {
      const r = a.responses[action.q];
      if (r?.kind === 'code') r.tests = action.tests;
      return a;
    }
    case 'submit': {
      // Ends every remaining section; the student confirmed in the UI.
      if (a.breakSince) {
        a.breakMs = (a.breakMs ?? 0) + Math.max(0, now - a.breakSince);
        delete a.breakSince;
      }
      delete a.between;
      for (let i = a.sectionIndex; i < a.sections.length; i++) a.sections[i].endedBy ??= 'student';
      a.status = 'submitted';
      a.submittedAt = now;
      log(a, 'section-end', undefined, now, section.id, 'student');
      log(a, 'submit', undefined, now);
      return a;
    }
  }
}

export function assignmentFromPack(pack: Pack, meta: Omit<Assignment['meta'], 'id'>): Assignment {
  return { schema: 'exam-assignment/1', meta: { ...meta, id: newId('as-') }, pack, createdAt: new Date().toISOString() };
}

const TIME_WORDS: Record<number, string> = { 1.25: '25% extra time', 1.5: '50% extra time', 2: 'double time' };

/** Plain words for how an attempt was sat, or null for a standard timed exam with no breaks. */
export function sittingSummary(a: Pick<Attempt, 'settings' | 'breakMs' | 'log'>): string | null {
  const s = settingsOf(a);
  const parts: string[] = [];
  if (s.mode === 'practice') parts.push('Practice, untimed');
  else if (s.timeMultiplier !== 1) parts.push(TIME_WORDS[s.timeMultiplier] ?? `${s.timeMultiplier}× time`);
  const breaks = a.log.filter((e) => e.type === 'break-start').length;
  if (breaks) parts.push(`${breaks} break${breaks === 1 ? '' : 's'} (${Math.max(1, Math.round((a.breakMs ?? 0) / 60_000))} min)`);
  else if (s.breaks) parts.push('breaks allowed, none taken');
  return parts.length ? parts.join(', ') : null;
}
