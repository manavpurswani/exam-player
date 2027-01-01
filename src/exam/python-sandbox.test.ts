// @ts-expect-error Node's types aren't installed; tests run in Node.
import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';

// Pack code is untrusted and Python can reach the worker's globals through
// `import js`. The worker must strip same-origin storage and network APIs
// after Pyodide loads. A browser check of the behaviour lives in the
// security notes; this guards against the lock-down being dropped.
describe('python worker sandbox', () => {
  const src = readFileSync(new URL('./python.worker.ts', import.meta.url), 'utf8') as string;
  it('locks down after Pyodide loads and before any pack code runs', () => {
    const boot = src.slice(src.indexOf('async function boot'), src.indexOf('function lockDown'));
    expect(boot.indexOf('loadPyodide')).toBeGreaterThan(-1);
    expect(boot.indexOf('lockDown()')).toBeGreaterThan(boot.indexOf('loadPyodide'));
  });
  it('removes storage, network and new-context APIs', () => {
    for (const name of ['indexedDB', 'caches', 'fetch', 'XMLHttpRequest', 'WebSocket', 'importScripts', 'Worker', 'BroadcastChannel', 'FontFace']) {
      expect(src).toContain(`'${name}'`);
    }
    expect(src).toContain("strip(self.navigator, ['storage'");
  });
  it('starts the worker from a blob: URL so it inherits the page CSP', () => {
    const host = readFileSync(new URL('./python.ts', import.meta.url), 'utf8') as string;
    expect(host).toMatch(/new Worker\(blob, \{ type: 'module' \}\)/);
    expect(host).not.toMatch(/new Worker\(new URL\(/);
  });
  it('gives each attempt a fresh Python', () => {
    const host = readFileSync(new URL('./python.ts', import.meta.url), 'utf8') as string;
    const runner = readFileSync(new URL('./ExamRunner.tsx', import.meta.url), 'utf8') as string;
    expect(host).toMatch(/export function pythonScope/);
    expect(runner).toMatch(/pythonScope\(attemptId\)/);
  });
});
