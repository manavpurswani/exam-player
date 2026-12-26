#!/usr/bin/env node
// Runs every code question's reference solution against all of its tests,
// the same way the exam does (solution + test in a fresh namespace), with the
// local python3. Also checks the starter code does NOT already pass every test.
//   node scripts/check-code.mjs     exits 1 if any solution fails or is missing
import { spawnSync } from 'node:child_process';
import { readdirSync, readFileSync, statSync } from 'node:fs';
import { dirname, join, relative } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const walk = (d) => readdirSync(d).flatMap((n) => (statSync(join(d, n)).isDirectory() ? walk(join(d, n)) : n.endsWith('.json') ? [join(d, n)] : []));

const HARNESS = `
import json, sys, signal
jobs = json.load(sys.stdin)
out = []
def handler(*_):
    raise TimeoutError("took longer than 10 s")
signal.signal(signal.SIGALRM, handler)
for job in jobs:
    res = []
    for t in job["tests"]:
        signal.alarm(10)
        try:
            exec(job["code"] + "\\n\\n" + t["code"], {"__name__": "__main__"})
            res.append(None)
        except BaseException as e:
            res.append(type(e).__name__ + ": " + str(e)[:200])
        finally:
            signal.alarm(0)
    out.append(res)
json.dump(out, sys.stdout)
`;

const jobs = [];
for (const file of walk(join(root, 'packs'))) {
  const pack = JSON.parse(readFileSync(file, 'utf8'));
  for (const q of pack.sections.flatMap((s) => s.questions)) {
    if (q.type !== 'code') continue;
    jobs.push({ file: relative(root, file), id: q.id, kind: 'solution', code: q.solution ?? null, tests: q.tests });
    if (q.starter) jobs.push({ file: relative(root, file), id: q.id, kind: 'starter', code: q.starter, tests: q.tests });
  }
}

let failed = 0;
const missing = jobs.filter((j) => j.kind === 'solution' && !j.code);
for (const j of missing) {
  console.error(`✗ ${j.file} ${j.id}: no "solution" to check the tests against`);
  failed++;
}
const runnable = jobs.filter((j) => j.code);
const r = spawnSync('python3', ['-I', '-c', HARNESS], { input: JSON.stringify(runnable), encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 });
if (r.status !== 0) {
  console.error(r.stderr);
  process.exit(1);
}
const results = JSON.parse(r.stdout);
runnable.forEach((j, i) => {
  const res = results[i];
  if (j.kind === 'solution') {
    const bad = res.map((e, k) => (e ? `${j.tests[k].name}: ${e}` : null)).filter(Boolean);
    if (bad.length) {
      failed++;
      console.error(`✗ ${j.file} ${j.id}: solution fails\n    ${bad.join('\n    ')}`);
    } else console.log(`✓ ${j.file} ${j.id} (${j.tests.length} tests)`);
  } else if (res.every((e) => e === null)) {
    failed++;
    console.error(`✗ ${j.file} ${j.id}: the starter code already passes every test`);
  }
});
if (failed) {
  console.error(`\n${failed} problem${failed === 1 ? '' : 's'} with code questions.`);
  process.exit(1);
}
console.log(`\nAll ${runnable.filter((j) => j.kind === 'solution').length} code solutions pass their tests.`);
