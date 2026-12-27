# Exam Player

A free, open-source exam environment that feels like sitting a real on-screen exam (the kind used for AP, SAT, ACT and many national tests) without being, copying or imitating any specific platform.

**Try it:** https://manavpurswani.github.io/exam-player/

## Vision

- A student opens it in a browser, picks a subject, paper and level, and sits a **timed exam** with a question navigator, flagging, highlighting, strikethrough, and a **split view** of the source beside the response.
- **Every kind of question**, mixed freely in one pack: multiple choice (single or multiple answers), numeric, short text, **equations** typed in an equation editor and marked by mathematical meaning, **extended writing** (essays) and **proofs or worked solutions** with typeset maths, all marked against a rubric, and **Python code** that actually runs.
- Calculator rules match the paper: each section allows none, basic, scientific or graphing.
- It **autosaves**, works **offline**, and survives a dropped connection or a closed tab (the clock pauses while the exam is closed).
- Afterwards the student sees **time per question**, their answers against the **mark scheme**, and **habits** such as rushing, never returning to flagged questions, or changing right answers to wrong ones.
- **Teachers** write packs, assign exams to a class, mark with a rubric, and see class-wide patterns. Any teacher anywhere can share a pack.
- **Packs are plain files**, so community libraries can grow by subject and by language.

It is not affiliated with any exam board or curriculum, ships **no past papers**, and is **not** proctoring software or a learning management system.

## How it works

Exam Player is a static web app. There is no server, no account and no database: everything is stored in the browser (IndexedDB) on the device that uses it.

| Who | Does what | Where data goes |
|---|---|---|
| Student | Opens a pack from the library, a link or a file, and sits it | Answers stay on the device |
| Student (assigned) | Submits, then downloads a result file or copies a result code | Sent by the student to the teacher however the class already shares files |
| Teacher | Writes a pack in the editor, creates an assignment, copies its link | The pack and assignment travel inside the link |
| Teacher | Drops in result files, marks with rubrics, downloads a CSV gradebook, returns marked files | Results stay on the teacher's device |

Because the pack travels inside the link (compressed), a teacher anywhere can share an exam with nothing but a URL.

### Question types

| `type` | What the student does | How it's marked |
|---|---|---|
| `choice` | Picks one option, or several with `multiple: true`. Can cross options out. | Automatically |
| `numeric` | Types a number (`3.5`, `3,5`, `1,234`, `7/2`, `-2e3`, `$180,000`, `12%`) | Automatically, with optional tolerance |
| `text` | Types a short answer | Automatically against accepted answers |
| `math` | Types an expression in the equation editor | Automatically: equivalent expressions are accepted (`2(x+1)` = `2x+2`) |
| `long` | Writes an essay or explanation. With `math: true`, writes a proof or worked solution with typeset equations | By a teacher (or the student, for practice) against a rubric |
| `code` | Writes Python, runs it, checks it against examples | Automatically by hidden tests, or by rubric |

See [docs/pack-format.md](docs/pack-format.md) for the full format with examples.

### Sitting it your way

Every exam starts with a choice of **timed** (answers and explanations at the end) or **practice** (untimed, check each answer as you go). Then:

- **Extra time** of +25%, +50% or double, applied to every section. On an assigned exam the teacher sees it on the result.
- **Rest breaks**: a Pause button stops the clock and hides the questions. The screen between sections also stops the clock.
- **Display**: four text sizes, light, dark, high contrast and yellow-on-black, colour overlays, Atkinson Hyperlegible or OpenDyslexic, wider spacing, a line-focus band, read-aloud with the device's own voices, and reduced motion. These follow the student from page to page and are stored on the device.
- **Time warnings** scale with the section, so a five-minute section doesn't open with a "5 minutes left" alarm.
- **Keyboard and screen readers**: every control has an accessible name, focus is kept in place when the navigator closes or the review page opens, and touch targets are at least 44px on phones.
- **The exam screen speaks the pack's language**: English, Spanish, French, German, Portuguese and Chinese.

### The starter library

The library has 84 original packs, grouped by stage and curriculum so a student can find theirs in a few taps:

- **School**: AP (14 courses), IB Diploma, A-level and GCSE, Abitur, the French baccalauréat, CBSE, gaokao-style maths, PAU (Spain), Argentina's NAP.
- **Admissions tests**: SAT, ACT, GRE, GMAT, LSAT, MCAT, JEE Main, NEET, ENEM, PAES (Chile), Saber 11 (Colombia), EXANI-II (Mexico).
- **University**: 23 first- to third-year courses, from calculus and organic chemistry to econometrics and algorithms with runnable Python.
- **Postgraduate**: 10 Masters and first-year PhD courses, such as measure theory, quantum theory and machine learning.

Each pack names the public syllabus it was written to, its version and the date it was last checked, and says it is not affiliated with the exam's owner. Questions are original. Numeric and symbolic answers are computed, not typed, by the scripts in [`tools/authoring`](tools/authoring/README.md), and every code question's reference solution must pass its own tests in CI.

## Run it locally

Node 20 or newer.

```bash
npm install
npm run dev        # http://localhost:5173
npm test           # engine tests: validation, marking, maths equivalence, habits
npm run validate   # check every pack in packs/
npm run check:code # run every code question's reference solution against its tests
npm run build      # production build in dist/
```

`npm run build` produces a folder of static files that can be served from anywhere: GitHub Pages, a school web server, or `npx serve dist` on a laptop in a classroom without internet.

## Add a pack to the library

1. Write it in the app (**Teach → New pack**) and press **Download JSON**, or write the JSON by hand.
2. Put it in `packs/<subject>/<short-name>.<language>.json`.
3. Open a pull request. CI validates it; the library rebuilds when it is merged.

Only submit questions you wrote yourself or have the right to share. Past papers and other copyrighted exam material will be removed. Community packs are licensed CC BY-SA 4.0 unless the pack says otherwise.

## Project layout

```
packs/                 community library (one JSON file per pack)
scripts/build-library.mjs   validates packs and builds public/library/
src/pack/              the engine: format, validation, marking, maths equivalence, habits
src/exam/              the exam screen: timer, navigator, split view, tools, editors, Python worker
src/pages/             library, start, results, history, privacy, terms, your data
src/teacher/           pack editor, assignments, marking, class patterns
src/store/db.ts        IndexedDB storage
tools/authoring/       Python scripts that write the starter library and check its answer keys
```

## Privacy

No analytics, no cookies, no tracking, no accounts. Python for code questions is downloaded once from jsDelivr (the code runs on the device). See the in-app **Privacy** page for the full list of data flows.

## Licence

Code: MIT. Community packs: CC BY-SA 4.0 unless stated in the pack.

Third-party code shipped in the app: React, Framer Motion, CodeMirror, KaTeX, MathLive, marked, lz-string, Lenis (MIT); idb (ISC); mathjs (Apache-2.0); DOMPurify (MPL-2.0 or Apache-2.0); Pyodide, loaded at run time from jsDelivr (MPL-2.0); fonts Inter, Source Serif 4, Bricolage Grotesque, JetBrains Mono, Atkinson Hyperlegible and OpenDyslexic (SIL OFL 1.1). The authoring kit uses SymPy, NumPy, SciPy and the ANTLR runtime (BSD), which are not shipped.
