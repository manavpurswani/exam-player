// Pack validator. Plain JavaScript so it runs in the browser (importing a pack)
// and in Node (scripts/build-library.mjs, CI) without a build step.
// Returns a list of human-readable problems; an empty list means the pack is valid.

const CALCULATORS = ['none', 'basic', 'scientific', 'graphing'];
const TYPES = ['choice', 'numeric', 'text', 'math', 'long', 'code'];
const ID = /^[a-z0-9][a-z0-9._-]*$/;
const STAGES = ['secondary', 'admissions', 'university', 'graduate'];

/**
 * @param {unknown} pack
 * @returns {string[]}
 */
export function validatePack(pack) {
  const errors = [];
  const err = (path, msg) => errors.push(`${path}: ${msg}`);
  const str = (v) => typeof v === 'string' && v.trim().length > 0;

  if (!pack || typeof pack !== 'object' || Array.isArray(pack)) {
    return ['pack: must be a JSON object'];
  }
  const p = /** @type {any} */ (pack);
  if (p.schema !== 'exam-pack/1') err('schema', 'must be "exam-pack/1"');
  if (!str(p.id) || !ID.test(p.id)) err('id', 'lowercase letters, digits, ".", "-" or "_"');
  for (const k of ['title', 'subject', 'level', 'language', 'version', 'license']) {
    if (!str(p[k])) err(k, 'is required');
  }
  if (!Array.isArray(p.authors) || p.authors.length === 0 || !p.authors.every((a) => a && str(a.name))) {
    err('authors', 'needs at least one { "name": ... }');
  }

  if (p.curriculum !== undefined && !str(p.curriculum)) err('curriculum', 'must be a non-empty string');
  if (p.stage !== undefined && !STAGES.includes(p.stage)) err('stage', `one of ${STAGES.join(', ')}`);
  if (p.syllabus !== undefined) {
    const sy = p.syllabus;
    if (!sy || typeof sy !== 'object') err('syllabus', 'must be an object');
    else {
      if (!str(sy.body)) err('syllabus.body', 'is required');
      if (!str(sy.name)) err('syllabus.name', 'is required');
      if (!str(sy.checked) || !/^\d{4}-\d{2}-\d{2}$/.test(sy.checked)) err('syllabus.checked', 'a date like 2026-12-26');
      if (sy.url !== undefined && !/^https:\/\//.test(sy.url)) err('syllabus.url', 'must start with https://');
    }
  }

  const stimulusIds = new Set();
  if (p.stimuli !== undefined) {
    if (!Array.isArray(p.stimuli)) err('stimuli', 'must be a list');
    else
      p.stimuli.forEach((s, i) => {
        if (!s || !str(s.id)) err(`stimuli[${i}].id`, 'is required');
        else if (stimulusIds.has(s.id)) err(`stimuli[${i}].id`, `duplicate "${s.id}"`);
        else stimulusIds.add(s.id);
        if (!s || !str(s.body)) err(`stimuli[${i}].body`, 'is required');
      });
  }

  if (!Array.isArray(p.sections) || p.sections.length === 0) {
    err('sections', 'needs at least one section');
    return errors;
  }
  const qids = new Set();
  const sids = new Set();
  p.sections.forEach((s, si) => {
    const sp = `sections[${si}]`;
    if (!s || typeof s !== 'object') return err(sp, 'must be an object');
    if (!str(s.id)) err(`${sp}.id`, 'is required');
    else if (sids.has(s.id)) err(`${sp}.id`, `duplicate "${s.id}"`);
    else sids.add(s.id);
    if (!str(s.title)) err(`${sp}.title`, 'is required');
    if (typeof s.minutes !== 'number' || !(s.minutes > 0) || s.minutes > 600) err(`${sp}.minutes`, 'a number of minutes, 1 to 600');
    if (!CALCULATORS.includes(s.calculator)) err(`${sp}.calculator`, `one of ${CALCULATORS.join(', ')}`);
    if (!Array.isArray(s.questions) || s.questions.length === 0) return err(`${sp}.questions`, 'needs at least one question');
    s.questions.forEach((q, qi) => {
      const qp = `${sp}.questions[${qi}]`;
      if (!q || typeof q !== 'object') return err(qp, 'must be an object');
      if (!str(q.id)) err(`${qp}.id`, 'is required');
      else if (qids.has(q.id)) err(`${qp}.id`, `duplicate "${q.id}" (question ids are unique across the pack)`);
      else qids.add(q.id);
      if (!TYPES.includes(q.type)) return err(`${qp}.type`, `one of ${TYPES.join(', ')}`);
      if (!str(q.prompt)) err(`${qp}.prompt`, 'is required');
      if (typeof q.points !== 'number' || q.points < 0) err(`${qp}.points`, 'a number, 0 or more');
      if (q.stimulus !== undefined && !stimulusIds.has(q.stimulus)) err(`${qp}.stimulus`, `no stimulus with id "${q.stimulus}"`);
      validateQuestion(q, qp, err, str);
    });
  });
  return errors;
}

function rubricMax(rubric) {
  return rubric.reduce((sum, c) => sum + Math.max(...c.levels.map((l) => l.points)), 0);
}

function validateRubric(rubric, path, err, str) {
  if (!Array.isArray(rubric) || rubric.length === 0) return err(path, 'needs at least one criterion');
  const ids = new Set();
  let ok = true;
  rubric.forEach((c, i) => {
    if (!c || !str(c.id)) err(`${path}[${i}].id`, 'is required');
    else if (ids.has(c.id)) err(`${path}[${i}].id`, `duplicate "${c.id}"`);
    else ids.add(c.id);
    if (!c || !str(c.title)) err(`${path}[${i}].title`, 'is required');
    if (!c || !Array.isArray(c.levels) || c.levels.length === 0) {
      ok = false;
      return err(`${path}[${i}].levels`, 'needs at least one level');
    }
    c.levels.forEach((l, li) => {
      if (typeof l?.points !== 'number') {
        ok = false;
        err(`${path}[${i}].levels[${li}].points`, 'is required');
      }
      if (!str(l?.descriptor)) err(`${path}[${i}].levels[${li}].descriptor`, 'is required');
    });
  });
  return ok;
}

function validateQuestion(q, qp, err, str) {
  switch (q.type) {
    case 'choice': {
      if (!Array.isArray(q.options) || q.options.length < 2) return err(`${qp}.options`, 'needs at least two options');
      const ids = new Set();
      q.options.forEach((o, i) => {
        if (!o || !str(o.id)) err(`${qp}.options[${i}].id`, 'is required');
        else if (ids.has(o.id)) err(`${qp}.options[${i}].id`, `duplicate "${o.id}"`);
        else ids.add(o.id);
        if (!o || !str(o.text)) err(`${qp}.options[${i}].text`, 'is required');
      });
      if (!Array.isArray(q.answer) || q.answer.length === 0) return err(`${qp}.answer`, 'list the correct option ids');
      q.answer.forEach((a) => {
        if (!ids.has(a)) err(`${qp}.answer`, `"${a}" is not an option id`);
      });
      if (q.answer.length > 1 && !q.multiple) err(`${qp}.multiple`, 'set "multiple": true when there is more than one correct option');
      return;
    }
    case 'numeric':
      if (typeof q.answer !== 'number' || !Number.isFinite(q.answer)) err(`${qp}.answer`, 'must be a number');
      if (q.tolerance !== undefined && !(q.tolerance >= 0)) err(`${qp}.tolerance`, 'must be 0 or more');
      return;
    case 'text':
    case 'math':
      if (!Array.isArray(q.accept) || q.accept.length === 0 || !q.accept.every(str)) err(`${qp}.accept`, 'list at least one accepted answer');
      return;
    case 'long':
      if (validateRubric(q.rubric, `${qp}.rubric`, err, str) === true && rubricMax(q.rubric) !== q.points) {
        err(`${qp}.points`, `must equal the rubric's maximum (${rubricMax(q.rubric)})`);
      }
      return;
    case 'code':
      if (q.language !== 'python') err(`${qp}.language`, 'only "python" is supported');
      if (!Array.isArray(q.tests) || q.tests.length === 0) err(`${qp}.tests`, 'needs at least one test');
      else
        q.tests.forEach((t, i) => {
          if (!str(t?.name)) err(`${qp}.tests[${i}].name`, 'is required');
          if (!str(t?.code)) err(`${qp}.tests[${i}].code`, 'is required');
        });
      if (q.rubric !== undefined) validateRubric(q.rubric, `${qp}.rubric`, err, str);
      if (q.solution !== undefined && !str(q.solution)) err(`${qp}.solution`, 'must be Python code');
      return;
  }
}
