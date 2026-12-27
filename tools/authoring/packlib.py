"""
A small authoring kit for the starter library.

Each curriculum file in this folder builds packs with these helpers and writes
them to packs/. The point is verification: numeric answers are computed here
rather than typed, maths answers are checked with SymPy, and multiple-choice
keys built from computed values. Run:

    python tools/authoring/build.py            # write every pack
    python tools/authoring/build.py ap         # only modules whose name contains "ap"

Needs Python 3.10+, sympy and antlr4-python3-runtime==4.11 (for LaTeX parsing).
The JSON in packs/ is what the app reads; contributors can also edit it directly.
"""
from __future__ import annotations

import hashlib
import json
import math
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACKS = ROOT / "packs"
CHECKED = "2026-12-26"
AUTHOR = [{"name": "Exam Player contributors"}]

_sympy_ready = None


def _sympy():
    global _sympy_ready
    if _sympy_ready is None:
        import sympy
        from sympy.parsing.latex import parse_latex

        _sympy_ready = (sympy, parse_latex)
    return _sympy_ready


def latex_value(tex: str, variables=("x",)):
    """Parse LaTeX with SymPy, reading e as Euler's number and i only if asked."""
    sympy, parse_latex = _sympy()
    # Like the app's checker, read a single letter before a bracket as a
    # product: n(n+1) is n times (n+1), not a function called n.
    tex = re.sub(r"(?<![a-zA-Z\\])([a-zA-Z])\s*\(", r"\1\\cdot(", tex)
    expr = parse_latex(tex)
    expr = expr.subs(sympy.Symbol("e"), sympy.E).subs(sympy.Symbol("pi"), sympy.pi)
    return expr


def assert_equivalent(tex: str, expected, variables=("x",)):
    """Fail the build unless the LaTeX answer equals the expected SymPy expression."""
    sympy, _ = _sympy()
    got = latex_value(tex, variables)
    # Compare by name: an expected expression built with positive=True symbols
    # must still match the plain symbols the LaTeX parser makes.
    expected = sympy.sympify(expected)
    expected = expected.xreplace({s: sympy.Symbol(s.name) for s in expected.free_symbols})
    if isinstance(got, sympy.Equality) or isinstance(expected, sympy.Equality):
        if not (isinstance(got, sympy.Equality) and isinstance(expected, sympy.Equality)):
            raise AssertionError(f"one side is an equation, the other isn't: {tex!r} vs {expected}")
        # An equation matches if it rearranges to a non-zero multiple of the expected one.
        a = sympy.simplify(got.lhs - got.rhs)
        b = sympy.simplify(expected.lhs - expected.rhs)
        ratio = sympy.simplify(a / b)
        if ratio.free_symbols or ratio == 0:
            raise AssertionError(f"{tex!r} is not equivalent to {expected}")
        return
    diff = sympy.simplify(got - expected)
    if diff != 0:
        # Numeric spot check for forms simplify can't close.
        syms = sorted(got.free_symbols | sympy.sympify(expected).free_symbols, key=str)
        rng = random.Random(7)
        for _ in range(6):
            vals = {s: rng.uniform(0.3, 2.2) for s in syms}
            g = complex(got.evalf(subs=vals))
            w = complex(sympy.sympify(expected).evalf(subs=vals))
            if abs(g - w) > 1e-9 * max(1, abs(w)):
                raise AssertionError(f"{tex!r} = {got} is not {expected} (diff {diff})")


def fmt(x, dp=None, sig=None):
    """Format a number for an option or prompt without float noise."""
    if sig is not None:
        x = float(f"{x:.{sig}g}")
    if dp is not None:
        x = round(x, dp)
        s = f"{x:.{dp}f}"
    else:
        s = repr(float(x)) if not float(x).is_integer() else str(int(x))
    return s


def _seed(*parts) -> random.Random:
    h = hashlib.sha256("|".join(map(str, parts)).encode()).hexdigest()
    return random.Random(int(h[:12], 16))


class Section:
    def __init__(self, pack: "Pack", id, title, minutes, calculator, instructions=None, reference=None):
        self.pack = pack
        self.d = {"id": id, "title": title, "minutes": minutes, "calculator": calculator}
        if instructions:
            self.d["instructions"] = instructions
        if reference:
            self.d["reference"] = reference
        self.d["questions"] = []

    def _q(self, q, stimulus=None, explanation=None, points=1):
        self.pack.n += 1
        q = {"id": f"{self.pack.prefix}-q{self.pack.n}", **q, "points": points}
        if stimulus:
            if stimulus not in self.pack.stimulus_ids:
                raise ValueError(f"unknown stimulus {stimulus}")
            q["stimulus"] = stimulus
        if explanation:
            q["explanation"] = explanation
        self.d["questions"].append(q)
        return q

    def mc(self, prompt, correct, wrong, explanation=None, points=1, stimulus=None, shuffle=True):
        """Single-answer multiple choice. `correct` is the right option's text, `wrong` the distractors."""
        opts = [str(correct)] + [str(w) for w in wrong]
        if len(set(opts)) != len(opts):
            raise ValueError(f"duplicate options in: {prompt[:60]}")
        if shuffle:
            _seed(self.pack.d["id"], prompt).shuffle(opts)
        ids = "abcdefgh"
        options = [{"id": ids[i], "text": t} for i, t in enumerate(opts)]
        answer = [ids[opts.index(str(correct))]]
        return self._q({"type": "choice", "prompt": prompt, "options": options, "answer": answer}, stimulus, explanation, points)

    def mc_fixed(self, prompt, options: list, correct, explanation=None, points=1, stimulus=None):
        """Single-answer choice with options in a set order (GRE quantity comparison, data sufficiency, NO CHANGE)."""
        opts = [str(o) for o in options]
        if len(set(opts)) != len(opts) or str(correct) not in opts:
            raise ValueError(f"bad fixed options in: {prompt[:60]}")
        ids = "abcdefgh"
        q = {"type": "choice", "prompt": prompt, "options": [{"id": ids[i], "text": t} for i, t in enumerate(opts)], "answer": [ids[opts.index(str(correct))]]}
        return self._q(q, stimulus, explanation, points)

    def multi(self, prompt, correct: list, wrong: list, explanation=None, points=1, stimulus=None):
        opts = [str(c) for c in correct] + [str(w) for w in wrong]
        if len(set(opts)) != len(opts):
            raise ValueError(f"duplicate options in: {prompt[:60]}")
        _seed(self.pack.d["id"], prompt).shuffle(opts)
        ids = "abcdefgh"
        options = [{"id": ids[i], "text": t} for i, t in enumerate(opts)]
        answer = sorted(ids[opts.index(str(c))] for c in correct)
        return self._q({"type": "choice", "prompt": prompt, "options": options, "answer": answer, "multiple": True}, stimulus, explanation, points)

    def num(self, prompt, answer, tolerance=None, unit=None, explanation=None, points=1, stimulus=None):
        if not isinstance(answer, (int, float)) or not math.isfinite(answer):
            raise ValueError(f"numeric answer must be a finite number: {prompt[:60]}")
        q = {"type": "numeric", "prompt": prompt, "answer": answer}
        if tolerance:
            q["tolerance"] = tolerance
        if unit:
            q["unit"] = unit
        return self._q(q, stimulus, explanation, points)

    def text(self, prompt, accept, explanation=None, points=1, stimulus=None, case_sensitive=False):
        q = {"type": "text", "prompt": prompt, "accept": list(accept)}
        if case_sensitive:
            q["caseSensitive"] = True
        return self._q(q, stimulus, explanation, points)

    def math(self, prompt, accept, expected=None, variables=("x",), explanation=None, points=1, stimulus=None):
        """Equation-editor answer. `expected` is a SymPy expression every accepted LaTeX form must equal."""
        accept = [accept] if isinstance(accept, str) else list(accept)
        if expected is not None:
            for a in accept:
                assert_equivalent(a, expected, variables)
        q = {"type": "math", "prompt": prompt, "accept": accept}
        if list(variables) != ["x"]:
            q["variables"] = list(variables)
        return self._q(q, stimulus, explanation, points)

    def long(self, prompt, rubric, model=None, math=False, word_limit=None, explanation=None, stimulus=None):
        """rubric: [(title, [(points, descriptor), ...]), ...]; points = sum of each criterion's maximum."""
        crit = []
        for i, (title, levels) in enumerate(rubric):
            crit.append({"id": f"c{i + 1}", "title": title, "levels": [{"points": p, "descriptor": d} for p, d in levels]})
        points = sum(max(l["points"] for l in c["levels"]) for c in crit)
        q = {"type": "long", "prompt": prompt, "rubric": crit}
        if model:
            q["modelAnswer"] = model
        if math:
            q["math"] = True
        if word_limit:
            q["wordLimit"] = word_limit
        return self._q(q, stimulus, explanation, points)

    def code(self, prompt, solution, tests, starter=None, explanation=None, points=4):
        """tests: [(name, code, hidden?)]. The solution is run against every test by scripts/check-code.mjs."""
        q = {"type": "code", "language": "python", "prompt": prompt}
        if starter:
            q["starter"] = starter
        q["tests"] = []
        for t in tests:
            test = {"name": t[0], "code": t[1]}
            if len(t) > 2 and t[2]:
                test["hidden"] = True
            q["tests"].append(test)
        q["solution"] = solution
        return self._q(q, None, explanation, points)


class Pack:
    def __init__(self, path, id, title, subject, level, curriculum, stage, language="en", syllabus=None, description=None, instructions=None, tags=(), prefix=None):
        self.path = path
        self.n = 0
        self.prefix = prefix or id.split(".")[-1][:12]
        self.stimulus_ids = set()
        self.d = {
            "schema": "exam-pack/1",
            "id": id,
            "title": title,
            "subject": subject,
            "level": level,
            "language": language,
            "version": "1.0.0",
            "authors": AUTHOR,
            "license": "CC-BY-SA-4.0",
        }
        if description:
            self.d["description"] = description
        if curriculum:
            self.d["curriculum"] = curriculum
        if stage:
            self.d["stage"] = stage
        if syllabus:
            self.d["syllabus"] = {**syllabus, "checked": syllabus.get("checked", CHECKED)}
        if instructions:
            self.d["instructions"] = instructions
        if tags:
            self.d["tags"] = list(tags)
        self.d["stimuli"] = []
        self.d["sections"] = []

    def stimulus(self, id, body, title=None):
        s = {"id": id, "body": body}
        if title:
            s["title"] = title
        self.d["stimuli"].append(s)
        self.stimulus_ids.add(id)
        return id

    def section(self, *a, **k) -> Section:
        s = Section(self, *a, **k)
        self.d["sections"].append(s.d)
        return s

    def write(self):
        if not self.d["stimuli"]:
            del self.d["stimuli"]
        for s in self.d["sections"]:
            if not s["questions"]:
                raise ValueError(f"empty section {s['id']} in {self.d['id']}")
        out = PACKS / self.path
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(self.d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        return out


def rubric3(title, low, mid, high, pts=(0, 1, 2)):
    return (title, [(pts[0], low), (pts[1], mid), (pts[2], high)])
