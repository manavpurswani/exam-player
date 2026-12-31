import { motion, useInView, useReducedMotion } from 'framer-motion';
import { useEffect, useMemo, useRef, useState } from 'react';
import { useCatalog } from '../library/catalog';
import { renderMarkdown } from '../lib/md';
import { href } from '../lib/router';
import { Chip, LinkButton, Page } from '../ui/kit';
import { FlagIcon } from '../exam/icons';
import { PenTick, PenUnderline } from '../ui/pen';

/* ---------- Hero demo: the real exam screen, one student action per step ---------- */

const STEPS = [1400, 1300, 1200, 1100, 1000, 2600]; // ms per step; the last is the payoff, held longest
const FINAL = STEPS.length - 1;

const PASSAGE =
  'Bees that forage in cities often find more kinds of flowers than bees on nearby farms, where a single crop can cover every field. Researchers counting pollen in hives found that urban colonies carried pollen from twice as many plant species.';
const HL = 'twice as many plant species';
const OPTIONS = [
  'Cities offer bees fewer flowers overall.',
  'Urban bees gather pollen from a wider range of plants.',
  'Farm bees produce more honey than city bees.',
  'Single crops are the best food source for bees.',
];

function usePausedPref() {
  const [paused, setPaused] = useState(false);
  return { paused, toggle: () => setPaused((p) => !p) };
}

function HeroDemo({ paused }: { paused: boolean }) {
  const ref = useRef<HTMLDivElement>(null);
  const inView = useInView(ref, { amount: 0.4 });
  const reduce = useReducedMotion();
  const [step, setStep] = useState(0);
  const [secs, setSecs] = useState(761);
  const still = reduce || paused;
  const s = still ? FINAL : step;

  useEffect(() => {
    if (still || !inView) return;
    const t = window.setTimeout(() => setStep((x) => (x + 1) % STEPS.length), STEPS[step]);
    return () => window.clearTimeout(t);
  }, [step, still, inView]);
  useEffect(() => {
    if (still || !inView) return;
    const t = window.setInterval(() => setSecs((x) => (x <= 700 ? 761 : x - 1)), 1000);
    return () => window.clearInterval(t);
  }, [still, inView]);

  const [before, after] = PASSAGE.split(HL);
  const marked = s >= 1;
  const struck = s >= 2;
  const chosen = s >= 3;
  const flagged = s >= 4;
  const navDone = s >= 5;

  return (
    <div ref={ref} className="overflow-hidden rounded-2xl border border-line bg-surface shadow-[var(--shadow)]" aria-label="Demo of the exam screen" role="img">
      <div className="grid grid-cols-[1fr_auto_1fr] items-center border-b border-line px-4 py-2.5">
        <span className="truncate text-xs font-semibold">Reading · Section 1</span>
        <span className="num text-base font-semibold">{Math.floor(secs / 60)}:{String(secs % 60).padStart(2, '0')}</span>
        <span className="flex justify-end gap-3 text-[11px] text-muted"><span>Calculator</span><span>Settings</span></span>
      </div>
      <div className="grid grid-cols-1 sm:grid-cols-2">
        <div className="border-b border-line bg-surface p-4 font-serif text-[14px] leading-relaxed sm:border-b-0 sm:border-r">
          {before}
          <span className="relative">
            <span
              aria-hidden="true"
              className="absolute inset-x-[-1px] inset-y-[2px] origin-left rounded-[2px] transition-transform duration-300 ease-out"
              style={{ background: 'var(--mark)', transform: `scaleX(${marked ? 1 : 0})` }}
            />
            <span className="relative">{HL}</span>
          </span>
          {after}
        </div>
        <div className="bg-ground p-4">
          <div className="mb-3 flex items-center gap-2 border-b border-dashed border-line pb-2">
            <span className="num flex h-6 w-6 items-center justify-center rounded bg-ink text-xs font-semibold text-ground">3</span>
            <span className={`inline-flex h-6 items-center gap-1 rounded px-1.5 text-[11px] font-medium transition-colors duration-150 ${flagged ? 'tint-flag' : 'text-muted'}`}>
              <FlagIcon filled={flagged} /> {flagged ? 'Marked for review' : 'Mark for review'}
            </span>
          </div>
          <p className="mb-3 font-serif text-[14px] leading-snug">Which choice best states the main finding of the research?</p>
          <div className="space-y-1.5">
            {OPTIONS.map((o, i) => {
              const isChosen = chosen && i === 1;
              const isStruck = struck && i === 2;
              return (
                <div key={i} className={`flex items-start gap-2 rounded-lg border-2 px-2 py-1.5 text-[12.5px] leading-snug transition-colors duration-150 ${isChosen ? 'border-accent bg-[color-mix(in_srgb,var(--accent)_7%,var(--surface))]' : 'border-line bg-surface'}`}>
                  <span className={`flex h-5 w-5 shrink-0 items-center justify-center rounded-full border-2 text-[10px] font-semibold transition-colors duration-150 ${isChosen ? 'border-accent bg-accent text-accent-ink' : 'border-[color-mix(in_srgb,var(--ink)_55%,var(--line))]'}`}>{'ABCD'[i]}</span>
                  <span className={`relative ${isStruck ? 'text-muted' : ''}`}>
                    {o}
                    <span aria-hidden="true" className="absolute left-0 right-0 top-1/2 h-[2px] origin-left bg-current transition-transform duration-200 ease-out" style={{ transform: `scaleX(${isStruck ? 1 : 0})` }} />
                  </span>
                </div>
              );
            })}
          </div>
        </div>
      </div>
      <div className="flex items-center justify-center gap-1.5 border-t border-line px-4 py-2.5">
        {[1, 2, 3, 4, 5, 6, 7].map((n) => {
          const answered = n < 3 || (n === 3 && navDone);
          return (
            <span key={n} className={`num relative flex h-6 w-6 items-center justify-center rounded text-[10px] font-semibold transition-colors duration-200 ${answered ? 'bg-accent text-accent-ink' : 'border border-dashed border-[color-mix(in_srgb,var(--ink)_35%,var(--line))]'} ${n === 3 ? 'ring-2 ring-ink ring-offset-1 ring-offset-surface' : ''}`}>
              {n}
              {n === 3 && navDone && flagged && <span className="absolute -right-1.5 -top-1.5 scale-75 text-flag"><FlagIcon filled /></span>}
            </span>
          );
        })}
      </div>
    </div>
  );
}

/* ---------- Feature demos (static, real components and real output) ---------- */

function MathDemo() {
  const html = useMemo(() => renderMarkdown('$$\\frac{d}{dx}\\left(x^{2}\\sin x\\right)=2x\\sin x+x^{2}\\cos x$$'), []);
  return (
    <div className="rounded-2xl border border-line bg-surface p-5">
      <div className="mb-3 flex flex-wrap gap-1.5">
        <Chip>Section 1 · No calculator</Chip>
        <Chip tone="accent">Section 2 · Graphing calculator</Chip>
      </div>
      <div className="rounded-xl border-2 border-accent px-4 py-2 prose-exam" dangerouslySetInnerHTML={{ __html: html }} />
      <p className="mt-3 flex items-start gap-2 text-sm"><PenTick className="mt-[-2px] size-6" /><span><span className="font-semibold text-pen">Marked right.</span> Equivalent forms like x(2 sin x + x cos x) are accepted too.</span></p>
    </div>
  );
}

function CodeDemo() {
  return (
    <div className="rounded-2xl border border-line bg-surface p-5 font-mono text-[13px] leading-relaxed">
      <pre className="rounded-lg bg-sunk p-3">{`def mean(xs):
    if not xs:
        return None
    return sum(xs) / len(xs)`}</pre>
      <ul className="mt-3 space-y-1">
        <li className="text-good">✓ mean of [2, 4, 9] is 5</li>
        <li className="text-good">✓ an empty list returns None</li>
        <li className="text-good">✓ works with negative numbers</li>
      </ul>
      <p className="mt-3 font-sans text-xs text-muted">Python 3 running in the browser. Nothing is uploaded.</p>
    </div>
  );
}

function HabitsDemo() {
  const bars = [52, 41, 38, 12, 140, 47, 9, 44, 60, 35];
  const tone = ['good', 'good', 'good', 'bad', 'accent', 'good', 'bad', 'good', 'good', 'bad'];
  return (
    <div className="rounded-2xl border border-line bg-surface p-5">
      <div className="flex h-28 items-end gap-1 border-b border-line">
        {bars.map((b, i) => (
          <span key={i} className="flex-1 rounded-t-sm" style={{ height: `${(b / 140) * 100}%`, background: `var(--${tone[i]})` }} />
        ))}
      </div>
      <div className="mt-4 grid gap-2 sm:grid-cols-2">
        <div className="rounded-xl tint-flag p-3 text-sm">
          <p className="font-semibold">Fast and wrong on 2 questions</p>
          <p className="mt-0.5 opacity-90">Q4 and Q7 took under a quarter of the time budget.</p>
        </div>
        <div className="rounded-xl tint-flag p-3 text-sm">
          <p className="font-semibold">1 time sink</p>
          <p className="mt-0.5 opacity-90">Q5 took three times your usual pace.</p>
        </div>
      </div>
      <p className="mt-3 text-xs text-muted">Sample data.</p>
    </div>
  );
}

function TeachDemo() {
  const rows: [string, number, string][] = [
    ['Q1', 0.92, '0:41'],
    ['Q2', 0.71, '1:05'],
    ['Q3', 0.34, '2:30'],
    ['Q4', 0.58, '1:12'],
  ];
  return (
    <div className="rounded-2xl border border-line bg-surface p-5">
      <p className="mb-3 text-sm font-semibold">Year 11 Physics · 24 results</p>
      <div className="space-y-2">
        {rows.map(([q, f, t]) => (
          <div key={q} className="grid grid-cols-[2.5rem_1fr_3rem_3rem] items-center gap-3 text-sm">
            <span className="num font-semibold">{q}</span>
            <span className="h-2 overflow-hidden rounded-full bg-sunk"><span className="block h-full origin-left rounded-full bg-accent" style={{ transform: `scaleX(${f})` }} /></span>
            <span className="num text-right">{Math.round(f * 100)}%</span>
            <span className="num text-right text-muted">{t}</span>
          </div>
        ))}
      </div>
      <p className="mt-4 rounded-lg tint-accent px-3 py-2 text-sm">Q3: 11 students chose C. Worth reteaching.</p>
      <p className="mt-3 text-xs text-muted">Sample data.</p>
    </div>
  );
}

function OfflineDemo() {
  return (
    <div className="rounded-2xl border border-line bg-surface p-5">
      <div className="flex items-center justify-between rounded-lg bg-sunk px-3 py-2 text-xs">
        <span className="font-medium">Offline. Your answers keep saving on this device.</span>
        <span className="text-muted">Saved on this device</span>
      </div>
      <ul className="mt-4 space-y-2 text-sm">
        <li className="flex justify-between"><span>Wi-Fi dropped at 10:14</span><span className="text-muted">nothing lost</span></li>
        <li className="flex justify-between"><span>Laptop lid closed 10:31 to 10:38</span><span className="text-muted">clock paused</span></li>
        <li className="flex justify-between"><span>Tab reopened</span><span className="text-muted">back on question 17</span></li>
      </ul>
    </div>
  );
}

function PackDemo() {
  return (
    <pre className="overflow-x-auto rounded-2xl border border-line bg-surface p-5 font-mono text-[12.5px] leading-relaxed">{`{
  "schema": "exam-pack/1",
  "title": "Mechanics: forces and motion",
  "language": "es",
  "sections": [{
    "title": "Sección 1",
    "minutes": 25,
    "calculator": "scientific",
    "questions": [ … ]
  }]
}`}</pre>
  );
}

const FEATURES = [
  {
    title: 'Maths answers, typed as maths',
    body: 'An equation editor for fractions, powers and roots, marked by meaning rather than by matching text. Each section sets its own calculator: none, basic, scientific or graphing.',
    demo: <MathDemo />,
  },
  {
    title: 'Computer science code that really runs',
    body: 'Write Python in a proper editor, run it, and check it against examples. Hidden checks run when you submit. All of it happens in your browser.',
    demo: <CodeDemo />,
  },
  {
    title: 'See how you sat it, not only what you scored',
    body: 'Time on every question against its budget, your answers beside the mark scheme, and habits: rushing, flags you never went back to, answers changed from right to wrong.',
    demo: <HabitsDemo />,
  },
  {
    title: 'Teachers write, assign and mark',
    body: 'Write a pack in the editor, send an assignment as a link, collect result files, mark long answers against a rubric, and see which questions tripped up the class.',
    demo: <TeachDemo />,
  },
  {
    title: 'Keeps going when the Wi-Fi does not',
    body: 'Every answer saves on the device the moment you give it. Once loaded, the whole player works offline, and a closed tab pauses the clock instead of losing the exam.',
    demo: <OfflineDemo />,
  },
  {
    title: 'Packs are plain files anyone can share',
    body: 'A pack is one JSON file. Write one, share it as a link, or add it to the community library so it grows by subject and by language.',
    demo: <PackDemo />,
  },
];

export function Home() {
  const { paused, toggle } = usePausedPref();
  const { entries } = useCatalog();
  const subjects = entries ? new Set(entries.map((e) => e.subject)).size : null;
  const languages = entries ? new Set(entries.map((e) => e.language)).size : null;
  return (
    <Page wide>
      <section className="grid items-center gap-10 pb-6 md:grid-cols-[1fr_1.15fr] md:pt-6">
        <motion.div initial={{ y: 10 }} animate={{ y: 0 }} transition={{ duration: 0.25, ease: 'easeOut' }}>
          <h1 className="font-display text-[clamp(2.25rem,11vw,3rem)] font-semibold leading-[1.03] tracking-tight sm:text-6xl">
            Sit the exam{' '}
            <PenUnderline>before the exam.</PenUnderline>
          </h1>
          <p className="mt-5 max-w-md text-lg text-muted">Timed, on-screen practice that feels like the real thing. Open question packs, any subject, any language. Free, and it works offline.</p>
          <div className="mt-7 flex flex-wrap gap-3">
            <LinkButton to={href('library')} variant="primary" size="lg">Browse the library</LinkButton>
            <LinkButton to={href('teach')} size="lg">For teachers</LinkButton>
          </div>
          <p className="mt-6 text-sm text-muted">
            {entries ? (
              <><span className="num font-semibold text-ink">{entries.length}</span> packs in <span className="num font-semibold text-ink">{subjects}</span> subjects and <span className="num font-semibold text-ink">{languages}</span> language{languages === 1 ? '' : 's'}. No account needed.</>
            ) : (
              <span className="inline-block h-4 w-64 rounded bg-sunk" />
            )}
          </p>
        </motion.div>
        <div>
          <HeroDemo paused={paused} />
          <div className="mt-2 flex justify-end">
            <button type="button" onClick={toggle} className="text-xs text-muted underline-offset-2 hover:text-ink hover:underline" aria-pressed={paused}>
              {paused ? 'Play demos' : 'Pause demos'}
            </button>
          </div>
        </div>
      </section>

      <div className="mt-16 space-y-0">
        {FEATURES.map((f, i) => (
          <motion.section
            key={f.title}
            initial={{ y: 24 }}
            whileInView={{ y: 0 }}
            viewport={{ once: true, amount: 0.2 }}
            transition={{ duration: 0.28, ease: 'easeOut' }}
            className={`grid grid-cols-[minmax(0,1fr)] items-center gap-8 py-16 md:grid-cols-2 md:gap-14 ${i % 2 ? '' : 'band'}`}
          >
            <div className={i % 2 ? 'md:order-2' : ''}>
              <h2 className="font-display text-3xl font-semibold tracking-tight">{f.title}</h2>
              <p className="mt-3 max-w-md text-muted">{f.body}</p>
            </div>
            <div className={i % 2 ? 'md:order-1' : ''}>{f.demo}</div>
          </motion.section>
        ))}
      </div>

      <section className="mt-20 rounded-3xl border border-line bg-surface p-8 md:p-12">
        <h2 className="font-display text-3xl font-semibold tracking-tight">What it won't do</h2>
        <ul className="mt-5 grid gap-4 text-muted md:grid-cols-3">
          <li><strong className="block text-ink">No past papers.</strong>Every pack is original work by its author. Exam Player isn't affiliated with any exam board.</li>
          <li><strong className="block text-ink">No proctoring.</strong>No camera, no screen recording, no lockdown. It's for practice.</li>
          <li><strong className="block text-ink">No accounts, no tracking.</strong>Your answers stay on your device until you choose to send them.</li>
        </ul>
      </section>
    </Page>
  );
}
