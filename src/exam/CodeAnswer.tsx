import { indentWithTab } from '@codemirror/commands';
import { python } from '@codemirror/lang-python';
import { keymap } from '@codemirror/view';
import { basicSetup, EditorView } from 'codemirror';
import { useEffect, useRef, useState } from 'react';
import type { CodeQuestion, CodeTestResult } from '../pack/types';
import { Button } from '../ui/kit';
import { pythonWarm, runPython } from './python';

const theme = EditorView.theme({
  '&': { color: 'var(--ink)', backgroundColor: 'var(--surface)' },
  '.cm-content': { padding: '10px 0', minHeight: '260px' },
  '.cm-cursor': { borderLeftColor: 'var(--ink)' },
  '&.cm-focused .cm-selectionBackground, .cm-selectionBackground': { backgroundColor: 'color-mix(in srgb, var(--accent) 22%, transparent) !important' },
});

type Out = { kind: 'run'; stdout?: string; error?: string } | { kind: 'tests'; tests: CodeTestResult[] } | null;

export default function CodeAnswer({ q, value, onChange, readOnly = false }: { q: CodeQuestion; value: string; onChange: (src: string) => void; readOnly?: boolean }) {
  const host = useRef<HTMLDivElement>(null);
  const view = useRef<EditorView | null>(null);
  const cb = useRef(onChange);
  cb.current = onChange;
  const [busy, setBusy] = useState<null | 'starting' | 'running'>(null);
  const [out, setOut] = useState<Out>(null);
  const visible = q.tests.filter((t) => !t.hidden);

  useEffect(() => {
    const v = new EditorView({
      parent: host.current!,
      doc: value,
      extensions: [
        basicSetup,
        python(),
        keymap.of([indentWithTab]),
        theme,
        EditorView.editable.of(!readOnly),
        EditorView.contentAttributes.of({ 'aria-label': 'Python code editor' }),
        EditorView.updateListener.of((u) => u.docChanged && cb.current(u.state.doc.toString())),
      ],
    });
    view.current = v;
    return () => v.destroy();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [q.id, readOnly]);

  const exec = async (tests: boolean) => {
    const src = view.current?.state.doc.toString() ?? '';
    setBusy(pythonWarm() ? 'running' : 'starting');
    setOut(null);
    const res = await runPython(src, tests ? visible : undefined, undefined, () => setBusy('running'));
    setBusy(null);
    setOut(tests ? { kind: 'tests', tests: res.tests ?? [] } : { kind: 'run', stdout: res.stdout, error: res.error });
  };

  return (
    <div>
      <div ref={host} />
      <div className="mt-3 flex flex-wrap items-center gap-2">
        <Button variant="primary" size="sm" disabled={!!busy} onClick={() => exec(false)}>
          <svg width="12" height="12" viewBox="0 0 12 12" aria-hidden="true"><path d="M3 2l7 4-7 4z" fill="currentColor" /></svg>
          Run
        </Button>
        {visible.length > 0 && (
          <Button size="sm" disabled={!!busy} onClick={() => exec(true)}>
            Check against {visible.length} example{visible.length === 1 ? '' : 's'}
          </Button>
        )}
        <span className="text-xs text-muted" aria-live="polite">
          {busy === 'starting' && 'Starting Python. The first time downloads it once (about 10 MB).'}
          {busy === 'running' && 'Running…'}
        </span>
      </div>
      <div className="mt-3 min-h-24 rounded-xl border border-line bg-sunk p-3 font-mono text-[13px] leading-relaxed" aria-live="polite" aria-label="Output">
        {!out && !busy && <span className="text-muted">Output appears here. Your code runs on this device and is never uploaded.</span>}
        {busy && !out && <span className="text-muted">…</span>}
        {out?.kind === 'run' && (
          <>
            {out.stdout && <pre className="whitespace-pre-wrap">{out.stdout}</pre>}
            {out.error && <pre className="whitespace-pre-wrap text-bad">{out.error}</pre>}
            {!out.stdout && !out.error && <span className="text-muted">Ran with no output.</span>}
          </>
        )}
        {out?.kind === 'tests' && (
          <ul className="space-y-1.5">
            {out.tests.map((t) => (
              <li key={t.name}>
                <span className={t.passed ? 'text-good' : 'text-bad'}>{t.passed ? '✓' : '✗'} {t.name}</span>
                {t.message && <pre className="mt-0.5 whitespace-pre-wrap pl-4 text-muted">{t.message}</pre>}
              </li>
            ))}
          </ul>
        )}
      </div>
      {q.tests.some((t) => t.hidden) && <p className="mt-2 text-xs text-muted">More checks run when you submit.</p>}
    </div>
  );
}
