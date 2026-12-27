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
})
