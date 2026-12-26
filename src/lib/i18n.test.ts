import { describe, expect, it } from 'vitest';
import { KEYS, missingKeys, translator, uiLang, type UiLang } from './i18n';

const LANGS: UiLang[] = ['es', 'fr', 'de', 'pt', 'zh'];

describe('exam screen translations', () => {
  it('maps pack languages to a UI language', () => {
    expect(uiLang('es')).toBe('es');
    expect(uiLang('pt-BR')).toBe('pt');
    expect(uiLang('zh-CN')).toBe('zh');
    expect(uiLang('it')).toBe('en');
    expect(uiLang(undefined)).toBe('en');
  });

  it.each(LANGS)('%s has every key', (lang) => {
    expect(missingKeys(lang)).toEqual([]);
  });

  it.each(LANGS)('%s keeps every placeholder', (lang) => {
    const en = translator('en');
    const t = translator(lang);
    for (const key of KEYS) {
      const ph = (s: string) => [...s.matchAll(/\{(\w+)\}/g)].map((m) => m[1]).sort();
      expect(ph(t(key)), `${lang}.${key}`).toEqual(ph(en(key)));
    }
  });

  it('fills placeholders', () => {
    expect(translator('es')('questionOf', { n: 2, total: 9 })).toBe('Pregunta 2 de 9');
    expect(translator('en')('partly', { p: 1, t: 2 })).toBe('Partly right: 1 of 2');
  });
});
