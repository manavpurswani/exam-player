import { describe, expect, it } from 'vitest';
import { createAttempt, reduceAttempt } from './attempt';
import { findHabits, itemStats } from './insights';
import { autoMark, parseNumber, scoreAttempt } from './marking';
import { acceptResult } from './results';
import { latexToExpr, mathEquivalent } from './mathcheck';
import type { Attempt, Pack } from './types';
import { validatePack } from './validate.js';

const pack: Pack = {
  schema: 'exam-pack/1',
  id: 'test.pack',
  title: 'Test',
  subject: 'Maths',
  level: 'Any',
  language: 'en',
  version: '1.0.0',
  authors: [{ name: 'Tester' }],
  license: 'CC-BY-SA-4.0',
  stimuli: [{ id: 's1', body: 'A passage.' }],
  sections: [
    {
      id: 'a',
      title: 'Section A',
      minutes: 10,
      calculator: 'none',
      questions: [
        { id: 'q1', type: 'choice', prompt: 'Pick B', points: 1, options: [{ id: 'A', text: 'a' }, { id: 'B', text: 'b' }], answer: ['B'], stimulus: 's1' },
        { id: 'q2', type: 'numeric', prompt: 'Half', points: 2, answer: 0.5, tolerance: 0.01 },
        { id: 'q3', type: 'math', prompt: 'Expand', points: 2, accept: ['2x+2'] },
        { id: 'q4', type: 'text', prompt: 'Capital of France', points: 1, accept: ['Paris'] },
        { id: 'q5', type: 'long', prompt: 'Explain', points: 3, rubric: [{ id: 'c', title: 'Clarity', levels: [{ points: 0, descriptor: 'none' }, { points: 3, descriptor: 'clear' }] }] },
        { id: 'q6', type: 'code', language: 'python', prompt: 'Add', points: 4, tests: [{ name: 't1', code: 'assert add(1,2)==3' }, { name: 't2', code: 'assert add(0,0)==0' }] },
      ],
    },
  ],
};

describe('validatePack', () => {
  it('accepts a valid pack', () => expect(validatePack(pack)).toEqual([]));
  it('reports useful errors', () => {
    const bad = structuredClone(pack) as any;
    bad.sections[0].questions[0].answer = ['Z'];
    bad.sections[0].questions[1].id = 'q1';
    bad.sections[0].questions[4].points = 5;
    bad.sections[0].questions[0].stimulus = 'nope';
    const errs = validatePack(bad);
    expect(errs.some((e) => e.includes('"Z" is not an option id'))).toBe(true);
    expect(errs.some((e) => e.includes('duplicate "q1"'))).toBe(true);
    expect(errs.some((e) => e.includes("rubric's maximum (3)"))).toBe(true);
    expect(errs.some((e) => e.includes('no stimulus'))).toBe(true);
  });
  it('rejects non-objects', () => expect(validatePack([])).toHaveLength(1));
});

describe('maths equivalence', () => {
  it('reads xe^{2x} as x times e^{2x}', () => {
    expect(mathEquivalent('e^{2x}+2xe^{2x}', '(1+2x)e^{2x}', ['x'])).toBe(true);
    expect(mathEquivalent('xe^{x}', 'x\\cdot e^{x}', ['x'])).toBe(true);
    expect(mathEquivalent('xe^{x}', 'e^{x}', ['x'])).toBe(false);
  });
  it('converts common LaTeX', () => {
    expect(latexToExpr('\\frac{1}{2}x')).toBe('((1)/(2))x');
    expect(latexToExpr('\\sqrt{x}')).toBe('sqrt(x)');
    expect(latexToExpr('x^{2}')).toBe('x^(2)');
  });
  it('accepts equivalent forms', () => {
    expect(mathEquivalent('2(x+1)', '2x+2')).toBe(true);
    expect(mathEquivalent('\\frac{4x+4}{2}', '2x+2')).toBe(true);
    expect(mathEquivalent('x^2-1', '(x+1)(x-1)')).toBe(true);
    expect(mathEquivalent('\\frac12', '0.5')).toBe(true);
    expect(mathEquivalent('2\\sin x\\cos x', '\\sin(2x)')).toBe(true);
    expect(mathEquivalent('\\sqrt[3]{8}', '2')).toBe(true);
    expect(mathEquivalent('x=3', 'x=3')).toBe(true);
    expect(mathEquivalent('x\\left(2\\sin x+x\\cos x\\right)', '2x\\sin x+x^2\\cos x')).toBe(true);
    expect(mathEquivalent('2e^{2x}\\left(x+1\\right)+e^{2x}', 'e^{2x}(2x+3)')).toBe(true);
    expect(mathEquivalent('\\cos x\\cdot x^2+2x\\sin x', '2x\\sin x+x^2\\cos x')).toBe(true);
  });
  it('handles logs, roots, powers of functions, products and equations', () => {
    expect(mathEquivalent('\\ln x', '\\ln x')).toBe(true);
    expect(mathEquivalent('\\sqrt{x}', 'x^{1/2}')).toBe(true);
    expect(mathEquivalent('\\arcsin x', '\\arcsin x')).toBe(true);
    expect(mathEquivalent('xy', 'yx', ['x', 'y'])).toBe(true);
    expect(mathEquivalent('\\sin^2 x+\\cos^2 x', '1')).toBe(true);
    expect(mathEquivalent('\\log_2 8', '3')).toBe(true);
    expect(mathEquivalent('3=x', 'x=3')).toBe(true);
    expect(mathEquivalent('2x=6', 'x=3')).toBe(true);
    expect(mathEquivalent('x^2+y^2=1', 'y^2+x^2=1', ['x', 'y'])).toBe(true);
    expect(mathEquivalent('x+10^{-9}', 'x')).toBe(false);
    expect(mathEquivalent('x=4', 'x=3')).toBe(false);
  });

  it('reads function arguments and inverse and absolute notation the usual way', () => {
    // \sin x^2 is sin(x^2), not (sin x)^2
    expect(mathEquivalent('\\sin x^2', '(\\sin x)^2')).toBe(false);
    expect(mathEquivalent('\\sin x^2', '\\sin(x^2)')).toBe(true);
    expect(mathEquivalent('\\sin 2x', '2\\sin x\\cos x')).toBe(true);
    // \tan^{-1} is arctan, not a reciprocal
    expect(mathEquivalent('\\tan^{-1}x', '\\arctan x')).toBe(true);
    expect(mathEquivalent('\\sin^{-1}\\left(x\\right)', '\\arcsin x')).toBe(true);
    // absolute value in every common spelling
    expect(mathEquivalent('|x|', '\\sqrt{x^2}')).toBe(true);
    expect(mathEquivalent('\\left|x-1\\right|', '|1-x|')).toBe(true);
    expect(mathEquivalent('\\lvert x\\rvert', '|x|')).toBe(true);
    expect(mathEquivalent('2|x|+1', '1+|2x|')).toBe(true);
    expect(mathEquivalent('|x|', 'x')).toBe(false);
  });

  it('rejects different expressions and junk', () => {
    expect(mathEquivalent('2x+1', '2x+2')).toBe(false);
    expect(mathEquivalent('x=3', 'y=3', ['x', 'y'])).toBe(false);
    expect(mathEquivalent('\\unknown{x}', 'x')).toBe(null);
    expect(mathEquivalent('', 'x')).toBe(false);
  });
});

describe('auto marking', () => {
  const [q1, q2, q3, q4, q5, q6] = pack.sections[0].questions;
  it('marks each type', () => {
    expect(autoMark(q1, { kind: 'choice', selected: ['B'] })?.points).toBe(1);
    expect(autoMark(q1, { kind: 'choice', selected: ['A'] })?.points).toBe(0);
    expect(autoMark(q2, { kind: 'numeric', value: '0,5' })?.points).toBe(2);
    expect(autoMark(q2, { kind: 'numeric', value: '1/2' })?.points).toBe(2);
    expect(autoMark(q2, { kind: 'numeric', value: 'half' })?.points).toBe(0);
    expect(autoMark(q3, { kind: 'math', latex: '2\\left(x+1\\right)' })?.points).toBe(2);
    expect(autoMark(q4, { kind: 'text', value: '  paris. ' })?.points).toBe(1);
    expect(autoMark(q5, { kind: 'long', value: 'An answer' })).toBeNull();
    expect(autoMark(q5, undefined)?.points).toBe(0);
    expect(autoMark(q6, { kind: 'code', source: 'def add(a,b): return a+b', tests: [{ name: 't1', passed: true }, { name: 't2', passed: false }] })?.points).toBe(2);
  });
  it('parses numbers the way students type them', () => {
    expect(parseNumber('1,234')).toBe(1234);
    expect(parseNumber('3,5')).toBe(3.5);
    expect(parseNumber('-2e3')).toBe(-2000);
    expect(parseNumber('7/2')).toBe(3.5);
    expect(parseNumber('0,739')).toBe(0.739);
    expect(parseNumber('19,8')).toBe(19.8);
    expect(parseNumber('1,234.5')).toBe(1234.5);
    expect(parseNumber('-0,5')).toBe(-0.5);
    expect(Number.isNaN(parseNumber('12abc'))).toBe(true);
    expect(parseNumber('$180,000')).toBe(180000);
    expect(parseNumber('-£3.50')).toBe(-3.5);
    expect(parseNumber('12 %')).toBe(12);
    expect(Number.isNaN(parseNumber('$$5'))).toBe(true);
  });
});

function run(steps: ((a: Attempt) => Attempt)[]): Attempt {
  let a = createAttempt(pack, 'Ana', undefined, 0);
  for (const s of steps) a = s(a);
  return a;
}

describe('attempt + habits', () => {
  it('scores a full attempt and leaves long answers pending', () => {
    const a = run([
      (x) => reduceAttempt(x, { type: 'respond', q: 'q1', response: { kind: 'choice', selected: ['B'] } }),
      (x) => reduceAttempt(x, { type: 'respond', q: 'q5', response: { kind: 'long', value: 'words' } }),
      (x) => reduceAttempt(x, { type: 'submit' }),
    ]);
    const s = scoreAttempt(a);
    expect(s.points).toBe(1);
    expect(s.max).toBe(13);
    expect(s.pending).toEqual(['q5']);
    expect(a.status).toBe('submitted');
  });

  it('ends the section when the timer runs out', () => {
    const a = run([(x) => reduceAttempt(x, { type: 'tick', ms: 11 * 60_000 })]);
    expect(a.status).toBe('submitted');
    expect(a.sections[0].endedBy).toBe('timer');
    expect(findHabits(a).map((h) => h.id)).toContain('ran-out-of-time');
  });

  it('spots a flag that was never revisited and a right-to-wrong change', () => {
    const a = run([
      (x) => reduceAttempt(x, { type: 'respond', q: 'q1', response: { kind: 'choice', selected: ['B'] } }),
      (x) => reduceAttempt(x, { type: 'respond', q: 'q1', response: { kind: 'choice', selected: ['A'] } }),
      (x) => reduceAttempt(x, { type: 'go', q: 'q2' }),
      (x) => reduceAttempt(x, { type: 'flag', q: 'q2' }),
      (x) => reduceAttempt(x, { type: 'go', q: 'q3' }),
      (x) => reduceAttempt(x, { type: 'submit' }),
    ]);
    const ids = findHabits(a).map((h) => h.id);
    expect(ids).toContain('flagged-not-revisited');
    expect(ids).toContain('changed-to-wrong');
    expect(ids).toContain('unanswered');
  });

  it('does not report a flag the student came back to', () => {
    const a = run([
      (x) => reduceAttempt(x, { type: 'flag', q: 'q1' }),
      (x) => reduceAttempt(x, { type: 'go', q: 'q2' }),
      (x) => reduceAttempt(x, { type: 'go', q: 'q1' }),
      (x) => reduceAttempt(x, { type: 'submit' }),
    ]);
    expect(findHabits(a).map((h) => h.id)).not.toContain('flagged-not-revisited');
  });

  it('counts time on the current question', () => {
    const a = run([(x) => reduceAttempt(x, { type: 'tick', ms: 5000 }), (x) => reduceAttempt(x, { type: 'go', q: 'q2' }), (x) => reduceAttempt(x, { type: 'tick', ms: 2000 })]);
    expect(a.timeMs).toEqual({ q1: 5000, q2: 2000 });
    expect(a.sections[0].remainingMs).toBe(10 * 60_000 - 7000);
  });

  it('builds class item statistics', () => {
    const right = run([(x) => reduceAttempt(x, { type: 'respond', q: 'q1', response: { kind: 'choice', selected: ['B'] } })]);
    const wrong = run([(x) => reduceAttempt(x, { type: 'respond', q: 'q1', response: { kind: 'choice', selected: ['A'] } })]);
    const stats = itemStats([right, wrong]);
    expect(stats[0].facility).toBe(0.5);
    expect(stats[0].choices).toEqual({ A: 1, B: 1 });
    expect(stats[4].pendingMarks).toBe(0); // both blank long answers auto-score 0
  });
});

describe('importing a student result', () => {
  const assignment = { schema: 'exam-assignment/1' as const, meta: { id: 'as1', className: '10A', teacher: 'T', showResults: 'immediately' as const }, pack, createdAt: '2026-11-29' };
  const submitted = (): Attempt => {
    const a = createAttempt(pack, 'Ana', assignment.meta, 0);
    return { ...a, responses: { q1: { kind: 'choice', selected: ['A'] }, q4: { kind: 'text', value: 'Paris' } }, status: 'submitted' };
  };

  it('marks against the teacher\'s key, not the one in the file', () => {
    const forged = submitted();
    forged.pack = { ...pack, sections: [{ ...pack.sections[0], questions: pack.sections[0].questions.map((q) => (q.id === 'q1' && q.type === 'choice' ? { ...q, answer: ['A'] } : q)) }] };
    forged.marks = { q5: { points: 3, by: 'teacher' } };
    const accepted = acceptResult(forged, assignment);
    const score = scoreAttempt(accepted);
    expect(score.questions.find((q) => q.id === 'q1')?.points).toBe(0);
    expect(score.questions.find((q) => q.id === 'q4')?.points).toBe(1);
    expect(accepted.marks).toEqual({});
  });

  it('keeps the teacher\'s marks when the same file is imported again', () => {
    const marked = { ...acceptResult(submitted(), assignment), marks: { q5: { points: 2, by: 'teacher' as const } } };
    expect(acceptResult(submitted(), assignment, marked).marks).toEqual({ q5: { points: 2, by: 'teacher' } });
  });

  it('refuses a result for another assignment', () => {
    expect(() => acceptResult({ ...submitted(), assignment: { ...assignment.meta, id: 'other' } }, assignment)).toThrow();
  });
});

describe('parseNumber on hostile input', () => {
  it('rejects absurdly long answers quickly', () => {
    const t = performance.now()
    expect(parseNumber('1'.repeat(50_000) + 'x')).toBeNaN()
    expect(performance.now() - t).toBeLessThan(50)
  })
})
