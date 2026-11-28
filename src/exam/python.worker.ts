/// <reference lib="webworker" />
// Runs student Python with Pyodide (CPython compiled to WebAssembly), off the
// main thread so a slow or endless loop never freezes the exam. The runtime is
// fetched once from jsDelivr and cached by the service worker for offline use.

export const PYODIDE_VERSION = '0.29.5';
const INDEX = `https://cdn.jsdelivr.net/pyodide/v${PYODIDE_VERSION}/full/`;

interface Req {
  id: number;
  code: string;
  tests?: { name: string; code: string }[];
  stdin?: string;
}

// eslint-disable-next-line @typescript-eslint/no-explicit-any
let ready: Promise<any> | null = null;

async function boot() {
  const mod = await import(/* @vite-ignore */ `${INDEX}pyodide.mjs`);
  return mod.loadPyodide({ indexURL: INDEX });
}

function lastLine(err: unknown): string {
  const s = String((err as Error)?.message ?? err);
  // Keep the useful tail of a Python traceback, not Pyodide's internals.
  const lines = s.trim().split('\n').filter((l) => !l.includes('/lib/python') && !l.includes('_pyodide'));
  return lines.slice(-6).join('\n');
}

self.onmessage = async (e: MessageEvent<Req>) => {
  const { id, code, tests, stdin } = e.data;
  try {
    ready ??= boot();
    const py = await ready;
    self.postMessage({ id, status: 'ready' });
    const out: string[] = [];
    py.setStdout({ batched: (s: string) => out.push(s) });
    py.setStderr({ batched: (s: string) => out.push(s) });
    const input = (stdin ?? '').split('\n');
    let n = 0;
    py.setStdin({ stdin: () => (n < input.length && stdin ? input[n++] : null) });

    const run = async (src: string) => {
      const ns = py.globals.get('dict')();
      try {
        await py.runPythonAsync(src, { globals: ns });
      } finally {
        ns.destroy();
      }
    };

    if (!tests) {
      let error: string | undefined;
      try {
        await run(code);
      } catch (err) {
        error = lastLine(err);
      }
      self.postMessage({ id, status: 'done', stdout: out.join('\n'), error });
      return;
    }

    const results = [];
    for (const t of tests) {
      out.length = 0;
      try {
        await run(`${code}\n\n${t.code}`);
        results.push({ name: t.name, passed: true });
      } catch (err) {
        const msg = lastLine(err);
        results.push({ name: t.name, passed: false, message: msg.includes('AssertionError') && msg.trim().endsWith('AssertionError') ? 'The result was not what the test expected.' : msg });
      }
    }
    self.postMessage({ id, status: 'done', tests: results });
  } catch (err) {
    self.postMessage({ id, status: 'failed', error: `Python could not start: ${lastLine(err)}` });
  }
};
