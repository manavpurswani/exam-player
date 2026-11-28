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
        // \sin^2 x  ->  sin(x)^2 is rare in answers; support \sin x and \sin(x)
        while (s[i] === ' ') i++;
        if (s[i] === '(' || s.startsWith('\\left(', i)) {
          out += ` ${FUNCS[name]}`;
        } else {
          const [a, j] = readArg(s, i);
          out += ` ${FUNCS[name]}(${latexToExpr(a)})`;
          i = j;
        }
      } else {
        throw new Error(`unsupported \\${name}`);
      }
      continue;
    }
    const ch = s[i];
    if (ch === '^' || ch === '_') {
      const [a, j] = readArg(s, i + 1);
      if (ch === '^') out += `^(${latexToExpr(a)})`;
      // subscripts are dropped (x_1 is treated as x1 below is out of scope)
      i = j;
      continue;
    }
    if (ch === '{') out += '(';
    else if (ch === '}') out += ')';
    else out += ch;
    i++;
  }
  // implicit multiplication between a closing bracket or a single-letter
  // variable and an opening bracket: (x+1)(x-1), x(x+1)
  return out.replace(/\)\s*\(/g, ')*(').replace(/(^|[^a-zA-Z])([a-zA-Z])\s*\(/g, (m, pre, v) => (FUNCS[v] ? m : `${pre}${v}*(`));
}

function splitEquation(latex: string): { lhs?: string; rhs: string } {
  const parts = latex.split('=');
  if (parts.length === 2) return { lhs: parts[0].trim(), rhs: parts[1].trim() };
  return { rhs: latex };
}

/** Deterministic pseudo-random points so marking is reproducible. */
function* points(vars: string[], n: number) {
  let seed = 12345;
  const rnd = () => {
    seed = (seed * 1103515245 + 12345) % 2147483648;
    return seed / 2147483648;
  };
  for (let k = 0; k < n; k++) {
    const scope: Record<string, number> = {};
    for (const v of vars) scope[v] = Math.round((rnd() * 6 - 3) * 1000) / 1000 || 0.37;
    yield scope;
  }
}

export function mathEquivalent(answerLatex: string, acceptLatex: string, vars: string[] = ['x']): boolean {
  try {
    const a = splitEquation(answerLatex);
    const b = splitEquation(acceptLatex);
    if (b.lhs && a.lhs && a.lhs.replace(/\s/g, '') !== b.lhs.replace(/\s/g, '')) return false;
    const fa = compile(latexToExpr(a.rhs));
    const fb = compile(latexToExpr(b.rhs));
    let compared = 0;
    for (const scope of points(vars, 24)) {
      let va: unknown, vb: unknown;
      try {
        va = fa.evaluate({ ...scope });
        vb = fb.evaluate({ ...scope });
      } catch {
        continue;
      }
      if (typeof va !== 'number' || typeof vb !== 'number') return false;
      if (!Number.isFinite(va) || !Number.isFinite(vb)) continue;
      const tol = 1e-6 * Math.max(1, Math.abs(va), Math.abs(vb));
      if (Math.abs(va - vb) > tol) return false;
      compared++;
      if (compared >= 8) break;
    }
    return compared >= 3;
  } catch {
    return false;
  }
}
