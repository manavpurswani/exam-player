import { AnimatePresence, motion } from 'framer-motion';
import { useEffect, useMemo, useRef, useState } from 'react';
import { currentSection, reduceAttempt } from '../pack/attempt';
import { isAnswered } from '../pack/marking';
import type { CodeQuestion } from '../pack/types';
import { renderMarkdown } from '../lib/md';
import { go, href } from '../lib/router';
import { saveAttempt } from '../store/db';
import { Button, fmtDuration, LinkButton, Skeleton } from '../ui/kit';
import { Calculator } from './Calculator';
import { Highlightable } from './Highlightable';
import { Legend, NavigatorPopover, QuestionGrid, sectionOffset } from './Navigator';
import { runPython } from './python';
import { QuestionView } from './QuestionView';
import { useAttempt, useOnline } from './useAttempt';

function Dialog({ open, onClose, title, children, wide }: { open: boolean; onClose: () => void; title: string; children: React.ReactNode; wide?: boolean }) {
  useEffect(() => {
    if (!open) return;
    const k = (e: KeyboardEvent) => e.key === 'Escape' && onClose();
    window.addEventListener('keydown', k);
    return () => window.removeEventListener('keydown', k);
  }, [open, onClose]);
  return (
    <AnimatePresence>
      {open && (
        <motion.div className="fixed inset-0 z-50 flex items-center justify-center bg-black/35 p-4" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} transition={{ duration: 0.15 }} onClick={onClose}>
          <motion.div
            role="dialog"
            aria-modal="true"
            aria-label={title}
            initial={{ y: 10, scale: 0.98 }}
            animate={{ y: 0, scale: 1 }}
            exit={{ y: 10, scale: 0.98 }}
            transition={{ duration: 0.18, ease: 'easeOut' }}
            onClick={(e) => e.stopPropagation()}
            className={`max-h-[85vh] w-full overflow-y-auto rounded-2xl border border-line bg-surface p-6 shadow-[var(--shadow)] ${wide ? 'max-w-2xl' : 'max-w-md'}`}
          >
            <h2 className="mb-3 font-display text-xl font-semibold">{title}</h2>
            {children}
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  );
}

function SettingsMenu({ onClose }: { onClose: () => void }) {
  const root = document.documentElement;
  const [text, setText] = useState(root.dataset.text ?? 'normal');
  const [theme, setTheme] = useState(root.dataset.theme ?? 'system');
  const setPref = (k: 'text' | 'theme', v: string) => {
    if (v === 'normal' || v === 'system') delete root.dataset[k];
    else root.dataset[k] = v;
    try {
      if (v === 'normal' || v === 'system') localStorage.removeItem(`ep-${k}`);
      else localStorage.setItem(`ep-${k}`, v);
    } catch {
      /* private mode */
    }
  };
  const Seg = ({ value, options, onPick }: { value: string; options: [string, string][]; onPick: (v: string) => void }) => (
    <div className="flex rounded-lg border border-line p-0.5">
      {options.map(([v, l]) => (
        <button key={v} type="button" onClick={() => onPick(v)} aria-pressed={value === v} className={`flex-1 rounded-md px-3 py-1.5 text-sm ${value === v ? 'bg-ink text-ground' : 'hover:bg-sunk'}`}>
          {l}
        </button>
      ))}
    </div>
  );
  return (
    <div className="space-y-4">
      <div>
        <p className="mb-1.5 text-sm font-medium">Text size</p>
        <Seg value={text} options={[['normal', 'Normal'], ['large', 'Large'], ['xl', 'Extra large']]} onPick={(v) => (setText(v), setPref('text', v))} />
      </div>
      <div>
        <p className="mb-1.5 text-sm font-medium">Colours</p>
        <Seg value={theme} options={[['system', 'Device'], ['light', 'Light'], ['dark', 'Dark']]} onPick={(v) => (setTheme(v), setPref('theme', v))} />
      </div>
      <div className="flex justify-end">
        <Button onClick={onClose}>Done</Button>
      </div>
    </div>
  );
}

function Timer({ ms, hidden, onToggle }: { ms: number; hidden: boolean; onToggle: () => void }) {
  const low = ms <= 5 * 60_000;
  return (
    <div className="flex flex-col items-center">
      <div className={`num h-7 text-xl font-semibold leading-7 ${low ? 'text-bad' : ''}`} role="timer" aria-live="off" aria-label={hidden ? 'Timer hidden' : `Time remaining ${fmtDuration(ms)}`}>
        {hidden ? <span className="text-sm font-medium text-muted">Timer hidden</span> : fmtDuration(ms)}
      </div>
      <button type="button" onClick={onToggle} className="rounded-full border border-line px-2.5 text-[11px] font-medium text-muted hover:bg-sunk">
        {hidden ? 'Show' : 'Hide'}
      </button>
    </div>
  );
}

const WARN_AT = [5 * 60_000, 60_000];

export function ExamRunner({ id }: { id: string }) {
  const { attempt, dispatch, save } = useAttempt(id);
  const online = useOnline();
  const [calc, setCalc] = useState(false);
  const [refOpen, setRefOpen] = useState(false);
  const [directions, setDirections] = useState<string | null>(null);
  const [settings, setSettings] = useState(false);
  const [nav, setNav] = useState(false);
  const [review, setReview] = useState(false);
  const [confirmEnd, setConfirmEnd] = useState(false);
  const [timerHidden, setTimerHidden] = useState(false);
  const [eliminate, setEliminate] = useState(false);
  const [split, setSplit] = useState(0.5);
  const [pane, setPane] = useState<'stimulus' | 'question'>('question');
  const [warning, setWarning] = useState<string | null>(null);
  const [finishing, setFinishing] = useState<string | null>(null);
  const splitRef = useRef<HTMLDivElement>(null);
  const shownDirections = useRef(new Set<string>());
  const warned = useRef(new Set<number>());

  const section = attempt ? currentSection(attempt) : null;
  const remaining = attempt ? attempt.sections[attempt.sectionIndex].remainingMs : 0;

  // Section directions open by themselves once, at the start of each section.
  useEffect(() => {
    if (!attempt || !section || attempt.status !== 'in-progress') return;
    if (section.instructions && !shownDirections.current.has(section.id)) {
      shownDirections.current.add(section.id);
      const since = attempt.log.findLastIndex((e) => e.type === 'section-start' && e.section === section.id);
      const fresh = !attempt.log.slice(since + 1).some((e) => e.type !== 'visit' && e.type !== 'pause' && e.type !== 'resume');
      if (fresh && attempt.log.filter((e, i) => i > since && e.type === 'visit').length <= 1) setDirections(section.id);
    }
    setReview(false);
  }, [section?.id]); // eslint-disable-line react-hooks/exhaustive-deps

  // Five-minute and one-minute warnings, shown even with the timer hidden.
  useEffect(() => {
    for (const w of WARN_AT) {
      const key = attempt ? attempt.sectionIndex * 1e9 + w : w;
      if (remaining > 0 && remaining <= w && remaining > w - 5000 && !warned.current.has(key)) {
        warned.current.add(key);
        setWarning(w >= 60_000 * 5 ? '5 minutes left in this section.' : '1 minute left in this section.');
        window.setTimeout(() => setWarning(null), 6000);
      }
    }
  }, [remaining, attempt]);

  // After submitting: run code checks on this device, save, then show results.
  useEffect(() => {
    if (!attempt || attempt.status !== 'submitted' || finishing) return;
    (async () => {
      setFinishing('Saving your answers…');
      const code = attempt.pack.sections
        .flatMap((s) => s.questions)
        .filter((q): q is CodeQuestion => q.type === 'code')
        .filter((q) => {
          const r = attempt.responses[q.id];
          return r?.kind === 'code' && r.source.trim() && !r.tests;
        });
      let a = attempt;
      if (code.length) {
        setFinishing('Checking your code…');
        for (const q of code) {
          const r = a.responses[q.id];
          if (r?.kind !== 'code') continue;
          const res = await Promise.race([runPython(r.source, q.tests), new Promise<null>((ok) => setTimeout(() => ok(null), 45_000))]);
          if (res?.tests) a = reduceAttempt(a, { type: 'code-tests', q: q.id, tests: res.tests });
        }
      }
      await saveAttempt(a);
      go('results', a.id);
    })();
  }, [attempt?.status]); // eslint-disable-line react-hooks/exhaustive-deps

  const qIndex = section && attempt ? section.questions.findIndex((q) => q.id === attempt.current) : 0;
  const question = section?.questions[qIndex];
  const stimulus = useMemo(() => attempt?.pack.stimuli?.find((s) => s.id === question?.stimulus), [attempt?.pack, question?.stimulus]);
  const stimulusHtml = useMemo(() => (stimulus ? renderMarkdown((stimulus.title ? `### ${stimulus.title}\n\n` : '') + stimulus.body) : ''), [stimulus]);

  useEffect(() => setEliminate(false), [question?.id]);

  if (attempt === undefined) {
    return (
      <div className="mx-auto max-w-3xl space-y-4 p-10">
        <Skeleton className="h-12" />
        <Skeleton className="h-40" />
        <Skeleton className="h-64" />
      </div>
    );
  }
  if (attempt === null) {
    return (
      <div className="mx-auto max-w-md p-10 text-center">
        <p className="mb-4 font-semibold">This exam isn't saved on this device.</p>
        <LinkButton to={href()} variant="primary">Back to start</LinkButton>
      </div>
    );
  }
  if (attempt.status === 'submitted' || !section || !question) {
    return (
      <div className="flex h-full flex-col items-center justify-center gap-3 p-10" aria-live="polite">
        <svg className="animate-spin" width="28" height="28" viewBox="0 0 28 28" aria-hidden="true"><circle cx="14" cy="14" r="11" fill="none" stroke="var(--line)" strokeWidth="3" /><path d="M14 3a11 11 0 0 1 11 11" fill="none" stroke="var(--accent)" strokeWidth="3" strokeLinecap="round" /></svg>
        <p className="font-medium">{finishing ?? 'Finishing…'}</p>
        <p className="text-sm text-muted">Everything is saved on this device.</p>
      </div>
    );
  }

  const offset = sectionOffset(attempt, attempt.sectionIndex);
  const isLastSection = attempt.sectionIndex === attempt.pack.sections.length - 1;
  const unanswered = section.questions.filter((q) => !isAnswered(attempt.responses[q.id])).length;
  const flagged = section.questions.filter((q) => attempt.flags[q.id]).length;
  const goTo = (qid: string) => {
    setReview(false);
    dispatch({ type: 'go', q: qid });
  };
  const next = () => (qIndex + 1 < section.questions.length ? goTo(section.questions[qIndex + 1].id) : setReview(true));
  const back = () => (review ? setReview(false) : qIndex > 0 && goTo(section.questions[qIndex - 1].id));

  const startDrag = (e: React.PointerEvent) => {
    const box = splitRef.current!.getBoundingClientRect();
    const move = (ev: PointerEvent) => setSplit(Math.min(0.75, Math.max(0.25, (ev.clientX - box.left) / box.width)));
    const up = () => {
      window.removeEventListener('pointermove', move);
      window.removeEventListener('pointerup', up);
    };
    window.addEventListener('pointermove', move);
    window.addEventListener('pointerup', up);
    e.preventDefault();
  };

  const tool = 'inline-flex flex-col items-center gap-0.5 rounded-lg px-2.5 py-1 text-[11px] font-medium text-muted hover:bg-sunk hover:text-ink';

  return (
    // The timed exam scrolls its own panes natively; page smoothing stays out of it.
    <div className="flex h-full flex-col bg-ground" data-lenis-prevent>
      {/* Top bar */}
      <header className="grid h-16 shrink-0 grid-cols-[1fr_auto_1fr] items-center gap-2 border-b border-line bg-surface px-3 sm:px-5">
        <div className="min-w-0">
          <p className="truncate text-sm font-semibold">{section.title}</p>
          <button type="button" onClick={() => setDirections(section.id)} className="text-xs text-muted underline-offset-2 hover:text-ink hover:underline">
            Directions{attempt.pack.sections.length > 1 ? ` · Section ${attempt.sectionIndex + 1} of ${attempt.pack.sections.length}` : ''}
          </button>
        </div>
        <Timer ms={remaining} hidden={timerHidden} onToggle={() => setTimerHidden(!timerHidden)} />
        <div className="flex items-center justify-end gap-0.5">
          {section.calculator !== 'none' && (
            <button type="button" className={tool} onClick={() => setCalc(!calc)} aria-pressed={calc}>
              <svg width="20" height="20" viewBox="0 0 20 20" aria-hidden="true"><rect x="4" y="2.5" width="12" height="15" rx="2" fill="none" stroke="currentColor" strokeWidth="1.5" /><path d="M7 6h6M7 10h.01M10 10h.01M13 10h.01M7 13.5h.01M10 13.5h.01M13 13.5h.01" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" /></svg>
              Calculator
            </button>
          )}
          {section.reference && (
            <button type="button" className={tool} onClick={() => setRefOpen(true)}>
              <svg width="20" height="20" viewBox="0 0 20 20" aria-hidden="true"><path d="M5 3h8l3 3v11H5z" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinejoin="round" /><path d="M8 9h5M8 12h5" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" /></svg>
              Reference
            </button>
          )}
          <button type="button" className={tool} onClick={() => setSettings(true)}>
            <svg width="20" height="20" viewBox="0 0 20 20" aria-hidden="true"><path d="M4 6h12M4 14h12" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" /><circle cx="8" cy="6" r="2" fill="var(--surface)" stroke="currentColor" strokeWidth="1.5" /><circle cx="13" cy="14" r="2" fill="var(--surface)" stroke="currentColor" strokeWidth="1.5" /></svg>
            Settings
          </button>
        </div>
      </header>

      {/* Status strip: save state and connection, always truthful */}
      <div className="flex h-7 shrink-0 items-center justify-between border-b border-line bg-sunk px-3 text-[11px] text-muted sm:px-5" aria-live="polite">
        <span className="truncate">{attempt.pack.title}</span>
        <span className="flex items-center gap-3">
          {!online && <span className="font-medium text-ink">Offline. Your answers keep saving on this device.</span>}
          <span className={save === 'failed' ? 'font-medium text-bad' : ''}>{save === 'saving' ? 'Saving…' : save === 'failed' ? "Couldn't save. Don't close this tab." : 'Saved on this device'}</span>
        </span>
      </div>

      <AnimatePresence>
        {warning && (
          <motion.div initial={{ y: -8, opacity: 0 }} animate={{ y: 0, opacity: 1 }} exit={{ opacity: 0 }} transition={{ duration: 0.2, ease: 'easeOut' }} role="alert" className="absolute left-1/2 top-24 z-40 -translate-x-1/2 rounded-full bg-ink px-4 py-2 text-sm font-medium text-ground shadow-[var(--shadow)]">
            {warning}
          </motion.div>
        )}
      </AnimatePresence>

      {/* Main */}
      <main className="min-h-0 flex-1">
        {review ? (
          <div className="mx-auto h-full max-w-3xl overflow-y-auto px-4 py-10">
            <h1 className="font-display text-3xl font-semibold tracking-tight">Check your work</h1>
            <p className="mt-2 text-muted">
              {unanswered ? `${unanswered} question${unanswered === 1 ? ' is' : 's are'} not answered. ` : 'Every question has an answer. '}
              {flagged ? `${flagged} ${flagged === 1 ? 'is' : 'are'} marked for review. ` : ''}Select a number to go back to it.
            </p>
            <div className="mt-8 rounded-2xl border border-line bg-surface p-6">
              <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
                <p className="font-semibold">{section.title}</p>
                <Legend />
              </div>
              <QuestionGrid attempt={attempt} section={section} offset={offset} onPick={goTo} />
            </div>
            <div className="mt-8 flex justify-end">
              <Button variant="primary" size="lg" onClick={() => setConfirmEnd(true)}>
                {isLastSection ? 'Submit exam' : 'Finish this section'}
              </Button>
            </div>
          </div>
        ) : stimulus ? (
          <>
            {/* Phone: one pane at a time */}
            <div className="flex h-full flex-col md:hidden">
              <div className="flex shrink-0 border-b border-line bg-surface text-sm" role="tablist">
                {(['stimulus', 'question'] as const).map((p) => (
                  <button key={p} role="tab" aria-selected={pane === p} type="button" onClick={() => setPane(p)} className={`flex-1 py-2.5 font-medium ${pane === p ? 'border-b-2 border-accent text-ink' : 'text-muted'}`}>
                    {p === 'stimulus' ? 'Source' : 'Question'}
                  </button>
                ))}
              </div>
              <div className="min-h-0 flex-1 overflow-y-auto px-4 py-6">
                {pane === 'stimulus' ? (
                  <Highlightable html={stimulusHtml} ranges={attempt.highlights[`s:${stimulus.id}`] ?? []} onChange={(r) => dispatch({ type: 'highlight', key: `s:${stimulus.id}`, ranges: r })} />
                ) : (
                  <QuestionView q={question} number={offset + qIndex + 1} attempt={attempt} dispatch={dispatch} eliminate={eliminate} setEliminate={setEliminate} />
                )}
              </div>
            </div>
            {/* Wider screens: side by side with a draggable divider */}
            <div ref={splitRef} className="hidden h-full md:flex">
              <section aria-label="Source" className="h-full overflow-y-auto bg-surface px-8 py-8" style={{ width: `${split * 100}%` }}>
                <Highlightable html={stimulusHtml} ranges={attempt.highlights[`s:${stimulus.id}`] ?? []} onChange={(r) => dispatch({ type: 'highlight', key: `s:${stimulus.id}`, ranges: r })} />
              </section>
              <div
                role="separator"
                aria-orientation="vertical"
                aria-label="Resize panes"
                aria-valuenow={Math.round(split * 100)}
                aria-valuemin={25}
                aria-valuemax={75}
                tabIndex={0}
                onKeyDown={(e) => {
                  if (e.key === 'ArrowLeft') setSplit((s) => Math.max(0.25, s - 0.05));
                  if (e.key === 'ArrowRight') setSplit((s) => Math.min(0.75, s + 0.05));
                }}
                onPointerDown={startDrag}
                className="group relative w-2 shrink-0 cursor-col-resize bg-line"
              >
                <span className="absolute left-1/2 top-1/2 flex h-10 w-4 -translate-x-1/2 -translate-y-1/2 items-center justify-center rounded-md border border-line bg-surface text-muted group-hover:text-ink">
                  <svg width="8" height="14" viewBox="0 0 8 14" aria-hidden="true"><path d="M2 1v12M6 1v12" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" /></svg>
                </span>
              </div>
              <section aria-label="Question" className="h-full flex-1 overflow-y-auto px-8 py-8">
                <QuestionView q={question} number={offset + qIndex + 1} attempt={attempt} dispatch={dispatch} eliminate={eliminate} setEliminate={setEliminate} />
              </section>
            </div>
          </>
        ) : (
          <div className="h-full overflow-y-auto">
            <div className="mx-auto max-w-3xl px-4 py-8 sm:px-8">
              <QuestionView q={question} number={offset + qIndex + 1} attempt={attempt} dispatch={dispatch} eliminate={eliminate} setEliminate={setEliminate} />
            </div>
          </div>
        )}
      </main>

      {/* Bottom bar */}
      <footer className="relative grid h-16 shrink-0 grid-cols-[1fr_auto_1fr] items-center gap-2 border-t border-line bg-surface px-3 sm:px-5">
        <span className="truncate text-sm font-medium">{attempt.studentName}</span>
        <button
          type="button"
          onClick={() => setNav(!nav)}
          aria-expanded={nav}
          className="inline-flex h-10 items-center gap-2 rounded-lg bg-ink px-4 text-sm font-semibold text-ground active:scale-[0.98]"
        >
          {review ? 'Review' : <span className="num">Question {offset + qIndex + 1} of {offset + section.questions.length}</span>}
          <svg width="12" height="12" viewBox="0 0 12 12" aria-hidden="true" className={nav ? '' : 'rotate-180'}><path d="M2 4l4 4 4-4" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" /></svg>
        </button>
        <div className="flex justify-end gap-2">
          <Button onClick={back} disabled={!review && qIndex === 0}>Back</Button>
          {!review && (
            <Button variant="primary" onClick={next}>
              Next
            </Button>
          )}
        </div>
      </footer>

      <NavigatorPopover open={nav} onClose={() => setNav(false)} attempt={attempt} section={section} offset={offset} onPick={goTo} onReview={() => setReview(true)} />
      {calc && section.calculator !== 'none' && <Calculator kind={section.calculator} onClose={() => setCalc(false)} />}

      <Dialog open={refOpen} onClose={() => setRefOpen(false)} title="Reference" wide>
        <div className="prose-exam" dangerouslySetInnerHTML={{ __html: renderMarkdown(section.reference ?? '') }} />
      </Dialog>
      <Dialog open={!!directions} onClose={() => setDirections(null)} title={`${section.title}: directions`} wide>
        <div className="prose-exam text-[15px]" dangerouslySetInnerHTML={{ __html: renderMarkdown(section.instructions ?? `You have ${section.minutes} minutes for ${section.questions.length} questions. ${section.calculator === 'none' ? 'No calculator is allowed.' : `A ${section.calculator} calculator is available from the top bar.`}`) }} />
        <div className="mt-5 flex justify-end">
          <Button variant="primary" onClick={() => setDirections(null)}>Close</Button>
        </div>
      </Dialog>
      <Dialog open={settings} onClose={() => setSettings(false)} title="Settings">
        <SettingsMenu onClose={() => setSettings(false)} />
      </Dialog>
      <Dialog open={confirmEnd} onClose={() => setConfirmEnd(false)} title={isLastSection ? 'Submit your exam?' : 'Finish this section?'}>
        <p className="text-muted">
          {unanswered > 0 && <><strong className="text-ink">{unanswered} unanswered.</strong> </>}
          {isLastSection ? "You can't change your answers after submitting." : "You can't come back to this section once you move on."}
          {remaining > 60_000 && ` You still have ${fmtDuration(remaining)} left.`}
        </p>
        <div className="mt-6 flex justify-end gap-2">
          <Button onClick={() => setConfirmEnd(false)}>Keep working</Button>
          <Button
            variant="primary"
            onClick={() => {
              setConfirmEnd(false);
              dispatch(isLastSection ? { type: 'submit' } : { type: 'end-section', by: 'student' });
            }}
          >
            {isLastSection ? 'Submit' : 'Finish section'}
          </Button>
        </div>
      </Dialog>
    </div>
  );
}
