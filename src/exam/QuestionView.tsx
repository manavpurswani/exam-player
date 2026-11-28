import { lazy, Suspense, useMemo } from 'react';
import type { AttemptAction } from '../pack/attempt';
import { parseNumber } from '../pack/marking';
import type { Attempt, ChoiceQuestion, Question, Response } from '../pack/types';
import { renderMarkdown } from '../lib/md';
import { Skeleton, inputCls } from '../ui/kit';
import { Highlightable } from './Highlightable';

const MathAnswer = lazy(() => import('./MathAnswer'));
const CodeAnswer = lazy(() => import('./CodeAnswer'));
const LongAnswer = lazy(() => import('./LongAnswer'));

export { FlagIcon, LETTERS } from './icons';
import { FlagIcon, LETTERS } from './icons';

export function QuestionHeader({
  number,
  attempt,
  q,
  dispatch,
  eliminate,
  setEliminate,
}: {
  number: number;
  attempt: Attempt;
  q: Question;
  dispatch: (a: AttemptAction) => void;
  eliminate: boolean;
  setEliminate: (v: boolean) => void;
}) {
  const flagged = !!attempt.flags[q.id];
  return (
    <div className="mb-5 flex items-center gap-3 border-b border-dashed border-line pb-3">
      <span className="num flex h-8 min-w-8 items-center justify-center rounded-md bg-ink px-2 text-sm font-semibold text-ground">{number}</span>
      <button
        type="button"
        onClick={() => dispatch({ type: 'flag', q: q.id })}
        aria-pressed={flagged}
        className={`inline-flex h-8 items-center gap-1.5 rounded-md px-2.5 text-sm font-medium ${flagged ? 'tint-flag' : 'text-muted hover:bg-sunk hover:text-ink'}`}
      >
        <FlagIcon filled={flagged} />
        {flagged ? 'Marked for review' : 'Mark for review'}
      </button>
      <span className="ml-auto text-xs text-muted num">
        {q.points} {q.points === 1 ? 'point' : 'points'}
      </span>
      {q.type === 'choice' && (
        <button
          type="button"
          onClick={() => setEliminate(!eliminate)}
          aria-pressed={eliminate}
          title="Cross out answer choices"
          aria-label="Cross out answer choices"
          className={`inline-flex h-8 items-center rounded-md px-2 text-sm font-semibold ${eliminate ? 'tint-accent' : 'text-muted hover:bg-sunk hover:text-ink'}`}
        >
          <span className="line-through decoration-2">ABC</span>
        </button>
      )}
    </div>
  );
}

function ChoiceAnswer({ q, attempt, dispatch, eliminate }: { q: ChoiceQuestion; attempt: Attempt; dispatch: (a: AttemptAction) => void; eliminate: boolean }) {
  const r = attempt.responses[q.id];
  const selected = r?.kind === 'choice' ? r.selected : [];
  const struck = attempt.eliminated[q.id] ?? [];
  const choose = (id: string) => {
    if (struck.includes(id)) dispatch({ type: 'eliminate', q: q.id, option: id });
    const next = q.multiple ? (selected.includes(id) ? selected.filter((s) => s !== id) : [...selected, id]) : selected.includes(id) ? [] : [id];
    dispatch({ type: 'respond', q: q.id, response: next.length ? { kind: 'choice', selected: next } : null });
  };
  const strike = (id: string) => {
    if (!struck.includes(id) && selected.includes(id)) {
      const next = selected.filter((s) => s !== id);
      dispatch({ type: 'respond', q: q.id, response: next.length ? { kind: 'choice', selected: next } : null });
    }
    dispatch({ type: 'eliminate', q: q.id, option: id });
  };
  return (
    <div role={q.multiple ? 'group' : 'radiogroup'} aria-label="Answer choices" className="space-y-2.5">
      {q.multiple && <p className="text-sm text-muted">Select all that apply.</p>}
      {q.options.map((o, i) => {
        const on = selected.includes(o.id);
        const isStruck = struck.includes(o.id);
        return (
          <div key={o.id} className={`flex items-stretch gap-2 ${isStruck ? 'struck' : ''}`}>
            <button
              type="button"
              role={q.multiple ? 'checkbox' : 'radio'}
              aria-checked={on}
              onClick={() => choose(o.id)}
              className={`flex flex-1 items-start gap-3 rounded-xl border-2 px-3.5 py-3 text-left transition-colors duration-100 active:scale-[0.995] ${
                on ? 'border-accent bg-[color-mix(in_srgb,var(--accent)_7%,var(--surface))]' : 'border-line bg-surface hover:border-[color-mix(in_srgb,var(--accent)_45%,var(--line))]'
              }`}
            >
              <span
                className={`mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-full border-2 text-sm font-semibold ${
                  on ? 'border-accent bg-accent text-accent-ink' : 'border-[color-mix(in_srgb,var(--ink)_55%,var(--line))]'
                } ${q.multiple ? 'rounded-md' : ''}`}
              >
                {LETTERS[i]}
              </span>
              <span className="opt-text prose-exam min-w-0 flex-1 pt-0.5" dangerouslySetInnerHTML={{ __html: renderMarkdown(o.text, true) }} />
            </button>
            {eliminate && (
              <button
                type="button"
                onClick={() => strike(o.id)}
                aria-label={isStruck ? `Undo cross out ${LETTERS[i]}` : `Cross out ${LETTERS[i]}`}
                className="flex w-11 shrink-0 items-center justify-center rounded-xl text-sm font-semibold text-muted hover:bg-sunk"
              >
                {isStruck ? <span className="text-xs underline">Undo</span> : <span className="relative">{LETTERS[i]}<span className="absolute left-[-3px] right-[-3px] top-1/2 h-[2px] bg-current" /></span>}
              </button>
            )}
          </div>
        );
      })}
    </div>
  );
}


function AnswerArea({ q, attempt, dispatch, eliminate }: { q: Question; attempt: Attempt; dispatch: (a: AttemptAction) => void; eliminate: boolean }) {
  const r = attempt.responses[q.id];
  const set = (response: Response | null) => dispatch({ type: 'respond', q: q.id, response });
  switch (q.type) {
    case 'choice':
      return <ChoiceAnswer q={q} attempt={attempt} dispatch={dispatch} eliminate={eliminate} />;
    case 'numeric': {
      const v = r?.kind === 'numeric' ? r.value : '';
      const parsed = parseNumber(v);
      return (
        <div>
          <label className="mb-2 block text-sm font-medium text-muted" htmlFor={`in-${q.id}`}>Your answer</label>
          <div className="flex max-w-sm items-center gap-2">
            <input
              id={`in-${q.id}`}
              inputMode="decimal"
              autoComplete="off"
              className={`${inputCls} num h-12 text-lg`}
              value={v}
              onChange={(e) => set(e.target.value ? { kind: 'numeric', value: e.target.value } : null)}
            />
            {q.unit && <span className="text-muted">{q.unit}</span>}
          </div>
          <p className="mt-2 h-5 text-sm text-muted num" aria-live="polite">
            {v && (Number.isFinite(parsed) ? `Read as ${parsed}` : 'Type a number, a decimal like 3.5, or a fraction like 7/2.')}
          </p>
        </div>
      );
    }
    case 'text': {
      const v = r?.kind === 'text' ? r.value : '';
      return (
        <div>
          <label className="mb-2 block text-sm font-medium text-muted" htmlFor={`in-${q.id}`}>Your answer</label>
          <input id={`in-${q.id}`} autoComplete="off" spellCheck={false} className={`${inputCls} h-12 max-w-md text-lg`} value={v} onChange={(e) => set(e.target.value ? { kind: 'text', value: e.target.value } : null)} />
        </div>
      );
    }
    case 'long':
      return (
        <Suspense fallback={<Skeleton className="h-72" />}>
          <LongAnswer q={q} value={r?.kind === 'long' ? r.value : ''} onChange={(v) => set(v.trim() ? { kind: 'long', value: v } : null)} />
        </Suspense>
      );
    case 'math':
      return (
        <Suspense fallback={<Skeleton className="h-14" />}>
          <MathAnswer value={r?.kind === 'math' ? r.latex : ''} onChange={(latex) => set(latex.trim() ? { kind: 'math', latex } : null)} />
        </Suspense>
      );
    case 'code':
      return (
        <Suspense fallback={<Skeleton className="h-72" />}>
          <CodeAnswer q={q} value={r?.kind === 'code' ? r.source : q.starter ?? ''} onChange={(source) => set(source.trim() && source !== q.starter ? { kind: 'code', source } : null)} />
        </Suspense>
      );
  }
}

export function QuestionView({
  q,
  number,
  attempt,
  dispatch,
  eliminate,
  setEliminate,
}: {
  q: Question;
  number: number;
  attempt: Attempt;
  dispatch: (a: AttemptAction) => void;
  eliminate: boolean;
  setEliminate: (v: boolean) => void;
}) {
  const html = useMemo(() => renderMarkdown(q.prompt), [q.prompt]);
  const key = `q:${q.id}`;
  return (
    <div>
      <QuestionHeader number={number} attempt={attempt} q={q} dispatch={dispatch} eliminate={eliminate} setEliminate={setEliminate} />
      <Highlightable html={html} ranges={attempt.highlights[key] ?? []} onChange={(ranges) => dispatch({ type: 'highlight', key, ranges })} className="mb-6" />
      <AnswerArea q={q} attempt={attempt} dispatch={dispatch} eliminate={eliminate} />
    </div>
  );
}
