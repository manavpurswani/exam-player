/**
 * Habits: patterns in how an exam was sat, read from the attempt's event log.
 * Every habit names the questions it is based on, so a student or teacher can
 * check it. Thresholds are deliberately simple and documented here.
 */
import { autoMark, isAnswered, scoreAttempt } from './marking';
import { isPractice, settingsOf } from './attempt';
import type { Attempt, Question } from './types';

export interface Habit {
  id: 'rushing' | 'flagged-not-revisited' | 'unanswered' | 'changed-to-wrong' | 'changed-to-right' | 'time-sink' | 'ran-out-of-time' | 'late-surge' | 'interrupted';
  tone: 'good' | 'watch' | 'info';
  count: number;
  questions: string[];
}

/** Below this share of the per-question time budget an answer counts as rushed. */
export const RUSH_SHARE = 0.25;
/** A question is a time sink above this many times the median answered time... */
export const SINK_MEDIAN = 3;
/** ...and above this share of the per-question budget. */
export const SINK_BUDGET = 2;

function median(xs: number[]): number {
  if (!xs.length) return 0;
  const s = [...xs].sort((a, b) => a - b);
  const m = Math.floor(s.length / 2);
  return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2;
}

export function budgetMs(attempt: Attempt, qid: string): number {
  const s = attempt.pack.sections.find((sec) => sec.questions.some((q) => q.id === qid));
  if (!s) return 0;
  return (s.minutes * 60_000 * settingsOf(attempt).timeMultiplier) / s.questions.length;
}

export function questionLabel(attempt: Attempt, qid: string): string {
  let n = 0;
  for (const s of attempt.pack.sections) {
    for (const q of s.questions) {
      n++;
      if (q.id === qid) return `Q${n}`;
    }
  }
  return qid;
}

export function findHabits(attempt: Attempt): Habit[] {
  const habits: Habit[] = [];
  const qs: Question[] = attempt.pack.sections.flatMap((s) => s.questions);
  const score = scoreAttempt(attempt);
  const correct = (id: string) => {
    const q = score.questions.find((x) => x.id === id);
    return q && q.points !== null ? q.points >= q.max : null;
  };

  // 1. Rushing: answered in under a quarter of the time budget, and got it wrong.
  const rushed = qs.filter((q) => {
    const t = attempt.timeMs[q.id] ?? 0;
    return isAnswered(attempt.responses[q.id]) && t > 0 && t < RUSH_SHARE * budgetMs(attempt, q.id) && correct(q.id) === false;
  });
  if (rushed.length >= 2) habits.push({ id: 'rushing', tone: 'watch', count: rushed.length, questions: rushed.map((q) => q.id) });

  // 2. Flagged and never returned to: a flag with no later visit to that question.
  const notRevisited = qs.filter((q) => {
    const lastFlag = attempt.log.findLastIndex((e) => e.type === 'flag' && e.q === q.id);
    if (lastFlag < 0) return false;
    if (!attempt.flags[q.id]) return false;
    const left = attempt.log.findIndex((e, i) => i > lastFlag && e.type === 'visit' && e.q !== q.id);
    if (left < 0) return true;
    return !attempt.log.some((e, i) => i > left && e.type === 'visit' && e.q === q.id);
  });
  if (notRevisited.length) habits.push({ id: 'flagged-not-revisited', tone: 'watch', count: notRevisited.length, questions: notRevisited.map((q) => q.id) });

  // 3. Left blank.
  const blank = qs.filter((q) => !isAnswered(attempt.responses[q.id]));
  if (blank.length) habits.push({ id: 'unanswered', tone: 'watch', count: blank.length, questions: blank.map((q) => q.id) });

  // 4. Changed answers (multiple choice only, where the history is exact).
  const toWrong: string[] = [];
  const toRight: string[] = [];
  for (const q of qs) {
    if (q.type !== 'choice') continue;
    const history = attempt.log.filter((e) => e.type === 'answer' && e.q === q.id).map((e) => e.detail ?? '');
    const distinct = history.filter((v, i) => i === 0 || v !== history[i - 1]);
    if (distinct.length < 2) continue;
    const isRight = (v: string) => autoMark(q, { kind: 'choice', selected: v ? v.split(',') : [] })?.points === q.points;
    const first = isRight(distinct[0]);
    const last = isRight(distinct[distinct.length - 1]);
    if (first && !last) toWrong.push(q.id);
    if (!first && last) toRight.push(q.id);
  }
  if (toWrong.length) habits.push({ id: 'changed-to-wrong', tone: 'watch', count: toWrong.length, questions: toWrong });
  if (toRight.length) habits.push({ id: 'changed-to-right', tone: 'good', count: toRight.length, questions: toRight });

  // 5. Time sinks.
  const answeredTimes = qs.filter((q) => isAnswered(attempt.responses[q.id])).map((q) => attempt.timeMs[q.id] ?? 0);
  const med = median(answeredTimes);
  const sinks = qs.filter((q) => {
    const t = attempt.timeMs[q.id] ?? 0;
    return med > 0 && t > SINK_MEDIAN * med && t > SINK_BUDGET * budgetMs(attempt, q.id);
  });
  if (sinks.length) habits.push({ id: 'time-sink', tone: 'watch', count: sinks.length, questions: sinks.map((q) => q.id) });

  // 6. Sections the timer ended with questions still blank.
  const outOfTime = attempt.pack.sections.filter(
    (s, i) => attempt.sections[i]?.endedBy === 'timer' && s.questions.some((q) => !isAnswered(attempt.responses[q.id])),
  );
  if (outOfTime.length)
    habits.push({ id: 'ran-out-of-time', tone: 'watch', count: outOfTime.length, questions: outOfTime.flatMap((s) => s.questions.filter((q) => !isAnswered(attempt.responses[q.id])).map((q) => q.id)) });

  // 7. Late surge: a third or more of a section's first answers came in its last tenth.
  const surge: string[] = [];
  for (const s of attempt.pack.sections) {
    const start = attempt.log.find((e) => e.type === 'section-start' && e.section === s.id)?.t;
    if (start === undefined) continue;
    const allowed = s.minutes * 60_000 * settingsOf(attempt).timeMultiplier;
    const end = start + allowed;
    const firsts = s.questions
      .map((q) => attempt.log.find((e) => e.type === 'answer' && e.q === q.id))
      .filter((e): e is NonNullable<typeof e> => !!e);
    const late = firsts.filter((e) => e.t >= end - allowed / 10);
    if (firsts.length >= 3 && late.length / firsts.length >= 1 / 3) surge.push(...late.map((e) => e.q!));
  }
  if (surge.length) habits.push({ id: 'late-surge', tone: 'watch', count: surge.length, questions: surge });

  // Practice is untimed, so pacing habits would be noise there.
  if (isPractice(attempt)) {
    const pacing = new Set<Habit['id']>(['rushing', 'time-sink', 'ran-out-of-time', 'late-surge']);
    habits.splice(0, habits.length, ...habits.filter((h) => !pacing.has(h.id)));
  }

  // 8. Interruptions: the exam was closed or the device slept, then resumed.
  const pauses = attempt.log.filter((e) => e.type === 'pause').length;
  if (pauses) habits.push({ id: 'interrupted', tone: 'info', count: pauses, questions: [] });

  return habits;
}

/* ---------- Class-wide statistics for teachers ---------- */

export interface ItemStat {
  id: string;
  label: string;
  max: number;
  /** Share of students on full marks among those marked, 0..1 */
  facility: number | null;
  meanPoints: number | null;
  medianTimeMs: number;
  blank: number;
  /** For multiple choice: option id -> number of students who chose it */
  choices?: Record<string, number>;
  pendingMarks: number;
}

export function itemStats(attempts: Attempt[]): ItemStat[] {
  if (!attempts.length) return [];
  const pack = attempts[0].pack;
  const scores = attempts.map(scoreAttempt);
  const qs = pack.sections.flatMap((s) => s.questions);
  return qs.map((q) => {
    const marks = scores.map((s) => s.questions.find((x) => x.id === q.id)!).filter((x) => x.points !== null);
    const choices =
      q.type === 'choice'
        ? Object.fromEntries(q.options.map((o) => [o.id, attempts.filter((a) => {
            const r = a.responses[q.id];
            return r?.kind === 'choice' && r.selected.includes(o.id);
          }).length]))
        : undefined;
    return {
      id: q.id,
      label: questionLabel(attempts[0], q.id),
      max: q.points,
      facility: marks.length ? marks.filter((m) => (m.points ?? 0) >= m.max).length / marks.length : null,
      meanPoints: marks.length ? marks.reduce((a, m) => a + (m.points ?? 0), 0) / marks.length : null,
      medianTimeMs: median(attempts.map((a) => a.timeMs[q.id] ?? 0)),
      blank: attempts.filter((a) => !isAnswered(a.responses[q.id])).length,
      choices,
      pendingMarks: attempts.length - marks.length,
    };
  });
}

export function habitPrevalence(attempts: Attempt[]): Record<Habit['id'], number> {
  const out = {} as Record<Habit['id'], number>;
  for (const a of attempts) for (const h of findHabits(a)) out[h.id] = (out[h.id] ?? 0) + 1;
  return out;
}
