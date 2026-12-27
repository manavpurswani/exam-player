/**
 * Read aloud with the device's own voices (Web Speech API). Voices that run on
 * the device are preferred, so question text stays on the device where the
 * browser offers one.
 */
export function canSpeak(): boolean {
  return typeof window !== 'undefined' && 'speechSynthesis' in window && typeof SpeechSynthesisUtterance !== 'undefined';
}

const WORDS: [RegExp, string][] = [
  [/\\left|\\right|\\,|\\;|\\!|\\quad/g, ' '],
  [/\\d?frac\{([^{}]*)\}\{([^{}]*)\}/g, ' $1 over $2 '],
  [/\\sqrt\[3\]\{([^{}]*)\}/g, ' cube root of $1 '],
  [/\\sqrt\{([^{}]*)\}/g, ' square root of $1 '],
  [/\^\{?2\}?/g, ' squared '],
  [/\^\{?3\}?/g, ' cubed '],
  [/\^\{([^{}]*)\}/g, ' to the power $1 '],
  [/\^(\w)/g, ' to the power $1 '],
  [/_\{([^{}]*)\}/g, ' sub $1 '],
  [/_(\w)/g, ' sub $1 '],
  [/\\times|\\cdot/g, ' times '],
  [/\\div/g, ' divided by '],
  [/\\pm/g, ' plus or minus '],
  [/\\leq?|≤/g, ' is less than or equal to '],
  [/\\geq?|≥/g, ' is greater than or equal to '],
  [/\\neq|≠/g, ' is not equal to '],
  [/</g, ' is less than '],
  [/>/g, ' is greater than '],
  [/\\approx/g, ' is approximately '],
  [/\\infty/g, ' infinity '],
  [/\\int/g, ' the integral of '],
  [/\\sum/g, ' the sum of '],
  [/\\lim/g, ' the limit '],
  [/\\to/g, ' tends to '],
  [/\\(alpha|beta|gamma|delta|theta|lambda|mu|pi|sigma|omega|phi|rho|tau|epsilon|Delta|Omega|Sigma)/g, ' $1 '],
  [/\\(sin|cos|tan|ln|log|exp)/g, ' $1 '],
  [/=/g, ' equals '],
  [/\+/g, ' plus '],
  [/(?<=\s|^)-(?=\s|\w)/g, ' minus '],
  [/[{}\\$]/g, ' '],
];

export function latexToWords(tex: string): string {
  let s = tex;
  // Inner-most groups first, a few passes for nesting.
  for (let i = 0; i < 3; i++) for (const [re, w] of WORDS.slice(0, 3)) s = s.replace(re, w);
  for (const [re, w] of WORDS) s = s.replace(re, w);
  return s.replace(/\s+/g, ' ').trim();
}

/** The words a listener should hear for a rendered element: KaTeX maths becomes spoken maths. */
export function speakableText(el: Element): string {
  const clone = el.cloneNode(true) as Element;
  clone.querySelectorAll('.katex').forEach((k) => {
    const tex = k.querySelector('annotation[encoding="application/x-tex"]')?.textContent ?? '';
    k.replaceWith(document.createTextNode(` ${latexToWords(tex)} `));
  });
  clone.querySelectorAll('[aria-hidden="true"], .sr-skip-speech').forEach((n) => n.remove());
  return (clone.textContent ?? '').replace(/\s+/g, ' ').trim();
}

let speaking: SpeechSynthesisUtterance | null = null;

export function speak(text: string, lang: string, onEnd?: () => void) {
  if (!canSpeak()) return;
  stopSpeaking();
  const u = new SpeechSynthesisUtterance(text);
  u.lang = lang;
  const voices = window.speechSynthesis.getVoices().filter((v) => v.lang.toLowerCase().startsWith(lang.toLowerCase().slice(0, 2)));
  // Only voices installed on the device. Some browsers also list online
  // voices, which send the text to their provider; with no local voice for
  // the language, the browser's default voice is used instead.
  u.voice = voices.find((v) => v.localService) ?? null;
  u.rate = 0.95;
  u.onend = () => {
    if (speaking === u) speaking = null;
    onEnd?.();
  };
  u.onerror = u.onend as never;
  speaking = u;
  window.speechSynthesis.speak(u);
}

export function stopSpeaking() {
  if (!canSpeak()) return;
  speaking = null;
  window.speechSynthesis.cancel();
}
