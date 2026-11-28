/**
 * Everything is stored in this browser's IndexedDB. Nothing is sent anywhere.
 * Stores:
 *   attempts     exams this student has sat or is sitting (key: id)
 *   packs        packs imported or written on this device (key: id)
 *   assignments  assignments a teacher created on this device (key: meta.id)
 *   results      student results a teacher imported (key: attempt.id)
 */
import { openDB, type DBSchema, type IDBPDatabase } from 'idb';
import type { Assignment, Attempt, Pack } from '../pack/types';

interface ExamDB extends DBSchema {
  attempts: { key: string; value: Attempt; indexes: { byStatus: string } };
  packs: { key: string; value: { pack: Pack; savedAt: number; source: 'imported' | 'authored' } };
  assignments: { key: string; value: Assignment };
  results: { key: string; value: { attempt: Attempt; assignmentId: string; importedAt: number }; indexes: { byAssignment: string } };
}

let dbp: Promise<IDBPDatabase<ExamDB>> | null = null;

export function db() {
  dbp ??= openDB<ExamDB>('exam-player', 1, {
    upgrade(d) {
      const attempts = d.createObjectStore('attempts', { keyPath: 'id' });
      attempts.createIndex('byStatus', 'status');
      d.createObjectStore('packs', { keyPath: 'pack.id' });
      d.createObjectStore('assignments', { keyPath: 'meta.id' });
      const results = d.createObjectStore('results', { keyPath: 'attempt.id' });
      results.createIndex('byAssignment', 'assignmentId');
    },
  });
  return dbp;
}

export async function saveAttempt(a: Attempt) {
  await (await db()).put('attempts', a);
}
export async function getAttempt(id: string) {
  return (await db()).get('attempts', id);
}
export async function listAttempts() {
  const all = await (await db()).getAll('attempts');
  return all.sort((a, b) => b.startedAt - a.startedAt);
}
export async function deleteAttempt(id: string) {
  await (await db()).delete('attempts', id);
}

export async function savePack(pack: Pack, source: 'imported' | 'authored') {
  await (await db()).put('packs', { pack, savedAt: Date.now(), source });
}
export async function listPacks() {
  return (await db()).getAll('packs');
}
export async function deletePack(id: string) {
  await (await db()).delete('packs', id);
}

export async function saveAssignment(a: Assignment) {
  await (await db()).put('assignments', a);
}
export async function listAssignments() {
  return (await db()).getAll('assignments');
}
export async function deleteAssignment(id: string) {
  const d = await db();
  await d.delete('assignments', id);
  const results = await d.getAllFromIndex('results', 'byAssignment', id);
  await Promise.all(results.map((r) => d.delete('results', r.attempt.id)));
}

export async function saveResult(attempt: Attempt) {
  if (!attempt.assignment) throw new Error('This result is not from an assignment.');
  await (await db()).put('results', { attempt, assignmentId: attempt.assignment.id, importedAt: Date.now() });
}
export async function listResults(assignmentId: string) {
  return (await (await db()).getAllFromIndex('results', 'byAssignment', assignmentId)).map((r) => r.attempt);
}

/** Everything on this device, for the "Your data" page. */
export async function exportEverything() {
  const d = await db();
  return {
    exportedAt: new Date().toISOString(),
    attempts: await d.getAll('attempts'),
    packs: await d.getAll('packs'),
    assignments: await d.getAll('assignments'),
    results: await d.getAll('results'),
  };
}

export async function eraseEverything() {
  const d = await db();
  await Promise.all((['attempts', 'packs', 'assignments', 'results'] as const).map((s) => d.clear(s)));
}
