# How the starter library is written

Every pack in `packs/` that says "Exam Player contributors" was built by a
script in this folder. The scripts exist so answer keys can be checked by
computation rather than trusted:

- numeric answers are calculated in Python, not typed;
- equation answers are checked against a SymPy expression (`Section.math(..., expected=...)`);
- many questions carry an `assert` next to them that re-derives the key;
- multiple-choice options are shuffled deterministically, so keys are spread across A to D
  (except where a test fixes the order, such as GRE quantity comparison or ACT "NO CHANGE");
- Java snippets in the AP Computer Science A pack are compiled and run with `javac`/`java`
  when a JDK is installed, so every "what is printed" key is Java's own output.

After a build, the usual checks run on the JSON: `npm run validate` (format),
`npm test` (every auto-marked key marks itself correct in the app's own
checker) and `npm run check:code` (every code question's reference solution
passes all its tests in Python).

```bash
python3 -m venv .venv && .venv/bin/pip install -r tools/authoring/requirements.txt
.venv/bin/python tools/authoring/build.py        # all packs
.venv/bin/python tools/authoring/build.py ap     # modules whose name contains "ap"
```

## Rules for content

- Original questions only. Never copy or closely paraphrase past papers,
  specimen papers, textbooks or question banks.
- Curriculum and exam names are used only to say what a pack practises. Each
  pack records the public syllabus it follows (`syllabus`) and the date it was
  last checked against it.
- A wrong key is worse than a missing question: if a fact or a number can't be
  checked, leave the question out.
- Record the syllabus each pack follows from the owner's own page, with the
  version and the date you checked it. Use American spelling for US exams and
  the curriculum's own language for national exams (Spanish packs use neutral
  "tú").
