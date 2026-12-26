import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import '@fontsource-variable/inter';
import '@fontsource-variable/bricolage-grotesque';
import '@fontsource-variable/jetbrains-mono';
import '@fontsource-variable/source-serif-4';
import 'katex/dist/katex.min.css';
import './styles.css';
import { App } from './App';
import { SmoothScroll } from './lib/smooth-scroll';
import { applyPrefs } from './lib/prefs';

applyPrefs();

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <SmoothScroll />
    <App />
  </StrictMode>,
);

// Ask the browser not to evict saved attempts and results under storage pressure (Safari clears unused sites).
void navigator.storage?.persist?.().catch(() => undefined);
