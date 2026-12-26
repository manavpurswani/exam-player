import { motion, useReducedMotion } from 'framer-motion';
import { useEffect, useState } from 'react';
import { scrollPage } from '../lib/smooth-scroll';
import { autoMark } from '../pack/marking';
import { isPractice, sectionMs, sittingSummary } from '../pack/attempt';
import { budgetMs, findHabits, questionLabel, type Habit } from '../pack/insights';
import { scoreAttempt } from '../pack/marking';
import type { Attempt, Mark } from '../pack/types';
import { downloadJson, shareCode, slug } from '../lib/files';
import { href } from '../lib/router';
import { getAttempt, saveAttempt } from '../store/db';
import { Button, Card, Chip, Empty, fmtShort, LinkButton, Page, Skeleton } from '../ui/kit';
import { QuestionReview } from './Review';
import { PenCircle } from '../ui/pen';

export const HABIT_COPY: Record<Habit['id'], { label: string; title: (n: number) => string; body: string }> = {
  rushing: {
    label: 'Fast and wrong',
    title: (n) => `Fast and wrong on ${n} questions`,
    body: 'You spent less than a quarter of the time budget on these and got them wrong. A second read could have picked up marks.',
  },
  'flagged-not-revisited': {
    label: 'Flags never revisited',
    title: (n) => `${n} marked for review, never revisited`,
    body: 'You flagged these and moved on, then never came back. Leave a minute at the end of each section for your flags.',
  },
  unanswered: {
    label: 'Left questions blank',
    title: (n) => `${n} left blank`,
    body: 'A blank always scores zero. If wrong answers cost nothing, a reasoned guess can only help.',
  },
  'changed-to-wrong': {
    label: 'Changed right to wrong',
    title: (n) => `Changed ${n} right answer${n === 1 ? '' : 's'} to wrong`,
    body: 'Your first choice was correct. Change an answer when you find a concrete reason, not on a feeling.',
  },
  'changed-to-right': {
    label: 'Fixed an answer on review',
    title: (n) => `Fixed ${n} answer${n === 1 ? '' : 's'} on a second look`,
    body: 'You changed these to the correct answer. Checking your work paid off.',
  },
  'time-sink': {
    label: 'Time sinks',
    title: (n) => `${n} time sink${n === 1 ? '' : 's'}`,
    body: 'These took more than three times your usual time and over twice the budget. Flag a hard one, move on, and come back.',
  },
  'ran-out-of-time': {
    label: 'Ran out of time',
    title: (n) => `Time ran out with ${n} question${n === 1 ? '' : 's'} blank`,
    body: 'The timer ended the section before you answered these. Pace against the clock: aim to be halfway through at half time.',
  },
  'late-surge': {
    label: 'Answers squeezed in at the end',
    title: (n) => `${n} answers squeezed into the last minutes`,
    body: 'A third or more of these answers came in the final tenth of the section. Earlier pacing leaves room to think.',
  },
  interrupted: {
    label: 'Interrupted',
    title: (n) => `The exam was interrupted ${n} time${n === 1 ? '' : 's'}`,
    body: 'The page was closed or the device slept. The clock paused while it was away and your answers were kept.',
  },
};

function TimeChart({ attempt }: { attempt: Attempt }) {
  const reduce = useReducedMotion();
  const score = scoreAttempt(attempt);
  const qs = attempt.pack.sections.flatMap((s) => s.questions);
  const max = Math.max(...qs.map((q) => Math.max(attempt.timeMs[q.id] ?? 0, budgetMs(attempt, q.id))), 1);
  return (
    <div>
      <div className="flex h-44 items-end gap-[3px] border-b border-line" role="img" aria-label="Time spent on each question">
        {qs.map((q) => {
          const t = attempt.timeMs[q.id] ?? 0;
          const s = score.questions.find((x) => x.id === q.id)!;
          const color = s.points === null ? 'var(--flag)' : s.points >= s.max ? 'var(--good)' : s.points > 0 ? 'var(--accent)' : 'var(--bad)';
          return (
            <a key={q.id} href={`#r-${q.id}`} onClick={(e) => { e.preventDefault(); const el = document.getElementById(`r-${q.id}`); if (el) scrollPage(el, true); }} className="group relative flex h-full min-w-0 flex-1 items-end" title={`${questionLabel(attempt, q.id)}: ${fmtShort(t)}`}>
              <span className="absolute inset-x-0 border-t border-dashed border-muted/60" style={{ bottom: `${(budgetMs(attempt, q.id) / max) * 100}%` }} />
              <motion.span
                className="block h-full w-full origin-bottom rounded-t-sm group-hover:brightness-110"
                style={{ background: color }}
                initial={reduce ? false : { scaleY: 0 }}
                animate={{ scaleY: Math.max(t / max, 0.01) }}
                transition={{ duration: 0.28, ease: 'easeOut' }}
              />
            </a>
          );
        })}
      </div>
      <div className="mt-1.5 flex gap-[3px] text-[10px] text-muted num">
        {qs.map((q, i) => (
          <span key={q.id} className="min-w-0 flex-1 text-center">{qs.length <= 30 || i % 5 === 0 ? i + 1 : ''}</span>
        ))}
      </div>
      <div className="mt-3 flex flex-wrap gap-x-4 gap-y-1 text-xs text-muted">
        <span className="flex items-center gap-1.5"><span className="h-2.5 w-2.5 rounded-sm bg-good" />Full marks</span>
        <span className="flex items-center gap-1.5"><span className="h-2.5 w-2.5 rounded-sm bg-accent" />Some marks</span>
        <span className="flex items-center gap-1.5"><span className="h-2.5 w-2.5 rounded-sm bg-bad" />No marks</span>
        <span className="flex items-center gap-1.5"><span className="h-2.5 w-2.5 rounded-sm bg-flag" />Not marked yet</span>
        <span className="flex items-center gap-1.5"><span className="w-4 border-t border-dashed border-muted" />Time budget per question</span>
      </div>
    </div>
  );
}

export function HabitList({ attempt }: { attempt: Attempt }) {
  const habits = findHabits(attempt);
  if (!habits.length)
    return <p className="text-sm text-muted">No habits stood out: no rushed mistakes, no forgotten flags, no blanks, and no question ate your time.</p>;
  return (
    <ul className="grid gap-3 sm:grid-cols-2">
      {habits.map((h) => (
        <li key={h.id} className={`rounded-xl p-4 ${h.tone === 'good' ? 'tint-good' : h.tone === 'watch' ? 'tint-flag' : 'tint-muted'}`}>
          <p className="font-semibold">{HABIT_COPY[h.id].title(h.count)}</p>
          <p className="mt-1 text-sm opacity-90">{HABIT_COPY[h.id].body}</p>
          {h.questions.length > 0 && (
            <p className="mt-2 flex flex-wrap gap-1">
              {h.questions.slice(0, 12).map((q) => (
                <a key={q} href={`#r-${q}`} onClick={(e) => { e.preventDefault(); const el = document.getElementById(`r-${q}`); if (el) scrollPage(el, true); }} className="num rounded bg-surface/70 px-1.5 text-xs font-semibold text-ink hover:bg-surface">
                  {questionLabel(attempt, q)}
                </a>
              ))}
            </p>
          )}
        </li>
      ))}
    </ul>
  );
}

export function SendToTeacher({ attempt }: { attempt: Attempt }) {
  const [copied, setCopied] = useState(false);
  const file = `${slug(attempt.studentName)}-${slug(attempt.pack.title)}.result.json`;
  return (
    <Card className="p-5">
      <p className="font-semibold">Send your result to {attempt.assignment?.teacher || 'your teacher'}</p>
      <p className="mt-1 text-sm text-muted">
        Your answers are only on this device. Download the result file and hand it in where your teacher asked (Classroom, email, a shared folder), or copy the result code.
      </p>
      <div className="mt-4 flex flex-wrap gap-2">
        <Button variant="primary" onClick={() => downloadJson(file, { schema: 'exam-result/1', attempt })}>Download result file</Button>
        <Button
          onClick={async () => {
            await navigator.clipboard.writeText(shareCode({ schema: 'exam-result/1', attempt }));
            setCopied(true);
            setTimeout(() => setCopied(false), 2500);
          }}
        >
          {copied ? 'Copied' : 'Copy result code'}
        </Button>
      </div>
    </Card>
  );
}

export function Results({ id }: { id: string }) {
  const [attempt, setAttempt] = useState<Attempt | null | undefined>(undefined);
  useEffect(() => {
    getAttempt(id).then((a) => setAttempt(a ?? null));
  }, [id]);

  if (attempt === undefined)
    return (
      <Page>
        <Skeleton className="mb-4 h-10 w-2/3" />
        <Skeleton className="mb-4 h-32" />
        <Skeleton className="h-64" />
      </Page>
    );
  if (attempt === null)
    return (
      <Page>
        <Empty title="This result isn't on this device.">Results stay in the browser where the exam was sat.</Empty>
      </Page>
    );
  if (attempt.status !== 'submitted')
    return (
      <Page>
        <Empty title="This exam is still in progress.">
          <LinkButton to={href('exam', attempt.id)} variant="primary" className="mt-3">Continue the exam</LinkButton>
        </Empty>
      </Page>
    );

  const hidden = attempt.assignment?.showResults === 'after-marking' && !Object.values(attempt.marks).some((m) => m.by === 'teacher');
  const score = scoreAttempt(attempt);
  const qs = attempt.pack.sections.flatMap((s) => s.questions);
  const totalMs = Object.values(attempt.timeMs).reduce((a, b) => a + b, 0);

  const onMark = async (qid: string, mark: Mark | null) => {
    const next = structuredClone(attempt);
    if (mark) next.marks[qid] = mark;
    else delete next.marks[qid];
    setAttempt(next);
    await saveAttempt(next);
  };

  if (hidden)
    return (
      <Page>
        <h1 className="font-display text-4xl font-semibold tracking-tight">Submitted</h1>
        <p className="mt-3 max-w-xl text-muted">
          {attempt.pack.title} for {attempt.assignment?.className}. Your teacher asked to share results after marking, so scores appear here once you load their marked file.
        </p>
        <div className="mt-8"><SendToTeacher attempt={attempt} /></div>
      </Page>
    );

  const pct = score.max ? Math.round((score.points / score.max) * 100) : 0;
  return (
    <Page>
      <p className="text-sm text-muted">{new Date(attempt.submittedAt ?? attempt.startedAt).toLocaleString()} · {attempt.studentName}</p>
      <h1 className="mt-1 font-display text-4xl font-semibold tracking-tight">{attempt.pack.title}</h1>

      <div className="mt-8 grid gap-4 md:grid-cols-[1.1fr_1fr]">
        <Card className="p-6">
          <p className="text-sm text-muted">Score</p>
          <p className="mt-1 flex items-center gap-3">
            {/* Circled in red pen, like the total on a marked script */}
            <PenCircle className="-ml-3">
              <span className="num text-5xl font-semibold tracking-tight">{score.points}</span>
              <span className="num ml-2 text-xl text-muted">/ {score.max}</span>
            </PenCircle>
            <span className="num text-lg font-medium text-pen">{pct}%</span>
          </p>
          {score.pending.length > 0 && (
            <p className="mt-2 text-sm text-flag">
              <span className="num">{score.pendingMax}</span> more points to be marked ({score.pending.length} answer{score.pending.length === 1 ? '' : 's'} need{score.pending.length === 1 ? 's' : ''} a rubric).
            </p>
          )}
          <div className="mt-5 space-y-2.5">
            {score.sections.map((s) => (
              <div key={s.id}>
                <div className="flex justify-between text-sm"><span>{s.title}</span><span className="num">{s.points} / {s.max}</span></div>
                <div className="mt-1 h-2 overflow-hidden rounded-full bg-sunk">
                  <div className="h-full origin-left rounded-full bg-accent" style={{ transform: `scaleX(${s.max ? s.points / s.max : 0})` }} />
                </div>
              </div>
            ))}
          </div>
        </Card>
        <Card className="p-6">
          <p className="text-sm text-muted">Time</p>
          <p className="num mt-1 text-3xl font-semibold">{fmtShort(totalMs)}</p>
          <p className="text-sm text-muted">{isPractice(attempt) ? 'untimed practice' : `of ${Math.round(attempt.pack.sections.reduce((t, _s, i) => t + sectionMs(attempt, i), 0) / 60_000)} minutes allowed`}</p>
          {sittingSummary(attempt) && <p className="mt-2"><Chip tone="accent">{sittingSummary(attempt)}</Chip></p>}
          <ul className="mt-4 space-y-1.5 text-sm">
            <li className="flex justify-between"><span>Answered</span><span className="num">{qs.filter((q) => attempt.responses[q.id]).length} / {qs.length}</span></li>
            <li className="flex justify-between"><span>Auto-marked correct</span><span className="num">{qs.filter((q) => autoMark(q, attempt.responses[q.id])?.points === q.points && q.points > 0).length}</span></li>
            <li className="flex justify-between"><span>Marked for review at the end</span><span className="num">{qs.filter((q) => attempt.flags[q.id]).length}</span></li>
          </ul>
        </Card>
      </div>

      {attempt.assignment && <div className="mt-4"><SendToTeacher attempt={attempt} /></div>}

      <section className="mt-12">
        <h2 className="font-display text-2xl font-semibold">Time per question</h2>
        <p className="mb-5 mt-1 text-sm text-muted">Each bar is one question. Select a bar to jump to it.</p>
        <TimeChart attempt={attempt} />
      </section>

      <section className="mt-12">
        <h2 className="font-display text-2xl font-semibold">How you sat it</h2>
        <p className="mb-5 mt-1 text-sm text-muted">Patterns read from your clicks and timings. Each one lists the questions it's based on.</p>
        <HabitList attempt={attempt} />
      </section>

      <section className="mt-12">
        <h2 className="mb-5 font-display text-2xl font-semibold">Your answers and the mark scheme</h2>
        <div className="space-y-4">
          {qs.map((q, i) => (
            <QuestionReview key={q.id} q={q} n={i + 1} attempt={attempt} canMark={!attempt.assignment && (q.type === 'long' || (q.type === 'code' && !!q.rubric))} markAs="self" onMark={onMark} />
          ))}
        </div>
      </section>
      <div className="mt-10 flex flex-wrap gap-2">
        <LinkButton to={href('pack', attempt.pack.id)} variant="primary">Sit it again</LinkButton>
        <LinkButton to={href('library')}>Back to the library</LinkButton>
        <Chip className="self-center">Saved only on this device</Chip>
      </div>
    </Page>
  );
}
