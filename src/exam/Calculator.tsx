import { motion, useDragControls } from 'framer-motion';
import { evaluate, compile } from 'mathjs';
import { useEffect, useMemo, useRef, useState } from 'react';
import type { Calculator as Kind } from '../pack/types';

const NAMES: Record<Kind, string> = { none: '', basic: 'Basic calculator', scientific: 'Scientific calculator', graphing: 'Graphing calculator' };

function degScope(deg: boolean) {
  if (!deg) return {};
  const r = Math.PI / 180;
  return {
    sin: (x: number) => Math.sin(x * r),
    cos: (x: number) => Math.cos(x * r),
    tan: (x: number) => Math.tan(x * r),
    asin: (x: number) => Math.asin(x) / r,
    acos: (x: number) => Math.acos(x) / r,
    atan: (x: number) => Math.atan(x) / r,
  };
}

function fmt(v: unknown): string {
  if (typeof v === 'number') {
    if (!Number.isFinite(v)) return v > 0 ? '∞' : v < 0 ? '-∞' : 'Error';
    const r = Number(v.toPrecision(12));
    return Math.abs(r) >= 1e12 || (Math.abs(r) < 1e-9 && r !== 0) ? r.toExponential(8) : String(r);
  }
  if (typeof v === 'boolean') return String(v);
  return 'Error';
}

function toMath(expr: string) {
  return expr.replace(/×/g, '*').replace(/÷/g, '/').replace(/−/g, '-').replace(/π/g, 'pi').replace(/√\(/g, 'sqrt(').replace(/(\d)%/g, '($1/100)');
}

const BASIC = [
  ['C', '(', ')', '÷'],
  ['7', '8', '9', '×'],
  ['4', '5', '6', '−'],
  ['1', '2', '3', '+'],
  ['0', '.', '⌫', '='],
];
const SCI = [
  ['sin(', 'cos(', 'tan(', '^'],
  ['asin(', 'acos(', 'atan(', '√('],
  ['ln(', 'log10(', 'π', 'e'],
  ['x²', '1/x', 'Ans', '%'],
];

function Graph({ fns, deg }: { fns: string[]; deg: boolean }) {
  const canvas = useRef<HTMLCanvasElement>(null);
  const [view, setView] = useState({ cx: 0, cy: 0, scale: 10 });
  const compiled = useMemo(
    () =>
      fns.map((f) => {
        try {
          return f.trim() ? compile(toMath(f)) : null;
        } catch {
          return null;
        }
      }),
    [fns],
  );
  useEffect(() => {
    const c = canvas.current!;
    const dpr = window.devicePixelRatio || 1;
    const w = c.clientWidth;
    const h = c.clientHeight;
    c.width = w * dpr;
    c.height = h * dpr;
    const g = c.getContext('2d')!;
    g.scale(dpr, dpr);
    const css = getComputedStyle(document.documentElement);
    const ink = css.getPropertyValue('--ink').trim();
    const line = css.getPropertyValue('--line').trim();
    const colors = [css.getPropertyValue('--accent').trim(), '#c2410c', '#15803d', '#9333ea'];
    const sx = (x: number) => w / 2 + ((x - view.cx) * w) / (2 * view.scale);
    const sy = (y: number) => h / 2 - ((y - view.cy) * w) / (2 * view.scale);
    g.clearRect(0, 0, w, h);
    const step = Math.pow(10, Math.floor(Math.log10(view.scale)));
    g.strokeStyle = line;
    g.lineWidth = 1;
    g.font = '10px ui-monospace, monospace';
    g.fillStyle = ink;
    for (let x = Math.ceil((view.cx - view.scale) / step) * step; x <= view.cx + view.scale; x += step) {
      g.beginPath();
      g.moveTo(sx(x), 0);
      g.lineTo(sx(x), h);
      g.stroke();
    }
    const yr = (view.scale * h) / w;
    for (let y = Math.ceil((view.cy - yr) / step) * step; y <= view.cy + yr; y += step) {
      g.beginPath();
      g.moveTo(0, sy(y));
      g.lineTo(w, sy(y));
      g.stroke();
    }
    g.strokeStyle = ink;
    g.lineWidth = 1.2;
    g.beginPath();
    g.moveTo(sx(0), 0);
    g.lineTo(sx(0), h);
    g.moveTo(0, sy(0));
    g.lineTo(w, sy(0));
    g.stroke();
    g.fillText(String(Number((view.cx + view.scale).toPrecision(3))), w - 28, sy(0) - 4);
    g.fillText(String(Number((view.cy + yr).toPrecision(3))), sx(0) + 4, 12);
    compiled.forEach((f, i) => {
      if (!f) return;
      g.strokeStyle = colors[i % colors.length];
      g.lineWidth = 2;
      g.beginPath();
      let pen = false;
      for (let px = 0; px <= w; px++) {
        const x = view.cx + ((px - w / 2) * 2 * view.scale) / w;
        let y: number;
        try {
          y = Number(f.evaluate({ x, ...degScope(deg) }));
        } catch {
          y = NaN;
        }
        const py = sy(y);
        if (!Number.isFinite(y) || Math.abs(py) > h * 4) {
          pen = false;
          continue;
        }
        if (pen) g.lineTo(px, py);
        else g.moveTo(px, py);
        pen = true;
      }
      g.stroke();
    });
  }, [compiled, view, deg]);
  const zoom = (k: number) => setView((v) => ({ ...v, scale: Math.min(1e4, Math.max(0.01, v.scale * k)) }));
  const pan = (dx: number, dy: number) => setView((v) => ({ ...v, cx: v.cx + dx * v.scale * 0.25, cy: v.cy + dy * v.scale * 0.25 }));
  return (
    <div>
      <canvas ref={canvas} className="h-56 w-full rounded-lg border border-line bg-surface" aria-label="Graph of the functions entered" role="img" />
      <div className="mt-1.5 flex flex-wrap gap-1 text-xs">
        {[
          ['−', () => zoom(1.5), 'Zoom out'],
          ['+', () => zoom(1 / 1.5), 'Zoom in'],
          ['←', () => pan(-1, 0), 'Pan left'],
          ['→', () => pan(1, 0), 'Pan right'],
          ['↑', () => pan(0, 1), 'Pan up'],
          ['↓', () => pan(0, -1), 'Pan down'],
          ['Reset', () => setView({ cx: 0, cy: 0, scale: 10 }), 'Reset view'],
        ].map(([l, f, a]) => (
          <button key={a as string} type="button" aria-label={a as string} onClick={f as () => void} className="h-7 min-w-7 rounded-md border border-line px-2 hover:bg-sunk">
            {l as string}
          </button>
        ))}
      </div>
    </div>
  );
}

export function Calculator({ kind, onClose }: { kind: Kind; onClose: () => void }) {
  const drag = useDragControls();
  const [expr, setExpr] = useState('');
  const [result, setResult] = useState('');
  const [ans, setAns] = useState(0);
  const [deg, setDeg] = useState(false);
  const [history, setHistory] = useState<{ e: string; r: string }[]>([]);
  const [fns, setFns] = useState(['', '', '']);
  const input = useRef<HTMLInputElement>(null);
  const sci = kind !== 'basic';

  const run = () => {
    if (!expr.trim()) return;
    try {
      const v = evaluate(toMath(expr), { Ans: ans, ...(sci ? degScope(deg) : {}) });
      const r = fmt(v);
      setResult(r);
      if (typeof v === 'number') setAns(v);
      setHistory((h) => [{ e: expr, r }, ...h].slice(0, 6));
    } catch {
      setResult('Error');
    }
  };
  const press = (k: string) => {
    if (k === 'C') return setExpr(''), setResult('');
    if (k === '⌫') return setExpr((e) => e.slice(0, -1));
    if (k === '=') return run();
    if (k === 'x²') return setExpr((e) => e + '^2');
    if (k === '1/x') return setExpr((e) => `1/(${e || 'Ans'})`);
    setExpr((e) => e + k);
    input.current?.focus();
  };

  return (
    <motion.div
      drag
      dragControls={drag}
      dragListener={false}
      dragMomentum={false}
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.15, ease: 'easeOut' }}
      role="dialog"
      aria-label={NAMES[kind]}
      className={`fixed right-4 top-20 z-40 rounded-2xl border border-line bg-surface shadow-[var(--shadow)] ${kind === 'graphing' ? 'w-[min(94vw,420px)]' : 'w-[min(94vw,320px)]'}`}
    >
      <div onPointerDown={(e) => drag.start(e)} className="flex cursor-grab touch-none items-center justify-between rounded-t-2xl border-b border-line bg-sunk px-3 py-2 active:cursor-grabbing">
        <span className="text-sm font-semibold">{NAMES[kind]}</span>
        <div className="flex items-center gap-1">
          {sci && (
            <button type="button" onClick={() => setDeg(!deg)} className="rounded-md border border-line bg-surface px-2 py-0.5 text-xs font-semibold" aria-label={`Angle unit: ${deg ? 'degrees' : 'radians'}. Switch`}>
              {deg ? 'DEG' : 'RAD'}
            </button>
          )}
          <button type="button" onClick={onClose} className="rounded-md p-1 text-muted hover:bg-surface" aria-label="Close calculator">
            <svg width="16" height="16" viewBox="0 0 18 18" aria-hidden="true"><path d="M4 4l10 10M14 4L4 14" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" /></svg>
          </button>
        </div>
      </div>
      <div className="max-h-[75vh] overflow-y-auto p-3">
        {kind === 'graphing' && (
          <div className="mb-3 space-y-1.5">
            {fns.map((f, i) => (
              <label key={i} className="flex items-center gap-2 text-sm">
                <span className="num w-10 shrink-0 text-muted">y{i + 1} =</span>
                <input
                  value={f}
                  onChange={(e) => setFns((xs) => xs.map((x, j) => (j === i ? e.target.value : x)))}
                  placeholder={i === 0 ? 'x^2 - 2' : ''}
                  className="num h-8 w-full rounded-md border border-line bg-surface px-2 text-sm"
                  aria-label={`Function y${i + 1}`}
                />
              </label>
            ))}
            <Graph fns={fns} deg={deg} />
          </div>
        )}
        <div className="mb-2 rounded-lg border border-line bg-ground px-3 py-2">
          <div className="h-4 truncate text-right text-xs text-muted num">{history[0] ? `${history[0].e} =` : ''}</div>
          <input
            ref={input}
            value={expr}
            onChange={(e) => setExpr(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && run()}
            className="num w-full bg-transparent text-right text-lg outline-none"
            aria-label="Expression"
            inputMode={kind === 'basic' ? 'decimal' : 'text'}
          />
          <div className="num h-7 text-right text-xl font-semibold" aria-live="polite">{result}</div>
        </div>
        {sci && (
          <div className="mb-1.5 grid grid-cols-4 gap-1.5">
            {SCI.flat().map((k) => (
              <button key={k} type="button" onClick={() => press(k)} className="num h-9 rounded-md bg-sunk text-[13px] hover:brightness-95 active:scale-[0.97]">
                {k.replace('(', '').replace('log10', 'log')}
              </button>
            ))}
          </div>
        )}
        <div className="grid grid-cols-4 gap-1.5">
          {BASIC.flat().map((k) => (
            <button
              key={k}
              type="button"
              onClick={() => press(k)}
              className={`num h-11 rounded-md text-base active:scale-[0.97] ${k === '=' ? 'bg-accent text-accent-ink' : /[0-9.]/.test(k) ? 'border border-line bg-surface hover:bg-sunk' : 'bg-sunk hover:brightness-95'}`}
            >
              {k}
            </button>
          ))}
        </div>
      </div>
    </motion.div>
  );
}
