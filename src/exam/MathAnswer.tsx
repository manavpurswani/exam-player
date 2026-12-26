import { MathfieldElement } from 'mathlive';
import { useEffect, useRef } from 'react';

// Fonts are copied into the build (scripts/build-library.mjs) so the editor works offline.
MathfieldElement.fontsDirectory = new URL('mathlive-fonts/', document.baseURI).href;
MathfieldElement.soundsDirectory = null;

const TEMPLATES: { label: string; latex: string; insert: string }[] = [
  { label: 'Fraction', latex: '\\frac{a}{b}', insert: '\\frac{#@}{#?}' },
  { label: 'Power', latex: 'x^n', insert: '#@^{#?}' },
  { label: 'Square root', latex: '\\sqrt{x}', insert: '\\sqrt{#0}' },
  { label: 'nth root', latex: '\\sqrt[n]{x}', insert: '\\sqrt[#?]{#0}' },
  { label: 'Pi', latex: '\\pi', insert: '\\pi' },
  { label: 'Absolute value', latex: '|x|', insert: '\\left|#0\\right|' },
];

export default function MathAnswer({ value, onChange, readOnly = false }: { value: string; onChange: (latex: string) => void; readOnly?: boolean }) {
  const ref = useRef<MathfieldElement>(null);
  const cb = useRef(onChange);
  cb.current = onChange;

  useEffect(() => {
    const mf = ref.current;
    if (!mf) return;
    mf.menuItems = [];
    mf.smartFence = true;
    const on = () => cb.current(mf.value);
    mf.addEventListener('input', on);
    return () => mf.removeEventListener('input', on);
  }, []);

  useEffect(() => {
    const mf = ref.current;
    if (mf && mf.value !== value) mf.value = value;
  }, [value]);

  useEffect(() => {
    if (ref.current) ref.current.readOnly = readOnly;
  }, [readOnly]);

  return (
    <div>
      <p className="mb-2 text-sm font-medium text-muted" id="math-label">Your answer</p>
      <div className={`mb-2 flex flex-wrap gap-1.5 ${readOnly ? 'hidden' : ''}`} role="toolbar" aria-label="Insert maths">
        {TEMPLATES.map((t) => (
          <button
            key={t.label}
            type="button"
            title={t.label}
            aria-label={t.label}
            onPointerDown={(e) => e.preventDefault()}
            onClick={() => {
              ref.current?.executeCommand(['insert', t.insert]);
              ref.current?.focus();
            }}
            className="h-9 min-w-11 rounded-md border border-line bg-surface px-2 font-serif text-[15px] italic hover:bg-sunk"
          >
            {t.latex.replace(/\\frac\{a\}\{b\}/, 'a⁄b').replace('x^n', 'xⁿ').replace('\\sqrt[n]{x}', 'ⁿ√x').replace('\\sqrt{x}', '√x').replace('\\pi', 'π').replace('|x|', '|x|')}
          </button>
        ))}
      </div>
      <math-field ref={ref as never} aria-labelledby="math-label" math-virtual-keyboard-policy="auto" />
      <p className="mt-2 text-xs text-muted">Type <kbd className="num">/</kbd> for a fraction, <kbd className="num">^</kbd> for a power, <kbd className="num">sqrt</kbd> for a root. Arrow keys move between parts.</p>
    </div>
  );
}
