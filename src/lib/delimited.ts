/**
 * Replace open…close spans (non-empty, shortest match), like /open([\s\S]+?)close/g
 * but in linear time: a lazy regex rescans to the end for every unclosed opener,
 * so a pack full of "\\[" could freeze the tab.
 */
export function replaceDelimited(s: string, open: string, close: string, fn: (inner: string) => string): string {
  let out = '';
  let from = 0;
  for (;;) {
    const i = s.indexOf(open, from);
    if (i < 0) break;
    const j = s.indexOf(close, i + open.length + 1);
    if (j < 0) break;
    out += s.slice(from, i) + fn(s.slice(i + open.length, j));
    from = j + close.length;
  }
  return out + s.slice(from);
}
