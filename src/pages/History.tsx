import { useEffect, useState } from 'react';
import { scoreAttempt } from '../pack/marking';
import type { Attempt } from '../pack/types';
import { href } from '../lib/router';
import { deleteAttempt, listAttempts } from '../store/db';
import { Button, Chip, Empty, LinkButton, Page, Skeleton } from '../ui/kit';

export function History() {
  const [list, setList] = useState<Attempt[] | null>(null);
  const load = () => listAttempts().then(setList);
  useEffect(() => {
    load();
  }, []);
  return (
    <Page>
      <h1 className="font-display text-4xl font-semibold tracking-tight">My exams</h1>
      <p className="mt-2 text-muted">Every exam you've started in this browser. They're stored on this device only.</p>
      <div className="mt-8 space-y-2">
        {list === null && [0, 1, 2].map((i) => <Skeleton key={i} className="h-20" />)}
        {list?.length === 0 && (
          <Empty title="No exams yet.">
            <LinkButton to={href('library')} variant="primary" className="mt-3">Find one in the library</LinkButton>
          </Empty>
        )}
        {list?.map((a) => {
          const s = a.status === 'submitted' ? scoreAttempt(a) : null;
          return (
            <div key={a.id} className="flex flex-wrap items-center gap-4 rounded-xl border border-line bg-surface px-4 py-3">
              <div className="min-w-0 flex-1">
                <p className="truncate font-medium">{a.pack.title}</p>
                <p className="text-sm text-muted">
                  {new Date(a.startedAt).toLocaleString()}
                  {a.assignment ? ` · ${a.assignment.className}` : ''}
                </p>
              </div>
              {s ? (
                <span className="num text-lg font-semibold">{s.points}<span className="text-sm text-muted"> / {s.max}</span></span>
              ) : (
                <Chip tone="flag">In progress</Chip>
              )}
              <LinkButton to={href(a.status === 'submitted' ? 'results' : 'exam', a.id)} variant={a.status === 'submitted' ? 'secondary' : 'primary'} size="sm">
                {a.status === 'submitted' ? 'Results' : 'Continue'}
              </LinkButton>
              <Button
                size="sm"
                variant="ghost"
                aria-label={`Delete ${a.pack.title}`}
                onClick={async () => {
                  if (!confirm('Delete this exam and its answers from this device?')) return;
                  await deleteAttempt(a.id);
                  load();
                }}
              >
                Delete
              </Button>
            </div>
          );
        })}
      </div>
    </Page>
  );
}
