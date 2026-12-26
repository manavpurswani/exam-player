#!/usr/bin/env node
// Builds the community library from packs/**/*.json into public/library/.
//   node scripts/build-library.mjs          validate + write the index
//   node scripts/build-library.mjs --check  validate only (CI); exits 1 on any problem
import { cpSync, existsSync, mkdirSync, readdirSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { dirname, join, relative } from 'node:path';
import { fileURLToPath } from 'node:url';
import { validatePack } from '../src/pack/validate.js';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const packsDir = join(root, 'packs');
const out = join(root, 'public', 'library');
const check = process.argv.includes('--check');

function walk(dir) {
  return readdirSync(dir).flatMap((name) => {
    const p = join(dir, name);
    return statSync(p).isDirectory() ? walk(p) : p.endsWith('.json') ? [p] : [];
  });
}

const files = existsSync(packsDir) ? walk(packsDir) : [];
const seen = new Map();
const entries = [];
let failed = 0;

for (const file of files) {
  const rel = relative(root, file);
  let pack;
  try {
    pack = JSON.parse(readFileSync(file, 'utf8'));
  } catch (e) {
    console.error(`✗ ${rel}: not valid JSON (${e.message})`);
    failed++;
    continue;
  }
  const problems = validatePack(pack);
  if (seen.has(pack.id)) problems.push(`id: "${pack.id}" is also used by ${seen.get(pack.id)}`);
  if (problems.length) {
    failed++;
    console.error(`✗ ${rel}`);
    for (const p of problems) console.error(`    ${p}`);
    continue;
  }
  seen.set(pack.id, rel);
  const qs = pack.sections.flatMap((s) => s.questions);
  entries.push({
    id: pack.id,
    title: pack.title,
    subject: pack.subject,
    level: pack.level,
    language: pack.language,
    description: pack.description,
    minutes: pack.sections.reduce((a, s) => a + s.minutes, 0),
    questions: qs.length,
    sections: pack.sections.length,
    authors: pack.authors.map((a) => a.name),
    license: pack.license,
    tags: pack.tags ?? [],
    curriculum: pack.curriculum,
    stage: pack.stage,
    syllabusBody: pack.syllabus?.body,
    types: [...new Set(qs.map((q) => q.type))],
    source: 'library',
    path: `packs/${pack.id}.json`,
    file: rel,
  });
  console.log(`✓ ${rel}  (${qs.length} questions)`);
}

if (failed) {
  console.error(`\n${failed} pack${failed === 1 ? '' : 's'} failed validation.`);
  process.exit(1);
}
if (check) {
  console.log(`\nAll ${entries.length} packs are valid.`);
  process.exit(0);
}

rmSync(out, { recursive: true, force: true });
mkdirSync(join(out, 'packs'), { recursive: true });
for (const e of entries) cpSync(join(root, e.file), join(out, e.path));
entries.sort((a, b) => (a.curriculum ?? '~').localeCompare(b.curriculum ?? '~') || a.subject.localeCompare(b.subject) || a.level.localeCompare(b.level) || a.title.localeCompare(b.title));
writeFileSync(join(out, 'index.json'), JSON.stringify({ generatedAt: new Date().toISOString(), packs: entries }, null, 1));

// MathLive's fonts, served locally so the equation editor works offline.
const mlFonts = join(root, 'node_modules', 'mathlive', 'fonts');
if (existsSync(mlFonts)) cpSync(mlFonts, join(root, 'public', 'mathlive-fonts'), { recursive: true });

console.log(`\nWrote public/library/index.json with ${entries.length} packs.`);
