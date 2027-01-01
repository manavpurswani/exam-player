/**
 * Markdown + maths rendering for pack text. Packs come from anyone, so the
 * output is always sanitised: no scripts, no event handlers, no iframes.
 */
import DOMPurify from 'dompurify';
import katex from 'katex';
import { Marked } from 'marked';
import { replaceDelimited } from './delimited';

const marked = new Marked({ gfm: true, breaks: false });

// Opening a pack must not contact anyone. A remote image would load the
// moment the question shows, telling its host who opened the pack and when
// (a tracking pixel in a shared pack). Embedded images (data:) still show;
// a remote one becomes a link the student can choose to open. Every link
// opens in a new tab so an exam is never navigated away from by accident.
DOMPurify.addHook('afterSanitizeAttributes', (node) => {
  if (node.tagName === 'IMG') {
    const src = node.getAttribute('src') ?? '';
    if (!/^data:image\//i.test(src)) {
      const a = document.createElement('a');
      let host = '';
      try {
        host = new URL(src).host;
      } catch {
        /* not a URL: dropped below */
      }
      if (!host) return void node.remove();
      a.setAttribute('href', src);
      a.textContent = `Image: ${node.getAttribute('alt') || 'picture'} (${host})`;
      node.replaceWith(a);
      node = a;
    }
  }
  if (node.tagName === 'A' && node.getAttribute('href')) {
    node.setAttribute('target', '_blank');
    node.setAttribute('rel', 'noopener noreferrer');
  }
});

function renderMath(src: string, display: boolean) {
  try {
    return katex.renderToString(src, { displayMode: display, throwOnError: false, output: 'htmlAndMathml', strict: 'ignore' });
  } catch {
    // KaTeX only swallows parse errors; deep nesting throws a RangeError. This
    // output is inserted after sanitising, so it must never be the raw source.
    return escapeHtml(src);
  }
}

function escapeHtml(s: string) {
  return s.replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
}

// Private-use sentinel around stashed maths. Stripped from pack text first, so
// a pack can't write the placeholder itself and splice KaTeX into an attribute.
const MARK = '\uE000';

const cache = new Map<string, string>();

export function renderMarkdown(src: string, inline = false): string {
  const key = (inline ? 'i:' : 'b:') + src;
  const hit = cache.get(key);
  if (hit) return hit;
  // Pull maths out first so markdown doesn't mangle underscores and asterisks.
  // The pack's own HTML is sanitised strictly; KaTeX output (trust: false,
  // input escaped by KaTeX) is inserted after sanitising so its layout styles survive.
  const math: string[] = [];
  const stash = (html: string) => `${MARK}${math.push(html) - 1}${MARK}`;
  let text = replaceDelimited(src.replaceAll(MARK, ''), '$$', '$$', (m) => stash(renderMath(m.trim(), true)));
  text = replaceDelimited(text, '\\[', '\\]', (m) => stash(renderMath(m.trim(), true)));
  text = replaceDelimited(text, '\\(', '\\)', (m) => stash(renderMath(m.trim(), false)));
  text = text.replace(/(^|[^\\$])\$([^\s$](?:[^$\n]*?[^\s$])?)\$(?!\d)/g, (_, pre, m) => pre + stash(renderMath(m, false)));
  const html = (inline ? marked.parseInline(text) : marked.parse(text)) as string;
  const clean = DOMPurify.sanitize(html, {
    USE_PROFILES: { html: true },
    // Media and responsive-image attributes could load remote files (tracking); only <img src> is handled above.
    FORBID_TAGS: ['style', 'iframe', 'form', 'input', 'button', 'textarea', 'select', 'video', 'audio', 'source', 'picture', 'track'],
    FORBID_ATTR: ['style', 'srcset', 'poster', 'background'],
    ALLOWED_URI_REGEXP: /^(?:https?:|mailto:|data:image\/(?:png|jpe?g|gif|webp);)/i,
    ADD_ATTR: ['target'],
  });
  const withKatex = clean.replace(new RegExp(`${MARK}(\\d+)${MARK}`, 'g'), (_, i) => math[Number(i)] ?? '');
  cache.set(key, withKatex);
  return withKatex;
}
