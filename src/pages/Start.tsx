import { useEffect, useState } from 'react';
import { createAttempt, DEFAULT_SETTINGS, TIME_MULTIPLIERS } from '../pack/attempt';
import type { AssignmentMeta, AttemptSettings, Pack } from '../pack/types';
import { loadPack, languageName } from '../library/catalog';
import { renderMarkdown } from '../lib/md';
import { go, href } from '../lib/router';
import { listAttempts, saveAttempt } from '../store/db';
import { Button, Card, Chip, DisplayButton, Empty, Field, inputCls, LinkButton, Page, Skeleton } from '../ui/kit';

const CALC: Record<string, string> = { none: 'No calculator', basic: 'Basic calculator', scientific: 'Scientific calculator', graphing: 'Graphing calculator' };
const TYPE: Record<string, string> = { choice: 'Multiple choice', numeric: 'Numeric answer', text: 'Short answer', math: 'Equation editor', long: 'Extended writing', code: 'Python code' };

const TIME_LABEL: Record<number, string> = { 1: 'Standard', 1.25: '+25%', 1.5: '+50%', 2: 'Double' };

function loadSitting(): AttemptSettings {
  try {
    const s = JSON.parse(localStorage.getItem('ep-sitting') ?? 'null');
    if (s && typeof s === 'object') return { ...DEFAULT_SETTINGS, ...s };
  } catch {
    /* ignore */
  }
  return DEFAULT_SETTINGS;
}

/** How to sit it: timed or practice, extra time, breaks. Remembered for next time on this device. */
function SittingOptions({ value, onChange, assigned, minutes }: { value: AttemptSettings; onChange: (s: AttemptSettings) => void; assigned: boolean; minutes: number }) {
  const radio = 'peer sr-only';
  const seg = 'flex min-h-10 cursor-pointer items-center justify-center rounded-md px-2 text-sm hover:bg-sunk peer-checked:bg-ink peer-checked:font-medium peer-checked:text-ground peer-checked:hover:bg-ink peer-focus-visible:outline-2 peer-focus-visible:outline-offset-1 peer-focus-visible:outline-[var(--focus)]';
  const practice = value.mode === 'practice';
  return (
    <div className="space-y-4">
      {!assigned && (
        <fieldset>
          <legend className="mb-1.5 text-sm font-medium">Mode</legend>
          <div className="grid grid-cols-2 gap-1 rounded-lg border border-line p-1">
            {(['exam', 'practice'] as const).map((m) => (
              <label key={m}>
                <input type="radio" name="mode" className={radio} checked={value.mode === m} onChange={() => onChange({ ...value, mode: m })} />
                <span className={seg}>{m === 'exam' ? 'Timed exam' : 'Practice'}</span>
              </label>
            ))}
          </div>
          <p className="mt-1 text-xs text-muted">{practice ? 'No time limit. Check each answer as you go and see the explanation straight away.' : 'Timed like the real thing. Answers and explanations come at the end.'}</p>
        </fieldset>
      )}
      {!practice && (
        <fieldset>
          <legend className="mb-1.5 text-sm font-medium">Extra time</legend>
          <div className="grid grid-cols-4 gap-1 rounded-lg border border-line p-1">
            {TIME_MULTIPLIERS.map((m) => (
              <label key={m}>
                <input type="radio" name="time" className={radio} checked={value.timeMultiplier === m} onChange={() => onChange({ ...value, timeMultiplier: m })} />
                <span className={m === 1 ? seg : `${seg} num`}>{TIME_LABEL[m]}</span>
              </label>
            ))}
          </div>
          <p className="mt-1 text-xs text-muted">
            {value.timeMultiplier === 1 ? `${minutes} minutes in total.` : `${Math.round(minutes * value.timeMultiplier)} minutes instead of ${minutes}.`}
            {assigned && value.timeMultiplier !== 1 ? ' Your teacher sees this on your result.' : ''}
          </p>
        </fieldset>
      )}
      <label className="flex cursor-pointer items-start gap-3">
        <input type="checkbox" className="mt-1 h-4 w-4 accent-[var(--accent)]" checked={value.breaks} onChange={(e) => onChange({ ...value, breaks: e.target.checked })} />
        <span>
          <span className="block text-sm font-medium">Breaks when I need them</span>
          <span className="block text-xs text-muted">A Pause button stops the clock and hides the questions until you come back.</span>
        </span>
      </label>
    </div>
  );
}

export function PackOverview({ pack, assignment }: { pack: Pack; assignment?: AssignmentMeta }) {
  const [name, setName] = useState(() => {
    try {
      return localStorage.getItem('ep-name') ?? '';
    } catch {
      return '';
    }
  });
  const [resume, setResume] = useState<string | null>(null);
  const [sitting, setSitting] = useState<AttemptSettings>(loadSitting);
  useEffect(() => {
    listAttempts().then((all) => {
      const open = all.find((a) => a.pack.id === pack.id && a.status === 'in-progress' && a.assignment?.id === assignment?.id);
      setResume(open?.id ?? null);
    });
  }, [pack.id, assignment?.id]);

  const start = async () => {
    const n = name.trim() || 'Student';
    try {
      localStorage.setItem('ep-name', n);
    } catch {
      /* private mode */
    }
    try {
      localStorage.setItem('ep-sitting', JSON.stringify(sitting));
    } catch {
      /* private mode */
    }
    const a = createAttempt(pack, n, assignment, Date.now(), sitting);
    await saveAttempt(a);
    go('exam', a.id);
  };

  const qs = pack.sections.flatMap((s) => s.questions);
  const types = [...new Set(qs.map((q) => q.type))];
  const minutes = pack.sections.reduce((a, s) => a + s.minutes, 0);
  return (
    <div className="grid gap-8 md:grid-cols-[1.3fr_1fr]">
      <div>
        <div className="flex flex-wrap gap-1.5">
          {pack.curriculum && <Chip tone="accent">{pack.curriculum}</Chip>}
          <Chip tone={pack.curriculum ? 'muted' : 'accent'}>{pack.subject}</Chip>
          <Chip>{pack.level}</Chip>
          {languageName(pack.language) !== pack.subject && <Chip>{languageName(pack.language)}</Chip>}
        </div>
        <h1 className="mt-3 font-display text-4xl font-semibold tracking-tight">{pack.title}</h1>
        {assignment && (
          <p className="mt-2 font-medium">
            Assigned by {assignment.teacher} to {assignment.className}
            {assignment.dueAt ? `, due ${new Date(assignment.dueAt).toLocaleString()}` : ''}
          </p>
        )}
        {pack.description && <p className="mt-3 text-muted">{pack.description}</p>}
        {pack.syllabus && (
          <p className="mt-4 max-w-2xl rounded-xl border border-dashed border-line px-4 py-3 text-sm text-muted">
            Follows the public{' '}
            {pack.syllabus.url ? <a className="text-ink underline underline-offset-2" href={pack.syllabus.url} target="_blank" rel="noreferrer noopener">{pack.syllabus.name}</a> : <span className="text-ink">{pack.syllabus.name}</span>}
            {pack.syllabus.version ? ` (${pack.syllabus.version})` : ''}, checked {new Date(pack.syllabus.checked + 'T12:00:00').toLocaleDateString(undefined, { day: 'numeric', month: 'short', year: 'numeric' })}. Questions are original. Not affiliated with or endorsed by {pack.syllabus.body}.
          </p>
        )}
        <div className="mt-6 overflow-hidden rounded-2xl border border-line bg-surface">
          {pack.sections.map((s, i) => (
            <div key={s.id} className="flex flex-wrap items-center gap-x-4 gap-y-1 border-b border-line px-4 py-3 last:border-0">
              <span className="num w-5 text-muted">{i + 1}</span>
              <span className="flex-1 font-medium">{s.title}</span>
              <span className="num text-sm text-muted">{s.questions.length} questions</span>
              <span className="num text-sm text-muted">{s.minutes} min</span>
              <Chip>{CALC[s.calculator]}</Chip>
            </div>
          ))}
        </div>
        <ul className="mt-5 space-y-1.5 text-sm text-muted">
          <li>Each section has its own timer. Once a section ends you can't go back to it.</li>
          <li>Answers save on this device as you go. If the page closes, the clock pauses and you can carry on.</li>
          <li>Mark questions for review, cross out choices, highlight text and keep notes.</li>
        </ul>
        {pack.instructions && <div className="prose-exam mt-6 !text-[15px]" dangerouslySetInnerHTML={{ __html: renderMarkdown(pack.instructions) }} />}
        <p className="mt-6 text-xs text-muted">
          By {pack.authors.map((a) => a.name).join(', ')} · {pack.license} · version {pack.version}
        </p>
      </div>
      <div>
        <Card className="sticky top-20 p-6">
          <p className="num text-3xl font-semibold">{minutes} min</p>
          <p className="text-sm text-muted">{qs.length} questions in {pack.sections.length} section{pack.sections.length === 1 ? '' : 's'}</p>
          <ul className="mt-4 flex flex-wrap gap-1.5">{types.map((t) => <Chip key={t}>{TYPE[t]}</Chip>)}</ul>
          <div className="mt-6 border-t border-line pt-5">
            <SittingOptions value={sitting} onChange={setSitting} assigned={!!assignment} minutes={minutes} />
            <div className="mt-3 flex items-center justify-between gap-2 text-sm">
              <span className="text-muted">Text size, colours, line focus, read aloud</span>
              <DisplayButton className="-mr-3 !text-ink underline-offset-2 hover:underline" />
            </div>
          </div>
          <div className="mt-6 space-y-3">
            <Field label="Your name" hint={assignment ? 'Your teacher sees this on your result.' : 'Shown on your results. Stays on this device.'}>
              <input className={inputCls} value={name} onChange={(e) => setName(e.target.value)} autoComplete="name" />
            </Field>
            <Button variant="primary" size="lg" className="w-full" onClick={start} disabled={!!assignment && !name.trim()}>
              {sitting.mode === 'practice' && !assignment ? 'Start practising' : 'Start the exam'}
            </Button>
            {resume && (
              <LinkButton to={href('exam', resume)} className="w-full">Continue where you left off</LinkButton>
            )}
          </div>
        </Card>
      </div>
    </div>
  );
}

export function Start({ id }: { id: string }) {
  const [pack, setPack] = useState<Pack | null | undefined>(undefined);
  useEffect(() => {
    loadPack(id).then(setPack);
  }, [id]);
  return (
    <Page wide>
      {pack === undefined && (
        <div className="grid gap-8 md:grid-cols-[1.3fr_1fr]">
          <div className="space-y-3"><Skeleton className="h-6 w-40" /><Skeleton className="h-12 w-3/4" /><Skeleton className="h-40" /></div>
          <Skeleton className="h-80" />
        </div>
      )}
      {pack === null && <Empty title="That pack isn't in the library or on this device." />}
      {pack && <PackOverview pack={pack} />}
    </Page>
  );
}
