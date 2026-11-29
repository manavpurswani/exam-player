import type { ReactNode } from 'react';

/**
 * The examiner's red pen. Hand-drawn marks that sit on top of text, complete
 * at rest (no JavaScript, reduced motion, a background tab), drawn in once
 * with a CSS stroke animation otherwise. Decorative: hidden from screen readers.
 */

/** A quick underline swipe beneath a phrase, kept on one line. */
export function PenUnderline({ children }: { children: ReactNode }) {
  return (
    <span className="relative inline-block whitespace-nowrap">
      {children}
      <svg aria-hidden viewBox="0 0 300 20" preserveAspectRatio="none" className="pointer-events-none absolute -bottom-[0.18em] left-[-2%] h-[0.32em] w-[104%] overflow-visible">
        <path className="pen-stroke pen-draw" pathLength={1} strokeWidth={4.5} vectorEffect="non-scaling-stroke" d="M3 13 C 60 6, 140 4, 297 9 M 40 17 C 120 12, 200 12, 260 14" />
      </svg>
    </span>
  );
}

/** A loose ring around a score, the way a marker circles the total. */
export function PenCircle({ children, className = '' }: { children: ReactNode; className?: string }) {
  return (
    <span className={`relative inline-flex items-baseline px-4 py-2 ${className}`}>
      {children}
      <svg aria-hidden viewBox="0 0 200 100" preserveAspectRatio="none" className="pointer-events-none absolute inset-0 h-full w-full overflow-visible">
        <path className="pen-stroke pen-draw" pathLength={1} strokeWidth={2.5} vectorEffect="non-scaling-stroke" d="M128 6 C 60 0, 6 18, 8 52 C 10 86, 70 98, 120 94 C 176 90, 198 66, 192 40 C 186 14, 140 2, 92 8" />
      </svg>
    </span>
  );
}

/** A tick in the margin. */
export function PenTick({ className = 'size-5' }: { className?: string }) {
  return (
    <svg aria-hidden viewBox="0 0 24 24" className={`shrink-0 ${className}`}>
      <path className="pen-stroke pen-draw" pathLength={1} strokeWidth={2.6} d="M4 13.5 L9.5 19 L20.5 5" />
    </svg>
  );
}
