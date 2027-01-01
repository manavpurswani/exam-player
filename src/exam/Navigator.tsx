import { AnimatePresence, motion } from 'framer-motion';
import { useEffect, useRef } from 'react';
import { isAnswered } from '../pack/marking';
import type { Attempt, Section } from '../pack/types';
import { Button } from '../ui/kit';
import { FlagIcon } from './icons';
import { useT } from '../lib/i18n';

export function sectionOffset(attempt: Attempt, sectionIndex: number) {
  return attempt.pack.sections.slice(0, sectionIndex).reduce((a, s) => a + s.questions.length, 0);
}

function Cell({ n, answered, flagged, current, onClick }: { n: number; answered: boolean; flagged: boolean; current: boolean; onClick: () => void }) {
  const t = useT();
  return (
    <button
      type="button"
      onClick={onClick}
      aria-current={current ? 'step' : undefined}
      aria-label={`${t('question')} ${n}${answered ? t('cellAnswered') : t('cellNotAnswered')}${flagged ? t('markedSuffix') : ''}${current ? t('cellCurrent') : ''}`}
      className={`relative flex h-11 w-11 items-center justify-center rounded-md text-sm font-semibold num active:scale-[0.97] ${
        answered ? 'bg-accent text-accent-ink' : 'border-2 border-dashed border-[color-mix(in_srgb,var(--ink)_35%,var(--line))] text-ink'
      } ${current ? 'ring-2 ring-ink ring-offset-2 ring-offset-surface' : ''}`}
    >
      {n}
      {flagged && (
        <span className="absolute -right-1.5 -top-1.5 rounded-full bg-surface p-0.5 text-flag">
          <FlagIcon filled />
        </span>
      )}
    </button>
  );
}

export function Legend() {
  const t = useT();
  return (
    <div className="flex flex-wrap items-center gap-x-5 gap-y-2 text-xs text-muted">
      <span className="flex items-center gap-1.5"><span className="h-3.5 w-3.5 rounded-sm bg-accent" /> {t('answered')}</span>
      <span className="flex items-center gap-1.5"><span className="h-3.5 w-3.5 rounded-sm border-2 border-dashed border-[color-mix(in_srgb,var(--ink)_35%,var(--line))]" /> {t('notAnswered')}</span>
      <span className="flex items-center gap-1.5 text-flag"><FlagIcon filled /> <span className="text-muted">{t('forReview')}</span></span>
    </div>
  );
}

export function QuestionGrid({ attempt, section, offset, onPick }: { attempt: Attempt; section: Section; offset: number; onPick: (id: string) => void }) {
  return (
    <div className="flex flex-wrap gap-3">
      {section.questions.map((q, i) => (
        <Cell
          key={q.id}
          n={offset + i + 1}
          answered={isAnswered(attempt.responses[q.id])}
          flagged={!!attempt.flags[q.id]}
          current={attempt.current === q.id}
          onClick={() => onPick(q.id)}
        />
      ))}
    </div>
  );
}

export function NavigatorPopover({
  open,
  onClose,
  attempt,
  section,
  offset,
  onPick,
  onReview,
}: {
  open: boolean;
  onClose: () => void;
  attempt: Attempt;
  section: Section;
  offset: number;
  onPick: (id: string) => void;
  onReview: () => void;
}) {
  const t = useT();
  const box = useRef<HTMLDivElement>(null);
  const close = useRef(onClose);
  close.current = onClose;
  // Opening moves focus to the current question; Escape closes from anywhere.
  useEffect(() => {
    if (!open) return;
    const id = requestAnimationFrame(() => box.current?.querySelector<HTMLElement>('[aria-current]')?.focus());
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        e.preventDefault();
        close.current();
      }
    };
    window.addEventListener('keydown', onKey);
    return () => {
      cancelAnimationFrame(id);
      window.removeEventListener('keydown', onKey);
    };
  }, [open]);
  return (
    <AnimatePresence>
      {open && (
        <>
          <div className="fixed inset-0 z-30" onClick={onClose} aria-hidden="true" />
          <motion.div
            ref={box}
            data-navigator=""
            role="dialog"
            aria-label={t('navigator')}
            initial={{ opacity: 0, y: 8, x: '-50%' }}
            animate={{ opacity: 1, y: 0, x: '-50%' }}
            exit={{ opacity: 0, y: 8, x: '-50%' }}
            transition={{ duration: 0.15, ease: 'easeOut' }}
            className="fixed bottom-20 left-1/2 z-40 w-[min(92vw,560px)] rounded-2xl border border-line bg-surface p-5 shadow-[var(--shadow)]"
          >
            <div className="mb-4 flex items-start justify-between gap-4">
              <div>
                <p className="font-semibold">{section.title}</p>
                <div className="mt-2"><Legend /></div>
              </div>
              <button type="button" onClick={onClose} className="-m-2.5 inline-flex h-11 w-11 shrink-0 items-center justify-center rounded-md text-muted hover:bg-sunk" aria-label={t('close')}>
                <svg width="18" height="18" viewBox="0 0 18 18" aria-hidden="true"><path d="M4 4l10 10M14 4L4 14" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" /></svg>
              </button>
            </div>
            <QuestionGrid attempt={attempt} section={section} offset={offset} onPick={(id) => { onPick(id); onClose(); }} />
            <div className="mt-5 flex justify-center">
              <Button variant="secondary" onClick={() => { onReview(); onClose(); }}>{t('goReview')}</Button>
            </div>
          </motion.div>
        </>
      )}
    </AnimatePresence>
  );
}
