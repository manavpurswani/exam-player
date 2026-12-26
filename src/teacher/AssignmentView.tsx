import { sittingSummary } from '../pack/attempt';
import { useEffect, useMemo, useRef, useState } from 'react';
import { habitPrevalence, itemStats } from '../pack/insights';
import { scoreAttempt } from '../pack/marking';
import { acceptResult } from '../pack/results';
import type { Assignment, Attempt, Mark } from '../pack/types';
import { downloadJson, downloadText, fromShareCode, readFile, shareLink, slug } from '../lib/files';
import { href } from '../lib/router';
import { deleteAssignment, listAssignments, listResults, saveResult } from '../store/db';
import { Button, Card, Chip, Empty, fmtShort, Page, Skeleton, textareaCls } from '../ui/kit';
import { QuestionReview } from '../pages/Review';
import { HABIT_COPY } from '../pages/Results';
import { LETTERS } from '../exam/icons';

function csv(rows: (string | number)[][]) {
  return rows.map((r) => r.map((c) => (/[",\n]/.test(String(c)) ? `"${String(c).replace(/"/g, '""')}"` : c)).join(',')).join('\n');
}

function ShareBox({ a }: { a: Assignment }) {
  const link = useMemo(() => shareLink(a), [a]);
  const [copied, setCopied] = useState(false);
  return (
    <Card className="p-5">
      <p className="font-semibold">Send this to your class</p>
      <p className="mt-1 text-sm text-muted">The whole exam travels inside the link, so it works without accounts or a server. You can also send the file.</p>
      <div className="mt-3 flex flex-wrap gap-2">
        <input readOnly value={link} className="h-10 min-w-0 flex-1 truncate rounded-lg border border-line bg-sunk px-3 text-sm" aria-label="Assignment link" onFocus={(e) => e.target.select()} />
        <Button
          variant="primary"
          onClick={async () => {
            await navigator.clipboard.writeText(link);
            setCopied(true);
            setTimeout(() => setCopied(false), 2500);
          }}
        >
          {copied ? 'Copied' : 'Copy link'}
        </Button>
        <Button onClick={() => downloadJson(`${slug(a.meta.className)}-${slug(a.pack.title)}.exam.json`, a)}>Download file</Button>
      </div>
      {link.length > 8000 && <p className="mt-2 text-xs text-flag">This link is long ({Math.round(link.length / 1000)}k characters). Some apps cut long links; the file always works.</p>}
    </Card>
  );
}

function AddResults({ a, onAdded }: { a: Assignment; onAdded: () => void }) {
  const input = useRef<HTMLInputElement>(null);
  const [code, setCode] = useState('');
  const [msg, setMsg] = useState<{ ok: number; problems: string[] } | null>(null);
  const [drag, setDrag] = useState(false);
  const add = async (attempts: (Attempt | Error)[]) => {
    let ok = 0;
    const problems: string[] = [];
    for (const at of attempts) {
      if (at instanceof Error) problems.push(at.message);
      else if (at.assignment?.id !== a.meta.id) problems.push(`${at.studentName}: this result is for a different assignment.`);
      else {
        const existing = (await listResults(a.meta.id)).find((r) => r.id === at.id);
        await saveResult(acceptResult(at, a, existing));
        ok++;
      }
    }
    setMsg({ ok, problems });
    onAdded();
  };
  const fromFiles = async (files: FileList | File[]) =>
    add(
      await Promise.all(
        [...files].map(async (f) => {
          try {
            const l = await readFile(f);
            return l.kind === 'result' ? l.result.attempt : new Error(`${f.name} is not a result file.`);
          } catch (e) {
            return e as Error;
          }
        }),
      ),
    );
  return (
    <Card className="p-5">
      <p className="font-semibold">Add results</p>
      <div
        onDragOver={(e) => {
          e.preventDefault();
          setDrag(true);
        }}
        onDragLeave={() => setDrag(false)}
        onDrop={(e) => {
          e.preventDefault();
          setDrag(false);
          fromFiles(e.dataTransfer.files);
        }}
        className={`mt-3 flex flex-col items-center justify-center rounded-xl border-2 border-dashed px-4 py-6 text-center text-sm ${drag ? 'border-accent tint-accent' : 'border-line text-muted'}`}
      >
        <p>Drop students' .result.json files here</p>
        <input ref={input} type="file" multiple accept=".json,application/json" hidden onChange={(e) => e.target.files && fromFiles(e.target.files)} />
        <Button size="sm" className="mt-2" onClick={() => input.current?.click()}>or choose files</Button>
      </div>
      <textarea className={`${textareaCls} mt-3 h-20 text-xs`} placeholder="…or paste result codes, one per line" value={code} onChange={(e) => setCode(e.target.value)} />
      <Button
        size="sm"
        className="mt-2"
        disabled={!code.trim()}
        onClick={async () => {
          await add(
            code
              .split(/\s+/)
              .filter(Boolean)
              .map((c) => {
                try {
                  const l = fromShareCode(c);
                  return l.kind === 'result' ? l.result.attempt : new Error('One code was not a result code.');
                } catch (e) {
                  return e as Error;
                }
              }),
          );
          setCode('');
        }}
      >
        Add codes
      </Button>
      {msg && (
        <div className="mt-3 text-sm" role="status">
          {msg.ok > 0 && <p className="text-good">Added {msg.ok} result{msg.ok === 1 ? '' : 's'}.</p>}
          {msg.problems.map((p) => <p key={p} className="text-bad">{p}</p>)}
        </div>
      )}
    </Card>
  );
}

function ClassPatterns({ results }: { results: Attempt[] }) {
  const stats = itemStats(results);
  const habits = habitPrevalence(results);
  const qs = results[0].pack.sections.flatMap((s) => s.questions);
  const scores = results.map((r) => scoreAttempt(r));
  const pcts = scores.map((s) => (s.max ? s.points / s.max : 0));
  const buckets = Array.from({ length: 10 }, (_, i) => pcts.filter((p) => Math.min(9, Math.floor(p * 10)) === i).length);
  const maxB = Math.max(...buckets, 1);
  const hardest = [...stats].filter((s) => s.facility !== null).sort((a, b) => (a.facility ?? 1) - (b.facility ?? 1)).slice(0, 3);
  return (
    <div className="space-y-8">
      <div className="grid gap-4 md:grid-cols-2">
        <Card className="p-5">
          <p className="font-semibold">Score distribution</p>
          <div className="mt-4 flex h-32 items-end gap-1.5 border-b border-line">
            {buckets.map((b, i) => (
              <div key={i} className="flex h-full flex-1 flex-col justify-end" title={`${i * 10}–${i * 10 + 9}%: ${b}`}>
                <span className="block h-full origin-bottom rounded-t bg-accent" style={{ transform: `scaleY(${b / maxB})` }} />
              </div>
            ))}
          </div>
          <div className="mt-1 flex justify-between text-[10px] text-muted num"><span>0%</span><span>50%</span><span>100%</span></div>
        </Card>
        <Card className="p-5">
          <p className="font-semibold">Habits across the class</p>
          <ul className="mt-3 space-y-1.5 text-sm">
            {Object.entries(habits).sort((a, b) => b[1] - a[1]).map(([id, n]) => (
              <li key={id} className="flex justify-between gap-3">
                <span>{HABIT_COPY[id as keyof typeof HABIT_COPY].label}</span>
                <span className="num shrink-0 text-muted">{n} of {results.length}</span>
              </li>
            ))}
            {Object.keys(habits).length === 0 && <li className="text-muted">No habits stood out.</li>}
          </ul>
        </Card>
      </div>
      {hardest.length > 0 && (
        <div className="rounded-xl tint-accent p-4 text-sm">
          <p className="font-semibold">Worth another look</p>
          <ul className="mt-1 space-y-0.5">
            {hardest.map((h) => {
              const q = qs.find((x) => x.id === h.id)!;
              let wrong = '';
              if (q.type === 'choice' && h.choices) {
                const top = Object.entries(h.choices).filter(([o]) => !q.answer.includes(o)).sort((a, b) => b[1] - a[1])[0];
                if (top && top[1] > 0) wrong = `; ${top[1]} chose ${LETTERS[q.options.findIndex((o) => o.id === top[0])]}`;
              }
              return <li key={h.id}><span className="num font-semibold">{h.label}</span>: {Math.round((h.facility ?? 0) * 100)}% full marks{wrong}</li>;
            })}
          </ul>
        </div>
      )}
      <div className="overflow-x-auto rounded-2xl border border-line bg-surface">
        <table className="w-full text-sm">
          <thead className="bg-sunk text-left text-xs text-muted">
            <tr>
              <th className="px-4 py-2 font-medium">Question</th>
              <th className="px-4 py-2 font-medium">Full marks</th>
              <th className="px-4 py-2 font-medium">Average</th>
              <th className="px-4 py-2 font-medium">Median time</th>
              <th className="px-4 py-2 font-medium">Blank</th>
              <th className="px-4 py-2 font-medium">Choices</th>
            </tr>
          </thead>
          <tbody>
            {stats.map((s) => {
              const q = qs.find((x) => x.id === s.id)!;
              return (
                <tr key={s.id} className="border-t border-line">
                  <td className="num px-4 py-2 font-semibold">{s.label}</td>
                  <td className="px-4 py-2">
                    {s.facility === null ? (
                      <Chip tone="flag">{s.pendingMarks} to mark</Chip>
                    ) : (
                      <span className="flex items-center gap-2">
                        <span className="h-2 w-20 overflow-hidden rounded-full bg-sunk"><span className="block h-full origin-left rounded-full bg-accent" style={{ transform: `scaleX(${s.facility})` }} /></span>
                        <span className="num">{Math.round(s.facility * 100)}%</span>
                      </span>
                    )}
                  </td>
                  <td className="num px-4 py-2">{s.meanPoints === null ? '' : `${s.meanPoints.toFixed(1)} / ${s.max}`}</td>
                  <td className="num px-4 py-2">{fmtShort(s.medianTimeMs)}</td>
                  <td className="num px-4 py-2">{s.blank || ''}</td>
                  <td className="num px-4 py-2 text-xs">
                    {q.type === 'choice' && s.choices
                      ? q.options.map((o, i) => (
                          <span key={o.id} className={`mr-2 ${q.answer.includes(o.id) ? 'font-semibold text-good' : ''}`}>{LETTERS[i]} {s.choices![o.id]}</span>
                        ))
                      : ''}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}

export function AssignmentView({ id }: { id: string }) {
  const [a, setA] = useState<Assignment | null | undefined>(undefined);
  const [results, setResults] = useState<Attempt[]>([]);
  const [tab, setTab] = useState<'students' | 'mark' | 'patterns'>('students');
  const [qid, setQid] = useState<string>('');
  const [student, setStudent] = useState<string | null>(null);
  const load = () => listResults(id).then((r) => setResults(r.sort((x, y) => x.studentName.localeCompare(y.studentName))));
  useEffect(() => {
    listAssignments().then((all) => setA(all.find((x) => x.meta.id === id) ?? null));
    load();
  }, [id]); // eslint-disable-line react-hooks/exhaustive-deps

  if (a === undefined) return <Page><Skeleton className="h-12 w-2/3" /><Skeleton className="mt-4 h-40" /></Page>;
  if (a === null) return <Page><Empty title="This assignment isn't on this device." /></Page>;

  const qs = a.pack.sections.flatMap((s) => s.questions);
  const activeQ = qs.find((q) => q.id === qid) ?? qs.find((q) => q.type === 'long' || q.type === 'code') ?? qs[0];

  const mark = async (attemptId: string, q: string, m: Mark | null) => {
    const r = results.find((x) => x.id === attemptId);
    if (!r) return;
    const next = structuredClone(r);
    if (m) next.marks[q] = m;
    else delete next.marks[q];
    await saveResult(next);
    setResults((rs) => rs.map((x) => (x.id === attemptId ? next : x)));
  };

  const gradebook = () => {
    const rows: (string | number)[][] = [['Student', 'Score', 'Max', 'Percent', 'Still to mark', 'Time (min)', 'Conditions', 'Submitted', ...qs.map((_, i) => `Q${i + 1}`)]];
    for (const r of results) {
      const s = scoreAttempt(r);
      rows.push([
        r.studentName,
        s.points,
        s.max,
        s.max ? Math.round((s.points / s.max) * 100) : 0,
        s.pending.length,
        Math.round(Object.values(r.timeMs).reduce((x, y) => x + y, 0) / 60000),
        sittingSummary(r) ?? 'Standard',
        r.submittedAt ? new Date(r.submittedAt).toISOString() : '',
        ...s.questions.map((q) => (q.points === null ? '' : q.points)),
      ]);
    }
    downloadText(`${slug(a.meta.className)}-${slug(a.pack.title)}-gradebook.csv`, csv(rows));
  };

  const tabBtn = (t: typeof tab, label: string) => (
    <button key={t} type="button" role="tab" aria-selected={tab === t} onClick={() => setTab(t)} className={`rounded-md px-3 py-1.5 text-sm font-medium ${tab === t ? 'bg-ink text-ground' : 'text-muted hover:bg-sunk'}`}>
      {label}
    </button>
  );

  const shownStudent = results.find((r) => r.id === student);

  return (
    <Page wide>
      <a href={href('teach')} className="text-sm text-muted hover:text-ink">← Teach</a>
      <h1 className="mt-2 font-display text-4xl font-semibold tracking-tight">{a.pack.title}</h1>
      <p className="mt-1 text-muted">
        {a.meta.className} · {a.meta.teacher}
        {a.meta.dueAt ? ` · due ${new Date(a.meta.dueAt).toLocaleString()}` : ''}
      </p>
      <div className="mt-6 grid gap-4 lg:grid-cols-[1.4fr_1fr]">
        <ShareBox a={a} />
        <AddResults a={a} onAdded={load} />
      </div>

      <div className="mt-10 flex flex-wrap items-center gap-2" role="tablist">
        {tabBtn('students', `Students (${results.length})`)}
        {tabBtn('mark', 'Mark by question')}
        {tabBtn('patterns', 'Class patterns')}
        <span className="flex-1" />
        <Button size="sm" disabled={!results.length} onClick={gradebook}>Download gradebook (CSV)</Button>
      </div>

      <div className="mt-5">
        {results.length === 0 ? (
          <Empty title="No results yet.">When students submit, they download a result file. Add the files above to mark them here.</Empty>
        ) : tab === 'students' ? (
          shownStudent ? (
            <div>
              <div className="mb-4 flex flex-wrap items-center gap-2">
                <Button size="sm" onClick={() => setStudent(null)}>← All students</Button>
                <span className="font-semibold">{shownStudent.studentName}</span>
                <span className="flex-1" />
                <Button size="sm" variant="primary" onClick={() => downloadJson(`${slug(shownStudent.studentName)}-${slug(a.pack.title)}-marked.result.json`, { schema: 'exam-result/1', attempt: shownStudent })}>
                  Return marked file
                </Button>
              </div>
              <div className="space-y-4">
                {qs.map((q, i) => (
                  <QuestionReview key={q.id} q={q} n={i + 1} attempt={shownStudent} canMark markAs="teacher" onMark={(qq, m) => mark(shownStudent.id, qq, m)} />
                ))}
              </div>
            </div>
          ) : (
            <div className="overflow-x-auto rounded-2xl border border-line bg-surface">
              <table className="w-full text-sm">
                <thead className="bg-sunk text-left text-xs text-muted">
                  <tr>
                    <th className="px-4 py-2 font-medium">Student</th>
                    <th className="px-4 py-2 font-medium">Score</th>
                    <th className="px-4 py-2 font-medium">To mark</th>
                    <th className="px-4 py-2 font-medium">Time</th>
                    <th className="px-4 py-2 font-medium">Conditions</th>
                    <th className="px-4 py-2 font-medium">Submitted</th>
                    <th />
                  </tr>
                </thead>
                <tbody>
                  {results.map((r) => {
                    const s = scoreAttempt(r);
                    const late = a.meta.dueAt && r.submittedAt && r.submittedAt > new Date(a.meta.dueAt).getTime();
                    return (
                      <tr key={r.id} className="border-t border-line">
                        <td className="px-4 py-2 font-medium">{r.studentName}</td>
                        <td className="num px-4 py-2">{s.points} / {s.max}</td>
                        <td className="px-4 py-2">{s.pending.length ? <Chip tone="flag">{s.pending.length}</Chip> : <Chip tone="good">Done</Chip>}</td>
                        <td className="num px-4 py-2">{fmtShort(Object.values(r.timeMs).reduce((x, y) => x + y, 0))}</td>
                        <td className="px-4 py-2 text-sm text-muted">{sittingSummary(r) ?? 'Standard'}</td>
                        <td className="px-4 py-2 text-muted">
                          {r.submittedAt ? new Date(r.submittedAt).toLocaleString() : ''} {late && <Chip tone="bad">Late</Chip>}
                        </td>
                        <td className="px-4 py-2 text-right"><Button size="sm" onClick={() => setStudent(r.id)}>Open</Button></td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          )
        ) : tab === 'mark' ? (
          <div>
            <div className="mb-4 flex flex-wrap gap-1.5">
              {qs.map((q, i) => {
                const pending = results.filter((r) => scoreAttempt(r).pending.includes(q.id)).length;
                return (
                  <button key={q.id} type="button" onClick={() => setQid(q.id)} className={`num relative h-9 min-w-9 rounded-md px-2 text-sm font-semibold ${activeQ.id === q.id ? 'bg-ink text-ground' : 'border border-line hover:bg-sunk'}`}>
                    {i + 1}
                    {pending > 0 && <span className="absolute -right-1.5 -top-1.5 rounded-full bg-flag px-1 text-[10px] text-white">{pending}</span>}
                  </button>
                );
              })}
            </div>
            <div className="space-y-4">
              {results.map((r) => (
                <div key={r.id}>
                  <p className="mb-1.5 text-sm font-semibold">{r.studentName}</p>
                  <QuestionReview q={activeQ} n={qs.indexOf(activeQ) + 1} attempt={r} canMark markAs="teacher" onMark={(qq, m) => mark(r.id, qq, m)} />
                </div>
              ))}
            </div>
          </div>
        ) : (
          <ClassPatterns results={results} />
        )}
      </div>

      <div className="mt-16 border-t border-line pt-6">
        <Button
          variant="danger"
          size="sm"
          onClick={async () => {
            if (!confirm('Delete this assignment and every result you added for it from this device?')) return;
            await deleteAssignment(id);
            window.location.hash = '#/teach';
          }}
        >
          Delete assignment and its results
        </Button>
      </div>
    </Page>
  );
}
