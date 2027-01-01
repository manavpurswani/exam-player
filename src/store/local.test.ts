// @ts-expect-error node builtin, available in the vitest node environment
import { readFileSync, readdirSync, statSync } from 'node:fs'
import { describe, expect, it } from 'vitest'
import { eraseLocal, exportLocal, LOCAL_KEYS } from './local'

function fakeStore(init: Record<string, string>) {
  const m = new Map(Object.entries(init))
  return { getItem: (k: string) => m.get(k) ?? null, removeItem: (k: string) => void m.delete(k), m }
}

function sources(dir: string): string[] {
  return readdirSync(dir).flatMap((f: string) => {
    const p = `${dir}/${f}`
    if (statSync(p).isDirectory()) return sources(p)
    return /\.tsx?$/.test(f) && !/\.test\./.test(f) ? [p] : []
  })
}

describe('local storage on the Your data page', () => {
  it('exports and erases every key', () => {
    const s = fakeStore({ 'ep-name': 'You', 'ep-teacher': 'Ms Example', 'ep-sitting': '{"time":1.5}', other: 'x' })
    expect(exportLocal(s)).toEqual({ 'ep-name': 'You', 'ep-teacher': 'Ms Example', 'ep-sitting': { time: 1.5 } })
    eraseLocal(s)
    expect([...s.m.keys()]).toEqual(['other'])
  })
  it('keeps names as typed, even when they look like JSON', () => {
    const s = fakeStore({ 'ep-name': '1e3', 'ep-teacher': '"Al"', 'ep-prefs': '{"text":"xl"}' })
    expect(exportLocal(s)).toEqual({ 'ep-name': '1e3', 'ep-teacher': '"Al"', 'ep-prefs': { text: 'xl' } })
  })
  it('lists every localStorage key the app writes', () => {
    const written = new Set<string>()
    for (const f of sources('src')) {
      const code: string = readFileSync(f, 'utf8')
      for (const m of code.matchAll(/localStorage\.setItem\(\s*['"]([^'"]+)['"]/g)) written.add(m[1])
      for (const m of code.matchAll(/const KEY = ['"](ep-[^'"]+)['"]/g)) written.add(m[1])
    }
    expect(written.size).toBeGreaterThan(2)
    for (const k of written) expect(LOCAL_KEYS as readonly string[]).toContain(k)
  })
})
