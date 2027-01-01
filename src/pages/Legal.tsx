import { useState } from 'react';
import { downloadJson } from '../lib/files';
import { eraseEverything, exportEverything } from '../store/db';
import { eraseLocal, exportLocal } from '../store/local';
import { resetPrefs } from '../lib/prefs';
import { Button, Card, Page } from '../ui/kit';

const prose = 'space-y-4 text-[15px] leading-relaxed [&_h2]:mt-8 [&_h2]:font-display [&_h2]:text-xl [&_h2]:font-semibold [&_ul]:list-disc [&_ul]:pl-5 [&_ul]:space-y-1';

export function Privacy() {
  return (
    <Page>
      <p className="text-sm text-muted">Draft for legal review · last updated 27 December 2026</p>
      <h1 className="mt-1 font-display text-4xl font-semibold tracking-tight">Privacy</h1>
      <div className={`${prose} mt-6`}>
        <p>Exam Player has no accounts and no server of its own. This page describes what the code actually does.</p>
        <h2>What is stored, and where</h2>
        <ul>
          <li>Your exams, answers, timings, highlights and flags are stored in this browser's IndexedDB, on this device only.</li>
          <li>Your name (as typed on the start screen), a teacher's name on the Teach page, your last sitting choices (timed or practice, extra time, breaks) and your display settings (text size, colours, typeface, spacing, line focus, read aloud, motion) are kept in this browser's local storage.</li>
          <li>Packs you import or write, and results a teacher imports, are stored the same way.</li>
        </ul>
        <h2>What leaves your device</h2>
        <ul>
          <li>Nothing is sent automatically. A result only leaves your device when you download the file or copy the code and send it yourself.</li>
          <li>Share links contain the pack or assignment inside the link itself. Anyone with the link can read that pack.</li>
          <li>Packs can't make your browser contact other servers when you open them: remote images are shown as links you can choose to open, and Python code in a pack can't read the exams and results saved on your device or contact other servers.</li>
          <li>Code questions download the Python runtime (Pyodide) once from cdn.jsdelivr.net. Your code runs on your device and is never uploaded. jsDelivr sees an ordinary download request (your IP address and browser).</li>
          <li>The site is served as static files by its host (for the public copy, GitHub Pages), which sees ordinary page requests.</li>
          <li>Read aloud is off unless you turn it on. It uses a voice installed on your device when there is one for the pack's language; otherwise your browser's default voice, which in some browsers is an online voice that sends the text being read to the browser's provider.</li>
          <li>Fonts, including Atkinson Hyperlegible and OpenDyslexic, are bundled with the app. No font service is contacted.</li>
        </ul>
        <h2>What we don't do</h2>
        <ul>
          <li>No analytics, no tracking pixels, no advertising, no cookies.</li>
          <li>No proctoring: no camera, microphone, screen recording or keystroke logging. The event log records only exam actions (which question was open, answers, flags) to show you your habits.</li>
        </ul>
        <h2>Deleting your data</h2>
        <p>Use <a className="underline" href="#/data">Your data</a> to download or erase everything, or clear this site's data in your browser settings.</p>
        <h2>Children</h2>
        <p>Students of any age can use Exam Player without giving personal information. A teacher who collects result files is responsible for handling them under their school's policies.</p>
      </div>
    </Page>
  );
}

export function Terms() {
  return (
    <Page>
      <p className="text-sm text-muted">Draft for legal review · last updated 28 November 2026</p>
      <h1 className="mt-1 font-display text-4xl font-semibold tracking-tight">Terms</h1>
      <div className={`${prose} mt-6`}>
        <p>Exam Player is free software under the MIT licence. You can run, copy and change it.</p>
        <h2>Packs</h2>
        <ul>
          <li>Packs are written by their authors, who are responsible for them. Each pack states its licence; community packs default to CC BY-SA 4.0.</li>
          <li>Only publish questions you wrote or have the right to share. Do not upload past papers or other copyrighted exam material.</li>
          <li>Exam Player is not affiliated with or endorsed by College Board, ACT, the International Baccalaureate, Cambridge, or any other exam board. Practice results are not predictions of real exam scores.</li>
        </ul>
        <h2>No warranty</h2>
        <p>The software is provided as is, without warranty of any kind. Keep a copy of results that matter: browser storage can be cleared by the browser or the user.</p>
        <h2>Not proctoring</h2>
        <p>Exam Player does not prevent or detect cheating and must not be used as the sole control for a high-stakes exam.</p>
      </div>
    </Page>
  );
}

export function YourData() {
  const [done, setDone] = useState(false);
  const [failed, setFailed] = useState(false);
  return (
    <Page>
      <h1 className="font-display text-4xl font-semibold tracking-tight">Your data</h1>
      <p className="mt-2 text-muted">Everything Exam Player knows is in this browser. Here it all is.</p>
      <div className="mt-8 grid gap-4 md:grid-cols-2">
        <Card className="p-6">
          <p className="font-semibold">Download everything</p>
          <p className="mt-1 text-sm text-muted">Exams, answers, timings, packs, assignments, imported results and your saved names and settings, as one JSON file.</p>
          <Button className="mt-4" onClick={async () => downloadJson(`exam-player-data-${new Date().toISOString().slice(0, 10)}.json`, { ...(await exportEverything()), onThisDevice: exportLocal() })}>Download</Button>
        </Card>
        <Card className="p-6">
          <p className="font-semibold">Erase everything</p>
          <p className="mt-1 text-sm text-muted">Removes every exam, pack, assignment and result from this browser, plus saved names and settings. This can't be undone.</p>
          <Button
            variant="danger"
            className="mt-4"
            onClick={async () => {
              if (!confirm('Erase all Exam Player data in this browser? This cannot be undone.')) return;
              // Names and settings go even if the database can't be opened.
              try {
                await eraseEverything();
                setFailed(false);
                setDone(true);
              } catch {
                setFailed(true);
              } finally {
                resetPrefs();
                eraseLocal();
              }
            }}
          >
            {done ? 'Erased' : 'Erase'}
          </Button>
          {failed && (
            <p role="alert" className="mt-3 text-sm text-bad">
              Names and settings were erased, but this browser wouldn't open the saved exams. Clear this site's data in your browser settings to remove them.
            </p>
          )}
        </Card>
      </div>
    </Page>
  );
}
