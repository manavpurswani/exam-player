// (no import from marking: keeps the maths engine out of the start-screen bundle)
import type { Assignment, Attempt, AssignmentMeta, LogType, Pack, Question, Response, Section } from './types';

export function newId(prefix = ''): string {
  const r = crypto.getRandomValues(new Uint8Array(8));
  return prefix + Array.from(r, (b) => b.toString(36).padStart(2, '0')).join('').slice(0, 12);
}

export function createAttempt(pack: Pack, studentName: string, assignment?: AssignmentMeta, now = Date.now()): Attempt {
  const first = pack.sections[0].questions[0];
  const a: Attempt = {
    id: newId('a-'),
    pack,
    studentName,
    assignment,
    startedAt: now,
    status: 'in-progress',
    sectionIndex: 0,
    sections: pack.sections.map((s) => ({ id: s.id, remainingMs: s.minutes * 60_000 })),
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
      const s = a.sections[a.sectionIndex];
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
      const next = currentSection(a);
      a.current = next.questions[0].id;
      log(a, 'section-start', undefined, now, next.id);
      log(a, 'visit', a.current, now);
      return a;
    }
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
