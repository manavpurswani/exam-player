import { useMemo } from 'react';
import { autoMark, isAnswered, rubricMax } from '../pack/marking';
import type { Attempt, Mark, Question, RubricCriterion } from '../pack/types';
import { renderMarkdown } from '../lib/md';
import { Chip, fmtShort, textareaCls } from '../ui/kit';
import { LETTERS } from '../exam/icons';
import { budgetMs } from '../pack/insights';

export function Html({ md, inline, className = '', lang }: { md: string; inline?: boolean; className?: string; lang?: string }) {
  const html = useMemo(() => renderMarkdown(md, inline), [md, inline]);
  return <div lang={lang} className={`prose-exam ${className}`} dangerouslySetInnerHTML={{ __html: html }} />;
}

function MathView({ latex }: { latex: string }) {
  return <Html md={`$${latex}$`} />;
}

function ResponseView({ q, attempt }: { q: Question; attempt: Attempt }) {
  const r = attempt.responses[q.id];
  if (!isAnswered(r) && q.type !== 'choice') return <p className="text-sm italic text-muted">No answer</p>;
  switch (q.type) {
    case 'choice': {
      const sel = r?.kind === 'choice' ? r.selected : [];
      return (
        <ul className="space-y-1.5">
          {!sel.length && <li className="text-sm italic text-muted">No answer</li>}
          {q.options.map((o, i) => {
            const chosen = sel.includes(o.id);
            const right = q.answer.includes(o.id);
            return (
              <li key={o.id} className={`flex items-start gap-2.5 rounded-lg px-2.5 py-1.5 ${right ? 'tint-good' : chosen ? 'tint-bad' : ''}`}>
                <span className={`mt-0.5 flex h-6 w-6 shrink-0 items-center justify-center rounded-full border text-xs font-semibold ${chosen ? 'border-current' : 'border-line'}`}>{LETTERS[i]}</span>
                <Html md={o.text} inline className="!text-[15px]" />
                <span className="ml-auto shrink-0 text-xs font-medium">{chosen && right ? 'Your answer, correct' : chosen ? 'Your answer' : right ? 'Correct answer' : ''}</span>
              </li>
            );
          })}
        </ul>
      );
    }
    case 'math':
      return r?.kind === 'math' ? <MathView latex={r.latex} /> : null;
    case 'code':
      return r?.kind === 'code' ? (
        <div>
          <pre className="max-h-80 overflow-auto rounded-lg bg-sunk p-3 font-mono text-[13px] leading-relaxed">{r.source}</pre>
          {r.tests && (
            <ul className="mt-2 space-y-1 font-mono text-[13px]">
              {r.tests.map((t) => (
                <li key={t.name} className={t.passed ? 'text-good' : 'text-bad'}>
                  {t.passed ? '✓' : '✗'} {t.name}
                  {t.message && <span className="text-muted"> · {t.message.split('\n').pop()}</span>}
                </li>
              ))}
            </ul>
          )}
          {!r.tests && <p className="mt-2 text-xs text-muted">The checks haven't run on this code yet (Python wasn't available offline).</p>}
        </div>
      ) : null;
    case 'long':
      return r?.kind === 'long' ? (q.math ? <Html md={r.value} className="!text-[15px]" /> : <p className="whitespace-pre-wrap font-serif text-[15px] leading-relaxed">{r.value}</p>) : null;
    default:
      return r && (r.kind === 'numeric' || r.kind === 'text') ? <p className="num text-[15px]">{r.value}</p> : null;
  }
}

export function SchemeView({ q }: { q: Question }) {
  switch (q.type) {
    case 'choice':
      return null;
    case 'numeric':
      return <p className="num text-[15px]">{q.answer}{q.unit ? ` ${q.unit}` : ''}{q.tolerance ? ` (± ${q.tolerance})` : ''}</p>;
    case 'text':
      return <p className="text-[15px]">{q.accept.join(' · ')}</p>;
    case 'math':
      return <MathView latex={q.accept[0]} />;
    case 'long':
      return q.modelAnswer ? <Html md={q.modelAnswer} className="!text-[15px]" /> : null;
    case 'code':
      return (
        <div className="space-y-2">
        {q.solution && (
          <div>
            <p className="mb-1 text-xs text-muted">One correct solution</p>
            <pre className="max-h-80 overflow-auto rounded-lg bg-sunk p-3 font-mono text-[13px] leading-relaxed">{q.solution}</pre>
          </div>
        )}
        <ul className="space-y-1 font-mono text-[13px]">
          {q.tests.map((t) => (
            <li key={t.name}>
              <span className="font-sans text-xs text-muted">{t.name}:</span> <code>{t.code}</code>
            </li>
          ))}
        </ul>
        </div>
      );
  }
}

function RubricMarker({ rubric, mark, onMark, editable }: { rubric: RubricCriterion[]; mark?: Mark; onMark?: (criteria: Record<string, number>) => void; editable: boolean }) {
  return (
    <div className="space-y-3">
      {rubric.map((c) => (
        <div key={c.id}>
          <p className="mb-1.5 text-sm font-medium">{c.title}</p>
          <div className="grid gap-1.5 sm:grid-cols-2">
            {c.levels.map((l) => {
              const on = mark?.criteria?.[c.id] === l.points;
              return (
                <button
                  key={l.points}
                  type="button"
                  disabled={!editable}
                  onClick={() => onMark?.({ ...(mark?.criteria ?? {}), [c.id]: l.points })}
                  aria-pressed={on}
                  className={`flex items-start gap-2 rounded-lg border px-2.5 py-2 text-left text-sm ${on ? 'border-accent tint-accent' : 'border-line'} ${editable ? 'hover:bg-sunk' : 'cursor-default'}`}
                >
                  <span className="num shrink-0 font-semibold">{l.points}</span>
                  <span>{l.descriptor}</span>
                </button>
              );
            })}
          </div>
        </div>
      ))}
    </div>
  );
}

export function QuestionReview({
  q,
  n,
  attempt,
  canMark,
  markAs,
  onMark,
}: {
  q: Question;
  n: number;
  attempt: Attempt;
  canMark: boolean;
  markAs: 'self' | 'teacher';
  onMark?: (qid: string, mark: Mark | null) => void;
}) {
  const auto = autoMark(q, attempt.responses[q.id]);
  const mark = attempt.marks[q.id] ?? auto;
  const rubric = q.type === 'long' ? q.rubric : q.type === 'code' ? q.rubric : undefined;
  const max = q.points;
  const t = attempt.timeMs[q.id] ?? 0;
  const tone = mark === null ? 'flag' : mark.points >= max ? 'good' : mark.points > 0 ? 'accent' : 'bad';
  const stim = q.stimulus ? attempt.pack.stimuli?.find((s) => s.id === q.stimulus) : undefined;

  const setCriteria = (criteria: Record<string, number>) => {
    const total = Object.values(criteria).reduce((a, b) => a + b, 0);
    onMark?.(q.id, { points: total, criteria, by: markAs, comment: attempt.marks[q.id]?.comment });
  };

  return (
    <article id={`r-${q.id}`} className="scroll-mt-20 rounded-2xl border border-line bg-surface p-5 sm:p-6">
      <header className="mb-4 flex flex-wrap items-center gap-2">
        <span className="num flex h-7 min-w-7 items-center justify-center rounded-md bg-ink px-2 text-sm font-semibold text-ground">{n}</span>
        <Chip tone={tone}>
          <span className="num">{mark === null ? `? / ${max}` : `${mark.points} / ${max}`}</span>
          {mark === null ? ' to mark' : mark.by === 'teacher' ? ' · teacher' : mark.by === 'self' ? ' · self-marked' : ''}
        </Chip>
        <Chip>
          <span className="num">{fmtShort(t)}</span>&nbsp;on this
          {t > 0 && <span className="num">&nbsp;({Math.round((t / budgetMs(attempt, q.id)) * 100)}% of budget)</span>}
        </Chip>
        {attempt.flags[q.id] && <Chip tone="flag">Still marked for review</Chip>}
      </header>
      {stim && (
        <details className="mb-3 rounded-lg bg-sunk px-3 py-2 text-sm">
          <summary className="cursor-pointer font-medium">{stim.title ?? 'Source'}</summary>
          <Html md={stim.body} lang={attempt.pack.language} className="mt-2 !text-[15px]" />
        </details>
      )}
      <Html md={q.prompt} lang={attempt.pack.language} className="mb-4" />
      <div className="grid gap-4 md:grid-cols-2">
        <div>
          <p className="mb-1.5 text-xs font-semibold uppercase tracking-wide text-muted">{markAs === 'teacher' ? 'Student answer' : 'Your answer'}</p>
          <ResponseView q={q} attempt={attempt} />
        </div>
        {q.type !== 'choice' && (
          <div>
            <p className="mb-1.5 text-xs font-semibold uppercase tracking-wide text-muted">{q.type === 'long' ? 'Model answer' : q.type === 'code' ? 'Checks' : 'Mark scheme'}</p>
            <SchemeView q={q} />
          </div>
        )}
      </div>
      {rubric && isAnswered(attempt.responses[q.id]) && (
        <div className="mt-5 border-t border-dashed border-line pt-4">
          <p className="mb-2 text-sm text-muted">
            Rubric, out of <span className="num">{rubricMax(rubric)}</span>
            {canMark ? (markAs === 'self' ? '. Mark yourself honestly against each criterion.' : '. Choose a level for each criterion.') : ''}
          </p>
          <RubricMarker rubric={rubric} mark={attempt.marks[q.id]} onMark={setCriteria} editable={canMark} />
        </div>
      )}
      {(canMark || attempt.marks[q.id]?.comment) && markAs === 'teacher' && (
        <div className="mt-4">
          {canMark ? (
            <textarea
              aria-label="Comment for the student"
              placeholder="Comment for the student (optional)"
              className={`${textareaCls} min-h-16 text-sm`}
              defaultValue={attempt.marks[q.id]?.comment}
              onBlur={(e) => {
                const m = attempt.marks[q.id] ?? auto ?? { points: 0, by: 'teacher' as const };
                onMark?.(q.id, { ...m, by: 'teacher', comment: e.target.value || undefined });
              }}
            />
          ) : null}
        </div>
      )}
      {markAs === 'self' && attempt.marks[q.id]?.comment && (
        <p className="mt-4 rounded-lg tint-accent px-3 py-2 text-sm"><strong>Teacher:</strong> {attempt.marks[q.id]!.comment}</p>
      )}
      {canMark && markAs === 'teacher' && q.type !== 'long' && !rubric && (
        <div className="mt-3 flex items-center gap-2 text-sm">
          <span className="text-muted">Override:</span>
          {[0, max / 2, max].filter((v, i, a) => a.indexOf(v) === i).map((p) => (
            <button key={p} type="button" onClick={() => onMark?.(q.id, { points: p, by: 'teacher', comment: attempt.marks[q.id]?.comment })} className="num rounded-md border border-line px-2 py-0.5 hover:bg-sunk">
              {p}
            </button>
          ))}
          {attempt.marks[q.id] && (
            <button type="button" className="text-muted underline" onClick={() => onMark?.(q.id, null)}>
              Use automatic mark
            </button>
          )}
        </div>
      )}
      {q.explanation && (
        <div className="mt-4 rounded-lg bg-sunk px-4 py-3">
          <p className="mb-1 text-xs font-semibold uppercase tracking-wide text-muted">Explanation</p>
          <Html md={q.explanation} className="!text-[15px]" />
        </div>
      )}
    </article>
  );
}
