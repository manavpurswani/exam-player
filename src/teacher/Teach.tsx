import { useEffect, useState } from 'react';
import { assignmentFromPack } from '../pack/attempt';
import type { Assignment, Pack } from '../pack/types';
import { groupForPicker, loadPack, useCatalog } from '../library/catalog';
import { go, href } from '../lib/router';
import { deletePack, listAssignments, listPacks, saveAssignment } from '../store/db';
import { Button, Card, Chip, Empty, Field, inputCls, LinkButton, Page } from '../ui/kit';

function NewAssignment({ onDone }: { onDone: () => void }) {
  const { entries } = useCatalog();
  const [packId, setPackId] = useState('');
  const [className, setClassName] = useState('');
  const [teacher, setTeacher] = useState(() => {
    try {
      return localStorage.getItem('ep-teacher') ?? '';
    } catch {
      return '';
    }
  });
  const [due, setDue] = useState('');
  const [showResults, setShowResults] = useState<'immediately' | 'after-marking'>('immediately');
  const [busy, setBusy] = useState(false);
  const create = async () => {
    setBusy(true);
    const pack = await loadPack(packId);
    if (!pack) return setBusy(false);
    try {
      localStorage.setItem('ep-teacher', teacher);
    } catch {
      /* ignore */
    }
    const a = assignmentFromPack(pack, { className: className.trim(), teacher: teacher.trim(), dueAt: due || undefined, showResults });
    await saveAssignment(a);
    onDone();
    go('teach', 'a', a.meta.id);
  };
  return (
    <Card className="p-6">
      <p className="font-display text-xl font-semibold">Assign an exam</p>
      <p className="mt-1 text-sm text-muted">You get a link to send your class. Students sit it in their browser and hand back a result file.</p>
      <div className="mt-5 grid gap-4 sm:grid-cols-2">
        <Field label="Pack">
          <select className={inputCls} value={packId} onChange={(e) => setPackId(e.target.value)}>
            <option value="">Choose a pack…</option>
            {entries && groupForPicker(entries).map((g) => (
              <optgroup key={g.label} label={g.label}>
                {g.entries.map((e) => (
                  <option key={e.id} value={e.id}>{e.title}</option>
                ))}
              </optgroup>
            ))}
          </select>
        </Field>
        <Field label="Class">
          <input className={inputCls} value={className} onChange={(e) => setClassName(e.target.value)} placeholder="Year 11 Chemistry, set 2" />
        </Field>
        <Field label="Your name, as students see it">
          <input className={inputCls} value={teacher} onChange={(e) => setTeacher(e.target.value)} placeholder="Ms Okafor" />
        </Field>
        <Field label="Due (optional)">
          <input type="datetime-local" className={inputCls} value={due} onChange={(e) => setDue(e.target.value)} />
        </Field>
        <Field label="Students see their results">
          <select className={inputCls} value={showResults} onChange={(e) => setShowResults(e.target.value as typeof showResults)}>
            <option value="immediately">As soon as they submit</option>
            <option value="after-marking">After you return marked results</option>
          </select>
        </Field>
      </div>
      <Button variant="primary" className="mt-5" disabled={!packId || !className.trim() || !teacher.trim() || busy} onClick={create}>
        Create assignment
      </Button>
    </Card>
  );
}

export function Teach() {
  const [assignments, setAssignments] = useState<Assignment[] | null>(null);
  const [packs, setPacks] = useState<{ pack: Pack; savedAt: number; source: string }[] | null>(null);
  const load = () => {
    listAssignments().then((a) => setAssignments(a.sort((x, y) => y.createdAt.localeCompare(x.createdAt))));
    listPacks().then((p) => setPacks(p.filter((x) => x.source === 'authored').sort((x, y) => y.savedAt - x.savedAt)));
  };
  useEffect(load, []);
  return (
    <Page wide>
      <h1 className="font-display text-4xl font-semibold tracking-tight">Teach</h1>
      <p className="mt-2 max-w-2xl text-muted">Write packs, assign them to a class, mark with a rubric, and see class-wide patterns. Everything is kept in this browser; download a backup from <a className="underline" href={href('data')}>Your data</a>.</p>

      <div className="mt-8 grid gap-4 lg:grid-cols-[1.4fr_1fr]">
        <NewAssignment onDone={load} />
        <Card className="flex flex-col p-6">
          <p className="font-display text-xl font-semibold">Write a pack</p>
          <p className="mt-1 text-sm text-muted">Sections, timers and calculator rules, six question types, rubrics and mark schemes. Preview it as a student at any point.</p>
          <div className="mt-5 flex flex-wrap gap-2">
            <LinkButton to={href('teach', 'edit', 'new')} variant="primary">New pack</LinkButton>
          </div>
          <div className="mt-5 space-y-1.5">
            {packs?.map((p) => (
              <div key={p.pack.id} className="flex items-center gap-2 rounded-lg border border-line px-3 py-2 text-sm">
                <a className="min-w-0 flex-1 truncate font-medium hover:underline" href={href('teach', 'edit', p.pack.id)}>{p.pack.title}</a>
                <span className="text-xs text-muted">{new Date(p.savedAt).toLocaleDateString()}</span>
                <button
                  type="button"
                  className="text-xs text-muted hover:text-bad"
                  onClick={async () => {
                    if (!confirm(`Delete "${p.pack.title}" from this device?`)) return;
                    await deletePack(p.pack.id);
                    load();
                  }}
                >
                  Delete
                </button>
              </div>
            ))}
          </div>
        </Card>
      </div>

      <h2 className="mt-12 font-display text-2xl font-semibold">Your assignments</h2>
      <div className="mt-4 space-y-2">
        {assignments?.length === 0 && <Empty title="No assignments yet.">Create one above and send the link to your class.</Empty>}
        {assignments?.map((a) => (
          <a key={a.meta.id} href={href('teach', 'a', a.meta.id)} className="flex flex-wrap items-center gap-3 rounded-xl border border-line bg-surface px-4 py-3 hover:bg-sunk">
            <span className="min-w-0 flex-1">
              <span className="block truncate font-medium">{a.pack.title}</span>
              <span className="text-sm text-muted">{a.meta.className}</span>
            </span>
            {a.meta.dueAt && <Chip>Due {new Date(a.meta.dueAt).toLocaleDateString()}</Chip>}
            <Chip tone={a.meta.showResults === 'immediately' ? 'good' : 'flag'}>{a.meta.showResults === 'immediately' ? 'Results on submit' : 'Results after marking'}</Chip>
          </a>
        ))}
      </div>
    </Page>
  );
}
