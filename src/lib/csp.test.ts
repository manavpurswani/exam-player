// Guards the Content-Security-Policy that vite.config.ts injects into the built page.
// @ts-expect-error node builtin, available in the vitest node environment
import { readFileSync } from 'node:fs'
import { describe, expect, it } from 'vitest'

const config: string = readFileSync('vite.config.ts', 'utf8')

describe('content security policy', () => {
  it('is injected into the built page', () => {
    expect(config).toMatch(/Content-Security-Policy/)
  })
  it('blocks plugins, base hijacks and form posts', () => {
    expect(config).toMatch(/object-src 'none'/)
    expect(config).toMatch(/base-uri 'self'/)
    expect(config).toMatch(/form-action 'none'/)
  })
  it('only lets images load from the app itself or inline data', () => {
    expect(config).toMatch(/img-src 'self' data: blob:/)
  })
  it('never allows unsafe-eval for scripts', () => {
    expect(config).not.toMatch(/'unsafe-eval'/)
  })
  it('allows only the pinned Pyodide folder on the CDN, not all of jsDelivr', () => {
    expect(config).toMatch(/https:\/\/cdn\.jsdelivr\.net\/pyodide\/v\$\{version\}\/full\//)
    expect(config).not.toMatch(/https:\/\/cdn\.jsdelivr\.net[ '"`]/)
  })
})

describe('markdown renderer', () => {
  const md: string = readFileSync('src/lib/md.ts', 'utf8')
  it('never returns raw pack text when KaTeX throws', () => {
    const catchBlock = md.slice(md.indexOf('function renderMath'), md.indexOf('function escapeHtml'))
    expect(catchBlock).toMatch(/catch \{[\s\S]*return escapeHtml\(src\)/)
    expect(catchBlock).not.toMatch(/return src;/)
  })
  it('strips the maths placeholder from pack text before stashing', () => {
    expect(md).toMatch(/src\.replaceAll\(MARK, ''\)/)
  })
  it('forbids attributes and tags that load remote media', () => {
    for (const a of ['srcset', 'poster', 'background', 'video', 'audio', 'source', 'picture']) expect(md).toContain(`'${a}'`)
  })
})
