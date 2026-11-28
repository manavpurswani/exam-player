import { useEffect, useState } from 'react';
import { createAttempt } from '../pack/attempt';
import type { AssignmentMeta, Pack } from '../pack/types';
import { loadPack, languageName } from '../library/catalog';
import { renderMarkdown } from '../lib/md';
import { go, href } from '../lib/router';
import { listAttempts, saveAttempt } from '../store/db';
import { Button, Card, Chip, Empty, Field, inputCls, LinkButton, Page, Skeleton } from '../ui/kit';

const CALC: Record<string, string> = { none: 'No calculator', basic: 'Basic calculator', scientific: 'Scientific calculator', graphing: 'Graphing calculator' };
const TYPE: Record<string, string> = { choice: 'Multiple choice', numeric: 'Numeric answer', text: 'Short answer', math: 'Equation editor', long: 'Extended writing', code: 'Python code' };

export function PackOverview({ pack, assignment }: { pack: Pack; assignment?: AssignmentMeta }) {
  const [name, setName] = useState(() => {
    try {
      return localStorage.getItem('ep-name') ?? '';
    } catch {
      return '';
    }
  });
  const [resume, setResume] = useState<string | null>(null);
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
    const a = createAttempt(pack, n, assignment);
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
          <Chip tone="accent">{pack.subject}</Chip>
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
          <ul className="mt-5 space-y-2 text-sm text-muted">
            <li>The timer runs per section. Once a section ends you can't go back to it.</li>
            <li>Answers save on this device as you go. If the page closes, the clock pauses and you can continue.</li>
            <li>Mark questions for review, cross out choices, highlight text.</li>
          </ul>
          <div className="mt-6 space-y-3">
            <Field label="Your name" hint={assignment ? 'Your teacher sees this on your result.' : 'Shown on your results. Stays on this device.'}>
              <input className={inputCls} value={name} onChange={(e) => setName(e.target.value)} autoComplete="name" />
            </Field>
            <Button variant="primary" size="lg" className="w-full" onClick={start} disabled={!!assignment && !name.trim()}>
              Start the exam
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
