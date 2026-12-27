import { lazy, Suspense, useEffect, useMemo, useRef, useState } from 'react';
import { isPractice } from '../pack/attempt';
import { autoMark } from '../pack/marking';
import { usePrefs } from '../lib/prefs';
import { canSpeak, speak, speakableText, stopSpeaking } from '../lib/speech';
import { Html, SchemeView } from '../pages/Review';
import { runPython } from './python';
import type { AttemptAction } from '../pack/attempt';
import { parseNumber } from '../pack/marking';
import type { Attempt, ChoiceQuestion, Question, Response } from '../pack/types';
import { renderMarkdown } from '../lib/md';
import { Button, Skeleton, inputCls } from '../ui/kit';
import { Highlightable } from './Highlightable';
import { useT } from '../lib/i18n';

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
  const prefs = usePrefs();
  const t = useT();
  return (
    <div className="mb-5 flex items-center gap-3 border-b border-dashed border-line pb-3">
      <span className="num flex h-8 min-w-8 items-center justify-center rounded-md bg-ink px-2 text-sm font-semibold text-ground">{number}</span>
      <button
        type="button"
        onClick={() => dispatch({ type: 'flag', q: q.id })}
        aria-pressed={flagged}
        className={`inline-flex h-8 pointer-coarse:h-11 items-center gap-1.5 rounded-md px-2.5 text-sm font-medium ${flagged ? 'tint-flag' : 'text-muted hover:bg-sunk hover:text-ink'}`}
      >
        <FlagIcon filled={flagged} />
        {flagged ? t('markedForReview') : t('markForReview')}
      </button>
      {prefs.readAloud && canSpeak() && <ReadAloud lang={attempt.pack.language} qid={q.id} />}
      <span className="ml-auto text-xs text-muted num">
        {q.points === 1 ? t('pointOne') : t('pointMany', { n: q.points })}
      </span>
      {q.type === 'choice' && (
        <button
          type="button"
          onClick={() => setEliminate(!eliminate)}
          aria-pressed={eliminate}
          title={t('crossOut')}
          aria-label={t('crossOut')}
          className={`inline-flex h-8 items-center rounded-md px-2 text-sm font-semibold ${eliminate ? 'tint-accent' : 'text-muted hover:bg-sunk hover:text-ink'}`}
        >
          <span className="line-through decoration-2">ABC</span>
        </button>
      )}
    </div>
  );
}

/** Reads the question and its choices with the device's voices. */
function ReadAloud({ lang, qid }: { lang: string; qid: string }) {
  const [on, setOn] = useState(false);
  const t = useT();
  useEffect(() => () => stopSpeaking(), [qid]);
  useEffect(() => setOn(false), [qid]);
  const toggle = () => {
    if (on) {
      stopSpeaking();
      setOn(false);
      return;
    }
    const root = document.querySelector(`[data-question="${CSS.escape(qid)}"]`);
    if (!root) return;
    const parts: string[] = [];
    const prompt = root.querySelector('[data-speak="prompt"]');
    if (prompt) parts.push(speakableText(prompt));
    root.querySelectorAll('[data-speak="option"]').forEach((o) => parts.push(`${o.getAttribute('data-letter')}. ${speakableText(o)}`));
    setOn(true);
    speak(parts.join('. '), lang, () => setOn(false));
  };
  return (
    <button type="button" onClick={toggle} aria-pressed={on} className={`inline-flex h-8 items-center gap-1.5 rounded-md px-2.5 text-sm font-medium ${on ? 'tint-accent' : 'text-muted hover:bg-sunk hover:text-ink'}`}>
      <svg width="16" height="16" viewBox="0 0 20 20" aria-hidden="true"><path d="M3 8v4h3l4 3.5v-11L6 8z" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinejoin="round" /><path d="M13 7.5a3.5 3.5 0 0 1 0 5M15.2 5.3a6.6 6.6 0 0 1 0 9.4" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" /></svg>
      {on ? t('stop') : t('readAloud')}
    </button>
  );
}

function ChoiceAnswer({ q, attempt, dispatch, eliminate }: { q: ChoiceQuestion; attempt: Attempt; dispatch: (a: AttemptAction) => void; eliminate: boolean }) {
  const r = attempt.responses[q.id];
  const selected = r?.kind === 'choice' ? r.selected : [];
  const struck = attempt.eliminated[q.id] ?? [];
  const t = useT();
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
    <div role={q.multiple ? 'group' : 'radiogroup'} aria-label={t('answerChoices')} className="space-y-2.5">
      {q.multiple && <p className="text-sm text-muted">{t('selectAll')}</p>}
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
              <span data-speak="option" lang={attempt.pack.language} data-letter={LETTERS[i]} className="opt-text prose-exam min-w-0 flex-1 pt-0.5" dangerouslySetInnerHTML={{ __html: renderMarkdown(o.text, true) }} />
            </button>
            {eliminate && (
              <button
                type="button"
                onClick={() => strike(o.id)}
                aria-label={isStruck ? t('undoCrossOut', { l: LETTERS[i] }) : t('crossOutLetter', { l: LETTERS[i] })}
                className="flex w-11 shrink-0 items-center justify-center rounded-xl text-sm font-semibold text-muted hover:bg-sunk"
              >
                {isStruck ? <span className="text-xs underline">{t('undo')}</span> : <span className="relative">{LETTERS[i]}<span className="absolute left-[-3px] right-[-3px] top-1/2 h-[2px] bg-current" /></span>}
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
  const t = useT();
  switch (q.type) {
    case 'choice':
      return <ChoiceAnswer q={q} attempt={attempt} dispatch={dispatch} eliminate={eliminate} />;
    case 'numeric': {
      const v = r?.kind === 'numeric' ? r.value : '';
      const parsed = parseNumber(v);
      return (
        <div>
          <label className="mb-2 block text-sm font-medium text-muted" htmlFor={`in-${q.id}`}>{t('yourAnswer')}</label>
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
            {v && (Number.isFinite(parsed) ? t('readAs', { v: parsed }) : t('numberHint'))}
          </p>
        </div>
      );
    }
    case 'text': {
      const v = r?.kind === 'text' ? r.value : '';
      return (
        <div>
          <label className="mb-2 block text-sm font-medium text-muted" htmlFor={`in-${q.id}`}>{t('yourAnswer')}</label>
          <input lang={attempt.pack.language} id={`in-${q.id}`} autoComplete="off" spellCheck={false} className={`${inputCls} h-12 max-w-md text-lg`} value={v} onChange={(e) => set(e.target.value ? { kind: 'text', value: e.target.value } : null)} />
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
          <MathAnswer value={r?.kind === 'math' ? r.latex : ''} onChange={(latex) => set(latex.trim() ? { kind: 'math', latex } : null)} readOnly={!!attempt.checked?.[q.id]} />
        </Suspense>
      );
    case 'code':
      return (
        <Suspense fallback={<Skeleton className="h-72" />}>
          <CodeAnswer q={q} value={r?.kind === 'code' ? r.source : q.starter ?? ''} onChange={(source) => set(source.trim() && source !== q.starter ? { kind: 'code', source } : null)} readOnly={!!attempt.checked?.[q.id]} />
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
  const locked = !!attempt.checked?.[q.id];
  const t = useT();
  return (
    <div data-question={q.id}>
      <QuestionHeader number={number} attempt={attempt} q={q} dispatch={dispatch} eliminate={eliminate && !locked} setEliminate={setEliminate} />
      <div data-speak="prompt" lang={attempt.pack.language}>
        <Highlightable html={html} ranges={attempt.highlights[key] ?? []} onChange={(ranges) => dispatch({ type: 'highlight', key, ranges })} className="mb-6" />
      </div>
      <fieldset disabled={locked} className="min-w-0">
        <legend className="sr-only">{t('yourAnswerTo', { n: number })}</legend>
        <AnswerArea q={q} attempt={attempt} dispatch={dispatch} eliminate={eliminate && !locked} />
      </fieldset>
      {isPractice(attempt) && <PracticeCheck q={q} attempt={attempt} dispatch={dispatch} />}
    </div>
  );
}

/**
 * Practice mode: check one answer and see the mark scheme straight away.
 * Checking locks the answer, so the final score stays honest.
 */
function PracticeCheck({ q, attempt, dispatch }: { q: Question; attempt: Attempt; dispatch: (a: AttemptAction) => void }) {
  const r = attempt.responses[q.id];
  const checked = !!attempt.checked?.[q.id];
  const [busy, setBusy] = useState(false);
  const box = useRef<HTMLDivElement>(null);
  const answered = !!r;
  const t = useT();
  useEffect(() => {
    if (checked) box.current?.focus();
  }, [checked]);
  const check = async () => {
    if (q.type === 'code' && r?.kind === 'code' && !r.tests) {
      setBusy(true);
      const res = await runPython(r.source, q.tests);
      if (res.tests) dispatch({ type: 'code-tests', q: q.id, tests: res.tests });
      setBusy(false);
    }
    dispatch({ type: 'check', q: q.id });
  };
  if (!checked) {
    const isLong = q.type === 'long' || (q.type === 'code' && q.rubric);
    return (
      <div className="mt-6 flex flex-wrap items-center gap-3 border-t border-dashed border-line pt-4">
        <Button onClick={check} disabled={!answered || busy}>{busy ? t('runningCode') : isLong ? t('showScheme') : t('checkAnswer')}</Button>
        <span className="text-sm text-muted">{answered ? t('checkLocks') : t('answerFirst')}</span>
      </div>
    );
  }
  const mark = autoMark(q, r);
  const tone = mark === null ? 'muted' : mark.points >= q.points ? 'good' : mark.points > 0 ? 'flag' : 'bad';
  const verdict = mark === null ? t('compareScheme') : mark.points >= q.points ? t('correct') : mark.points > 0 ? t('partly', { p: mark.points, t: q.points }) : t('notQuite');
  const correctChoice = q.type === 'choice' ? q.options.map((o, i) => (q.answer.includes(o.id) ? `${LETTERS[i]}` : null)).filter(Boolean).join(', ') : '';
  return (
    <div ref={box} tabIndex={-1} role="status" className="mt-6 rounded-xl border border-line bg-surface p-4 focus:outline-none">
      <p className={`inline-flex rounded-md px-2 py-0.5 text-sm font-semibold tint-${tone}`}>{verdict}</p>
      {q.type === 'choice' ? (
        <p className="mt-3 text-sm"><span className="text-muted">{t('correctAnswer')}</span> <strong>{correctChoice}</strong></p>
      ) : (
        <div className="mt-3">
          <p className="mb-1 text-sm text-muted">{q.type === 'long' ? t('modelAnswer') : t('markScheme')}</p>
          <div lang={attempt.pack.language}><SchemeView q={q} /></div>
        </div>
      )}
      {q.type === 'long' && (
        <ul className="mt-3 space-y-1 text-sm">
          {q.rubric.map((c) => (
            <li key={c.id} lang={attempt.pack.language}><span className="font-medium">{c.title}:</span> <span className="text-muted">{c.levels[c.levels.length - 1].descriptor}</span></li>
          ))}
        </ul>
      )}
      {q.explanation && <Html md={q.explanation} lang={attempt.pack.language} className="mt-3 border-t border-line pt-3 !text-[15px]" />}
    </div>
  );
}
