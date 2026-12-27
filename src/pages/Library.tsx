import { useEffect, useMemo, useRef, useState } from 'react';
import { languageName, useCatalog, type CatalogEntry } from '../library/catalog';
import type { Stage } from '../pack/types';
import { fromShareCode, PackError, readFile, shareCode, type Loaded } from '../lib/files';
import { go, href, query } from '../lib/router';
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

const STAGES: [Stage | '', string][] = [
  ['', 'Everything'],
  ['secondary', 'School'],
  ['admissions', 'Admissions tests'],
  ['university', 'University'],
  ['graduate', 'Postgraduate'],
];

/** Groups appear in this order; anything else follows alphabetically. */
const ORDER = ['AP', 'IB Diploma', 'A-level', 'GCSE', 'SAT', 'ACT', 'Abitur', 'Baccalauréat', 'CBSE', 'JEE Main', 'NEET', 'Gaokao', 'PAU (Spain)', 'ENEM', 'Argentina', 'University', 'GRE', 'GMAT', 'LSAT', 'MCAT', 'Graduate'];
const rank = (c: string) => (ORDER.indexOf(c) === -1 ? 999 : ORDER.indexOf(c));
const groupOf = (e: CatalogEntry) => e.curriculum ?? (e.source === 'local' ? 'On this device' : 'General');

function setQuery(params: Record<string, string>) {
  const q = new URLSearchParams(Object.entries(params).filter(([, v]) => v));
  const base = window.location.hash.split('?')[0];
  history.replaceState(null, '', `${base}${q.toString() ? `?${q}` : ''}`);
}

function PackCard({ e }: { e: CatalogEntry }) {
  return (
    <a href={href('pack', e.id)} className="group flex flex-col rounded-2xl border border-line bg-surface p-5 transition-colors duration-100 hover:border-[color-mix(in_srgb,var(--accent)_45%,var(--line))] active:scale-[0.99]">
      <div className="flex flex-wrap gap-1.5">
        <Chip tone="accent">{e.subject}</Chip>
        {e.language !== 'en' && <Chip>{languageName(e.language)}</Chip>}
        {e.source === 'local' && <Chip tone="flag">On this device</Chip>}
      </div>
      <p lang={e.language} className="mt-3 font-display text-lg font-semibold leading-snug group-hover:underline">{e.title}</p>
      <p lang={e.language} className="mt-1 text-sm text-muted">{e.level}</p>
      {e.description && <p lang={e.language} className="mt-2 line-clamp-2 text-sm text-muted">{e.description}</p>}
      <div className="mt-auto flex flex-wrap items-center gap-x-3 gap-y-1 pt-4 text-xs text-muted">
        <span className="num">{e.minutes} min</span>
        <span className="num">{e.questions} questions</span>
        <span>{e.types.map((t) => TYPE_SHORT[t]).join(' · ')}</span>
      </div>
    </a>
  );
}

export function Library() {
  const { entries } = useCatalog();
  const init = query();
  const [q, setQ] = useState(init.get('q') ?? '');
  const [stage, setStage] = useState<Stage | ''>((init.get('stage') as Stage) ?? '');
  const [cur, setCur] = useState(init.get('c') ?? '');
  const [lang, setLang] = useState(init.get('lang') ?? '');
  useEffect(() => setQuery({ q, stage, c: cur, lang }), [q, stage, cur, lang]);

  const all = entries ?? [];
  const langs = useMemo(() => [...new Set(all.map((e) => e.language))].sort(), [all]);
  const inStage = all.filter((e) => (!stage || e.stage === stage) && (!lang || e.language === lang));
  const curricula = useMemo(() => {
    const m = new Map<string, number>();
    for (const e of inStage) m.set(groupOf(e), (m.get(groupOf(e)) ?? 0) + 1);
    return [...m.entries()].sort((a, b) => rank(a[0]) - rank(b[0]) || a[0].localeCompare(b[0]));
  }, [inStage]);
  const words = q.trim().toLowerCase().split(/\s+/).filter(Boolean);
  const shown = inStage.filter((e) => {
    if (cur && groupOf(e) !== cur) return false;
    const hay = [e.title, e.subject, e.level, e.curriculum ?? '', e.description ?? '', ...e.tags].join(' ').toLowerCase();
    return words.every((w) => hay.includes(w));
  });
  const groups = useMemo(() => {
    const m = new Map<string, CatalogEntry[]>();
    for (const e of shown) m.set(groupOf(e), [...(m.get(groupOf(e)) ?? []), e]);
    return [...m.entries()].sort((a, b) => rank(a[0]) - rank(b[0]) || a[0].localeCompare(b[0]));
  }, [shown]);
  const stageCount = (st: Stage | '') => all.filter((e) => (!st || e.stage === st) && (!lang || e.language === lang)).length;
  const bodyOf = (g: string) => shown.find((e) => groupOf(e) === g && e.syllabusBody)?.syllabusBody;
  const pill = (on: boolean) => `inline-flex min-h-10 pointer-coarse:min-h-11 items-center gap-1.5 whitespace-nowrap rounded-full border px-3.5 text-sm ${on ? 'border-ink bg-ink font-medium text-ground' : 'border-line bg-surface hover:bg-sunk'}`;

  return (
    <Page wide>
      <h1 className="font-display text-4xl font-semibold tracking-tight">Library</h1>
      <p className="mt-2 max-w-2xl text-muted">Original practice exams written to public syllabuses, from school to postgraduate. Pick one, choose timed or practice, and start.</p>

      <div className="mt-8 flex flex-wrap gap-2">
        <input type="search" className={`${inputCls} h-11 min-w-56 flex-1 text-base`} placeholder="Search: subject, exam, topic" value={q} onChange={(e) => setQ(e.target.value)} aria-label="Search packs" />
        <select className={`${inputCls} h-11 !w-auto pr-8`} value={lang} onChange={(e) => setLang(e.target.value)} aria-label="Language">
          <option value="">All languages</option>
          {langs.map((l) => <option key={l} value={l}>{languageName(l)}</option>)}
        </select>
      </div>

      <nav aria-label="Stage" className="mt-5 flex flex-wrap gap-2">
        {STAGES.map(([v, l]) => (
          <button key={v} type="button" aria-pressed={stage === v} onClick={() => { setStage(v); setCur(''); }} className={pill(stage === v)}>
            {l} <span className={`num text-xs ${stage === v ? 'opacity-80' : 'text-muted'}`}>{entries ? stageCount(v) : ''}</span>
          </button>
        ))}
      </nav>
      {curricula.length > 1 && (
        <div className="-mx-4 mt-3 flex gap-1.5 overflow-x-auto px-4 [scrollbar-width:none] sm:mx-0 sm:flex-wrap sm:overflow-visible sm:px-0" role="group" aria-label="Curriculum or exam">
          <button type="button" aria-pressed={!cur} onClick={() => setCur('')} className={`min-h-9 shrink-0 whitespace-nowrap pointer-coarse:min-h-11 rounded-lg px-3 text-sm ${!cur ? 'tint-accent font-medium' : 'text-muted hover:bg-sunk hover:text-ink'}`}>All</button>
          {curricula.map(([c, n]) => (
            <button key={c} type="button" aria-pressed={cur === c} onClick={() => setCur(cur === c ? '' : c)} className={`min-h-9 shrink-0 whitespace-nowrap pointer-coarse:min-h-11 rounded-lg px-3 text-sm ${cur === c ? 'tint-accent font-medium' : 'text-muted hover:bg-sunk hover:text-ink'}`}>
              {c} <span className="num text-xs">{n}</span>
            </button>
          ))}
        </div>
      )}

      <p className="sr-only" aria-live="polite">{entries ? `${shown.length} packs shown` : ''}</p>
      {entries === null && <div className="mt-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">{[0, 1, 2, 3, 4, 5].map((i) => <Skeleton key={i} className="h-48" />)}</div>}
      {groups.map(([g, list]) => (
        <section key={g} className="mt-10" aria-labelledby={`g-${g}`}>
          <div className="mb-4 flex flex-wrap items-baseline justify-between gap-x-4 gap-y-1 border-b border-line pb-2">
            <h2 id={`g-${g}`} className="font-display text-2xl font-semibold">{g} <span className="num text-base font-normal text-muted">{list.length}</span></h2>
            {bodyOf(g) && <p className="text-xs text-muted">Written to the public syllabus. Not affiliated with or endorsed by {bodyOf(g)}.</p>}
          </div>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {list.map((e) => <PackCard key={e.id} e={e} />)}
          </div>
        </section>
      ))}
      {entries && shown.length === 0 && (
        <div className="mt-8">
          <Empty title="No packs match.">
            Try fewer words, another stage or language, or <button type="button" className="underline" onClick={() => { setQ(''); setStage(''); setCur(''); setLang(''); }}>clear every filter</button>. You can also write your own in the <a className="underline" href={href('teach')}>pack editor</a>.
          </Empty>
        </div>
      )}
      <div className="mt-14"><OpenPanel /></div>
      <p className="mt-6 text-sm text-muted">
        Want your pack here? Packs live in the <a className="underline" href="https://github.com/manavpurswani/exam-player/tree/main/packs">packs folder</a> on GitHub. Open a pull request with your JSON file; a check validates it automatically.
      </p>
    </Page>
  );
}
