import { MathfieldElement } from 'mathlive';
import { useMemo, useRef, useState } from 'react';
import type { LongQuestion } from '../pack/types';
import { renderMarkdown } from '../lib/md';
import { Button, textareaCls } from '../ui/kit';
import { useT, useUiLang } from '../lib/i18n';

MathfieldElement.fontsDirectory = new URL('mathlive-fonts/', document.baseURI).href;
MathfieldElement.soundsDirectory = null;

function wordCount(s: string) {
  return s.replace(/\$[^$]*\$/g, ' x ').trim() ? s.replace(/\$[^$]*\$/g, ' x ').trim().split(/\s+/).length : 0;
}

/**
 * Extended answers: essays, explanations, and (with `math: true`) proofs and
 * worked solutions that mix prose with equations. Equations are stored as
 * $LaTeX$ inside the text, so the answer stays plain text anyone can read.
 */
export default function LongAnswer({ q, value, onChange }: { q: LongQuestion; value: string; onChange: (v: string) => void }) {
  const area = useRef<HTMLTextAreaElement>(null);
  const t = useT();
  const lang = useUiLang();
  const mf = useRef<MathfieldElement>(null);
  const [inserting, setInserting] = useState(false);
  const preview = useMemo(() => (q.math && value.includes('$') ? renderMarkdown(value) : ''), [q.math, value]);
  const words = wordCount(value);

  const insert = () => {
    const latex = mf.current?.value.trim();
    if (!latex) return setInserting(false);
    const el = area.current!;
    const at = el.selectionStart ?? value.length;
    const before = value.slice(0, at);
    const after = value.slice(el.selectionEnd ?? at);
    const pad = before && !/\s$/.test(before) ? ' ' : '';
    const next = `${before}${pad}$${latex}$ ${after}`;
    onChange(next);
    setInserting(false);
    requestAnimationFrame(() => {
      el.focus();
      const pos = (before + pad).length + latex.length + 3;
      el.setSelectionRange(pos, pos);
    });
  };

  return (
    <div>
      {q.math && (
        <div className="mb-2 flex flex-wrap items-center gap-2">
          <Button size="sm" onClick={() => setInserting((v) => !v)} aria-expanded={inserting}>
            <span className="font-serif italic">√x</span> {t('insertEquation')}
          </Button>
          <span className="text-xs text-muted">{t('eqHint')}</span>
        </div>
      )}
      {inserting && (
        <div className="mb-3 rounded-xl border border-line bg-sunk p-3">
          <math-field ref={mf as never} math-virtual-keyboard-policy="auto" aria-label={t('eqToInsert')} />
          <div className="mt-2 flex gap-2">
            <Button size="sm" variant="primary" onClick={insert}>{t('insert')}</Button>
            <Button size="sm" variant="ghost" onClick={() => setInserting(false)}>{t('cancel')}</Button>
          </div>
        </div>
      )}
      <textarea
        ref={area}
        lang={lang}
        aria-label={t('yourAnswer')}
        className={`${textareaCls} min-h-[40vh] font-serif text-[length:var(--read)] leading-relaxed`}
        value={value}
        spellCheck={false}
        onChange={(e) => onChange(e.target.value)}
      />
      <p className={`mt-1.5 text-right text-xs num ${q.wordLimit && words > q.wordLimit ? 'text-bad' : 'text-muted'}`}>
        {words === 1 ? t('wordOne') : t('wordMany', { n: words })}
        {q.wordLimit ? ` ${t('ofLimit', { n: q.wordLimit })}` : ''}
      </p>
      {preview && (
        <div className="mt-3">
          <p className="mb-1 text-xs font-semibold uppercase tracking-wide text-muted">{t('howItReads')}</p>
          <div className="prose-exam rounded-xl border border-line bg-surface px-4 py-3" dangerouslySetInnerHTML={{ __html: preview }} />
        </div>
      )}
    </div>
  );
}
