import { describe, expect, it } from 'vitest';
import { createAttempt, lowTimeAt, reduceAttempt, sectionMs, sittingSummary, warningTimes } from './attempt';
import { findHabits } from './insights';
import type { Pack } from './types';

const pack: Pack = {
  schema: 'exam-pack/1',
  id: 'test.acc',
  title: 'Two sections',
  subject: 'Maths',
  level: 'Any',
  language: 'en',
  version: '1.0.0',
  authors: [{ name: 'Tester' }],
  license: 'CC-BY-SA-4.0',
  sections: [
    { id: 's1', title: 'Section 1', minutes: 10, calculator: 'none', questions: [{ id: 'q1', type: 'numeric', prompt: '1+1', points: 1, answer: 2 }] },
    { id: 's2', title: 'Section 2', minutes: 20, calculator: 'basic', questions: [{ id: 'q2', type: 'numeric', prompt: '2+2', points: 1, answer: 4 }] },
  ],
};

describe('extra time', () => {
  it('multiplies every section', () => {
    const a = createAttempt(pack, 'S', undefined, 0, { mode: 'exam', timeMultiplier: 1.5, breaks: false });
    expect(a.sections.map((s) => s.remainingMs)).toEqual([15 * 60_000, 30 * 60_000]);
    expect(sectionMs(a, 1)).toBe(30 * 60_000);
    expect(sittingSummary(a)).toBe('50% extra time');
  });
  it('ignores an unknown multiplier', () => {
    const a = createAttempt(pack, 'S', undefined, 0, { mode: 'exam', timeMultiplier: 9, breaks: false });
    expect(a.sections[0].remainingMs).toBe(10 * 60_000);
    expect(sittingSummary(a)).toBeNull();
  });
});

describe('breaks', () => {
  it('stop the clock and are recorded', () => {
    let a = createAttempt(pack, 'S', undefined, 0, { mode: 'exam', timeMultiplier: 1, breaks: true });
    a = reduceAttempt(a, { type: 'tick', ms: 60_000 }, 60_000);
    a = reduceAttempt(a, { type: 'break-start' }, 60_000);
    a = reduceAttempt(a, { type: 'tick', ms: 60_000 }, 120_000);
    expect(a.sections[0].remainingMs).toBe(9 * 60_000);
    a = reduceAttempt(a, { type: 'break-end' }, 300_000);
    expect(a.breakMs).toBe(240_000);
    expect(a.breakSince).toBeUndefined();
    expect(sittingSummary(a)).toBe('1 break (4 min)');
    // Breaks are not interruptions.
    expect(findHabits(a).some((h) => h.id === 'interrupted')).toBe(false);
  });
});

describe('between sections', () => {
  it('waits for the student before the next clock starts', () => {
    let a = createAttempt(pack, 'S', undefined, 0);
    a = reduceAttempt(a, { type: 'end-section', by: 'student' }, 1000);
    expect(a.sectionIndex).toBe(1);
    expect(a.between).toBe(true);
    a = reduceAttempt(a, { type: 'tick', ms: 60_000 }, 61_000);
    expect(a.sections[1].remainingMs).toBe(20 * 60_000);
    a = reduceAttempt(a, { type: 'begin-section' }, 90_000);
    expect(a.between).toBeUndefined();
    expect(a.log.filter((e) => e.type === 'section-start').map((e) => e.section)).toEqual(['s1', 's2']);
    a = reduceAttempt(a, { type: 'tick', ms: 1000 }, 91_000);
    expect(a.sections[1].remainingMs).toBe(20 * 60_000 - 1000);
  });
  it('timer running out still moves on', () => {
    let a = createAttempt(pack, 'S', undefined, 0);
    a = reduceAttempt(a, { type: 'tick', ms: 11 * 60_000 }, 1);
    expect(a.sections[0].endedBy).toBe('timer');
    expect(a.between).toBe(true);
  });
});

describe('practice mode', () => {
  it('is untimed and locks checked answers', () => {
    let a = createAttempt(pack, 'S', undefined, 0, { mode: 'practice', timeMultiplier: 1, breaks: false });
    a = reduceAttempt(a, { type: 'tick', ms: 60 * 60_000 }, 1);
    expect(a.status).toBe('in-progress');
    expect(a.sections[0].remainingMs).toBe(10 * 60_000);
    expect(a.clockMs).toBe(60 * 60_000);
    // Can't check before answering.
    expect(reduceAttempt(a, { type: 'check', q: 'q1' }, 2).checked).toBeUndefined();
    a = reduceAttempt(a, { type: 'respond', q: 'q1', response: { kind: 'numeric', value: '3' } }, 2);
    a = reduceAttempt(a, { type: 'check', q: 'q1' }, 3);
    expect(a.checked?.q1).toBe(true);
    a = reduceAttempt(a, { type: 'respond', q: 'q1', response: { kind: 'numeric', value: '2' } }, 4);
    expect(a.responses.q1).toEqual({ kind: 'numeric', value: '3' });
    expect(sittingSummary(a)).toBe('Practice, untimed');
  });
  it('is never used for an assignment', () => {
    const a = createAttempt(pack, 'S', { id: 'as1', className: 'C', teacher: 'T', showResults: 'immediately' }, 0, { mode: 'practice', timeMultiplier: 1, breaks: false });
    expect(a.settings?.mode).toBe('exam');
    expect(reduceAttempt(reduceAttempt(a, { type: 'respond', q: 'q1', response: { kind: 'numeric', value: '2' } }), { type: 'check', q: 'q1' }).checked).toBeUndefined();
  });
});

describe('notes', () => {
  it('are saved with the attempt', () => {
    const a = reduceAttempt(createAttempt(pack, 'S', undefined, 0), { type: 'notes', value: 'x = 3' });
    expect(a.notes).toBe('x = 3');
  });
});

describe('time warnings scale with the section', () => {
  it('skips a 5-minute warning in a 5-minute section', () => {
    expect(warningTimes(5 * 60_000)).toEqual([60_000]);
    expect(warningTimes(35 * 60_000)).toEqual([5 * 60_000, 60_000]);
    expect(warningTimes(60_000)).toEqual([]);
  });
  it('turns the clock red late enough to matter', () => {
    expect(lowTimeAt(35 * 60_000)).toBe(5 * 60_000);
    expect(lowTimeAt(5 * 60_000)).toBe(60_000);
    expect(lowTimeAt(60_000)).toBe(30_000);
  });
});
