import { describe, expect, it } from 'vitest';
import { groupForPicker, type CatalogEntry } from './catalog';

const e = (id: string, title: string, extra: Partial<CatalogEntry> = {}): CatalogEntry => ({
  id, title, subject: 'x', level: 'x', language: 'en', minutes: 1, questions: 1, sections: 1, authors: [], license: 'x', tags: [], types: [], source: 'library', ...extra,
});

describe('groupForPicker', () => {
  it('puts your packs first, then stages in order, curricula alphabetically, titles sorted', () => {
    const groups = groupForPicker([
      e('g', 'Measure theory', { stage: 'graduate', curriculum: 'Postgraduate' }),
      e('b', 'AP Physics', { stage: 'secondary', curriculum: 'AP' }),
      e('a', 'AP Biology', { stage: 'secondary', curriculum: 'AP' }),
      e('s', 'SAT Math', { stage: 'admissions', curriculum: 'SAT' }),
      e('i', 'IB Maths', { stage: 'secondary', curriculum: 'IB' }),
      e('l', 'My quiz', { source: 'local' }),
      e('o', 'Old pack'),
    ]);
    expect(groups.map((g) => g.label)).toEqual(['Your packs', 'School · AP', 'School · IB', 'Admissions tests · SAT', 'Postgraduate', 'Other']);
    expect(groups[1].entries.map((x) => x.title)).toEqual(['AP Biology', 'AP Physics']);
  });
});
