// @ts-expect-error node builtins, available in the vitest node environment
import { readdirSync, readFileSync, statSync } from 'node:fs'
import { describe, expect, it } from 'vitest'

// A numeric question that asks for "3 significant figures" must accept the
// correctly rounded answer. Twice a key was stored at a different precision
// (1246 for 1250 J, 1.385 for 1.38) and marked right answers wrong.
const WORDS: Record<string, number> = { one: 1, two: 2, three: 3, four: 4, five: 5, '1': 1, '2': 2, '3': 3, '4': 4, '5': 5 }
const SF = /(\w+)\s+(?:significant figures|s\.?\s?f\.?|cifras significativas|chiffres significatifs|signifikante)/i
const DP = /(\w+)\s+(?:decimal places|d\.p\.|cifras decimales|decimales|décimales|Nachkommastellen|casas decimais)/i

function packs(dir: string): string[] {
  return readdirSync(dir).flatMap((f: string) => {
    const p = `${dir}/${f}`
    return statSync(p).isDirectory() ? packs(p) : p.endsWith('.json') ? [p] : []
  })
}

describe('stated precision', () => {
  const cases: [string, number, number, number][] = []
  for (const f of packs('packs')) {
    const pack = JSON.parse(readFileSync(f, 'utf8'))
    for (const s of pack.sections)
      for (const q of s.questions) {
        if (q.type !== 'numeric') continue
        const sf = SF.exec(q.prompt)?.[1]?.toLowerCase()
        const dp = DP.exec(q.prompt)?.[1]?.toLowerCase()
        let rounded: number | null = null
        if (sf && WORDS[sf]) rounded = Number(q.answer.toPrecision(WORDS[sf]))
        if (dp && WORDS[dp]) rounded = Number(q.answer.toFixed(WORDS[dp]))
        if (rounded !== null) cases.push([`${pack.id} ${q.id}`, q.answer, rounded, q.tolerance ?? 0])
      }
  }
  it('finds the questions that state a precision', () => {
    expect(cases.length).toBeGreaterThan(40)
  })
  it.each(cases)('%s accepts its correctly rounded answer', (_id, answer, rounded, tol) => {
    expect(Math.abs(rounded - answer)).toBeLessThanOrEqual(tol + 1e-9)
  })
})
