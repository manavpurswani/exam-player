import type { Assignment, Attempt } from './types';

/**
 * A result file comes from a student's device, so nothing in it is trusted
 * except their answers. Before a teacher sees it:
 * - the pack (with its answer key) is the teacher's own copy, not the file's;
 * - only answers to questions in that pack are kept;
 * - marks in the file are dropped (a student could write `by: 'teacher'`);
 *   auto-marks are recomputed from the teacher's key;
 * - marks the teacher already gave this attempt survive a re-import.
 */
export function acceptResult(incoming: Attempt, assignment: Assignment, existing?: Attempt): Attempt {
  if (incoming.assignment?.id !== assignment.meta.id) throw new Error('This result is for a different assignment.');
  const ids = new Set(assignment.pack.sections.flatMap((s) => s.questions.map((q) => q.id)));
  const keep = <T,>(record: Record<string, T> | undefined): Record<string, T> =>
    Object.fromEntries(Object.entries(record ?? {}).filter(([id]) => ids.has(id)));
  const teacherMarks = Object.fromEntries(Object.entries(existing?.marks ?? {}).filter(([id, m]) => ids.has(id) && m.by === 'teacher'));
  return {
    ...incoming,
    pack: assignment.pack,
    assignment: assignment.meta,
    studentName: String(incoming.studentName ?? '').slice(0, 80) || 'Unnamed student',
    responses: keep(incoming.responses),
    flags: keep(incoming.flags),
    eliminated: keep(incoming.eliminated),
    timeMs: keep(incoming.timeMs),
    marks: teacherMarks,
  };
}
