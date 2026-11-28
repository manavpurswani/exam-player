/**
 * Markdown + maths rendering for pack text. Packs come from anyone, so the
 * output is always sanitised: no scripts, no event handlers, no iframes.
 */
import DOMPurify from 'dompurify';
import katex from 'katex';
import { Marked } from 'marked';

const marked = new Marked({ gfm: true, breaks: false });

function renderMath(src: string, display: boolean) {
  try {
    return katex.renderToString(src, { displayMode: display, throwOnError: false, output: 'htmlAndMathml', strict: 'ignore' });
  } catch {
    return src;
  }
}

const cache = new Map<string, string>();

export function renderMarkdown(src: string, inline = false): string {
  const key = (inline ? 'i:' : 'b:') + src;
  const hit = cache.get(key);
  if (hit) return hit;
  // Pull maths out first so markdown doesn't mangle underscores and asterisks.
  // The pack's own HTML is sanitised strictly; KaTeX output (trust: false,
  // input escaped by KaTeX) is inserted after sanitising so its layout styles survive.
  const math: string[] = [];
  const stash = (html: string) => `KTXMATH${math.push(html) - 1}KTX`;
  const text = src
    .replace(/\$\$([\s\S]+?)\$\$/g, (_, m) => stash(renderMath(m.trim(), true)))
    .replace(/\\\[([\s\S]+?)\\\]/g, (_, m) => stash(renderMath(m.trim(), true)))
    .replace(/\\\(([\s\S]+?)\\\)/g, (_, m) => stash(renderMath(m.trim(), false)))
    .replace(/(^|[^\\$])\$([^\s$](?:[^$\n]*?[^\s$])?)\$(?!\d)/g, (_, pre, m) => pre + stash(renderMath(m, false)));
  const html = (inline ? marked.parseInline(text) : marked.parse(text)) as string;
  const clean = DOMPurify.sanitize(html, {
    USE_PROFILES: { html: true },
    FORBID_TAGS: ['style', 'iframe', 'form', 'input', 'button', 'textarea', 'select'],
    FORBID_ATTR: ['style'],
    ALLOWED_URI_REGEXP: /^(?:https?:|mailto:|data:image\/(?:png|jpe?g|gif|webp);)/i,
  });
  const withKatex = clean.replace(/KTXMATH(\d+)KTX/g, (_, i) => math[Number(i)] ?? '');
  cache.set(key, withKatex);
  return withKatex;
}
