import { mathEquivalent } from './mathcheck';
import type { Attempt, Mark, Pack, Question, Response, RubricCriterion } from './types';

export function allQuestions(pack: Pack): Question[] {
  return pack.sections.flatMap((s) => s.questions);
}

export function rubricMax(rubric: RubricCriterion[]): number {
  return rubric.reduce((sum, c) => sum + Math.max(...c.levels.map((l) => l.points)), 0);
}

export function isAnswered(r: Response | undefined): boolean {
  if (!r) return false;
  switch (r.kind) {
    case 'choice':
      return r.selected.length > 0;
    case 'math':
      return r.latex.trim().length > 0;
    case 'code':
      return r.source.trim().length > 0;
    default:
      return r.value.trim().length > 0;
  }
}

/**
 * Read a number the way students type it: "3.5", "3,5", "0,739", "1,234", "7/2", "-2e3".
 * A comma is a thousands separator only in the 1,234 pattern with a non-zero integer part;
 * otherwise it is a decimal comma. The UI shows "Read as …" so the student sees the result.
 */
export function parseNumber(raw: string): number {
  // A leading currency sign or a trailing percent sign is part of how people
  // write the number ($180,000, 12%), not a different answer.
  if (raw.length > 200) return NaN; // no real answer is this long; keeps the regexes cheap
  let s = raw.trim().replace(/\s/g, '').replace(/^([-+]?)[$€£¥₹]/, '$1').replace(/%$/, '');
  if (/^[-+]?\d{1,3}(,\d{3})+(\.\d+)?$/.test(s) && !/^[-+]?0,/.test(s)) s = s.replace(/,/g, '');
  else if (/^[-+]?\d*,\d+$/.test(s)) s = s.replace(',', '.');
  const frac = /^([-+]?\d+(?:\.\d+)?)\/(\d+(?:\.\d+)?)$/.exec(s);
  if (frac) return Number(frac[1]) / Number(frac[2]);
  if (!/^[-+]?(\d+(\.\d*)?|\.\d+)(e[-+]?\d+)?$/i.test(s)) return NaN;
  return Number(s);
}

function normaliseText(s: string, caseSensitive?: boolean) {
  const t = s.trim().replace(/\s+/g, ' ').replace(/[.!?]$/, '');
  return caseSensitive ? t : t.toLowerCase();
}

/**
 * Mark one response against the mark scheme. Returns null when a person has
 * to mark it (extended answers, code with a rubric).
 */
export function autoMark(q: Question, r: Response | undefined): Mark | null {
  const zero: Mark = { points: 0, by: 'auto' };
  const full: Mark = { points: q.points, by: 'auto' };
  switch (q.type) {
    case 'choice': {
      if (r?.kind !== 'choice') return zero;
      const want = [...q.answer].sort().join('|');
      const got = [...r.selected].sort().join('|');
      return want === got ? full : zero;
    }
    case 'numeric': {
      if (r?.kind !== 'numeric') return zero;
      const v = parseNumber(r.value);
      return Number.isFinite(v) && Math.abs(v - q.answer) <= (q.tolerance ?? 0) + 1e-9 ? full : zero;
    }
    case 'text': {
      if (r?.kind !== 'text') return zero;
      const v = normaliseText(r.value, q.caseSensitive);
      return q.accept.some((a) => normaliseText(a, q.caseSensitive) === v) ? full : zero;
    }
    case 'math': {
      if (r?.kind !== 'math' || !r.latex.trim()) return zero;
      const results = q.accept.map((a) => mathEquivalent(r.latex, a, q.variables ?? ['x']));
      if (results.includes(true)) return full;
      // Notation the checker can't evaluate goes to a person instead of scoring zero.
      return results.includes(null) ? null : zero;
    }
    case 'long':
      return isAnswered(r) ? null : zero;
    case 'code': {
      if (r?.kind !== 'code' || !r.source.trim()) return zero;
      if (q.rubric) return null;
      if (!r.tests) return null;
      const passed = r.tests.filter((t) => t.passed).length;
      return { points: Math.round((q.points * passed * 100) / q.tests.length) / 100, by: 'auto' };
    }
  }
}

export interface QuestionScore {
  id: string;
  sectionId: string;
  points: number | null;
  max: number;
  mark: Mark | null;
}

export interface AttemptScore {
  points: number;
  max: number;
  /** Max points still waiting for a person to mark. */
  pendingMax: number;
  pending: string[];
  questions: QuestionScore[];
  sections: { id: string; title: string; points: number; max: number }[];
}

export function scoreAttempt(attempt: Attempt): AttemptScore {
  const questions: QuestionScore[] = [];
  for (const s of attempt.pack.sections) {
    for (const q of s.questions) {
      const mark = attempt.marks[q.id] ?? autoMark(q, attempt.responses[q.id]);
      questions.push({ id: q.id, sectionId: s.id, points: mark ? mark.points : null, max: q.points, mark });
    }
  }
  const sections = attempt.pack.sections.map((s) => {
    const qs = questions.filter((q) => q.sectionId === s.id);
    return { id: s.id, title: s.title, points: qs.reduce((a, q) => a + (q.points ?? 0), 0), max: qs.reduce((a, q) => a + q.max, 0) };
  });
  const pending = questions.filter((q) => q.points === null);
  return {
    points: questions.reduce((a, q) => a + (q.points ?? 0), 0),
    max: questions.reduce((a, q) => a + q.max, 0),
    pendingMax: pending.reduce((a, q) => a + q.max, 0),
    pending: pending.map((q) => q.id),
    questions,
    sections,
  };
}
