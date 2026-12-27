// Vitest stubs CSS imports (even ?raw), so read the file directly.
// @ts-expect-error Node's types aren't installed; tests run in Node.
import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';

// text-wrap is a shorthand that resets text-wrap-mode. Unlayered, it beats
// Tailwind's layered `truncate` and long titles wrap instead of truncating.
describe('global styles', () => {
  it('keeps text-wrap rules inside a cascade layer', () => {
    const css = (readFileSync(new URL('../styles.css', import.meta.url), 'utf8') as string).replace(/(^|\s)\/\*[\s\S]*?\*\//g, '$1');
    expect(css).toMatch(/text-wrap\s*:/);
    let depth = 0;
    let layerDepth = -1;
    const lines = css.split('\n');
    for (const line of lines) {
      if (/@layer\s+\w+\s*\{/.test(line) && layerDepth < 0) layerDepth = depth;
      if (/text-wrap\s*:/.test(line)) expect(layerDepth >= 0 && depth > layerDepth, line.trim()).toBe(true);
      depth += (line.match(/\{/g) ?? []).length - (line.match(/\}/g) ?? []).length;
      if (layerDepth >= 0 && depth <= layerDepth) layerDepth = -1;
    }
  });
});
