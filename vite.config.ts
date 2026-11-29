import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react-swc';
import tailwindcss from '@tailwindcss/vite';
import { VitePWA } from 'vite-plugin-pwa';

// base './' + hash routing: the build works from any folder or domain
// (GitHub Pages, a school server, a USB stick opened over http).
export default defineConfig({
  base: './',
  plugins: [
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
