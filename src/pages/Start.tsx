import { useEffect, useState } from 'react';
import { createAttempt, DEFAULT_SETTINGS, TIME_MULTIPLIERS } from '../pack/attempt';
import type { AssignmentMeta, AttemptSettings, Pack } from '../pack/types';
import { loadPack, languageName } from '../library/catalog';
import { renderMarkdown } from '../lib/md';
import { go, href } from '../lib/router';
import { listAttempts, saveAttempt } from '../store/db';
import { Button, Card, Chip, DisplayButton, Empty, Field, inputCls, LinkButton, Page, Skeleton } from '../ui/kit';
import { translator, uiLang, UiLangContext, type T } from '../lib/i18n';

const TIME_LABEL: Record<number, string> = { 1.25: '+25%', 1.5: '+50%' };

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
function SittingOptions({ value, onChange, assigned, minutes, t }: { value: AttemptSettings; onChange: (s: AttemptSettings) => void; assigned: boolean; minutes: number; t: T }) {
  const radio = 'peer sr-only';
  const seg = 'flex min-h-10 pointer-coarse:min-h-11 cursor-pointer items-center justify-center rounded-md px-2 text-sm hover:bg-sunk peer-checked:bg-ink peer-checked:font-medium peer-checked:text-ground peer-checked:hover:bg-ink peer-focus-visible:outline-2 peer-focus-visible:outline-offset-1 peer-focus-visible:outline-[var(--focus)]';
  const practice = value.mode === 'practice';
  return (
    <div className="space-y-4">
      {!assigned && (
        <fieldset>
          <legend className="mb-1.5 text-sm font-medium">{t('mode')}</legend>
          <div className="grid grid-cols-2 gap-1 rounded-lg border border-line p-1">
            {(['exam', 'practice'] as const).map((m) => (
              <label key={m}>
                <input type="radio" name="mode" className={radio} checked={value.mode === m} onChange={() => onChange({ ...value, mode: m })} />
                <span className={seg}>{m === 'exam' ? t('timedExam') : t('practice')}</span>
              </label>
            ))}
          </div>
          <p className="mt-1 text-xs text-muted">{practice ? t('practiceHint') : t('examHint')}</p>
        </fieldset>
      )}
      {!practice && (
        <fieldset>
          <legend className="mb-1.5 text-sm font-medium">{t('extraTime')}</legend>
          <div className="grid grid-cols-4 gap-1 rounded-lg border border-line p-1">
            {TIME_MULTIPLIERS.map((m) => (
              <label key={m}>
                <input type="radio" name="time" className={radio} checked={value.timeMultiplier === m} onChange={() => onChange({ ...value, timeMultiplier: m })} />
                <span className={m === 1 ? seg : `${seg} num`}>{m === 1 ? t('timeStandard') : m === 2 ? t('timeDouble') : TIME_LABEL[m]}</span>
              </label>
            ))}
          </div>
          <p className="mt-1 text-xs text-muted">
            {value.timeMultiplier === 1 ? t('minutesTotal', { m: minutes }) : t('minutesInstead', { a: Math.round(minutes * value.timeMultiplier), m: minutes })}
            {assigned && value.timeMultiplier !== 1 ? ` ${t('teacherSees')}` : ''}
          </p>
        </fieldset>
      )}
      <label className="flex cursor-pointer items-start gap-3">
        <input type="checkbox" className="mt-1 h-4 w-4 accent-[var(--accent)]" checked={value.breaks} onChange={(e) => onChange({ ...value, breaks: e.target.checked })} />
        <span>
          <span className="block text-sm font-medium">{t('breaksLabel')}</span>
          <span className="block text-xs text-muted">{t('breaksHint')}</span>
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

  const ui = uiLang(pack.language);
  const t = translator(ui);
  const qs = pack.sections.flatMap((s) => s.questions);
  const types = [...new Set(qs.map((q) => q.type))];
  const minutes = pack.sections.reduce((a, s) => a + s.minutes, 0);
  return (
    <UiLangContext.Provider value={ui}>
    <div lang={ui} className="grid gap-8 md:grid-cols-[1.3fr_1fr]">
      <div>
        <div className="flex flex-wrap gap-1.5">
          {pack.curriculum && <Chip tone="accent">{pack.curriculum}</Chip>}
          <Chip tone={pack.curriculum ? 'muted' : 'accent'}>{pack.subject}</Chip>
          <Chip>{pack.level}</Chip>
          {languageName(pack.language) !== pack.subject && <Chip>{languageName(pack.language)}</Chip>}
        </div>
        <h1 lang={pack.language} className="mt-3 font-display text-4xl font-semibold tracking-tight">{pack.title}</h1>
        {assignment && (
          <p className="mt-2 font-medium">
            {t('assignedBy', { t: assignment.teacher, c: assignment.className })}
            {assignment.dueAt ? `, ${t('due', { d: new Date(assignment.dueAt).toLocaleString(ui === 'en' ? undefined : ui) })}` : ''}
          </p>
        )}
        {pack.description && <p lang={pack.language} className="mt-3 text-muted">{pack.description}</p>}
        {pack.syllabus && (
          <p className="mt-4 max-w-2xl rounded-xl border border-dashed border-line px-4 py-3 text-sm text-muted">
            {t('followsPublic')}{' '}
            {pack.syllabus.url ? <a className="text-ink underline underline-offset-2" href={pack.syllabus.url} target="_blank" rel="noreferrer noopener">{pack.syllabus.name}</a> : <span className="text-ink">{pack.syllabus.name}</span>}
            {pack.syllabus.version ? ` (${pack.syllabus.version})` : ''}, {t('checkedOn', { d: new Date(pack.syllabus.checked + 'T12:00:00').toLocaleDateString(ui === 'en' ? undefined : ui, { day: 'numeric', month: 'short', year: 'numeric' }) })} {t('original', { body: pack.syllabus.body })}
          </p>
        )}
        <div className="mt-6 overflow-hidden rounded-2xl border border-line bg-surface">
          {pack.sections.map((s, i) => (
            <div key={s.id} className="flex flex-wrap items-center gap-x-4 gap-y-1 border-b border-line px-4 py-3 last:border-0">
              <span className="num w-5 text-muted">{i + 1}</span>
              <span className="flex-1 font-medium">{s.title}</span>
              <span className="num text-sm text-muted">{t('nQuestions', { n: s.questions.length })}</span>
              <span className="num text-sm text-muted">{t('minutes', { n: s.minutes })}</span>
              <Chip>{t(`calc_${s.calculator}`)}</Chip>
            </div>
          ))}
        </div>
        <ul className="mt-5 space-y-1.5 text-sm text-muted">
          <li>{t('rule1')}</li>
          <li>{t('rule2')}</li>
          <li>{t('rule3')}</li>
        </ul>
        {pack.instructions && <div lang={pack.language} className="prose-exam mt-6 !text-[15px]" dangerouslySetInnerHTML={{ __html: renderMarkdown(pack.instructions) }} />}
        <p className="mt-6 text-xs text-muted">
          {t('byLine', { a: pack.authors.map((a) => a.name).join(', '), l: pack.license, v: pack.version })}
        </p>
      </div>
      <div>
        <Card className="sticky top-20 p-6">
          <p className="num text-3xl font-semibold">{t('minutes', { n: minutes })}</p>
          <p className="text-sm text-muted">{pack.sections.length === 1 ? t('inOneSection', { q: qs.length }) : t('inSections', { q: qs.length, s: pack.sections.length })}</p>
          <ul className="mt-4 flex flex-wrap gap-1.5">{types.map((ty) => <Chip key={ty}>{t(`type_${ty}`)}</Chip>)}</ul>
          <div className="mt-6 border-t border-line pt-5">
            <SittingOptions value={sitting} onChange={setSitting} assigned={!!assignment} minutes={minutes} t={t} />
            <div className="mt-3 flex items-center justify-between gap-2 text-sm">
              <span className="text-muted">{t('displayRow')}</span>
              <DisplayButton className="-mr-3 !text-ink underline-offset-2 hover:underline" />
            </div>
          </div>
          <div className="mt-6 space-y-3">
            <Field label={t('yourName')} hint={assignment ? t('teacherSees') : t('nameHint')}>
              <input className={inputCls} value={name} onChange={(e) => setName(e.target.value)} autoComplete="name" />
            </Field>
            <Button variant="primary" size="lg" className="w-full" onClick={start} disabled={!!assignment && !name.trim()}>
              {sitting.mode === 'practice' && !assignment ? t('startPractising') : t('startExam')}
            </Button>
            {resume && (
              <LinkButton to={href('exam', resume)} className="w-full">{t('continueAttempt')}</LinkButton>
            )}
          </div>
        </Card>
      </div>
    </div>
    </UiLangContext.Provider>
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
