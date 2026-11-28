# Contributing

Two kinds of contribution keep Exam Player useful: **packs** and **code**.

## Packs

1. Write a pack in the app (**Teach → New pack**) or by hand (see [docs/pack-format.md](docs/pack-format.md)).
2. Save it as `packs/<subject>/<short-name>.<language>.json`, for example `packs/chemistry/moles.es.json`.
3. Run `npm run validate`, then open a pull request.

Rules for the community library:

- **Original work only.** No past papers, no questions copied from textbooks or exam boards, no material you don't have the right to share.
- **Mark schemes are part of the pack.** Every question needs a correct answer, accepted answers, a rubric or tests, and an explanation is strongly encouraged.
- **Check your maths and code.** Sit your own pack once in preview before submitting.
- Packs are published under **CC BY-SA 4.0** unless the file says otherwise.
- Translations are welcome: copy a pack, translate it, give it a new `id` and the right `language`.

## Code

```bash
npm install
npm run dev
npm test && npm run typecheck && npm run build
```

- Keep the engine (`src/pack/`) free of React and browser APIs so it stays testable.
- No analytics, trackers or network calls beyond those listed on the Privacy page.
- UI copy: plain, specific, no em dashes.
- Animations: transform and opacity only, 300 ms or less, and respect reduced motion.
