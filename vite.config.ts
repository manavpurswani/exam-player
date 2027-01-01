import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react-swc';
import tailwindcss from '@tailwindcss/vite';
import { VitePWA } from 'vite-plugin-pwa';
import { createHash } from 'node:crypto';
import type { Plugin } from 'vite';
import { readFileSync } from 'node:fs';

/**
 * A Content Security Policy for the built site (GitHub Pages can't send
 * headers, so it goes in a meta tag). Packs are untrusted content, so this is
 * a second wall behind the sanitiser: no script but our own files and the
 * pinned pre-paint snippet, no requests except to our origin and the pinned
 * Pyodide folder, no remote images. Build only: the dev server injects inline scripts.
 */
function contentSecurityPolicy(): Plugin {
  // Only the pinned Pyodide folder on the CDN, not all of jsDelivr (anyone can publish there).
  const version = /PYODIDE_VERSION = '([\d.]+)'/.exec(readFileSync('src/exam/python.worker.ts', 'utf8'))?.[1];
  if (!version) throw new Error('PYODIDE_VERSION not found in src/exam/python.worker.ts');
  const pyodide = `https://cdn.jsdelivr.net/pyodide/v${version}/full/`;
  return {
    name: 'exam-player-csp',
    apply: 'build',
    transformIndexHtml(html) {
      const hashes = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map((m) => `'sha256-${createHash('sha256').update(m[1]).digest('base64')}'`);
      const csp = [
        "default-src 'self'",
        `script-src 'self' ${hashes.join(' ')} ${pyodide} 'wasm-unsafe-eval'`,
        "style-src 'self' 'unsafe-inline'",
        "img-src 'self' data: blob:",
        "font-src 'self' data:",
        `connect-src 'self' ${pyodide}`,
        "worker-src 'self' blob:",
        "media-src 'self' data: blob:",
        "object-src 'none'",
        "base-uri 'self'",
        "form-action 'none'",
      ].join('; ');
      return html.replace('<meta charset="UTF-8" />', `<meta charset="UTF-8" />\n    <meta http-equiv="Content-Security-Policy" content="${csp}" />`);
    },
  };
}

// base './' + hash routing: the build works from any folder or domain
// (GitHub Pages, a school server, a USB stick opened over http).
export default defineConfig({
  base: './',
  plugins: [
    contentSecurityPolicy(),
    react(),
    tailwindcss(),
    VitePWA({
      // A new version waits until every tab is closed: an update must never swap code under a running exam.
      registerType: 'prompt',
      includeAssets: ['icon.svg', 'mathlive-fonts/*'],
      manifest: {
        name: 'Exam Player',
        short_name: 'Exam Player',
        description: 'Sit timed, on-screen practice exams from open question packs. Works offline.',
        theme_color: '#1f4fd1',
        background_color: '#f6f7f9',
        display: 'standalone',
        start_url: './',
        icons: [
          { src: 'icon-192.png', sizes: '192x192', type: 'image/png' },
          { src: 'icon-512.png', sizes: '512x512', type: 'image/png' },
          { src: 'icon-512.png', sizes: '512x512', type: 'image/png', purpose: 'maskable' },
        ],
      },
      workbox: {
        globPatterns: ['**/*.{js,css,html,svg,png,woff2,woff}', 'library/**/*.json'],
        maximumFileSizeToCacheInBytes: 6 * 1024 * 1024,
        runtimeCaching: [
          {
            // Python runtime for code questions, cached after first use so it works offline.
            urlPattern: /^https:\/\/cdn\.jsdelivr\.net\/pyodide\//,
            handler: 'CacheFirst',
            options: { cacheName: 'pyodide', expiration: { maxEntries: 60 }, cacheableResponse: { statuses: [0, 200] } },
          },
        ],
      },
    }),
  ],
  worker: { format: 'es' },
  build: { target: 'es2022', chunkSizeWarningLimit: 1500 },
});
