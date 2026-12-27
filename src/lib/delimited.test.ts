import { describe, expect, it } from 'vitest'
import { replaceDelimited } from './delimited'

const regexReplace = (s: string, re: RegExp) => s.replace(re, (_, m: string) => `<${m}>`)
const scan = (s: string, open: string, close: string) => replaceDelimited(s, open, close, (m) => `<${m}>`)

describe('replaceDelimited', () => {
  const samples = ['$$x$$ and $$y$$', '$$$a$$', '$$$$', '$$ $$', 'a $$b', '$$a$$$$b$$c', '', 'no math', '$$\nx\n$$']
  it('matches the lazy regex it replaces for $$…$$', () => {
    for (const s of samples) expect(scan(s, '$$', '$$')).toBe(regexReplace(s, /\$\$([\s\S]+?)\$\$/g))
  })
  it('matches the lazy regex for \\[…\\] and \\(…\\)', () => {
    const more = ['\\[x\\] \\(y\\)', '\\[\\]', '\\[ \\]\\]', '\\(\\(a\\)', 'x \\( unclosed']
    for (const s of more) {
      expect(scan(s, '\\[', '\\]')).toBe(regexReplace(s, /\\\[([\s\S]+?)\\\]/g))
      expect(scan(s, '\\(', '\\)')).toBe(regexReplace(s, /\\\(([\s\S]+?)\\\)/g))
    }
  })
  it('stays fast on thousands of unclosed openers', () => {
    const s = '\\['.repeat(200_000)
    const t = performance.now()
    expect(scan(s, '\\[', '\\]')).toBe(s)
    expect(performance.now() - t).toBeLessThan(200)
  })
})
