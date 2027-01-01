"""IB Diploma Programme: Maths AA SL/HL, Maths AI SL, Physics, Chemistry, Biology, Economics. Original questions."""
import math
from fractions import Fraction as F

import sympy as sp

from packlib import Pack, rubric3

x, n, z = sp.symbols("x n z")
IB = "International Baccalaureate Organization"
MATHS_URL = "https://www.ibo.org/programmes/diploma-programme/curriculum/mathematics/"
SCI_URL = "https://www.ibo.org/programmes/diploma-programme/curriculum/sciences/"
MATHS_VER = "first assessment 2021; last assessment November 2028"


def aa_sl():
    p = Pack("ib/maths-aa-sl.en.json", "community.ib.maths-aa-sl", "IB Maths: analysis and approaches SL", "Mathematics", "IB Diploma SL", "IB Diploma", "secondary",
             syllabus={"body": IB, "name": "Mathematics: analysis and approaches guide (SL)", "version": MATHS_VER, "url": MATHS_URL},
             description="Number and algebra, functions, trigonometry, statistics and probability, and calculus, in a no-technology paper and a calculator paper.",
             instructions="Paper 1 has no calculator. Paper 2 allows a graphic display calculator. Give exact answers in Paper 1.",
             tags=["sequences", "logarithms", "functions", "trigonometry", "probability", "calculus"], prefix="aasl")
    p1 = p.section("p1", "Paper 1 (no technology)", 30, "none")
    u1, d = 7, 4
    s20 = sp.Rational(20, 2) * (2 * u1 + 19 * d)
    p1.num("An arithmetic sequence has first term $7$ and common difference $4$. Find the sum of the first $20$ terms.", int(s20), explanation="$S_{20} = \\frac{20}{2}(2\\cdot7 + 19\\cdot4) = 10(14 + 76) = 900$.")
    p1.num("Solve $\\log_3(x + 5) = 2$.", 4, explanation="$x + 5 = 3^2 = 9$.")
    p1.math("Let $f(x) = 2x + 3$. Find $f^{-1}(x)$.", ["\\frac{x-3}{2}"], (x - 3) / 2, explanation="Swap and solve: $x = 2y + 3$ gives $y = \\frac{x-3}{2}$.")
    p1.mc("Which is the exact value of $\\cos\\left(\\frac{2\\pi}{3}\\right)$?", "$-\\frac{1}{2}$", ["$\\frac12$", "$-\\frac{\\sqrt3}{2}$", "$\\frac{\\sqrt3}{2}$"],
          "$\\frac{2\\pi}{3}$ lies in the second quadrant, where cosine is negative, with reference angle $\\frac{\\pi}{3}$. So $\\cos\\frac{2\\pi}{3} = -\\cos\\frac{\\pi}{3} = -\\frac12$; $-\\frac{\\sqrt3}{2}$ is $\\cos\\frac{5\\pi}{6}$.")
    assert sp.cos(2 * sp.pi / 3) == -sp.Rational(1, 2)
    p1.math("Find $\\displaystyle\\int (6x^2 - 4x + 1)\\,dx$. Omit the constant of integration.", ["2x^3-2x^2+x"], sp.integrate(6 * x**2 - 4 * x + 1, x),
            explanation="Integrate term by term, adding 1 to each power and dividing by the new power: $\\frac{6x^3}{3} - \\frac{4x^2}{2} + x = 2x^3 - 2x^2 + x$.")
    p1.math("Differentiate $y = x^2\\sin x$.", ["2x\\sin x+x^2\\cos x", "2x\\sin(x)+x^2\\cos(x)"], sp.diff(x**2 * sp.sin(x), x),
            explanation="Product rule with $u = x^2$ and $v = \\sin x$: $\\frac{dy}{dx} = u'v + uv' = 2x\\sin x + x^2\\cos x$.")
    pa, pb = F(3, 5), F(1, 2)
    p1.num("Events $A$ and $B$ are independent with $P(A) = 0.6$ and $P(B) = 0.5$. Find $P(A \\cup B)$.", float(pa + pb - pa * pb), tolerance=1e-9,
           explanation="$P(A\\cup B) = 0.6 + 0.5 - 0.6 \\times 0.5 = 0.8$.")
    xs = sorted(sp.solve(2 * x**2 - 5 * x - 3, x))
    p1.mc("Solve $2x^2 - 5x - 3 = 0$.", "$x = -\\frac12$ or $x = 3$", ["$x = \\frac12$ or $x = -3$", "$x = -1$ or $x = \\frac32$", "$x = 1$ or $x = -\\frac32$"],
          "Factorise: $2x^2 - 5x - 3 = (2x + 1)(x - 3)$, so $x = -\\frac12$ or $x = 3$. Check: $2(3)^2 - 5(3) - 3 = 18 - 15 - 3 = 0$.")
    assert xs == [-sp.Rational(1, 2), 3]
    p1.long("The function $f(x) = x^3 - 3x^2 - 9x + 5$.\n\n**(a)** Find $f'(x)$.\n\n**(b)** Find the $x$-coordinates of the stationary points.\n\n**(c)** Determine the nature of each stationary point, justifying your answer.",
            [rubric3("(a) Derivative", "Incorrect.", "One term wrong.", "$f'(x) = 3x^2 - 6x - 9$."),
             rubric3("(b) Stationary points", "Not attempted.", "Sets $f'(x) = 0$ but solves incorrectly.", "$3(x-3)(x+1) = 0$, so $x = -1$ and $x = 3$."),
             rubric3("(c) Nature", "No justification.", "Correct nature for one point, or no reason given.", "$f''(x) = 6x - 6$: $f''(-1) = -12 < 0$, maximum; $f''(3) = 12 > 0$, minimum.")],
            model="**(a)** $f'(x) = 3x^2 - 6x - 9$.\n\n**(b)** $3(x^2 - 2x - 3) = 3(x - 3)(x + 1) = 0$, so $x = -1$ or $x = 3$.\n\n**(c)** $f''(x) = 6x - 6$. $f''(-1) = -12 < 0$ so $x = -1$ is a local maximum; $f''(3) = 12 > 0$ so $x = 3$ is a local minimum.", math=True)
    f = x**3 - 3 * x**2 - 9 * x + 5
    assert sorted(sp.solve(sp.diff(f, x), x)) == [-1, 3]
    p2 = p.section("p2", "Paper 2 (calculator)", 25, "graphing")
    pv = 5000 * 1.035**8
    p2.num("\\$5000 is invested at 3.5% per year, compounded annually. Find its value after 8 years, to the nearest dollar.", round(pv), tolerance=1, explanation=f"$5000(1.035)^8 \\approx {pv:.2f}$.")
    from scipy.stats import norm  # noqa: E402  (scipy is in the authoring requirements)
    pn = 1 - norm.cdf(185, 170, 8)
    p2.num("Heights of adults in a town are normally distributed with mean 170 cm and standard deviation 8 cm. Find the probability that a randomly chosen adult is taller than 185 cm. Give three decimal places.", round(pn, 3), tolerance=0.001,
           explanation=f"$P(H > 185) = P(Z > 1.875) \\approx {pn:.3f}$.")
    from scipy.stats import binom  # noqa: E402
    pb3 = binom.pmf(3, 10, 0.2)
    p2.num("A fair spinner lands on red with probability 0.2. It is spun 10 times. Find the probability of exactly 3 reds. Give three decimal places.", round(pb3, 3), tolerance=0.001,
           explanation=f"$\\binom{{10}}{{3}}(0.2)^3(0.8)^7 \\approx {pb3:.3f}$.")
    area = float(sp.integrate(sp.exp(x) - x**2, (x, 0, 1)))
    p2.num("Find the area of the region enclosed by $y = e^x$, $y = x^2$, $x = 0$ and $x = 1$. Give three significant figures.", round(area, 2), tolerance=0.005,
           explanation=f"$\\int_0^1 (e^x - x^2)\\,dx = e - 1 - \\tfrac13 \\approx {area:.4f}$, which is 1.38 to three significant figures.")
    ang = math.degrees(math.acos((7**2 + 9**2 - 12**2) / (2 * 7 * 9)))
    p2.num("A triangle has sides 7 cm, 9 cm and 12 cm. Find its largest angle in degrees, to one decimal place.", round(ang, 1), tolerance=0.1,
           explanation=f"The largest angle is opposite 12 cm: $\\cos C = \\frac{{49 + 81 - 144}}{{126}}$, so $C \\approx {ang:.1f}°$.")
    return p


def aa_hl():
    p = Pack("ib/maths-aa-hl.en.json", "community.ib.maths-aa-hl", "IB Maths: analysis and approaches HL", "Mathematics", "IB Diploma HL", "IB Diploma", "secondary",
             syllabus={"body": IB, "name": "Mathematics: analysis and approaches guide (HL)", "version": MATHS_VER, "url": MATHS_URL},
             description="HL topics: complex numbers, proof by induction, counting, Maclaurin series, further calculus and vectors, plus a Paper 3 style investigation.",
             instructions="Paper 1 has no calculator; Paper 2 and Paper 3 allow a graphic display calculator.", tags=["complex numbers", "induction", "series", "vectors", "differential equations"], prefix="aahl")
    p1 = p.section("p1", "Paper 1 (no technology)", 30, "none")
    w = (3 + 4 * sp.I) * (1 - 2 * sp.I)
    p1.mc("Simplify $(3 + 4i)(1 - 2i)$.", "$11 - 2i$", ["$-5 - 2i$", "$11 + 2i$", "$3 - 8i$"],
          "Expand: $3 - 6i + 4i - 8i^2$. Since $i^2 = -1$, $-8i^2 = +8$, giving $11 - 2i$. Taking $i^2$ as $+1$ gives the wrong answer $-5 - 2i$.")
    assert sp.expand(w) == 11 - 2 * sp.I
    p1.num("Find the modulus of $z = 5 - 12i$.", 13, explanation="$|a + bi| = \\sqrt{a^2 + b^2}$, so $|5 - 12i| = \\sqrt{25 + 144} = \\sqrt{169} = 13$.")
    p1.num("How many ways can the letters of the word LEVEL be arranged?", math.factorial(5) // (2 * 2), explanation="$\\frac{5!}{2!\\,2!} = 30$ (two Ls and two Es).")
    coeff = sp.Poly(sp.expand((2 * x - 1)**6), x).coeff_monomial(x**4)
    p1.num("Find the coefficient of $x^4$ in the expansion of $(2x - 1)^6$.", int(coeff), explanation="$\\binom64(2)^4(-1)^2 = 15 \\times 16 = 240$.")
    ser = sp.series(sp.exp(x) * sp.sin(x), x, 0, 4).removeO()
    p1.math("Find the Maclaurin series for $e^x\\sin x$ up to and including the $x^3$ term.", ["x+x^2+\\frac{x^3}{3}"], ser,
            explanation="$(1 + x + \\frac{x^2}{2})(x - \\frac{x^3}{6}) = x + x^2 + \\frac{x^3}{2} - \\frac{x^3}{6} + \\dots$")
    p1.math("Use integration by parts to find $\\displaystyle\\int x e^{x}\\,dx$. Omit the constant.", ["xe^x-e^x", "(x-1)e^x"], sp.integrate(x * sp.exp(x), x),
            explanation="Take $u = x$ (it becomes simpler when differentiated) and $\\frac{dv}{dx} = e^x$: $\\int xe^x\\,dx = xe^x - \\int e^x\\,dx = xe^x - e^x = (x - 1)e^x$.")
    p1.long("Prove by mathematical induction that $\\displaystyle\\sum_{r=1}^{n} r(r+1) = \\frac{n(n+1)(n+2)}{3}$ for all $n \\in \\mathbb{Z}^+$.",
            [rubric3("Base case", "Missing.", "States it without showing both sides.", "Shows $n = 1$: LHS $= 2$, RHS $= \\frac{1\\cdot2\\cdot3}{3} = 2$."),
             rubric3("Inductive step", "Missing or assumes the result for $k+1$.", "Assumes for $n = k$ and adds the next term but the algebra is incomplete.", "Adds $(k+1)(k+2)$ and factorises to $\\frac{(k+1)(k+2)(k+3)}{3}$."),
             rubric3("Conclusion", "Missing.", "Vague.", "States that true for $n=1$ and true for $k$ implies true for $k+1$, so true for all $n \\in \\mathbb{Z}^+$.")],
            model="**Base case.** For $n = 1$: LHS $= 1 \\cdot 2 = 2$; RHS $= \\frac{1 \\cdot 2 \\cdot 3}{3} = 2$.\n\n**Step.** Assume $\\sum_{r=1}^{k} r(r+1) = \\frac{k(k+1)(k+2)}{3}$. Then\n$$\\sum_{r=1}^{k+1} r(r+1) = \\frac{k(k+1)(k+2)}{3} + (k+1)(k+2) = \\frac{(k+1)(k+2)(k+3)}{3}.$$\n\n**Conclusion.** The result holds for $n = 1$, and if it holds for $n = k$ it holds for $n = k+1$, so it holds for all positive integers $n$.", math=True)
    k = sp.symbols("k", positive=True, integer=True)
    assert sp.simplify(k * (k + 1) * (k + 2) / 3 + (k + 1) * (k + 2) - (k + 1) * (k + 2) * (k + 3) / 3) == 0
    p2 = p.section("p2", "Paper 2 (calculator)", 20, "graphing")
    a = sp.Matrix([1, 2, 2]); b = sp.Matrix([2, -1, 2])
    ang = math.degrees(math.acos(float(a.dot(b) / (a.norm() * b.norm()))))
    p2.num("Find the angle between the vectors $\\begin{pmatrix}1\\\\2\\\\2\\end{pmatrix}$ and $\\begin{pmatrix}2\\\\-1\\\\2\\end{pmatrix}$, in degrees to one decimal place.", round(ang, 1), tolerance=0.1,
           explanation=f"$\\cos\\theta = \\frac{{4}}{{3 \\times 3}}$, so $\\theta \\approx {ang:.1f}°$.")
    y = sp.Function("y")
    sol = sp.dsolve(sp.Eq(y(x).diff(x), x * y(x)), ics={y(0): 3})
    v = float(sol.rhs.subs(x, 1))
    p2.num("Solve $\\dfrac{dy}{dx} = xy$ with $y(0) = 3$, and give $y(1)$ to three significant figures.", round(v, 2), tolerance=0.01,
           explanation=f"Separating gives $y = 3e^{{x^2/2}}$, so $y(1) = 3\\sqrt e \\approx {v:.2f}$.")
    vol = float(sp.pi * sp.integrate(sp.sqrt(x)**2, (x, 0, 4)))
    p2.num("The region under $y = \\sqrt{x}$ from $x = 0$ to $x = 4$ is rotated $2\\pi$ about the $x$-axis. Find the volume, to three significant figures.", round(vol, 1), tolerance=0.1,
           explanation=f"$V = \\pi\\int_0^4 x\\,dx = 8\\pi \\approx {vol:.1f}$.")
    p3 = p.section("p3", "Paper 3 (investigation)", 20, "graphing", instructions="One extended problem. Show your reasoning; a calculator is allowed.")
    p3.long("Let $S_n = 1^3 + 2^3 + \\dots + n^3$ and $T_n = 1 + 2 + \\dots + n$.\n\n**(a)** Compute $S_n$ and $T_n$ for $n = 1, 2, 3, 4$.\n\n**(b)** Make a conjecture relating $S_n$ and $T_n$.\n\n**(c)** Using $T_n = \\frac{n(n+1)}{2}$, write your conjecture as a formula for $S_n$ and prove it by induction.",
            [rubric3("(a) Values", "Mostly wrong.", "Some values wrong.", "$S_n$: 1, 9, 36, 100. $T_n$: 1, 3, 6, 10."),
             rubric3("(b) Conjecture", "None or unsupported.", "Partly correct pattern.", "$S_n = T_n^2$."),
             rubric3("(c) Proof", "No valid proof.", "Correct formula, incomplete induction.", "$S_n = \\frac{n^2(n+1)^2}{4}$, with base case, step (adding $(k+1)^3$) and conclusion.", pts=(0, 2, 4))],
            model="**(a)** $S_n = 1, 9, 36, 100$; $T_n = 1, 3, 6, 10$.\n\n**(b)** Each $S_n$ is the square of $T_n$: $S_n = T_n^2$.\n\n**(c)** $S_n = \\frac{n^2(n+1)^2}{4}$. For $n=1$ both sides are $1$. If true for $k$, then $S_{k+1} = \\frac{k^2(k+1)^2}{4} + (k+1)^3 = \\frac{(k+1)^2(k^2 + 4k + 4)}{4} = \\frac{(k+1)^2(k+2)^2}{4}$. So it holds for all $n \\in \\mathbb{Z}^+$.", math=True)
    assert all(sum(i**3 for i in range(1, m + 1)) == (m * (m + 1) // 2) ** 2 for m in range(1, 30))
    return p


def ai_sl():
    p = Pack("ib/maths-ai-sl.en.json", "community.ib.maths-ai-sl", "IB Maths: applications and interpretation SL", "Mathematics", "IB Diploma SL", "IB Diploma", "secondary",
             syllabus={"body": IB, "name": "Mathematics: applications and interpretation guide (SL)", "version": MATHS_VER, "url": MATHS_URL},
             description="Financial maths, modelling, statistics, probability and geometry, with a graphic display calculator throughout.",
             instructions="A graphic display calculator is allowed throughout, as in both AI papers.", tags=["financial maths", "modelling", "statistics", "chi-squared", "geometry"], prefix="aisl")
    s = p.section("p1", "Paper 1 style", 30, "graphing")
    s.num("Write $0.000\\,0472$ in the form $a \\times 10^k$, where $1 \\le a < 10$. Give $k$.", -5,
          explanation="Move the decimal point 5 places to the right to get $4.72$, so $0.000\\,0472 = 4.72 \\times 10^{-5}$ and $k = -5$. The power is negative because the number is less than 1.")
    loan = 12000 * (0.005) / (1 - 1.005**-36)
    s.num("A loan of \\$12 000 is repaid monthly over 3 years at 6% annual interest, compounded monthly. Find the monthly payment, to the nearest cent.", round(loan, 2), tolerance=0.01,
          explanation=f"Monthly rate $0.5\\%$, 36 payments: $\\frac{{12000(0.005)}}{{1 - 1.005^{{-36}}}} \\approx {loan:.2f}$.")
    dep = 25000 * (1 - 0.15)**4
    s.num("A car bought for \\$25 000 loses 15% of its value each year. Find its value after 4 years, to the nearest dollar.", round(dep), tolerance=1,
          explanation=f"Each year the value is multiplied by $1 - 0.15 = 0.85$: $25\\,000 \\times 0.85^4 \\approx {dep:.2f}$. Subtracting $4 \\times 15\\% = 60\\%$ of the price would ignore that each year's loss is taken from a smaller value.")
    import numpy as np
    xs = np.array([2, 4, 6, 8, 10]); ys = np.array([5.1, 8.9, 13.2, 16.8, 21.0])
    m, c = np.polyfit(xs, ys, 1)
    r = np.corrcoef(xs, ys)[0, 1]
    p.stimulus("reg", "| Hours of practice, $x$ | 2 | 4 | 6 | 8 | 10 |\n|---|---|---|---|---|---|\n| Score, $y$ | 5.1 | 8.9 | 13.2 | 16.8 | 21.0 |")
    s.num("Using the table, find the gradient of the regression line of $y$ on $x$. Give three significant figures.", round(m, 2), tolerance=0.01, stimulus="reg", explanation=f"By calculator, $y \\approx {m:.3f}x + {c:.3f}$.")
    s.num("Find Pearson's correlation coefficient $r$ for the data. Give three decimal places.", round(r, 3), tolerance=0.001, stimulus="reg",
          explanation=f"By calculator, $r \\approx {r:.4f}$, which is ${r:.3f}$ to three decimal places. This shows a very strong positive linear correlation, though not an exact straight line.")
    from scipy.stats import chi2_contingency
    obs = [[30, 20], [20, 30]]
    chi, pval, dof, _ = chi2_contingency(obs, correction=False)
    p.stimulus("chi", "| | Prefers tea | Prefers coffee |\n|---|---|---|\n| Under 30 | 30 | 20 |\n| 30 and over | 20 | 30 |", "Drink preference survey")
    s.num("A $\\chi^2$ test for independence is carried out at the 5% level on the survey. Find the $\\chi^2$ statistic.", round(chi, 2), tolerance=0.01, stimulus="chi", explanation="Every expected count is 25, so $\\chi^2 = 4 \\times \\frac{25}{25} = 4$.")
    s.mc("The critical value for 1 degree of freedom at the 5% level is 3.841. What is the conclusion?", "Reject the null hypothesis: preference and age group are not independent",
         ["Do not reject the null hypothesis: they are independent", "The test is invalid because a count is below 5", "Accept the alternative with certainty"],
         f"$\\chi^2 = {chi:.2f}$ is greater than the critical value 3.841 (equivalently the $p$-value, about {pval:.3f}, is below 0.05), so reject the null hypothesis of independence. Every expected count is 25, so the test is valid, and a test gives evidence, never certainty.", stimulus="chi")
    sa = 4 * math.pi * 6**2 / 2 + math.pi * 6**2
    s.num("A solid hemisphere has radius 6 cm. Find its total surface area, including the flat face, to three significant figures.", round(sa), tolerance=1,
          explanation=f"Curved $2\\pi r^2$ plus base $\\pi r^2$: $3\\pi(36) \\approx {sa:.1f}$ cm².")
    h = 40 * math.tan(math.radians(32))
    s.num("From a point 40 m from the base of a tower, the angle of elevation to the top is 32°. Find the tower's height to one decimal place.", round(h, 1), tolerance=0.1,
          explanation=f"The height is opposite the 32° angle and the 40 m distance is adjacent, so $\\tan 32° = \\frac{{h}}{{40}}$ and $h = 40\\tan 32° \\approx {h:.1f}$ m.")
    s.long("A café models daily coffee sales $C$ against the outside temperature $T$ (°C) with $C = -2.1T + 180$ for $5 \\le T \\le 30$.\n\n**(a)** Interpret the gradient in context.\n\n**(b)** Predict sales at 20 °C.\n\n**(c)** Explain why using the model at $T = 40$ is unreliable.",
           [rubric3("(a) Gradient", "Missing or no context.", "Says 'decreases' without the amount.", "Each extra degree is associated with about 2.1 fewer coffees a day."),
            rubric3("(b) Prediction", "Wrong.", "Method shown, arithmetic slip.", "$C = -42 + 180 = 138$ coffees."),
            rubric3("(c) Extrapolation", "Missing.", "Says 'outside data' without explaining.", "40 °C is outside the 5 to 30 °C range the model was built on (extrapolation), so the pattern may not hold.")],
           model="**(a)** For each 1 °C rise, sales fall by about 2.1 coffees a day.\n\n**(b)** $C = -2.1(20) + 180 = 138$.\n\n**(c)** It is extrapolation: the model was built for 5 to 30 °C, and behaviour at 40 °C may differ (for example, people switch to cold drinks).")
    return p


def physics():
    p = Pack("ib/physics.en.json", "community.ib.physics", "IB Physics SL and HL: mixed practice", "Physics", "IB Diploma SL/HL", "IB Diploma", "secondary",
             syllabus={"body": IB, "name": "Physics guide", "version": "first assessment 2025", "url": SCI_URL},
             description="Space, time and motion; the particulate nature of matter; wave behaviour; fields; nuclear and quantum physics. HL-only items are marked.",
             instructions="Paper 1A style multiple choice, then Paper 2 style questions. A calculator and a short data sheet are allowed.", tags=["mechanics", "thermal", "waves", "fields", "nuclear"], prefix="ibph")
    ref = "$g = 9.81$ m s⁻², $\\ c = 3.00\\times10^8$ m s⁻¹, $\\ h = 6.63\\times10^{-34}$ J s, $\\ e = 1.60\\times10^{-19}$ C, $\\ k_B = 1.38\\times10^{-23}$ J K⁻¹\n\n$E = mc\\Delta T$, $\\ pV = nRT$, $\\ v = f\\lambda$, $\\ F = \\frac{kq_1q_2}{r^2}$, $\\ E = hf$, $\\ N = N_0e^{-\\lambda t}$"
    s = p.section("p1a", "Paper 1A style", 20, "scientific", reference=ref)
    s.mc("A ball is dropped from rest. Ignoring air resistance, which quantity stays constant during its fall?", "Acceleration", ["Velocity", "Kinetic energy", "Momentum"],
         "With no air resistance the only force is the ball's weight, which is constant, so the acceleration stays at $g$. Velocity, kinetic energy and momentum all increase as the ball speeds up.")
    e = 0.50 * 4200 * 60
    s.num("How much energy is needed to heat 0.50 kg of water from 20 °C to 80 °C? ($c = 4200$ J kg⁻¹ K⁻¹). Give your answer in kJ.", e / 1000, tolerance=0.5, unit="kJ",
          explanation=f"$Q = mc\\Delta T$ with $\\Delta T = 80 - 20 = 60$ K: $Q = 0.50 \\times 4200 \\times 60 = {e:.0f}$ J, which is ${e / 1000:g}$ kJ.")
    s.num("A wave has frequency 250 Hz and wavelength 1.36 m. Find its speed.", 250 * 1.36, tolerance=0.5, unit="m s⁻¹",
          explanation=f"$v = f\\lambda = 250 \\times 1.36 = {250 * 1.36:g}$ m s⁻¹.")
    s.mc("Two point charges are moved so that the distance between them doubles. The electric force between them becomes", "one quarter as large", ["half as large", "twice as large", "four times as large"],
         "Coulomb's law is an inverse-square law, $F = \\frac{kq_1q_2}{r^2}$, so doubling $r$ divides the force by $2^2 = 4$. Half as large would be true only if $F$ fell as $\\frac{1}{r}$.")
    s.mc("A radioactive sample has a half-life of 6 hours. What fraction remains after 24 hours?", "$\\frac{1}{16}$", ["$\\frac14$", "$\\frac18$", "$\\frac{1}{24}$"],
         "24 hours is $24 \\div 6 = 4$ half-lives, and the amount halves each time: $\\left(\\frac12\\right)^4 = \\frac{1}{16}$. $\\frac14$ comes from dividing by the number of half-lives instead of halving four times.")
    ef = 6.63e-34 * 3e8 / 500e-9 / 1.6e-19
    s.num("Find the energy of a photon of wavelength 500 nm, in electronvolts. Give two decimal places.", round(ef, 2), tolerance=0.02, unit="eV", explanation=f"$E = hc/\\lambda \\approx {ef:.2f}$ eV.")
    s.mc("**(HL)** In the photoelectric effect, increasing the intensity of light above the threshold frequency increases", "the number of electrons emitted per second",
         ["the maximum kinetic energy of the electrons", "the threshold frequency", "the work function"],
         "Higher intensity means more photons arrive each second, and each photon can release at most one electron, so more electrons are emitted per second. The maximum kinetic energy, $E_{k,\\max} = hf - \\Phi$, depends on the frequency, not the intensity.")
    p2 = p.section("p2", "Paper 2 style", 20, "scientific", reference=ref)
    T2 = 300 * 2 * 1.5
    p2.num("An ideal gas at 300 K is compressed to half its volume while its pressure triples. Find its new temperature.", T2 / 2, tolerance=0.5, unit="K",
           explanation="$\\frac{p_1V_1}{T_1} = \\frac{p_2V_2}{T_2}$: $T_2 = 300 \\times 3 \\times \\frac12 = 450$ K.")
    v_orb = math.sqrt(6.67e-11 * 5.97e24 / (6.37e6 + 4.0e5))
    p2.num("**(HL)** Find the orbital speed of a satellite 400 km above Earth's surface. Use $G = 6.67\\times10^{-11}$, $M_E = 5.97\\times10^{24}$ kg, $R_E = 6.37\\times10^6$ m. Give the answer in km s⁻¹ to two decimal places.", round(v_orb / 1000, 2), tolerance=0.02, unit="km s⁻¹",
           explanation=f"Gravity provides the centripetal force: $\\frac{{GMm}}{{r^2}} = \\frac{{mv^2}}{{r}}$, so $v = \\sqrt{{\\frac{{GM}}{{r}}}}$. The orbital radius is measured from Earth's centre, $r = 6.37\\times10^6 + 4.0\\times10^5 = 6.77\\times10^6$ m, giving $v \\approx {v_orb / 1000:.2f}$ km s⁻¹.")
    p2.long("A student measures the period of a simple pendulum for several lengths.\n\n**(a)** Explain why plotting $T^2$ against $L$ is useful.\n\n**(b)** State how $g$ can be found from the graph.\n\n**(c)** Suggest one way to reduce the uncertainty in $T$.",
            [rubric3("(a) Linearisation", "Missing.", "Says it gives a straight line, no reason.", "$T^2 = \\frac{4\\pi^2}{g}L$, so the graph is a straight line through the origin."),
             rubric3("(b) Finding g", "Wrong.", "Mentions the gradient only.", "Gradient $= \\frac{4\\pi^2}{g}$, so $g = \\frac{4\\pi^2}{\\text{gradient}}$."),
             rubric3("(c) Uncertainty", "Missing.", "Vague ('be careful').", "Time 10 or more oscillations and divide, reducing the effect of reaction time.")],
            model="**(a)** From $T = 2\\pi\\sqrt{L/g}$, $T^2 = \\frac{4\\pi^2}{g}L$: a straight line through the origin, easy to check and fit.\n\n**(b)** $g = 4\\pi^2 / \\text{gradient}$.\n\n**(c)** Time many oscillations (say 20) and divide by the number, so reaction time is a smaller fraction of the measurement.")
    return p


def chemistry():
    p = Pack("ib/chemistry.en.json", "community.ib.chemistry", "IB Chemistry SL and HL: mixed practice", "Chemistry", "IB Diploma SL/HL", "IB Diploma", "secondary",
             syllabus={"body": IB, "name": "Chemistry guide", "version": "first assessment 2025", "url": SCI_URL},
             description="Structure (models of matter, bonding) and reactivity (energetics, kinetics, equilibrium, acids, redox, organic). HL items are marked.",
             instructions="A calculator and data booklet values given in the question are allowed.", tags=["stoichiometry", "bonding", "energetics", "equilibrium", "acids", "organic"], prefix="ibch")
    s = p.section("p1", "Paper 1 style", 20, "scientific")
    mm = 12.01 * 6 + 1.008 * 12 + 16.00 * 6
    s.num("Find the molar mass of glucose, C₆H₁₂O₆, using C = 12.01, H = 1.008, O = 16.00. Give two decimal places.", round(mm, 2), tolerance=0.02, unit="g mol⁻¹",
          explanation=f"Multiply each atomic mass by the number of atoms and add: $6(12.01) + 12(1.008) + 6(16.00) = 72.06 + 12.096 + 96.00 \\approx {mm:.2f}$ g mol⁻¹.")
    s.num("What volume of 0.200 mol dm⁻³ NaOH exactly neutralises 25.0 cm³ of 0.150 mol dm⁻³ HCl? Give the answer in cm³.", 25.0 * 0.150 / 0.200, tolerance=0.05, unit="cm³",
          explanation=f"HCl and NaOH react 1 : 1. Amount of HCl $= 0.0250 \\times 0.150 = 3.75\\times10^{{-3}}$ mol, so the volume of NaOH is $\\frac{{3.75\\times10^{{-3}}}}{{0.200}} = 0.01875$ dm³ $= {25.0 * 0.150 / 0.200:g}$ cm³.")
    s.mc("Which molecule is polar?", "NH₃", ["CO₂", "CH₄", "BF₃"], "NH₃ is trigonal pyramidal, so its bond dipoles don't cancel; the others are symmetrical.")
    s.mc("What is the hybridization of carbon in ethene, C₂H₄?", "sp²", ["sp", "sp³", "sp³d"],
         "Each carbon forms three σ bonds (two to H and one to the other C), so it needs three hybrid orbitals: sp². The remaining unhybridised p orbital on each carbon overlaps sideways to form the π bond of C=C.")
    dh = (4 * 414 + 2 * 498) - (2 * 804 + 4 * 463)
    s.num("Using average bond enthalpies (kJ mol⁻¹) C–H 414, O=O 498, C=O 804, O–H 463, estimate $\\Delta H$ for $\\text{CH}_4 + 2\\text{O}_2 \\to \\text{CO}_2 + 2\\text{H}_2\\text{O}$ (gases).", dh, tolerance=1, unit="kJ mol⁻¹",
          explanation=f"Bonds broken $- $ bonds made $= (1656 + 996) - (1608 + 1852) = {dh}$ kJ mol⁻¹.")
    s.mc("Adding a catalyst to a reaction at equilibrium", "has no effect on the position of equilibrium", ["shifts it towards the products", "increases the equilibrium constant", "shifts it towards the reactants"],
         "A catalyst lowers the activation energy of the forward and reverse reactions by the same amount, so both rates increase equally. Equilibrium is reached sooner, but its position and the value of $K$ do not change.")
    s.num("**(HL)** Find the pH of 0.0050 mol dm⁻³ Ba(OH)₂ at 298 K. Give two decimal places.", round(14 + math.log10(0.010), 2), tolerance=0.01, explanation="$[\\text{OH}^-] = 0.010$, pOH $= 2.00$, pH $= 12.00$.")
    s.mc("What is the oxidation state of manganese in KMnO₄?", "+7", ["+2", "+4", "+6"],
         "K is $+1$ and each O is $-2$, and the oxidation states in a neutral compound add to zero: $+1 + x + 4(-2) = 0$, so $x = +7$.")
    s.mc("Which is the IUPAC name of CH₃CH₂CH(CH₃)CH₂OH?", "2-methylbutan-1-ol", ["3-methylbutan-1-ol", "2-methylbutan-2-ol", "pentan-1-ol"],
         "The longest chain holding the OH has four carbons, the OH on C1 and a methyl on C2.")
    s.mc("**(HL)** A reaction is first order in A and second order in B. The units of the rate constant are", "mol⁻² dm⁶ s⁻¹", ["s⁻¹", "mol⁻¹ dm³ s⁻¹", "mol dm⁻³ s⁻¹"], "Overall third order: rate/[conc]³.")
    return p


def biology():
    p = Pack("ib/biology.en.json", "community.ib.biology", "IB Biology SL and HL: mixed practice", "Biology", "IB Diploma SL/HL", "IB Diploma", "secondary",
             syllabus={"body": IB, "name": "Biology guide", "version": "first assessment 2025", "url": SCI_URL},
             description="Unity and diversity, form and function, interaction and interdependence, continuity and change. HL items are marked.",
             instructions="A calculator is allowed.", tags=["cells", "genetics", "ecology", "evolution", "physiology"], prefix="ibbio")
    s = p.section("p1", "Paper 1 style", 20, "scientific")
    s.mc("Which feature is found in prokaryotic cells but not in eukaryotic cells?", "A nucleoid region with circular DNA", ["Mitochondria", "A nuclear membrane", "80S ribosomes"],
         "Prokaryotes have no nucleus: their main DNA is a circular molecule in the nucleoid region of the cytoplasm. Mitochondria, a nuclear membrane and 80S ribosomes are eukaryotic features (prokaryotes have 70S ribosomes).")
    s.mc("What does the semi-conservative model of DNA replication state?", "Each new double helix contains one original strand and one new strand", ["Both original strands stay together", "Each strand is a mix of old and new pieces", "Replication only occurs in the nucleus"],
         "Each original strand acts as a template for a new complementary strand, so every daughter molecule keeps one parent strand. The other two patterns describe the conservative and dispersive models, which Meselson and Stahl's experiment ruled out.")
    s.num("A cell is 50 µm long. In a drawing it is 40 mm long. Find the magnification.", 40_000 / 50, explanation="$40\\,\\text{mm} = 40\\,000\\,\\mu\\text{m}$; $40\\,000 / 50 = 800$.")
    s.mc("Which process produces the most ATP per glucose in aerobic respiration?", "Oxidative phosphorylation", ["Glycolysis", "The link reaction", "The Krebs cycle"],
         "Reduced NAD and FAD from the earlier stages pass electrons along the electron transport chain, and chemiosmosis through ATP synthase makes most of the cell's ATP. Glycolysis and the Krebs cycle each make only 2 ATP per glucose directly, and the link reaction makes none.")
    s.num("In a population of 400 snails, 36 are homozygous recessive. Assuming Hardy-Weinberg equilibrium, how many are expected to be heterozygous?", 400 * 2 * 0.3 * 0.7, tolerance=0.5,
          explanation="$q^2 = 36/400 = 0.09$, $q = 0.3$, $p = 0.7$; $2pq \\times 400 = 168$.")
    s.mc("Which hormone lowers blood glucose concentration?", "Insulin", ["Glucagon", "Adrenaline", "Thyroxin"],
         "Insulin, secreted by β cells in the pancreas, makes body cells take up glucose and the liver and muscles store it as glycogen. Glucagon and adrenaline have the opposite effect and raise blood glucose.")
    s.mc("**(HL)** Which describes the action of a non-competitive inhibitor?", "It binds away from the active site and changes the enzyme's shape", ["It binds to the active site and blocks the substrate", "It increases the rate at high substrate concentration", "It is broken down by the enzyme"],
         "A non-competitive inhibitor binds at an allosteric site, changing the shape of the active site so the substrate binds less well. Adding more substrate cannot overcome it; blocking the active site itself describes competitive inhibition.")
    s.mc("In a food web, an organism that eats both producers and primary consumers occupies", "more than one trophic level", ["only the second trophic level", "only the third trophic level", "the producer level"],
         "Eating producers makes it a primary consumer (second trophic level), and eating primary consumers makes it a secondary consumer (third trophic level). So it occupies both levels at once.")
    s.long("Explain how natural selection can lead to antibiotic resistance in a population of bacteria.",
           [rubric3("Variation", "Missing.", "Mentions variation without its source.", "Random mutations give some bacteria resistance genes."),
            rubric3("Selection", "Missing.", "Says resistant bacteria survive, without the role of the antibiotic.", "The antibiotic kills susceptible bacteria; resistant ones survive and reproduce."),
            rubric3("Inheritance and change", "Missing.", "Says resistance spreads, no mechanism.", "Resistance alleles pass to offspring (and by plasmid transfer), so their frequency rises over generations.")],
           model="Mutation produces variation: some bacteria carry an allele (often on a plasmid) for resistance. When the antibiotic is used, susceptible bacteria die while resistant ones survive and divide. Their offspring inherit the resistance allele, and plasmids can also pass it to other bacteria. Over many generations the proportion of resistant bacteria rises.")
    return p


def economics():
    p = Pack("ib/economics.en.json", "community.ib.economics", "IB Economics SL and HL: mixed practice", "Economics", "IB Diploma SL/HL", "IB Diploma", "secondary",
             syllabus={"body": IB, "name": "Economics guide", "version": "first assessment 2022",
                       "url": "https://www.ibo.org/programmes/diploma-programme/curriculum/individuals-and-societies/economics/"},
             description="Microeconomics, macroeconomics and the global economy, with HL quantitative items and an extended response.",
             instructions="A calculator is allowed.", tags=["elasticity", "market failure", "macroeconomics", "trade", "development"], prefix="ibecon")
    s = p.section("p2", "Short answer and data", 25, "scientific")
    ped = (-20 / 100) / (10 / 50)
    s.num("When the price of a good rises from \\$50 to \\$60, quantity demanded falls from 100 to 80 units. Find the price elasticity of demand (as a signed number).", ped, tolerance=0.01,
          explanation="$\\%\\Delta Q = -20\\%$, $\\%\\Delta P = +20\\%$, so PED $= -1$.")
    s.mc("A good with a positive income elasticity of demand less than 1 is", "a normal necessity", ["a luxury", "an inferior good", "a Giffen good"],
         "A positive YED means demand rises as income rises, so the good is normal; a value below 1 means demand rises less than proportionally, which marks a necessity. A luxury has YED above 1, and an inferior good has a negative YED.")
    s.mc("A negative externality of production causes a free market to", "overproduce the good relative to the social optimum", ["underproduce the good", "reach allocative efficiency", "charge too high a price"],
         "Producers ignore the external cost, so the market supply curve (marginal private cost) lies below marginal social cost. The market settles where MPC meets demand, at a higher output and lower price than the social optimum where MSC meets demand.")
    s.mc("Which policy is expansionary fiscal policy?", "Cutting income tax rates", ["Raising the central bank's interest rate", "Selling government bonds", "Reducing government spending"],
         "Fiscal policy uses government spending and taxation; cutting income tax raises disposable income, consumption and aggregate demand. Raising interest rates and selling bonds are contractionary monetary policy, and reducing government spending is contractionary fiscal policy.")
    gdp_real = 1210 / 1.10
    s.num("Nominal GDP is \\$1210 billion and the GDP deflator is 110 (base year = 100). Find real GDP in billions.", round(gdp_real), tolerance=0.5,
          explanation=f"Real GDP $= \\frac{{\\text{{nominal GDP}}}}{{\\text{{deflator}}}} \\times 100 = \\frac{{1210}}{{110}} \\times 100 = {round(gdp_real)}$ billion. Prices are 10% above the base year, so real GDP is below nominal GDP.")
    cpi = (106 - 100) / 100 * 100
    s.num("A price index rises from 100 to 106 in a year. What is the inflation rate, in percent?", cpi,
          explanation=f"Inflation is the percentage change in the index: $\\frac{{106 - 100}}{{100}} \\times 100\\% = {cpi:g}\\%$.")
    s.num("**(HL)** Demand is $Q_d = 100 - 2P$ and supply is $Q_s = -20 + 4P$. Find the equilibrium price.", 20, explanation="$100 - 2P = -20 + 4P$ gives $P = 20$ (and $Q = 60$).")
    s.num("**(HL)** With the same demand and supply, a \\$3 per-unit tax is placed on producers, so supply becomes $Q_s = -20 + 4(P - 3)$. Find the new price paid by consumers.", 22, explanation="$100 - 2P = -32 + 4P$ gives $P = 22$.")
    assert sp.solve(100 - 2 * x - (-20 + 4 * (x - 3)), x) == [22]
    s.mc("A country has a comparative advantage in a good when it", "has the lower opportunity cost of producing it", ["can produce more of it in absolute terms", "imports it", "has the higher wage rate"],
         "Comparative advantage is about opportunity cost: the country gives up less of other goods to produce this one. Being able to produce more of it outright is absolute advantage, which is not needed for gains from trade.")
    w = p.section("p1", "Extended response", 20, "none")
    w.long("Using an appropriate diagram, explain how a minimum wage set above the equilibrium wage may affect the labour market, and evaluate this policy.",
           [rubric3("Diagram", "Missing or wrong.", "Diagram drawn but key features unlabelled.", "Labour market diagram with the minimum wage above equilibrium, showing the excess supply of labour."),
            rubric3("Explanation", "Little understanding.", "Explains unemployment but not why it arises.", "At the higher wage, quantity of labour supplied rises and demanded falls, giving unemployment."),
            rubric3("Evaluation", "None.", "One-sided.", "Weighs gains (higher pay, less poverty, possible productivity) against costs (unemployment for low-skilled workers, firms' costs) and depends on elasticity.", pts=(0, 2, 4))],
           model="Draw a labour market with the wage on the vertical axis and quantity of labour on the horizontal. A minimum wage above equilibrium raises the quantity of labour supplied and lowers the quantity demanded; the gap is unemployment.\n\nEvaluation: workers who keep their jobs earn more, which reduces poverty and may raise productivity and morale. But if labour demand is elastic, many low-skilled jobs disappear. The effect depends on how far above equilibrium the minimum is, local labour markets and whether employers have monopsony power, in which case a minimum wage can raise employment.", word_limit=600)
    return p


def build():
    return [aa_sl(), aa_hl(), ai_sl(), physics(), chemistry(), biology(), economics()]
