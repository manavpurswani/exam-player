import { AnimatePresence, motion } from 'framer-motion';
import { useEffect, useMemo, useRef, useState } from 'react';
import { currentSection, isPractice, lowTimeAt, reduceAttempt, sectionMs, settingsOf, warningTimes } from '../pack/attempt';
import { isAnswered } from '../pack/marking';
import type { CodeQuestion } from '../pack/types';
import { renderMarkdown } from '../lib/md';
import { go, href } from '../lib/router';
import { saveAttempt } from '../store/db';
import { Button, fmtDuration, LinkButton, Skeleton } from '../ui/kit';
import { Dialog } from '../ui/Dialog';
import { DisplaySettings } from '../ui/DisplaySettings';
import { BreakScreen, BetweenSections, NotesPanel, SidePanel } from './Interludes';
import { Calculator } from './Calculator';
import { Highlightable } from './Highlightable';
import { Legend, NavigatorPopover, QuestionGrid, sectionOffset } from './Navigator';
import { pythonScope, runPython } from './python';
import { QuestionView } from './QuestionView';
import { useAttempt, useOnline } from './useAttempt';
import { translator, uiLang, UiLangContext, useT } from '../lib/i18n';

function Timer({ ms, lowAt, hidden, onToggle, practice, elapsed, onPause }: { ms: number; lowAt: number; hidden: boolean; onToggle: () => void; practice: boolean; elapsed: number; onPause?: () => void }) {
  const t = useT();
  const low = !practice && ms <= lowAt;
  // As in most on-screen exams, the clock can't be hidden in the last few minutes.
  const isHidden = hidden && !low;
  const small = 'relative min-h-6 rounded-full after:absolute after:-inset-x-1 after:-inset-y-2.5 after:content-[\'\'] border border-line px-2.5 text-[11px] font-medium text-muted hover:bg-sunk hover:text-ink';
  return (
    <div className="flex flex-col items-center">
      <div className={`num h-7 text-xl font-semibold leading-7 ${low ? 'text-bad' : ''}`} role="timer" aria-live="off" aria-label={practice ? t('practiceSoFar', { t: fmtDuration(elapsed) }) : isHidden ? t('timerHidden') : t('timeRemaining', { t: fmtDuration(ms) })}>
        {practice ? <span title={t('untimedPractice')}>{fmtDuration(elapsed)}</span> : isHidden ? <span className="text-sm font-medium text-muted">{t('timerHidden')}</span> : fmtDuration(ms)}
      </div>
      <div className="flex gap-1">
        {practice ? (
          <span className="text-[11px] font-medium text-muted">{t('untimedPractice')}</span>
        ) : (
          !low && <button type="button" onClick={onToggle} className={small}>{isHidden ? t('show') : t('hide')}</button>
        )}
        {onPause && <button type="button" onClick={onPause} className={small}>{t('pause')}</button>}
      </div>
    </div>
  );
}


export function ExamRunner({ id }: { id: string }) {
  const { attempt, dispatch, save } = useAttempt(id);
  const online = useOnline();
  const [calc, setCalc] = useState(false);
  const [directions, setDirections] = useState<string | null>(null);
  const [settings, setSettings] = useState(false);
  const [panel, setPanel] = useState<'reference' | 'notes' | null>(null);
  const [announce, setAnnounce] = useState('');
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
  // Where keyboard and screen-reader focus lands when the button that had it
  // disappears (the navigator closing, Next opening the review page).
  const mainRef = useRef<HTMLElement>(null);
  const reviewHeading = useRef<HTMLHeadingElement>(null);
  const navToggle = useRef<HTMLButtonElement>(null);
  const shownDirections = useRef(new Set<string>());
  const warned = useRef(new Set<number>());

  const ui = uiLang(attempt?.pack.language);
  const t = translator(ui);
  const section = attempt ? currentSection(attempt) : null;
  const remaining = attempt ? attempt.sections[attempt.sectionIndex].remainingMs : 0;

  // A fresh Python for each attempt, so one pack's code can't observe another's.
  const attemptId = attempt?.id;
  useEffect(() => {
    if (attemptId) pythonScope(attemptId);
  }, [attemptId]);

  // Section directions open by themselves once, at the start of each section.
  useEffect(() => {
    if (!attempt || !section || attempt.status !== 'in-progress' || attempt.between) return;
    if (section.instructions && !shownDirections.current.has(section.id)) {
      shownDirections.current.add(section.id);
      const since = attempt.log.findLastIndex((e) => e.type === 'section-start' && e.section === section.id);
      const fresh = !attempt.log.slice(since + 1).some((e) => e.type !== 'visit' && e.type !== 'pause' && e.type !== 'resume');
      if (fresh && attempt.log.filter((e, i) => i > since && e.type === 'visit').length <= 1) setDirections(section.id);
    }
    setReview(false);
  }, [section?.id, attempt?.between]); // eslint-disable-line react-hooks/exhaustive-deps

  // Five-minute and one-minute warnings, shown even with the timer hidden.
  useEffect(() => {
    if (!attempt || attempt.between) return;
    for (const w of warningTimes(sectionMs(attempt, attempt.sectionIndex))) {
      const key = attempt ? attempt.sectionIndex * 1e9 + w : w;
      if (attempt && isPractice(attempt)) break;
      if (remaining > 0 && remaining <= w && remaining > w - 5000 && !warned.current.has(key)) {
        warned.current.add(key);
        setWarning(w >= 60_000 * 5 ? t('warn5') : t('warn1'));
        window.setTimeout(() => setWarning(null), 6000);
      }
    }
  }, [remaining, attempt]);

  // After submitting: run code checks on this device, save, then show results.
  useEffect(() => {
    if (!attempt || attempt.status !== 'submitted' || finishing) return;
    (async () => {
      setFinishing(t('finishingSave'));
      const code = attempt.pack.sections
        .flatMap((s) => s.questions)
        .filter((q): q is CodeQuestion => q.type === 'code')
        .filter((q) => {
          const r = attempt.responses[q.id];
          return r?.kind === 'code' && r.source.trim() && !r.tests;
        });
      let a = attempt;
      if (code.length) {
        setFinishing(t('finishingCode'));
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
  useEffect(() => {
    if (!attempt || !section || !question) return;
    const total = attempt.pack.sections.reduce((n, sec) => n + sec.questions.length, 0);
    const n = sectionOffset(attempt, attempt.sectionIndex) + qIndex + 1;
    setAnnounce(t('questionOf', { n, total }) + (attempt.flags[question.id] ? t('markedSuffix') : ''));
  }, [question?.id]); // eslint-disable-line react-hooks/exhaustive-deps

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
        <p className="mb-4 font-semibold">{t('notSaved')}</p>
        <LinkButton to={href()} variant="primary">{t('backToStart')}</LinkButton>
      </div>
    );
  }
  if (attempt.status === 'submitted' || !section || !question) {
    return (
      <div lang={ui} className="flex h-dvh flex-col items-center justify-center gap-3 p-10" aria-live="polite">
        <svg className="animate-spin" width="28" height="28" viewBox="0 0 28 28" aria-hidden="true"><circle cx="14" cy="14" r="11" fill="none" stroke="var(--line)" strokeWidth="3" /><path d="M14 3a11 11 0 0 1 11 11" fill="none" stroke="var(--accent)" strokeWidth="3" strokeLinecap="round" /></svg>
        <p className="font-medium">{finishing ?? t('finishing')}</p>
        <p className="text-sm text-muted">{t('allSaved')}</p>
      </div>
    );
  }

  if (attempt.between) {
    return (
      <UiLangContext.Provider value={ui}>
        <BetweenSections attempt={attempt} onStart={() => dispatch({ type: 'begin-section' })} />
      </UiLangContext.Provider>
    );
  }

  const offset = sectionOffset(attempt, attempt.sectionIndex);
  const practice = isPractice(attempt);
  const sitting = settingsOf(attempt);
  const isLastSection = attempt.sectionIndex === attempt.pack.sections.length - 1;
  const unanswered = section.questions.filter((q) => !isAnswered(attempt.responses[q.id])).length;
  const flagged = section.questions.filter((q) => attempt.flags[q.id]).length;
  const goTo = (qid: string, moveFocus = false) => {
    setReview(false);
    dispatch({ type: 'go', q: qid });
    if (moveFocus) requestAnimationFrame(() => mainRef.current?.focus({ preventScroll: true }));
  };
  // Closing the navigator removes the focused button; hand focus back to the
  // toggle unless a pick or Review already moved it somewhere useful.
  const closeNav = () => {
    setNav(false);
    requestAnimationFrame(() => {
      // Still inside the navigator (it fades out for 150 ms) counts as lost too.
      const a = document.activeElement;
      if (!a || a === document.body || a.closest('[data-navigator]')) navToggle.current?.focus();
    });
  };
  const openReview = () => {
    setReview(true);
    requestAnimationFrame(() => reviewHeading.current?.focus({ preventScroll: true }));
  };
  const next = () => (qIndex + 1 < section.questions.length ? goTo(section.questions[qIndex + 1].id) : openReview());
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

  const tool = 'inline-flex min-h-11 min-w-11 flex-col items-center justify-center gap-0.5 rounded-lg px-1.5 py-1 text-[11px] font-medium text-muted hover:bg-sunk hover:text-ink aria-pressed:bg-sunk aria-pressed:text-ink sm:px-2.5';

  return (
    // The timed exam scrolls its own panes natively; page smoothing stays out of it.
    <UiLangContext.Provider value={ui}>
    <div lang={ui} className="flex h-dvh flex-col bg-ground" data-lenis-prevent>
      {/* Top bar */}
      <header className="grid h-16 shrink-0 grid-cols-[1fr_auto_1fr] items-center gap-2 border-b border-line bg-surface px-3 sm:px-5">
        <div className="min-w-0">
          <p className="truncate text-sm font-semibold" title={section.title}>{section.title}</p>
          <button type="button" onClick={() => setDirections(section.id)} className="relative text-xs text-muted after:absolute after:-inset-x-1 after:-inset-y-3.5 after:content-[''] underline-offset-2 hover:text-ink hover:underline">
            {t('directions')}<span className="max-sm:hidden">{attempt.pack.sections.length > 1 ? ` · ${t('sectionOf', { n: attempt.sectionIndex + 1, total: attempt.pack.sections.length })}` : ''}</span>
          </button>
        </div>
        <Timer ms={remaining} lowAt={lowTimeAt(sectionMs(attempt, attempt.sectionIndex))} hidden={timerHidden} onToggle={() => setTimerHidden(!timerHidden)} practice={practice} elapsed={attempt.clockMs} onPause={sitting.breaks ? () => dispatch({ type: 'break-start' }) : undefined} />
        <div className="flex items-center justify-end gap-0.5">
          {section.calculator !== 'none' && (
            <button type="button" className={tool} onClick={() => setCalc(!calc)} aria-pressed={calc}>
              <svg width="20" height="20" viewBox="0 0 20 20" aria-hidden="true"><rect x="4" y="2.5" width="12" height="15" rx="2" fill="none" stroke="currentColor" strokeWidth="1.5" /><path d="M7 6h6M7 10h.01M10 10h.01M13 10h.01M7 13.5h.01M10 13.5h.01M13 13.5h.01" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" /></svg>
              <span className="max-sm:sr-only">{t('calculator')}</span>
            </button>
          )}
          {section.reference && (
            <button type="button" className={tool} onClick={() => setPanel(panel === 'reference' ? null : 'reference')} aria-pressed={panel === 'reference'}>
              <svg width="20" height="20" viewBox="0 0 20 20" aria-hidden="true"><path d="M5 3h8l3 3v11H5z" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinejoin="round" /><path d="M8 9h5M8 12h5" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" /></svg>
              <span className="max-sm:sr-only">{t('reference')}</span>
            </button>
          )}
          <button type="button" className={tool} onClick={() => setPanel(panel === 'notes' ? null : 'notes')} aria-pressed={panel === 'notes'}>
            <svg width="20" height="20" viewBox="0 0 20 20" aria-hidden="true"><path d="M12.5 4.5l3 3-8 8H4.5v-3z" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinejoin="round" /><path d="M10.5 6.5l3 3M11 16.5h5" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" /></svg>
            <span className="max-sm:sr-only">{t('notes')}</span>
          </button>
          <button type="button" className={tool} onClick={() => setSettings(true)}>
            <svg width="20" height="20" viewBox="0 0 20 20" aria-hidden="true"><path d="M4 6h12M4 14h12" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" /><circle cx="8" cy="6" r="2" fill="var(--surface)" stroke="currentColor" strokeWidth="1.5" /><circle cx="13" cy="14" r="2" fill="var(--surface)" stroke="currentColor" strokeWidth="1.5" /></svg>
            <span className="max-sm:sr-only">{t('settings')}</span>
          </button>
        </div>
      </header>

      {/* Status strip: save state and connection, always truthful */}
      <div className="flex h-7 shrink-0 items-center justify-between gap-3 border-b border-line bg-sunk px-3 text-[11px] text-muted sm:px-5" aria-live="polite">
        <span className="min-w-0 truncate">{attempt.pack.title}</span>
        <span className="flex shrink-0 items-center gap-3">
          {!online && <span className="truncate font-medium text-ink">{t('offline')}</span>}
          <span className={`shrink-0 whitespace-nowrap ${save === 'failed' ? 'font-medium text-bad' : ''}`}>{save === 'saving' ? t('saving') : save === 'failed' ? t('saveFailed') : t('saved')}</span>
        </span>
      </div>

      <AnimatePresence>
        {warning && (
          <motion.div initial={{ y: -8, opacity: 0 }} animate={{ y: 0, opacity: 1 }} exit={{ opacity: 0 }} transition={{ duration: 0.2, ease: 'easeOut' }} role="alert" className="absolute left-1/2 top-24 z-40 -translate-x-1/2 rounded-full bg-ink px-4 py-2 text-sm font-medium text-ground shadow-[var(--shadow)]">
            {warning}
          </motion.div>
        )}
      </AnimatePresence>

      <p className="sr-only" aria-live="polite" aria-atomic="true">{announce}</p>

      {/* Main, with the reference sheet or notes docked beside it so they never cover the question */}
      <div className="flex min-h-0 flex-1">
      <main ref={mainRef} tabIndex={-1} className="min-h-0 min-w-0 flex-1 outline-none" aria-label={t('exam')}>
        {review ? (
          <div className="mx-auto h-full max-w-3xl overflow-y-auto px-4 py-10">
            <h1 ref={reviewHeading} tabIndex={-1} className="font-display text-3xl font-semibold tracking-tight outline-none">{t('checkWork')}</h1>
            <p className="mt-2 text-muted">
              {unanswered ? (unanswered === 1 ? t('unansweredOne') : t('unansweredMany', { n: unanswered })) : t('allAnswered')}{' '}
              {flagged ? `${flagged === 1 ? t('flaggedOne') : t('flaggedMany', { n: flagged })} ` : ''}{t('pickNumber')}
            </p>
            <div className="mt-8 rounded-2xl border border-line bg-surface p-6">
              <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
                <p className="font-semibold">{section.title}</p>
                <Legend />
              </div>
              <QuestionGrid attempt={attempt} section={section} offset={offset} onPick={(id) => goTo(id, true)} />
            </div>
            <div className="mt-8 flex justify-end">
              <Button variant="primary" size="lg" onClick={() => setConfirmEnd(true)}>
                {isLastSection ? t('submitExam') : t('finishThisSection')}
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
                    {p === 'stimulus' ? t('source') : t('question')}
                  </button>
                ))}
              </div>
              <div className="min-h-0 flex-1 overflow-y-auto px-4 py-6">
                {pane === 'stimulus' ? (
                  <div lang={attempt.pack.language}><Highlightable html={stimulusHtml} ranges={attempt.highlights[`s:${stimulus.id}`] ?? []} onChange={(r) => dispatch({ type: 'highlight', key: `s:${stimulus.id}`, ranges: r })} /></div>
                ) : (
                  <QuestionView q={question} number={offset + qIndex + 1} attempt={attempt} dispatch={dispatch} eliminate={eliminate} setEliminate={setEliminate} />
                )}
              </div>
            </div>
            {/* Wider screens: side by side with a draggable divider */}
            <div ref={splitRef} className="hidden h-full md:flex">
              <section aria-label={t('source')} className="h-full overflow-y-auto bg-surface px-8 py-8" style={{ width: `${split * 100}%` }}>
                <div lang={attempt.pack.language}><Highlightable html={stimulusHtml} ranges={attempt.highlights[`s:${stimulus.id}`] ?? []} onChange={(r) => dispatch({ type: 'highlight', key: `s:${stimulus.id}`, ranges: r })} /></div>
              </section>
              <div
                role="separator"
                aria-orientation="vertical"
                aria-label={t('resizePanes')}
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
              <section aria-label={t('question')} className="h-full flex-1 overflow-y-auto px-8 py-8">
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
      {panel && (
        <SidePanel title={panel === 'reference' ? t('reference') : t('notes')} onClose={() => setPanel(null)}>
          {panel === 'reference' ? (
            <div className="prose-exam text-[15px]" dangerouslySetInnerHTML={{ __html: renderMarkdown(section.reference ?? '') }} />
          ) : (
            <NotesPanel value={attempt.notes ?? ''} onChange={(v) => dispatch({ type: 'notes', value: v })} />
          )}
        </SidePanel>
      )}
      </div>

      {/* Bottom bar */}
      <footer className="relative flex h-16 shrink-0 items-center justify-between gap-2 border-t border-line bg-surface px-3 sm:grid sm:grid-cols-[1fr_auto_1fr] sm:px-5">
        <span className="truncate text-sm font-medium max-sm:sr-only">{attempt.studentName}</span>
        <button
          type="button"
          ref={navToggle}
          onClick={() => setNav(!nav)}
          aria-expanded={nav}
          className="inline-flex h-10 pointer-coarse:h-11 items-center gap-2 whitespace-nowrap rounded-lg bg-ink px-4 text-sm font-semibold text-ground active:scale-[0.98] max-sm:px-3"
        >
          {review ? (
            t('review')
          ) : (
            <span className="num">
              {/* Phones get "3/10" (French and Spanish labels pushed Next off-screen); screen readers always hear the full label. */}
              <span className="max-sm:sr-only">{t('questionOf', { n: offset + qIndex + 1, total: offset + section.questions.length })}</span>
              <span aria-hidden="true" className="sm:hidden">{offset + qIndex + 1}/{offset + section.questions.length}</span>
            </span>
          )}
          <svg width="12" height="12" viewBox="0 0 12 12" aria-hidden="true" className={nav ? '' : 'rotate-180'}><path d="M2 4l4 4 4-4" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" /></svg>
        </button>
        <div className="flex justify-end gap-2">
          <Button onClick={back} disabled={!review && qIndex === 0}>{t('back')}</Button>
          {!review && (
            <Button variant="primary" onClick={next}>
              {t('next')}
            </Button>
          )}
        </div>
      </footer>

      <NavigatorPopover open={nav} onClose={closeNav} attempt={attempt} section={section} offset={offset} onPick={(id) => goTo(id, true)} onReview={openReview} />
      {calc && section.calculator !== 'none' && <Calculator kind={section.calculator} onClose={() => setCalc(false)} />}

      <Dialog open={!!directions} onClose={() => setDirections(null)} title={t('directionsTitle', { s: section.title })} wide>
        <div className="prose-exam text-[15px]" dangerouslySetInnerHTML={{ __html: renderMarkdown(section.instructions ?? `${t('defaultDirections', { m: Math.round(sectionMs(attempt, attempt.sectionIndex) / 60_000), n: section.questions.length })} ${section.calculator === 'none' ? t('noCalc') : t('calcAvailable', { calc: t(`calc_${section.calculator}`) })}`) }} />
        <div className="mt-5 flex justify-end">
          <Button variant="primary" onClick={() => setDirections(null)}>{t('close')}</Button>
        </div>
      </Dialog>
      <Dialog open={settings} onClose={() => setSettings(false)} title={t('displayTitle')} wide>
        <DisplaySettings onDone={() => setSettings(false)} />
      </Dialog>
      {attempt.breakSince && <BreakScreen since={attempt.breakSince} remaining={practice ? null : remaining} onResume={() => dispatch({ type: 'break-end' })} />}
      <Dialog open={confirmEnd} onClose={() => setConfirmEnd(false)} title={isLastSection ? t('confirmSubmit') : t('confirmFinish')}>
        <p className="text-muted">
          {unanswered > 0 && <><strong className="text-ink">{t('unansweredCount', { n: unanswered })}</strong> </>}
          {isLastSection ? t('noChangeAfterSubmit') : t('noComingBack')}
          {!practice && remaining > 60_000 && ` ${t('timeLeft', { t: fmtDuration(remaining) })}`}
        </p>
        <div className="mt-6 flex justify-end gap-2">
          <Button onClick={() => setConfirmEnd(false)}>{t('keepWorking')}</Button>
          <Button
            variant="primary"
            onClick={() => {
              setConfirmEnd(false);
              dispatch(isLastSection ? { type: 'submit' } : { type: 'end-section', by: 'student' });
            }}
          >
            {isLastSection ? t('submit') : t('finishSection')}
          </Button>
        </div>
      </Dialog>
    </div>
    </UiLangContext.Provider>
  );
}
