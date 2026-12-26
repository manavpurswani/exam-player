import { useEffect, useState } from 'react';
import { usePrefs } from '../lib/prefs';

const BAND = { sm: 2.2, md: 5.2, lg: 8.4 }; // in rem: about one, three and five lines of exam text

/**
 * Line focus: a reading band that follows the pointer (or Alt + arrow keys) and
 * dims the rest of the screen. It never takes clicks, so everything under it
 * still works. Positioned with transforms only.
 */
function LineFocus({ size }: { size: keyof typeof BAND }) {
  const [y, setY] = useState(() => window.innerHeight / 3);
  const rem = parseFloat(getComputedStyle(document.documentElement).fontSize) || 16;
  const h = BAND[size] * rem;
  useEffect(() => {
    const move = (e: PointerEvent) => setY(e.clientY);
    const key = (e: KeyboardEvent) => {
      if (!e.altKey || (e.key !== 'ArrowUp' && e.key !== 'ArrowDown')) return;
      e.preventDefault();
      setY((v) => Math.min(window.innerHeight - h / 2, Math.max(h / 2, v + (e.key === 'ArrowUp' ? -1 : 1) * Math.max(rem * 1.6, h / 3))));
    };
    window.addEventListener('pointermove', move, { passive: true });
    window.addEventListener('pointerdown', move, { passive: true });
    window.addEventListener('keydown', key);
    return () => {
      window.removeEventListener('pointermove', move);
      window.removeEventListener('pointerdown', move);
      window.removeEventListener('keydown', key);
    };
  }, [h, rem]);
  const top = y - h / 2;
  const shade = 'rgb(8 10 14 / 0.6)';
  return (
    <div aria-hidden="true" className="pointer-events-none fixed inset-0 z-[90] overflow-hidden" data-testid="line-focus">
      <div className="absolute inset-x-0 top-0 h-screen" style={{ background: shade, transform: `translateY(${top - window.innerHeight}px)` }} />
      <div className="absolute inset-x-0 top-0 h-screen" style={{ background: shade, transform: `translateY(${top + h}px)` }} />
      <div className="absolute inset-x-0 top-0 border-y-2 border-accent" style={{ height: h, transform: `translateY(${top}px)` }} />
    </div>
  );
}

/** Everything that sits over the whole app: colour overlay and line focus. */
export function ScreenOverlays() {
  const p = usePrefs();
  return (
    <>
      <div className="ep-overlay" aria-hidden="true" />
      {p.lineFocus && <LineFocus size={p.lineFocusSize} />}
    </>
  );
}
