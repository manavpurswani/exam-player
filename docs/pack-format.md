# The exam pack format (`exam-pack/1`)

A pack is one JSON file. The source of truth is [`src/pack/types.ts`](../src/pack/types.ts) and the validator in [`src/pack/validate.js`](../src/pack/validate.js); run `npm run validate` to check every pack in `packs/`.

The easiest way to write one is the editor in the app (**Teach → New pack**), which validates as you type and can preview the pack as a student. This page is for people who prefer to write JSON directly.

## Top level

```json
{
  "schema": "exam-pack/1",
  "id": "community.chemistry.moles-1",
  "title": "Moles and stoichiometry",
  "subject": "Chemistry",
  "level": "Upper secondary",
  "language": "en",
  "version": "1.0.0",
  "authors": [{ "name": "Your Name", "url": "https://example.org" }],
  "license": "CC-BY-SA-4.0",
  "description": "One or two sentences for the library card.",
  "instructions": "Markdown shown on the start screen.",
  "tags": ["moles", "stoichiometry"],
  "stimuli": [ ... ],
  "sections": [ ... ]
}
```

| Field | Notes |
|---|---|
| `id` | Unique. Lowercase letters, digits, `.`, `-`, `_`. Community packs start with `community.` |
| `language` | A BCP 47 tag: `en`, `es`, `pt-BR`, `fr`, `zh`… The library filters by it. |
| `license` | An SPDX id. `CC-BY-SA-4.0` is the default for the community library. |
| `curriculum` | Optional. The exam or curriculum the pack practises (`AP`, `IB Diploma`, `GRE`, `PAU`…). The library groups packs by it. |
| `stage` | Optional. `secondary`, `admissions`, `university` or `graduate`: the library's top-level tabs. |
| `syllabus` | Optional, recommended for anything written to an official specification: `{ "body", "name", "version", "url", "checked" }`. `url` must be `https`, `checked` is a `YYYY-MM-DD` date. The start screen shows it with a not-affiliated note. |

```json
"curriculum": "AP", "stage": "secondary",
"syllabus": { "body": "College Board", "name": "AP Chemistry Course and Exam Description", "version": "effective fall 2024",
              "url": "https://apcentral.collegeboard.org/media/pdf/ap-chemistry-course-and-exam-description.pdf", "checked": "2026-12-26" }
```

## Text, maths and code

Every `prompt`, `text`, `body`, `explanation`, `instructions` and `modelAnswer` is **Markdown**. Maths uses `$inline$` and `$$display$$` LaTeX (rendered with KaTeX). Code blocks use fenced Markdown. HTML is sanitised: no scripts, styles or forms. Images must be embedded as `data:` URIs (PNG, JPEG, GIF or WebP); an image on another server is shown as a link instead, so opening a pack never contacts anyone. Links open in a new tab.

In JSON, backslashes must be doubled: `"$\\frac{1}{2}$"`.

## Sources (`stimuli`)

Passages, data tables or code shown **beside** a question in split view. Several questions can share one.

```json
{ "id": "passage-1", "title": "Passage 1", "body": "Markdown…" }
```

A question links to it with `"stimulus": "passage-1"`.

## Sections

```json
{
  "id": "paper-1",
  "title": "Paper 1: No calculator",
  "minutes": 45,
  "calculator": "none",
  "instructions": "Shown when the section starts and under Directions.",
  "reference": "A formula sheet, opened from the top bar.",
  "questions": [ ... ]
}
```

`calculator` is `none`, `basic`, `scientific` or `graphing`. Each section has its own timer. When a section ends (by the student or the timer), it can't be reopened, as in most real on-screen exams.

## Questions

Every question has `id` (unique across the pack), `type`, `prompt`, `points`, and optionally `stimulus` and `explanation`.

### Multiple choice

```json
{ "id": "q1", "type": "choice", "prompt": "…", "points": 1,
  "options": [{ "id": "a", "text": "…" }, { "id": "b", "text": "…" }],
  "answer": ["b"] }
```

Add `"multiple": true` for select-all-that-apply; then `answer` lists every correct option and only an exact match scores.

### Numeric

```json
{ "id": "q2", "type": "numeric", "prompt": "…", "points": 2, "answer": 9.81, "tolerance": 0.01, "unit": "m/s²" }
```

Students may type `9.81`, `9,81`, `1,234` (thousands), fractions like `7/2`, `1.2e3`, a leading currency sign (`$180,000`) or a trailing `%`. The screen shows how their input was read.

### Short text

```json
{ "id": "q3", "type": "text", "prompt": "…", "points": 1, "accept": ["mitochondria", "mitochondrion"], "caseSensitive": false }
```

Spacing, a trailing full stop and (by default) capitals are ignored.

### Equation

```json
{ "id": "q4", "type": "math", "prompt": "Differentiate $x^2\\sin x$.", "points": 2,
  "accept": ["2x\\sin x+x^2\\cos x"], "variables": ["x"] }
```

The student types in an equation editor. Answers are compared by evaluating both expressions at several points, so any equivalent form scores. Supported: arithmetic, powers, roots, fractions, `\sin`…`\arctan`, `\ln`, `\log`, `e`, `\pi`, absolute value, and `x = …` equations.

### Extended writing, proofs and worked solutions

```json
{ "id": "q5", "type": "long", "prompt": "…", "points": 6, "wordLimit": 300, "math": true,
  "rubric": [
    { "id": "argument", "title": "Argument", "levels": [
      { "points": 0, "descriptor": "…" }, { "points": 2, "descriptor": "…" }, { "points": 4, "descriptor": "…" } ] },
    { "id": "evidence", "title": "Evidence", "levels": [
      { "points": 0, "descriptor": "…" }, { "points": 2, "descriptor": "…" } ] }
  ],
  "modelAnswer": "Markdown, shown after marking." }
```

`points` must equal the sum of each criterion's highest level. With `"math": true` the student gets an **Insert equation** button and a typeset preview, which suits proofs and multi-step solutions. A teacher marks it by choosing a level per criterion; in self-study the student can mark themselves.

### Python code

```json
{ "id": "q6", "type": "code", "language": "python", "prompt": "…", "points": 4,
  "starter": "def mean(xs):\n    pass\n",
  "tests": [
    { "name": "mean of [2, 4, 9] is 5", "code": "assert mean([2, 4, 9]) == 5" },
    { "name": "empty list gives None", "code": "assert mean([]) is None", "hidden": true }
  ] }
```

Each test runs the student's code and then the test code in a fresh namespace; a test passes if nothing raises. Visible tests are available to the student while writing; hidden ones run on submit. Points are shared equally between tests, or add a `rubric` to mark by hand instead. Code runs in the browser (Pyodide) and stops after 10 seconds.

Add `"solution"` with a reference answer and `npm run check:code` (which CI runs) checks that it passes every test, visible and hidden. The app shows it only after the exam, on the review page.

## Assignments and results

The app also reads two wrapper formats, which it creates itself:

- `exam-assignment/1`: `{ "schema", "meta": { "id", "className", "teacher", "dueAt", "showResults" }, "pack", "createdAt" }`
- `exam-result/1`: `{ "schema", "attempt" }`, where the attempt holds responses, marks, time per question and the event log the habits are read from.
