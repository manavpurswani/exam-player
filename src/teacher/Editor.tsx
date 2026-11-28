import { useEffect, useMemo, useState } from 'react';
import { createAttempt, newId } from '../pack/attempt';
import { rubricMax } from '../pack/marking';
import type { Calculator, Pack, Question, QuestionType, RubricCriterion, Section } from '../pack/types';
import { validatePack } from '../pack/validate.js';
import { loadPack } from '../library/catalog';
import { downloadJson, readFile, shareLink, slug } from '../lib/files';
import { renderMarkdown } from '../lib/md';
import { href } from '../lib/router';
import { saveAttempt, savePack } from '../store/db';
import { Button, Chip, Field, inputCls, Page, Skeleton, textareaCls } from '../ui/kit';
import { LETTERS } from '../exam/icons';

const TYPES: [QuestionType, string][] = [
  ['choice', 'Multiple choice'],
  ['numeric', 'Numeric'],
  ['text', 'Short text'],
  ['math', 'Equation'],
  ['long', 'Extended writing or proof'],
  ['code', 'Python code'],
];

function blankQuestion(type: QuestionType): Question {
  const id = newId('q');
  switch (type) {
    case 'choice':
      return { id, type, prompt: '', points: 1, options: ['a', 'b', 'c', 'd'].map((o) => ({ id: o, text: '' })), answer: ['a'] };
    case 'numeric':
      return { id, type, prompt: '', points: 1, answer: 0 };
    case 'text':
      return { id, type, prompt: '', points: 1, accept: [''] };
    case 'math':
      return { id, type, prompt: '', points: 1, accept: [''] };
    case 'long':
      return {
        id,
        type,
        prompt: '',
        points: 4,
        rubric: [
          { id: 'c1', title: 'Argument', levels: [{ points: 0, descriptor: 'No relevant argument' }, { points: 1, descriptor: 'Some relevant points' }, { points: 2, descriptor: 'Clear, supported argument' }] },
          { id: 'c2', title: 'Evidence', levels: [{ points: 0, descriptor: 'No evidence' }, { points: 1, descriptor: 'Some evidence, loosely linked' }, { points: 2, descriptor: 'Precise evidence, explained' }] },
        ],
      };
    case 'code':
      return { id, type, language: 'python', prompt: '', points: 3, starter: 'def solve(x):\n    pass\n', tests: [{ name: 'example', code: 'assert solve(1) == 1' }] };
  }
}

function blankPack(): Pack {
  return {
    schema: 'exam-pack/1',
    id: `my.${newId()}`,
    title: 'Untitled pack',
    subject: '',
    level: '',
    language: 'en',
    version: '1.0.0',
    authors: [{ name: '' }],
    license: 'CC-BY-SA-4.0',
    sections: [{ id: 's1', title: 'Section 1', minutes: 20, calculator: 'none', questions: [blankQuestion('choice')] }],
  };
}

function Preview({ md }: { md: string }) {
  const html = useMemo(() => renderMarkdown(md || '*Preview appears here*'), [md]);
  return <div className="prose-exam rounded-lg border border-dashed border-line bg-ground px-3 py-2 !text-[15px]" dangerouslySetInnerHTML={{ __html: html }} />;
}

function MdField({ label, value, onChange, rows = 4, hint }: { label: string; value: string; onChange: (v: string) => void; rows?: number; hint?: string }) {
  return (
    <div>
      <Field label={label} hint={hint ?? 'Markdown. Maths in $…$ or $$…$$.'}>
        <textarea className={`${textareaCls} font-mono text-[13px]`} rows={rows} value={value} onChange={(e) => onChange(e.target.value)} />
      </Field>
      {value && <div className="mt-2"><Preview md={value} /></div>}
    </div>
  );
}

function RubricEditor({ rubric, onChange }: { rubric: RubricCriterion[]; onChange: (r: RubricCriterion[]) => void }) {
  const set = (i: number, c: RubricCriterion) => onChange(rubric.map((x, j) => (j === i ? c : x)));
  return (
    <div className="space-y-3">
      {rubric.map((c, i) => (
        <div key={i} className="rounded-xl border border-line p-3">
          <div className="flex gap-2">
            <input className={inputCls} value={c.title} onChange={(e) => set(i, { ...c, title: e.target.value })} placeholder="Criterion" aria-label="Criterion title" />
            <Button size="sm" variant="ghost" onClick={() => onChange(rubric.filter((_, j) => j !== i))}>Remove</Button>
          </div>
          <div className="mt-2 space-y-1.5">
            {c.levels.map((l, li) => (
              <div key={li} className="flex gap-2">
                <input type="number" className={`${inputCls} w-20 num`} value={l.points} onChange={(e) => set(i, { ...c, levels: c.levels.map((x, k) => (k === li ? { ...x, points: Number(e.target.value) } : x)) })} aria-label="Points" />
                <input className={inputCls} value={l.descriptor} onChange={(e) => set(i, { ...c, levels: c.levels.map((x, k) => (k === li ? { ...x, descriptor: e.target.value } : x)) })} placeholder="What earns these points" aria-label="Descriptor" />
                <button type="button" className="px-2 text-sm text-muted hover:text-bad" onClick={() => set(i, { ...c, levels: c.levels.filter((_, k) => k !== li) })} aria-label="Remove level">×</button>
              </div>
            ))}
            <Button size="sm" variant="ghost" onClick={() => set(i, { ...c, levels: [...c.levels, { points: (c.levels.at(-1)?.points ?? -1) + 1, descriptor: '' }] })}>+ Level</Button>
          </div>
        </div>
      ))}
      <Button size="sm" onClick={() => onChange([...rubric, { id: `c${rubric.length + 1}-${newId().slice(0, 4)}`, title: '', levels: [{ points: 0, descriptor: '' }, { points: 1, descriptor: '' }] }])}>+ Criterion</Button>
    </div>
  );
}

function QuestionForm({ q, pack, onChange }: { q: Question; pack: Pack; onChange: (q: Question) => void }) {
  const lines = (xs: string[]) => xs.join('\n');
  const unlines = (s: string) => s.split('\n');
  return (
    <div className="space-y-5">
      <div className="flex flex-wrap gap-3">
        <Field label="Type">
          <select
            className={inputCls}
            value={q.type}
            onChange={(e) => {
              const n = blankQuestion(e.target.value as QuestionType);
              onChange({ ...n, id: q.id, prompt: q.prompt, stimulus: q.stimulus, explanation: q.explanation } as Question);
            }}
          >
            {TYPES.map(([t, l]) => <option key={t} value={t}>{l}</option>)}
          </select>
        </Field>
        <Field label="Points" hint={q.type === 'long' ? 'Set by the rubric' : undefined}>
          <input type="number" min={0} className={`${inputCls} w-24 num`} value={q.points} disabled={q.type === 'long'} onChange={(e) => onChange({ ...q, points: Number(e.target.value) })} />
        </Field>
        {(pack.stimuli?.length ?? 0) > 0 && (
          <Field label="Source shown beside it">
            <select className={inputCls} value={q.stimulus ?? ''} onChange={(e) => onChange({ ...q, stimulus: e.target.value || undefined })}>
              <option value="">None</option>
              {pack.stimuli!.map((s) => <option key={s.id} value={s.id}>{s.title || s.id}</option>)}
            </select>
          </Field>
        )}
      </div>
      <MdField label="Question" value={q.prompt} onChange={(prompt) => onChange({ ...q, prompt })} />

      {q.type === 'choice' && (
        <div>
          <p className="mb-1.5 text-sm font-medium">Options <span className="font-normal text-muted">(tick the correct one{q.multiple ? 's' : ''})</span></p>
          <div className="space-y-1.5">
            {q.options.map((o, i) => (
              <div key={o.id} className="flex items-center gap-2">
                <input
                  type={q.multiple ? 'checkbox' : 'radio'}
                  name={`ans-${q.id}`}
                  checked={q.answer.includes(o.id)}
                  onChange={() => onChange({ ...q, answer: q.multiple ? (q.answer.includes(o.id) ? q.answer.filter((a) => a !== o.id) : [...q.answer, o.id]) : [o.id] })}
                  aria-label={`Option ${LETTERS[i]} is correct`}
                  className="h-4 w-4 accent-[var(--accent)]"
                />
                <span className="num w-4 text-sm font-semibold">{LETTERS[i]}</span>
                <input className={inputCls} value={o.text} onChange={(e) => onChange({ ...q, options: q.options.map((x) => (x.id === o.id ? { ...x, text: e.target.value } : x)) })} aria-label={`Option ${LETTERS[i]}`} />
                <button type="button" disabled={q.options.length <= 2} className="px-2 text-muted hover:text-bad disabled:opacity-30" onClick={() => onChange({ ...q, options: q.options.filter((x) => x.id !== o.id), answer: q.answer.filter((a) => a !== o.id) })} aria-label={`Remove option ${LETTERS[i]}`}>×</button>
              </div>
            ))}
          </div>
          <div className="mt-2 flex items-center gap-4">
            <Button size="sm" variant="ghost" disabled={q.options.length >= 8} onClick={() => onChange({ ...q, options: [...q.options, { id: newId('o').slice(0, 6), text: '' }] })}>+ Option</Button>
            <label className="flex items-center gap-2 text-sm"><input type="checkbox" checked={!!q.multiple} onChange={(e) => onChange({ ...q, multiple: e.target.checked || undefined, answer: e.target.checked ? q.answer : q.answer.slice(0, 1) })} /> More than one correct</label>
          </div>
        </div>
      )}
      {q.type === 'numeric' && (
        <div className="flex flex-wrap gap-3">
          <Field label="Answer"><input type="number" step="any" className={`${inputCls} w-36 num`} value={q.answer} onChange={(e) => onChange({ ...q, answer: Number(e.target.value) })} /></Field>
          <Field label="Tolerance (±)"><input type="number" step="any" min={0} className={`${inputCls} w-28 num`} value={q.tolerance ?? 0} onChange={(e) => onChange({ ...q, tolerance: Number(e.target.value) || undefined })} /></Field>
          <Field label="Unit (optional)"><input className={`${inputCls} w-28`} value={q.unit ?? ''} onChange={(e) => onChange({ ...q, unit: e.target.value || undefined })} /></Field>
        </div>
      )}
      {q.type === 'text' && (
        <div>
          <Field label="Accepted answers" hint="One per line. Spacing, a final full stop and (unless ticked) capitals are ignored.">
            <textarea className={textareaCls} rows={3} value={lines(q.accept)} onChange={(e) => onChange({ ...q, accept: unlines(e.target.value) })} />
          </Field>
          <label className="mt-2 flex items-center gap-2 text-sm"><input type="checkbox" checked={!!q.caseSensitive} onChange={(e) => onChange({ ...q, caseSensitive: e.target.checked || undefined })} /> Capitals matter</label>
        </div>
      )}
      {q.type === 'math' && (
        <div>
          <Field label="Accepted answers (LaTeX)" hint="One per line. Equivalent expressions are accepted automatically, so 2(x+1) also matches 2x+2.">
            <textarea className={`${textareaCls} font-mono text-[13px]`} rows={2} value={lines(q.accept)} onChange={(e) => onChange({ ...q, accept: unlines(e.target.value) })} />
          </Field>
          {q.accept[0] && <div className="mt-2"><Preview md={`$${q.accept[0]}$`} /></div>}
          <Field label="Variables" hint="Comma separated. Default x.">
            <input className={`${inputCls} w-40`} value={(q.variables ?? ['x']).join(', ')} onChange={(e) => onChange({ ...q, variables: e.target.value.split(',').map((v) => v.trim()).filter(Boolean) })} />
          </Field>
        </div>
      )}
      {q.type === 'long' && (
        <>
          <div>
            <p className="mb-1.5 text-sm font-medium">Rubric <span className="num font-normal text-muted">(out of {rubricMax(q.rubric)})</span></p>
            <RubricEditor rubric={q.rubric} onChange={(rubric) => onChange({ ...q, rubric, points: rubric.length ? rubricMax(rubric) : 0 })} />
          </div>
          <MdField label="Model answer (shown after marking)" value={q.modelAnswer ?? ''} onChange={(v) => onChange({ ...q, modelAnswer: v || undefined })} />
          <Field label="Word limit (optional)"><input type="number" min={0} className={`${inputCls} w-28 num`} value={q.wordLimit ?? ''} onChange={(e) => onChange({ ...q, wordLimit: Number(e.target.value) || undefined })} /></Field>
          <label className="flex items-center gap-2 text-sm"><input type="checkbox" checked={!!q.math} onChange={(e) => onChange({ ...q, math: e.target.checked || undefined })} /> Answers include maths (proofs, worked solutions): students get an equation inserter and a typeset preview</label>
        </>
      )}
      {q.type === 'code' && (
        <>
          <Field label="Starter code">
            <textarea className={`${textareaCls} font-mono text-[13px]`} rows={5} value={q.starter ?? ''} onChange={(e) => onChange({ ...q, starter: e.target.value })} />
          </Field>
          <div>
            <p className="mb-1.5 text-sm font-medium">Checks <span className="font-normal text-muted">(Python run after the student's code; a check passes if it doesn't raise)</span></p>
            <div className="space-y-2">
              {q.tests.map((t, i) => (
                <div key={i} className="rounded-xl border border-line p-3">
                  <div className="flex flex-wrap items-center gap-2">
                    <input className={`${inputCls} flex-1`} value={t.name} placeholder="What it checks" onChange={(e) => onChange({ ...q, tests: q.tests.map((x, j) => (j === i ? { ...x, name: e.target.value } : x)) })} aria-label="Check name" />
                    <label className="flex items-center gap-1.5 text-sm"><input type="checkbox" checked={!!t.hidden} onChange={(e) => onChange({ ...q, tests: q.tests.map((x, j) => (j === i ? { ...x, hidden: e.target.checked || undefined } : x)) })} /> Hidden</label>
                    <Button size="sm" variant="ghost" disabled={q.tests.length <= 1} onClick={() => onChange({ ...q, tests: q.tests.filter((_, j) => j !== i) })}>Remove</Button>
                  </div>
                  <textarea className={`${textareaCls} mt-2 font-mono text-[13px]`} rows={2} value={t.code} onChange={(e) => onChange({ ...q, tests: q.tests.map((x, j) => (j === i ? { ...x, code: e.target.value } : x)) })} aria-label="Check code" />
                </div>
              ))}
            </div>
            <Button size="sm" className="mt-2" onClick={() => onChange({ ...q, tests: [...q.tests, { name: '', code: 'assert ' }] })}>+ Check</Button>
          </div>
        </>
      )}
      <MdField label="Explanation (shown with the mark scheme)" value={q.explanation ?? ''} onChange={(v) => onChange({ ...q, explanation: v || undefined })} rows={3} />
    </div>
  );
}

type Sel = { kind: 'pack' } | { kind: 'stimuli' } | { kind: 'section'; s: number } | { kind: 'q'; s: number; q: number };

export function Editor({ id }: { id: string }) {
  const [pack, setPack] = useState<Pack | null>(null);
  const [sel, setSel] = useState<Sel>({ kind: 'pack' });
  const [saved, setSaved] = useState(true);
  const [json, setJson] = useState<string | null>(null);
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    if (id === 'new') setPack(blankPack());
    else loadPack(id).then((p) => setPack(p ? structuredClone(p) : blankPack()));
  }, [id]);

  // Autosave to this device a moment after each edit.
  useEffect(() => {
    if (!pack || saved) return;
    const t = setTimeout(() => {
      savePack(pack, 'authored').then(() => {
        setSaved(true);
        if (id === 'new') history.replaceState(null, '', href('teach', 'edit', pack.id));
      });
    }, 600);
    return () => clearTimeout(t);
  }, [pack, saved, id]);

  const problems = useMemo(() => (pack ? validatePack(pack) : []), [pack]);
  if (!pack) return <Page wide><Skeleton className="h-96" /></Page>;

  const update = (p: Pack) => {
    setPack(p);
    setSaved(false);
  };
  const setSection = (i: number, s: Section) => update({ ...pack, sections: pack.sections.map((x, j) => (j === i ? s : x)) });
  const setQuestion = (si: number, qi: number, q: Question) => setSection(si, { ...pack.sections[si], questions: pack.sections[si].questions.map((x, j) => (j === qi ? q : x)) });

  const preview = async () => {
    await savePack(pack, 'authored');
    const a = createAttempt(pack, 'Preview');
    await saveAttempt(a);
    window.open(href('exam', a.id), '_blank');
  };

  const navItem = (active: boolean) => `block w-full truncate rounded-md px-2.5 py-1.5 text-left text-sm ${active ? 'bg-ink text-ground' : 'hover:bg-sunk'}`;
  let n = 0;

  return (
    <Page wide>
      <div className="flex flex-wrap items-center gap-2">
        <a href={href('teach')} className="text-sm text-muted hover:text-ink">← Teach</a>
        <span className="flex-1" />
        <Chip tone={saved ? 'muted' : 'flag'}>{saved ? 'Saved on this device' : 'Saving…'}</Chip>
        {problems.length ? <Chip tone="bad">{problems.length} to fix</Chip> : <Chip tone="good">Valid pack</Chip>}
      </div>
      <h1 className="mt-2 font-display text-3xl font-semibold tracking-tight">{pack.title || 'Untitled pack'}</h1>
      <div className="mt-4 flex flex-wrap gap-2">
        <Button variant="primary" onClick={preview} disabled={problems.length > 0}>Preview as a student</Button>
        <Button onClick={() => downloadJson(`${slug(pack.title)}.json`, pack)}>Download JSON</Button>
        <Button
          disabled={problems.length > 0}
          onClick={async () => {
            await navigator.clipboard.writeText(shareLink(pack));
            setCopied(true);
            setTimeout(() => setCopied(false), 2500);
          }}
        >
          {copied ? 'Link copied' : 'Copy share link'}
        </Button>
        <Button onClick={() => setJson(json === null ? JSON.stringify(pack, null, 2) : null)}>{json === null ? 'Edit as JSON' : 'Back to the form'}</Button>
        <label className="inline-flex h-10 cursor-pointer items-center rounded-lg border border-line bg-surface px-4 text-sm font-medium hover:bg-sunk">
          Import JSON
          <input
            type="file"
            accept=".json"
            hidden
            onChange={async (e) => {
              const f = e.target.files?.[0];
              if (!f) return;
              try {
                const l = await readFile(f);
                if (l.kind === 'pack') update(l.pack);
                else if (l.kind === 'assignment') update(l.assignment.pack);
              } catch (err) {
                alert((err as Error).message);
              }
            }}
          />
        </label>
      </div>
      {problems.length > 0 && (
        <details className="mt-4 rounded-xl tint-bad px-4 py-3 text-sm">
          <summary className="cursor-pointer font-medium">What needs fixing before it can be previewed or shared</summary>
          <ul className="mt-2 list-disc space-y-0.5 pl-5 font-mono text-xs">{problems.map((p) => <li key={p}>{p}</li>)}</ul>
        </details>
      )}

      {json !== null ? (
        <div className="mt-6">
          <textarea className={`${textareaCls} h-[65vh] font-mono text-[12.5px]`} value={json} onChange={(e) => setJson(e.target.value)} spellCheck={false} aria-label="Pack JSON" />
          <Button
            variant="primary"
            className="mt-2"
            onClick={() => {
              try {
                update(JSON.parse(json));
                setJson(null);
              } catch (e) {
                alert(`That isn't valid JSON: ${(e as Error).message}`);
              }
            }}
          >
            Apply JSON
          </Button>
        </div>
      ) : (
        <div className="mt-6 grid gap-6 md:grid-cols-[240px_1fr]">
          <nav className="space-y-1 md:sticky md:top-20 md:self-start" aria-label="Pack outline">
            <button type="button" className={navItem(sel.kind === 'pack')} onClick={() => setSel({ kind: 'pack' })}>Pack details</button>
            <button type="button" className={navItem(sel.kind === 'stimuli')} onClick={() => setSel({ kind: 'stimuli' })}>Sources ({pack.stimuli?.length ?? 0})</button>
            {pack.sections.map((s, si) => (
              <div key={s.id} className="pt-2">
                <button type="button" className={`${navItem(sel.kind === 'section' && sel.s === si)} font-semibold`} onClick={() => setSel({ kind: 'section', s: si })}>{s.title || `Section ${si + 1}`}</button>
                <div className="ml-2 mt-0.5 space-y-0.5 border-l border-line pl-2">
                  {s.questions.map((q, qi) => {
                    n++;
                    return (
                      <button key={q.id} type="button" className={navItem(sel.kind === 'q' && sel.s === si && sel.q === qi)} onClick={() => setSel({ kind: 'q', s: si, q: qi })}>
                        <span className="num mr-1.5 text-muted">{n}</span>
                        {q.prompt.replace(/[#*_$`>]/g, '').slice(0, 40) || TYPES.find((t) => t[0] === q.type)![1]}
                      </button>
                    );
                  })}
                  <select
                    className="mt-1 h-8 w-full rounded-md border border-dashed border-line bg-transparent px-2 text-sm text-muted"
                    value=""
                    onChange={(e) => {
                      if (!e.target.value) return;
                      const q = blankQuestion(e.target.value as QuestionType);
                      setSection(si, { ...s, questions: [...s.questions, q] });
                      setSel({ kind: 'q', s: si, q: s.questions.length });
                    }}
                    aria-label="Add a question"
                  >
                    <option value="">+ Add question…</option>
                    {TYPES.map(([t, l]) => <option key={t} value={t}>{l}</option>)}
                  </select>
                </div>
              </div>
            ))}
            <Button
              size="sm"
              variant="ghost"
              className="mt-2"
              onClick={() => {
                update({ ...pack, sections: [...pack.sections, { id: `s${pack.sections.length + 1}-${newId().slice(0, 4)}`, title: `Section ${pack.sections.length + 1}`, minutes: 20, calculator: 'none', questions: [blankQuestion('choice')] }] });
                setSel({ kind: 'section', s: pack.sections.length });
              }}
            >
              + Section
            </Button>
          </nav>

          <div className="min-w-0 rounded-2xl border border-line bg-surface p-5 sm:p-6">
            {sel.kind === 'pack' && (
              <div className="grid gap-4 sm:grid-cols-2">
                <Field label="Title"><input className={inputCls} value={pack.title} onChange={(e) => update({ ...pack, title: e.target.value })} /></Field>
                <Field label="Subject" hint="e.g. Mathematics, Chemistry, Computer Science"><input className={inputCls} value={pack.subject} onChange={(e) => update({ ...pack, subject: e.target.value })} /></Field>
                <Field label="Level" hint="e.g. Higher, Grade 11, College-level"><input className={inputCls} value={pack.level} onChange={(e) => update({ ...pack, level: e.target.value })} /></Field>
                <Field label="Language" hint="A language code: en, es, pt-BR, fr…"><input className={inputCls} value={pack.language} onChange={(e) => update({ ...pack, language: e.target.value })} /></Field>
                <Field label="Author"><input className={inputCls} value={pack.authors[0]?.name ?? ''} onChange={(e) => update({ ...pack, authors: [{ ...pack.authors[0], name: e.target.value }, ...pack.authors.slice(1)] })} /></Field>
                <Field label="Licence" hint="CC-BY-SA-4.0 lets anyone reuse and adapt it with credit.">
                  <select className={inputCls} value={pack.license} onChange={(e) => update({ ...pack, license: e.target.value })}>
                    {['CC-BY-SA-4.0', 'CC-BY-4.0', 'CC0-1.0', 'CC-BY-NC-SA-4.0'].map((l) => <option key={l}>{l}</option>)}
                  </select>
                </Field>
                <Field label="Pack id" hint="Unique. Lowercase letters, digits, dots and dashes."><input className={`${inputCls} font-mono text-sm`} value={pack.id} onChange={(e) => update({ ...pack, id: e.target.value })} /></Field>
                <Field label="Version"><input className={`${inputCls} num`} value={pack.version} onChange={(e) => update({ ...pack, version: e.target.value })} /></Field>
                <div className="sm:col-span-2"><MdField label="Description" value={pack.description ?? ''} onChange={(v) => update({ ...pack, description: v || undefined })} rows={2} /></div>
                <div className="sm:col-span-2"><MdField label="Instructions on the start screen" value={pack.instructions ?? ''} onChange={(v) => update({ ...pack, instructions: v || undefined })} rows={3} /></div>
              </div>
            )}
            {sel.kind === 'stimuli' && (
              <div className="space-y-5">
                <p className="text-sm text-muted">Sources are passages, data or code shown beside a question in split view. Several questions can share one.</p>
                {(pack.stimuli ?? []).map((s, i) => (
                  <div key={i} className="space-y-3 rounded-xl border border-line p-4">
                    <div className="flex gap-2">
                      <input className={inputCls} value={s.title ?? ''} placeholder="Title (optional)" onChange={(e) => update({ ...pack, stimuli: pack.stimuli!.map((x, j) => (j === i ? { ...x, title: e.target.value || undefined } : x)) })} aria-label="Source title" />
                      <Button size="sm" variant="ghost" onClick={() => update({ ...pack, stimuli: pack.stimuli!.filter((_, j) => j !== i), sections: pack.sections.map((sec) => ({ ...sec, questions: sec.questions.map((q) => (q.stimulus === s.id ? { ...q, stimulus: undefined } : q)) })) })}>Remove</Button>
                    </div>
                    <MdField label="Text" rows={8} value={s.body} onChange={(body) => update({ ...pack, stimuli: pack.stimuli!.map((x, j) => (j === i ? { ...x, body } : x)) })} />
                  </div>
                ))}
                <Button onClick={() => update({ ...pack, stimuli: [...(pack.stimuli ?? []), { id: newId('src'), body: '' }] })}>+ Source</Button>
              </div>
            )}
            {sel.kind === 'section' && pack.sections[sel.s] && (() => {
              const s = pack.sections[sel.s];
              return (
                <div className="grid gap-4 sm:grid-cols-2">
                  <Field label="Section title"><input className={inputCls} value={s.title} onChange={(e) => setSection(sel.s, { ...s, title: e.target.value })} /></Field>
                  <Field label="Minutes"><input type="number" min={1} max={600} className={`${inputCls} num`} value={s.minutes} onChange={(e) => setSection(sel.s, { ...s, minutes: Number(e.target.value) })} /></Field>
                  <Field label="Calculator">
                    <select className={inputCls} value={s.calculator} onChange={(e) => setSection(sel.s, { ...s, calculator: e.target.value as Calculator })}>
                      <option value="none">None allowed</option>
                      <option value="basic">Basic</option>
                      <option value="scientific">Scientific</option>
                      <option value="graphing">Graphing</option>
                    </select>
                  </Field>
                  <div className="sm:col-span-2"><MdField label="Directions" value={s.instructions ?? ''} onChange={(v) => setSection(sel.s, { ...s, instructions: v || undefined })} /></div>
                  <div className="sm:col-span-2"><MdField label="Reference sheet (formulas, constants)" value={s.reference ?? ''} onChange={(v) => setSection(sel.s, { ...s, reference: v || undefined })} /></div>
                  <div className="sm:col-span-2">
                    <Button variant="danger" size="sm" disabled={pack.sections.length <= 1} onClick={() => { update({ ...pack, sections: pack.sections.filter((_, j) => j !== sel.s) }); setSel({ kind: 'pack' }); }}>Delete section</Button>
                  </div>
                </div>
              );
            })()}
            {sel.kind === 'q' && pack.sections[sel.s]?.questions[sel.q] && (
              <div>
                <QuestionForm q={pack.sections[sel.s].questions[sel.q]} pack={pack} onChange={(q) => setQuestion(sel.s, sel.q, q)} />
                <div className="mt-6 flex flex-wrap gap-2 border-t border-line pt-4">
                  <Button size="sm" disabled={sel.q === 0} onClick={() => { const qs = [...pack.sections[sel.s].questions]; [qs[sel.q - 1], qs[sel.q]] = [qs[sel.q], qs[sel.q - 1]]; setSection(sel.s, { ...pack.sections[sel.s], questions: qs }); setSel({ ...sel, q: sel.q - 1 }); }}>Move up</Button>
                  <Button size="sm" disabled={sel.q === pack.sections[sel.s].questions.length - 1} onClick={() => { const qs = [...pack.sections[sel.s].questions]; [qs[sel.q + 1], qs[sel.q]] = [qs[sel.q], qs[sel.q + 1]]; setSection(sel.s, { ...pack.sections[sel.s], questions: qs }); setSel({ ...sel, q: sel.q + 1 }); }}>Move down</Button>
                  <Button size="sm" onClick={() => { const qs = [...pack.sections[sel.s].questions]; qs.splice(sel.q + 1, 0, { ...structuredClone(qs[sel.q]), id: newId('q') }); setSection(sel.s, { ...pack.sections[sel.s], questions: qs }); setSel({ ...sel, q: sel.q + 1 }); }}>Duplicate</Button>
                  <span className="flex-1" />
                  <Button size="sm" variant="danger" disabled={pack.sections[sel.s].questions.length <= 1} onClick={() => { setSection(sel.s, { ...pack.sections[sel.s], questions: pack.sections[sel.s].questions.filter((_, j) => j !== sel.q) }); setSel({ kind: 'section', s: sel.s }); }}>Delete question</Button>
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </Page>
  );
}
