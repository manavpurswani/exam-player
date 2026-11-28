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
| `numeric` | Types a number (`3.5`, `3,5`, `7/2`, `-2e3`) | Automatically, with optional tolerance |
| `text` | Types a short answer | Automatically against accepted answers |
| `math` | Types an expression in the equation editor | Automatically: equivalent expressions are accepted (`2(x+1)` = `2x+2`) |
| `long` | Writes an essay or explanation. With `math: true`, writes a proof or worked solution with typeset equations | By a teacher (or the student, for practice) against a rubric |
| `code` | Writes Python, runs it, checks it against examples | Automatically by hidden tests, or by rubric |

See [docs/pack-format.md](docs/pack-format.md) for the full format with examples.

## Run it locally

Node 20 or newer.

```bash
npm install
npm run dev        # http://localhost:5173
npm test           # engine tests: validation, marking, maths equivalence, habits
npm run validate   # check every pack in packs/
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
```

## Privacy

No analytics, no cookies, no tracking, no accounts. Python for code questions is downloaded once from jsDelivr (the code runs on the device). See the in-app **Privacy** page for the full list of data flows.

## Licence

Code: MIT. Community packs: CC BY-SA 4.0 unless stated in the pack.
