import type { CodeTest, CodeTestResult } from '../pack/types';
import workerUrl from './python.worker.ts?worker&url';

const TIMEOUT_MS = 10_000;

let worker: Worker | null = null;
let seq = 0;
let warm = false;
let scope = '';

/**
 * Started from a blob: URL that imports the real worker, because a blob:
 * worker inherits this page's Content Security Policy while a same-origin
 * script URL would take its (empty) policy from GitHub Pages' headers. Pack
 * Python then can't import, eval or contact anything the page itself can't.
 */
function getWorker() {
  if (!worker) {
    const blob = URL.createObjectURL(new Blob([`import ${JSON.stringify(new URL(workerUrl, location.href).href)};`], { type: 'text/javascript' }));
    worker = new Worker(blob, { type: 'module' });
    setTimeout(() => URL.revokeObjectURL(blob), 60_000);
  }
  return worker;
}

/**
 * One Python per attempt: Pyodide keeps state between runs, so code from one
 * pack must not be able to watch the next pack's answers and hidden tests.
 */
export function pythonScope(key: string) {
  if (key === scope) return;
  scope = key;
  worker?.terminate();
  worker = null;
  warm = false;
}

export interface RunResult {
  stdout?: string;
  error?: string;
  tests?: CodeTestResult[];
}

/**
 * Run code (and optionally tests) in the Python worker. The first run downloads
 * Python (about 10 MB, once). Code that runs longer than 10 s is stopped.
 */
export function runPython(code: string, tests?: CodeTest[], stdin?: string, onReady?: () => void): Promise<RunResult> {
  const w = getWorker();
  const id = ++seq;
  return new Promise((resolve) => {
    let timer = 0;
    const startTimer = () => {
      timer = window.setTimeout(() => {
        w.removeEventListener('message', on);
        w.terminate();
        worker = null;
        warm = false;
        resolve({ error: `Stopped after ${TIMEOUT_MS / 1000} seconds. Check for a loop that never ends.`, tests: tests?.map((t) => ({ name: t.name, passed: false, message: 'Timed out' })) });
      }, TIMEOUT_MS);
    };
    if (warm) startTimer();
    const on = (e: MessageEvent) => {
      if (e.data.id !== id) return;
      if (e.data.status === 'ready') {
        if (!warm) {
          warm = true;
          startTimer();
        }
        onReady?.();
        return;
      }
      window.clearTimeout(timer);
      w.removeEventListener('message', on);
      resolve({ stdout: e.data.stdout, error: e.data.error, tests: e.data.tests });
    };
    w.addEventListener('message', on);
    w.postMessage({ id, code, tests: tests?.map((t) => ({ name: t.name, code: t.code })), stdin });
  });
}

export function pythonWarm() {
  return warm;
}
