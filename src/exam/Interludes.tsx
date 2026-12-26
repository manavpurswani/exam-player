import { useEffect, useRef, useState, type ReactNode } from 'react';
import { sectionMs, settingsOf } from '../pack/attempt';
import type { Attempt } from '../pack/types';
import { Button, fmtDuration, textareaCls } from '../ui/kit';

const CALC: Record<string, string> = { none: 'No calculator', basic: 'Basic calculator', scientific: 'Scientific calculator', graphing: 'Graphing calculator' };

function useNow(every = 1000) {
  const [now, setNow] = useState(Date.now());
  useEffect(() => {
    const t = window.setInterval(() => setNow(Date.now()), every);
    return () => window.clearInterval(t);
  }, [every]);
  return now;
}

/** A break: the clock is stopped and the questions are hidden until the student comes back. */
export function BreakScreen({ since, remaining, onResume }: { since: number; remaining: number | null; onResume: () => void }) {
  const now = useNow();
  const btn = useRef<HTMLButtonElement>(null);
  useEffect(() => btn.current?.focus(), []);
  return (
    <div role="dialog" aria-modal="true" aria-labelledby="break-title" className="fixed inset-0 z-[60] flex items-center justify-center bg-ground p-6">
      <div className="max-w-md text-center">
        <p id="break-title" className="font-display text-3xl font-semibold tracking-tight">On a break</p>
        <p className="mt-2 text-muted">The exam clock is stopped and your answers are saved. Stand up, stretch, look at something far away.</p>
        <p className="num mt-8 text-5xl font-semibold" aria-label={`Break time ${fmtDuration(now - since)}`}>{fmtDuration(now - since)}</p>
        <p className="mt-1 text-sm text-muted">break so far</p>
        {remaining !== null && <p className="num mt-6 text-sm text-muted">{fmtDuration(remaining)} left in this section when you return</p>}
        <Button ref={btn} variant="primary" size="lg" className="mt-8" onClick={onResume}>Back to the exam</Button>
      </div>
    </div>
  );
}

/** Between sections: a natural break. The next section's clock starts only when the student is ready. */
export function BetweenSections({ attempt, onStart }: { attempt: Attempt; onStart: () => void }) {
  const done = attempt.pack.sections[attempt.sectionIndex - 1];
  const next = attempt.pack.sections[attempt.sectionIndex];
  const started = useRef(Date.now());
  const now = useNow();
  const heading = useRef<HTMLHeadingElement>(null);
  useEffect(() => heading.current?.focus(), []);
  const practice = settingsOf(attempt).mode === 'practice';
  const mins = Math.round(sectionMs(attempt, attempt.sectionIndex) / 60_000);
  return (
    <div className="flex h-dvh items-center justify-center overflow-y-auto bg-ground p-6" data-lenis-prevent>
      <div className="w-full max-w-lg">
        <p className="text-sm font-medium text-muted">Finished: {done?.title}. Your answers are saved.</p>
        <h1 ref={heading} tabIndex={-1} className="mt-2 font-display text-3xl font-semibold tracking-tight focus:outline-none">Up next: {next.title.replace(/^[^:]+:\s*/, '')}</h1>
        <div className="mt-6 overflow-hidden rounded-2xl border border-line bg-surface">
          <div className="flex justify-between border-b border-line px-4 py-3"><span className="text-muted">Questions</span><span className="num font-medium">{next.questions.length}</span></div>
          <div className="flex justify-between border-b border-line px-4 py-3"><span className="text-muted">Time</span><span className="num font-medium">{practice ? 'Untimed' : `${mins} min`}</span></div>
          <div className="flex justify-between px-4 py-3"><span className="text-muted">Calculator</span><span className="font-medium">{CALC[next.calculator]}</span></div>
        </div>
        <p className="mt-6 text-muted">
          Take a break if you need one. The clock for this section starts when you press Start.
          <span className="num ml-1 text-ink">{fmtDuration(now - started.current)}</span> so far.
        </p>
        <Button variant="primary" size="lg" className="mt-6 w-full sm:w-auto" onClick={onStart}>Start {next.title.split(':')[0]}</Button>
      </div>
    </div>
  );
}

/**
 * A panel docked beside the question (a sheet on phones). Unlike a modal, the
 * question stays visible and usable while it's open.
 */
export function SidePanel({ title, onClose, children }: { title: string; onClose: () => void; children: ReactNode }) {
  return (
    <aside aria-label={title} className="fixed inset-x-0 bottom-16 z-30 flex max-h-[55vh] flex-col border-t border-line bg-surface shadow-[var(--shadow)] md:static md:inset-auto md:max-h-none md:w-[min(30rem,38vw)] md:border-l md:border-t-0 md:shadow-none">
      <div className="flex h-12 shrink-0 items-center justify-between border-b border-line px-4">
        <h2 className="font-semibold">{title}</h2>
        <button type="button" onClick={onClose} className="-mr-2 flex h-10 w-10 items-center justify-center rounded-md text-muted hover:bg-sunk hover:text-ink" aria-label={`Close ${title.toLowerCase()}`}>
          <svg width="18" height="18" viewBox="0 0 18 18" aria-hidden="true"><path d="M4 4l10 10M14 4L4 14" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" /></svg>
        </button>
      </div>
      <div className="min-h-0 flex-1 overflow-y-auto p-4">{children}</div>
    </aside>
  );
}

/** One scratch notepad for the whole exam, saved with the attempt. Like scrap paper, it isn't marked. */
export function NotesPanel({ value, onChange }: { value: string; onChange: (v: string) => void }) {
  const [text, setText] = useState(value);
  const timer = useRef<number | null>(null);
  useEffect(() => () => {
    if (timer.current) window.clearTimeout(timer.current);
  }, []);
  return (
    <div className="flex h-full flex-col">
      <label htmlFor="exam-notes" className="mb-2 text-sm text-muted">Scratch notes for this exam. Saved on this device, never marked.</label>
      <textarea
        id="exam-notes"
        className={`${textareaCls} min-h-48 flex-1 font-mono text-sm`}
        value={text}
        onChange={(e) => {
          const v = e.target.value;
          setText(v);
          if (timer.current) window.clearTimeout(timer.current);
          timer.current = window.setTimeout(() => onChange(v), 400);
        }}
        onBlur={() => onChange(text)}
      />
    </div>
  );
}
