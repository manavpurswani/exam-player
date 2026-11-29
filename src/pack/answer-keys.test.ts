import { describe, expect, it } from 'vitest';
import { autoMark } from './marking';
import type { Pack, Question, Response } from './types';

/** Every .json pack under packs/, loaded by Vite at test time. */
const PACKS = import.meta.glob<Pack>('/packs/**/*.json', { eager: true, import: 'default' });

/** What a student would type if they gave each accepted answer. */
function keyResponses(q: Question): Response[] {
  switch (q.type) {
    case 'choice':
      return [{ kind: 'choice', selected: q.answer }];
    case 'numeric':
      return [{ kind: 'numeric', value: String(q.answer) }];
    case 'text':
      return q.accept.map((value) => ({ kind: 'text', value }));
    case 'math':
      return q.accept.map((latex) => ({ kind: 'math', latex }));
    default:
      // Long answers go to a person; code is checked by running its tests in Pyodide.
      return [];
  }
}

// A key that doesn't mark itself correct means every student who gets it right
// is marked wrong. This is the check that would have caught the old \ln bug.
describe('every library answer key marks itself correct', () => {
  for (const [file, pack] of Object.entries(PACKS)) {
    for (const q of pack.sections.flatMap((s) => s.questions)) {
      const responses = keyResponses(q);
      if (!responses.length) continue;
      it(`${file} ${q.id}`, () => {
        for (const r of responses) expect(autoMark(q, r)?.points, JSON.stringify(r)).toBe(q.points);
      });
    }
  }
});
