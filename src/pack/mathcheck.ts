/**
 * Equivalence checking for maths answers typed in the equation editor.
 * LaTeX is turned into a plain expression, then both sides are evaluated at
 * random points. Equivalent forms (2x+2, 2(x+1), \frac{4x+4}{2}) all match.
 */
import { compile } from 'mathjs';

const FUNCS: Record<string, string> = {
  sin: 'sin', cos: 'cos', tan: 'tan', sec: 'sec', csc: 'csc', cot: 'cot',
  arcsin: 'asin', arccos: 'acos', arctan: 'atan',
  sinh: 'sinh', cosh: 'cosh', tanh: 'tanh',
  ln: 'log', log: 'log10', exp: 'exp',
};

/**
 * A function's bare argument, by the usual convention: \sin 2x is sin(2x) and
 * \sin x^2 is sin(x^2). Reads letters, digits and powers up to a space,
 * operator or the next command. Falls back to readArg for {groups}.
 */
function readTerm(s: string, i: number): [string, number] {
  while (s[i] === ' ') i++;
  if (s[i] === '{' || s[i] === '\\') return readArg(s, i);
  let j = i;
  while (j < s.length) {
    if (/[A-Za-z0-9.]/.test(s[j])) j++;
    else if (s[j] === '^' && j > i) j = readArg(s, j + 1)[1];
    else break;
  }
  return j > i ? [s.slice(i, j), j] : readArg(s, i);
}

const INVERSE: Record<string, string> = { sin: 'asin', cos: 'acos', tan: 'atan' };

/** Read a {group} or a single token starting at i. Returns [content, nextIndex]. */
function readArg(s: string, i: number): [string, number] {
  while (s[i] === ' ') i++;
  if (s[i] === '{') {
    let depth = 0;
    for (let j = i; j < s.length; j++) {
      if (s[j] === '{') depth++;
      else if (s[j] === '}') {
        depth--;
        if (depth === 0) return [s.slice(i + 1, j), j + 1];
      }
    }
    throw new Error('unbalanced braces');
  }
  if (s[i] === '\\') {
    const m = /^\\[a-zA-Z]+/.exec(s.slice(i));
    if (m) return [m[0], i + m[0].length];
  }
  return [s[i] ?? '', i + 1];
}

export function latexToExpr(latex: string): string {
  let s = latex
    .replace(/\\left|\\right|\\displaystyle/g, '')
    .replace(/\\[lr]vert|\\vert|\\mid/g, '|')
    .replace(/\\[,;:! ]|~/g, ' ')
    .replace(/\\mathrm\{e\}|\\exponentialE/g, 'e')
    .replace(/\\operatorname\{([a-z]+)\}/g, '\\$1')
    .replace(/\\(cdot|times)/g, '*')
    .replace(/\\div/g, '/')
    .replace(/\\pi/g, ' pi ')
    .replace(/\\infty/g, 'Infinity')
    .trim();

  let out = '';
  let i = 0;
  let bars = 0;
  while (i < s.length) {
    const rest = s.slice(i);
    const cmd = /^\\([a-zA-Z]+)/.exec(rest);
    if (cmd) {
      const name = cmd[1];
      i += cmd[0].length;
      if (name === 'frac' || name === 'dfrac' || name === 'tfrac') {
        const [a, j] = readArg(s, i);
        const [b, k] = readArg(s, j);
        out += `((${latexToExpr(a)})/(${latexToExpr(b)}))`;
        i = k;
      } else if (name === 'sqrt') {
        let n = '';
        if (s[i] === '[') {
          const close = s.indexOf(']', i);
          n = s.slice(i + 1, close);
          i = close + 1;
        }
        const [a, j] = readArg(s, i);
        out += n ? `nthRoot(${latexToExpr(a)}, ${latexToExpr(n)})` : `sqrt(${latexToExpr(a)})`;
        i = j;
      } else if (FUNCS[name]) {
        // \log_b x  ->  log(x, b)
        let base = '';
        if (name === 'log' && s[i] === '_') {
          const [b, j] = readArg(s, i + 1);
          base = latexToExpr(b);
          i = j;
        }
        // \sin^2 x  ->  (sin(x))^(2)
        let power = '';
        if (s[i] === '^') {
          const [p, j] = readArg(s, i + 1);
          power = latexToExpr(p);
          i = j;
        }
        while (s[i] === ' ') i++;
        let arg: string;
        if (s[i] === '(') {
          let depth = 0;
          let j = i;
          for (; j < s.length; j++) {
            if (s[j] === '(') depth++;
            else if (s[j] === ')' && --depth === 0) break;
          }
          arg = s.slice(i + 1, j);
          i = j + 1;
        } else {
          const [a, j] = readTerm(s, i);
          arg = a;
          i = j;
        }
        // \tan^{-1} x is the inverse function, not 1/tan x.
        const inverse = power.replace(/[()\s]/g, '') === '-1' && INVERSE[name];
        const fn = base ? `log(${latexToExpr(arg)}, ${base})` : `${inverse || FUNCS[name]}(${latexToExpr(arg)})`;
        out += power && !inverse ? ` (${fn})^(${power})` : ` ${fn}`;
      } else {
        throw new Error(`unsupported \\${name}`);
      }
      continue;
    }
    const ch = s[i];
    // |x|: a bar opens unless it follows something it could close.
    if (ch === '|') {
      const before = out.trimEnd().slice(-1);
      const closes = bars > 0 && /[A-Za-z0-9.)]/.test(before);
      out += closes ? ')' : ' abs(';
      bars += closes ? -1 : 1;
      i++;
      continue;
    }
    if (ch === '^' || ch === '_') {
      const [a, j] = readArg(s, i + 1);
      if (ch === '^') out += `^(${latexToExpr(a)})`;
      // subscripts on plain symbols are dropped
      i = j;
      continue;
    }
    if (ch === '{') out += '(';
    else if (ch === '}') out += ')';
    else out += ch;
    i++;
  }
  if (bars !== 0) throw new Error('unbalanced |');
  // implicit multiplication between a closing bracket or a single-letter
  // variable and an opening bracket: (x+1)(x-1), x(x+1)
  return out.replace(/\)\s*\(/g, ')*(').replace(/(^|[^a-zA-Z])([a-zA-Z])\s*\(/g, (m, pre, v) => (FUNCS[v] ? m : `${pre}${v}*(`));
}

const KNOWN = new Set(['pi', 'e', 'sqrt', 'nthRoot', 'log', 'log10', 'exp', 'Infinity', ...Object.values(FUNCS)]);

/**
 * "xy" with variables x and y means x*y, not one unknown called xy. The
 * constant e joins in too: the editor writes x e^{2x} as "xe^{2x}".
 */
function splitVariables(expr: string, vars: string[]): string {
  const single = new Set([...vars.filter((v) => v.length === 1), 'e']);
  return expr.replace(/[a-zA-Z]{2,}/g, (word) => (!KNOWN.has(word) && [...word].every((c) => single.has(c)) ? [...word].join('*') : word));
}

function splitEquation(latex: string): { lhs?: string; rhs: string } {
  const parts = latex.split('=');
  if (parts.length === 2) return { lhs: parts[0].trim(), rhs: parts[1].trim() };
  return { rhs: latex };
}

/** Deterministic points so marking is reproducible. Half are positive, so logs and roots get real values. */
function* points(vars: string[], n: number) {
  let seed = 12345;
  const rnd = () => {
    seed = (seed * 1103515245 + 12345) % 2147483648;
    return seed / 2147483648;
  };
  for (let k = 0; k < n; k++) {
    const scope: Record<string, number> = {};
    for (const v of vars) {
      const r = k % 2 === 0 ? 0.1 + rnd() * 2.9 : rnd() * 6 - 3;
      scope[v] = Math.round(r * 1000) / 1000 || 0.37;
    }
    yield scope;
  }
}

type Evaluator = (scope: Record<string, number>) => number | null;

function evaluator(latex: string, vars: string[]): Evaluator {
  const f = compile(splitVariables(latexToExpr(latex), vars));
  return (scope) => {
    try {
      const v = f.evaluate({ ...scope });
      return typeof v === 'number' && Number.isFinite(v) ? v : null; // complex or undefined here: skip this point
    } catch {
      return null;
    }
  };
}

/**
 * true: equivalent. false: different. null: the answer uses notation the
 * checker can't evaluate, so a person should mark it rather than the
 * student silently losing the marks.
 */
export function mathEquivalent(answerLatex: string, acceptLatex: string, vars: string[] = ['x']): boolean | null {
  if (!answerLatex.trim()) return false;
  const a = splitEquation(answerLatex);
  const b = splitEquation(acceptLatex);
  if (Boolean(a.lhs) !== Boolean(b.lhs)) return false;
  let fa: Evaluator, fb: Evaluator;
  try {
    // Equations compare (lhs - rhs) up to a constant factor, so x=3 matches 3=x and 2x=6.
    fa = a.lhs ? evaluator(`(${a.lhs})-(${a.rhs})`, vars) : evaluator(a.rhs, vars);
  } catch {
    return null;
  }
  try {
    fb = b.lhs ? evaluator(`(${b.lhs})-(${b.rhs})`, vars) : evaluator(b.rhs, vars);
  } catch {
    return false;
  }
  const equation = Boolean(a.lhs);
  let ratio: number | null = null;
  let compared = 0;
  for (const scope of points(vars, 40)) {
    const va = fa(scope);
    const vb = fb(scope);
    if (va === null || vb === null) continue;
    const tol = 1e-11 * Math.max(1, Math.abs(va), Math.abs(vb));
    if (equation) {
      if (Math.abs(vb) < tol) {
        if (Math.abs(va) > tol) return false;
      } else {
        const r = va / vb;
        if (ratio === null) ratio = r;
        if (Math.abs(r - ratio) > 1e-9 * Math.max(1, Math.abs(ratio)) || ratio === 0) return false;
      }
    } else if (Math.abs(va - vb) > tol) return false;
    compared++;
    if (compared >= 10) break;
  }
  return compared >= 3 ? true : null;
}
