import { useMemo, useRef, useState } from 'react';
import { languageName, useCatalog } from '../library/catalog';
import { fromShareCode, PackError, readFile, shareCode, type Loaded } from '../lib/files';
import { go, href } from '../lib/router';
import { getAttempt, saveAttempt, savePack } from '../store/db';
import { Button, Card, Chip, Empty, inputCls, Page, Skeleton } from '../ui/kit';

const TYPE_SHORT: Record<string, string> = { choice: 'MCQ', numeric: 'Numeric', text: 'Short answer', math: 'Equations', long: 'Writing', code: 'Python' };

/** Route anything a person opens to the right place. */
export async function openLoaded(l: Loaded) {
  if (l.kind === 'pack') {
    await savePack(l.pack, 'imported');
    go('pack', l.pack.id);
  } else if (l.kind === 'assignment') {
    go('s', shareCode(l.assignment));
  } else {
    // A result: either a teacher returning a marked copy, or moving between devices.
    const incoming = l.result.attempt;
    const local = await getAttempt(incoming.id);
    await saveAttempt(local ? { ...local, marks: { ...local.marks, ...incoming.marks } } : incoming);
    go('results', incoming.id);
  }
}

function OpenPanel() {
  const file = useRef<HTMLInputElement>(null);
  const [code, setCode] = useState('');
  const [err, setErr] = useState<{ msg: string; problems?: string[] } | null>(null);
  const handle = async (p: Promise<Loaded> | Loaded) => {
    setErr(null);
    try {
      await openLoaded(await p);
    } catch (e) {
      setErr({ msg: (e as Error).message, problems: e instanceof PackError ? e.problems : undefined });
    }
  };
  return (
    <Card className="p-5">
      <p className="font-semibold">Open a pack, assignment or result</p>
      <p className="mt-1 text-sm text-muted">From a file your teacher sent, or a code or link someone shared.</p>
      <div className="mt-4 flex flex-wrap gap-2">
        <input ref={file} type="file" accept=".json,application/json" hidden onChange={(e) => e.target.files?.[0] && handle(readFile(e.target.files[0]))} />
        <Button onClick={() => file.current?.click()}>Choose a file</Button>
        <form
          className="flex min-w-0 flex-1 gap-2"
          onSubmit={(e) => {
            e.preventDefault();
            const c = code.includes('#/s/') ? code.split('#/s/')[1] : code;
            if (c.trim()) handle(Promise.resolve().then(() => fromShareCode(c)));
          }}
        >
          <input className={`${inputCls} min-w-0 flex-1`} placeholder="Paste a link or code" value={code} onChange={(e) => setCode(e.target.value)} aria-label="Link or code" />
          <Button type="submit" disabled={!code.trim()}>Open</Button>
        </form>
      </div>
      {err && (
        <div className="mt-3 rounded-lg tint-bad px-3 py-2 text-sm" role="alert">
          <p className="font-medium">{err.msg}</p>
          {err.problems && (
            <ul className="mt-1 list-disc pl-5 font-mono text-xs">
              {err.problems.slice(0, 8).map((p) => <li key={p}>{p}</li>)}
            </ul>
          )}
        </div>
      )}
    </Card>
  );
}

export function Library() {
  const { entries } = useCatalog();
  const [q, setQ] = useState('');
  const [subject, setSubject] = useState('');
  const [lang, setLang] = useState('');
  const subjects = useMemo(() => [...new Set((entries ?? []).map((e) => e.subject))].sort(), [entries]);
  const langs = useMemo(() => [...new Set((entries ?? []).map((e) => e.language))].sort(), [entries]);
  const shown = (entries ?? []).filter((e) => {
    if (subject && e.subject !== subject) return false;
    if (lang && e.language !== lang) return false;
    const s = q.trim().toLowerCase();
    return !s || [e.title, e.subject, e.level, e.description ?? '', ...e.tags].some((x) => x.toLowerCase().includes(s));
  });
  const select = `${inputCls} w-auto pr-8`;
  return (
    <Page wide>
      <h1 className="font-display text-4xl font-semibold tracking-tight">Library</h1>
      <p className="mt-2 max-w-2xl text-muted">Original practice packs written by teachers and students. Pick one, enter your name, and the clock starts when you're ready.</p>
      <div className="mt-8"><OpenPanel /></div>
      <div className="mt-8 flex flex-wrap gap-2">
        <input className={`${inputCls} min-w-56 flex-1`} placeholder="Search packs" value={q} onChange={(e) => setQ(e.target.value)} aria-label="Search packs" />
        <select className={select} value={subject} onChange={(e) => setSubject(e.target.value)} aria-label="Subject">
          <option value="">All subjects</option>
          {subjects.map((s) => <option key={s}>{s}</option>)}
        </select>
        <select className={select} value={lang} onChange={(e) => setLang(e.target.value)} aria-label="Language">
          <option value="">All languages</option>
          {langs.map((l) => <option key={l} value={l}>{languageName(l)}</option>)}
        </select>
      </div>
      <div className="mt-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {entries === null && [0, 1, 2, 3, 4, 5].map((i) => <Skeleton key={i} className="h-48" />)}
        {shown.map((e) => (
          <a key={e.id} href={href('pack', e.id)} className="group flex flex-col rounded-2xl border border-line bg-surface p-5 transition-colors duration-100 hover:border-[color-mix(in_srgb,var(--accent)_45%,var(--line))] active:scale-[0.99]">
            <div className="flex flex-wrap gap-1.5">
              <Chip tone="accent">{e.subject}</Chip>
              <Chip>{languageName(e.language)}</Chip>
              {e.source === 'local' && <Chip tone="flag">On this device</Chip>}
            </div>
            <p className="mt-3 font-display text-lg font-semibold leading-snug group-hover:underline">{e.title}</p>
            <p className="mt-1 text-sm text-muted">{e.level}</p>
            {e.description && <p className="mt-2 line-clamp-2 text-sm text-muted">{e.description}</p>}
            <div className="mt-auto flex flex-wrap items-center gap-x-3 gap-y-1 pt-4 text-xs text-muted">
              <span className="num">{e.minutes} min</span>
              <span className="num">{e.questions} questions</span>
              <span>{e.types.map((t) => TYPE_SHORT[t]).join(' · ')}</span>
            </div>
          </a>
        ))}
      </div>
      {entries && shown.length === 0 && <div className="mt-6"><Empty title="No packs match.">Try another subject or language, or write one in the <a className="underline" href={href('teach')}>pack editor</a>.</Empty></div>}
      <p className="mt-10 text-sm text-muted">
        Want your pack here? Packs live in the <a className="underline" href="https://github.com/manavpurswani/exam-player/tree/main/packs">packs folder</a> on GitHub. Open a pull request with your JSON file; a check validates it automatically.
      </p>
    </Page>
  );
}
