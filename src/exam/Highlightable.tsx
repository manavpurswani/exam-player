import { useEffect, useLayoutEffect, useRef, useState } from 'react';

type Range2 = [number, number];

/** All text nodes under root, in document order. */
function textNodes(root: Node): Text[] {
  const out: Text[] = [];
  const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  for (let n = w.nextNode(); n; n = w.nextNode()) out.push(n as Text);
  return out;
}

function offsetOf(root: Node, node: Node, offset: number): number {
  let total = 0;
  for (const t of textNodes(root)) {
    if (t === node) return total + offset;
    total += t.data.length;
  }
  // node is an element: offset counts child nodes
  if (node.nodeType === Node.ELEMENT_NODE) {
    const child = node.childNodes[offset];
    if (!child) return total;
    const first = textNodes(child)[0];
    return first ? offsetOf(root, first, 0) : total;
  }
  return total;
}

function merge(ranges: Range2[]): Range2[] {
  const s = [...ranges].sort((a, b) => a[0] - b[0]);
  const out: Range2[] = [];
  for (const r of s) {
    const last = out[out.length - 1];
    if (last && r[0] <= last[1]) last[1] = Math.max(last[1], r[1]);
    else out.push([...r] as Range2);
  }
  return out;
}

function apply(root: HTMLElement, ranges: Range2[]) {
  ranges.forEach(([start, end], i) => {
    let pos = 0;
    for (const t of textNodes(root)) {
      const len = t.data.length;
      const a = Math.max(start, pos);
      const b = Math.min(end, pos + len);
      if (a < b && !t.parentElement?.closest('.katex, mark.ep-hl')) {
        const mid = t.splitText(a - pos);
        mid.splitText(b - a);
        const mark = document.createElement('mark');
        mark.className = 'ep-hl';
        mark.dataset.i = String(i);
        mid.replaceWith(mark);
        mark.appendChild(mid);
      }
      pos += len;
      if (pos >= end) break;
    }
  });
}

/**
 * Renders pack HTML and lets the student highlight passages by selecting text.
 * Highlights are stored as text offsets so they survive reloads and re-renders.
 */
export function Highlightable({
  html,
  ranges,
  onChange,
  className = '',
}: {
  html: string;
  ranges: Range2[];
  onChange: (r: Range2[]) => void;
  className?: string;
}) {
  const ref = useRef<HTMLDivElement>(null);
  const [menu, setMenu] = useState<{ x: number; y: number; add?: Range2; remove?: number } | null>(null);

  useLayoutEffect(() => {
    const el = ref.current;
    if (!el) return;
    el.innerHTML = html;
    apply(el, ranges);
  }, [html, ranges]);

  useEffect(() => {
    if (!menu) return;
    const close = (e: Event) => {
      if (!(e.target as HTMLElement).closest('[data-hl-menu]')) setMenu(null);
    };
    const onKey = (e: KeyboardEvent) => e.key === 'Escape' && setMenu(null);
    document.addEventListener('pointerdown', close);
    document.addEventListener('keydown', onKey);
    return () => {
      document.removeEventListener('pointerdown', close);
      document.removeEventListener('keydown', onKey);
    };
  }, [menu]);

  const onPointerUp = (e: React.PointerEvent) => {
    const el = ref.current!;
    const host = el.getBoundingClientRect();
    const sel = window.getSelection();
    if (sel && !sel.isCollapsed && sel.rangeCount) {
      const r = sel.getRangeAt(0);
      if (!el.contains(r.commonAncestorContainer)) return;
      const a = offsetOf(el, r.startContainer, r.startOffset);
      const b = offsetOf(el, r.endContainer, r.endOffset);
      if (b - a < 1) return;
      const rect = r.getBoundingClientRect();
      setMenu({ x: rect.left + rect.width / 2 - host.left, y: rect.top - host.top, add: [a, b] });
      return;
    }
    const mark = (e.target as HTMLElement).closest('mark.ep-hl') as HTMLElement | null;
    if (mark) {
      const rect = mark.getBoundingClientRect();
      setMenu({ x: rect.left + rect.width / 2 - host.left, y: rect.top - host.top, remove: Number(mark.dataset.i) });
    }
  };

  return (
    <div className="relative">
      <div ref={ref} className={`prose-exam ${className}`} onPointerUp={onPointerUp} />
      {menu && (
        <div
          data-hl-menu
          className="absolute z-20 -translate-x-1/2 -translate-y-full pb-2"
          style={{ left: menu.x, top: menu.y }}
        >
          <div className="flex overflow-hidden rounded-lg border border-line bg-surface text-sm shadow-[var(--shadow)]">
            {menu.add && (
              <button
                type="button"
                className="flex items-center gap-2 px-3 py-1.5 hover:bg-sunk"
                onClick={() => {
                  onChange(merge([...ranges, menu.add!]));
                  window.getSelection()?.removeAllRanges();
                  setMenu(null);
                }}
              >
                <span className="h-3 w-3 rounded-sm" style={{ background: 'var(--mark)' }} /> Highlight
              </button>
            )}
            {menu.remove !== undefined && (
              <button
                type="button"
                className="px-3 py-1.5 hover:bg-sunk"
                onClick={() => {
                  onChange(ranges.filter((_, i) => i !== menu.remove));
                  setMenu(null);
                }}
              >
                Remove highlight
              </button>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
