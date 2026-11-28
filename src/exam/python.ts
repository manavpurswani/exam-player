import type { CodeTest, CodeTestResult } from '../pack/types';

const TIMEOUT_MS = 10_000;

let worker: Worker | null = null;
let seq = 0;
let warm = false;

function getWorker() {
  worker ??= new Worker(new URL('./python.worker.ts', import.meta.url), { type: 'module' });
  return worker;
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
