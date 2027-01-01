"""AP mathematics: Calculus AB, Calculus BC, Precalculus, Statistics. Original questions."""
from fractions import Fraction as F
import math

import sympy as sp

from packlib import Pack, rubric3

x, t = sp.symbols("x t")
CB = "College Board"
NOTE = "Practice only: written independently to the public course framework. Not affiliated with or endorsed by College Board. AP is a trademark of College Board, used here only to name the course."


def calc_ab():
    p = Pack(
        "ap/calculus-ab.en.json", "community.ap.calculus-ab", "AP Calculus AB: mixed practice", "Calculus", "AP Calculus AB",
        "AP", "secondary",
        syllabus={"body": CB, "name": "AP Calculus AB and BC Course and Exam Description", "version": "current edition with fall 2026 clarifications", "url": "https://apcentral.collegeboard.org/media/pdf/ap-calculus-ab-and-bc-course-and-exam-description.pdf"},
        description="Limits, derivatives, integrals and differential equations across all eight AB units. A no-calculator part, then a graphing-calculator part.",
        instructions="A short mixed set in the shape of the exam: a no-calculator part, then a part with a graphing calculator. Give exact answers unless a question asks you to round.",
        tags=["limits", "derivatives", "integrals", "differential equations", "related rates"],
        prefix="ab",
    )
    a = p.section("nocalc", "Part A: No calculator", 25, "none", instructions="Ten questions, 25 minutes. No calculator.")
    a.mc("What is $\\displaystyle\\lim_{x\\to 3}\\frac{x^2-9}{x-3}$?", "$6$", ["$0$", "$3$", "The limit does not exist"],
         "Factor: $\\frac{(x-3)(x+3)}{x-3} = x+3$ for $x \\ne 3$, which tends to $6$.")
    assert sp.limit((x**2 - 9) / (x - 3), x, 3) == 6
    a.num("Evaluate $\\displaystyle\\lim_{x\\to 0}\\frac{\\sin(5x)}{x}$.", 5, explanation="Write it as $5\\cdot\\frac{\\sin(5x)}{5x}$; the second factor tends to $1$.")
    assert sp.limit(sp.sin(5 * x) / x, x, 0) == 5
    a.math("Find $\\dfrac{d}{dx}\\ln(x^2+1)$.", ["\\frac{2x}{x^2+1}"], sp.diff(sp.log(x**2 + 1), x),
           explanation="Chain rule: $\\frac{1}{x^2+1}\\cdot 2x$.")
    a.math("Find $\\dfrac{d}{dx}\\left(x e^{2x}\\right)$.", ["e^{2x}+2xe^{2x}", "(1+2x)e^{2x}"], sp.diff(x * sp.exp(2 * x), x),
           explanation="Product rule: $1\\cdot e^{2x} + x\\cdot 2e^{2x}$.")
    a.num("The curve $x^2 + y^2 = 25$ passes through $(3, 4)$. Find $\\dfrac{dy}{dx}$ at that point. Give a decimal.", -0.75,
          explanation="Implicitly, $2x + 2y\\,y' = 0$, so $y' = -x/y = -3/4$.")
    a.num("Evaluate $\\displaystyle\\int_0^2 (3x^2 - 2x)\\,dx$.", int(sp.integrate(3 * x**2 - 2 * x, (x, 0, 2))),
          explanation="An antiderivative is $x^3 - x^2$; $(8-4) - 0 = 4$.")
    a.mc("A function $f$ has derivative $f'(x) = (x-1)(x+2)^2$. At which $x$-values does $f$ have a relative minimum?",
         "$x = 1$ only", ["$x = -2$ only", "$x = -2$ and $x = 1$", "None"],
         "$f'$ changes from negative to positive at $x=1$. At $x=-2$ the squared factor keeps $f'$ negative on both sides, so there is no extremum there.")
    a.mc("The radius of a circle grows at $2$ cm/s. How fast is its area growing when the radius is $5$ cm?",
         "$20\\pi$ cm²/s", ["$10\\pi$ cm²/s", "$25\\pi$ cm²/s", "$4\\pi$ cm²/s"],
         "$A = \\pi r^2$, so $\\frac{dA}{dt} = 2\\pi r\\frac{dr}{dt} = 2\\pi(5)(2) = 20\\pi$.")
    a.mc("Which is $\\displaystyle\\int \\cos(3x)\\,dx$?", "$\\tfrac{1}{3}\\sin(3x) + C$", ["$3\\sin(3x) + C$", "$-\\tfrac{1}{3}\\sin(3x) + C$", "$\\sin(3x) + C$"],
         "Differentiate each option: only $\\frac13\\sin(3x)$ gives back $\\cos(3x)$.")
    a.math("Solve $\\dfrac{dy}{dx} = 2xy$ with $y(0) = 3$. Type $y$ as a function of $x$.", ["3e^{x^2}"], 3 * sp.exp(x**2),
           explanation="Separate: $\\frac{dy}{y} = 2x\\,dx$, so $\\ln|y| = x^2 + C$ and $y = Ae^{x^2}$; $y(0)=3$ gives $A = 3$.")
    sol = sp.dsolve(sp.Eq(sp.Function("y")(x).diff(x), 2 * x * sp.Function("y")(x)), ics={sp.Function("y")(0): 3})
    assert sp.simplify(sol.rhs - 3 * sp.exp(x**2)) == 0

    b = p.section("calc", "Part B: Graphing calculator", 20, "graphing", instructions="Four questions, 20 minutes. A graphing calculator is in the top bar.")
    v = t**2 - 4 * t + 3
    dist = sp.integrate(sp.Abs(v), (t, 0, 4))
    assert dist == 4
    b.num("A particle moves along a line with velocity $v(t) = t^2 - 4t + 3$ for $0 \\le t \\le 4$. Find the **total distance** it travels.", 4, tolerance=0.01,
          explanation="$v = (t-1)(t-3)$ changes sign at $t=1$ and $t=3$. The pieces have areas $\\frac43, \\frac43, \\frac43$, so the distance is $4$ (the displacement is only $\\frac43$).")
    avg = sp.integrate(sp.sqrt(x), (x, 0, 4)) / 4
    assert avg == sp.Rational(4, 3)
    b.num("Find the average value of $f(x) = \\sqrt{x}$ on $[0, 4]$. Round to three decimal places.", round(float(avg), 3), tolerance=0.002,
          explanation="$\\frac{1}{4}\\int_0^4 \\sqrt{x}\\,dx = \\frac14\\cdot\\frac{2}{3}\\cdot 8 = \\frac43 \\approx 1.333$.")
    c = 2 / math.sqrt(3)
    b.num("For $f(x) = x^3$ on $[0, 2]$, find the value $c$ guaranteed by the Mean Value Theorem. Round to three decimal places.", round(c, 3), tolerance=0.002,
          explanation="$\\frac{f(2)-f(0)}{2} = 4 = 3c^2$, so $c = \\frac{2}{\\sqrt3} \\approx 1.155$.")
    b.long(
        "The function $f$ is twice differentiable with $f(2) = 5$, $f'(2) = 0$ and $f''(2) = -3$.\n\n**(a)** Does $f$ have a relative maximum, a relative minimum, or neither at $x = 2$? Justify your answer.\n\n**(b)** Write the equation of the tangent line to $f$ at $x = 2$ and use it to approximate $f(2.1)$. Is the approximation an overestimate or an underestimate? Explain.",
        [
            rubric3("(a) Classification", "Wrong or no conclusion.", "Says relative maximum without a valid reason.", "Relative maximum, justified by $f'(2)=0$ and $f''(2)<0$ (second derivative test)."),
            ("(b) Tangent line and estimate", [(0, "Missing or wrong line."), (1, "Line $y = 5$ or estimate $f(2.1) \\approx 5$."), (2, "Both the line $y = 5$ and the estimate $5$.")]),
            ("(b) Over or under", [(0, "Missing or wrong."), (1, "Overestimate, because $f'' < 0$ near $x=2$ makes the graph concave down, below its tangent line.")]),
        ],
        model="**(a)** $f'(2) = 0$ and $f''(2) = -3 < 0$, so by the second derivative test $f$ has a relative maximum at $x = 2$.\n\n**(b)** The tangent line is $y = 5 + 0(x-2)$, that is $y = 5$, so $f(2.1) \\approx 5$. Since $f''(2) < 0$ and $f''$ is continuous, $f$ is concave down near $2$ and lies below its tangent line, so $5$ is an **overestimate**.",
        math=True,
    )
    return p


def calc_bc():
    p = Pack(
        "ap/calculus-bc.en.json", "community.ap.calculus-bc", "AP Calculus BC: series, parametric and polar", "Calculus", "AP Calculus BC",
        "AP", "secondary",
        syllabus={"body": CB, "name": "AP Calculus AB and BC Course and Exam Description", "version": "current edition with fall 2026 clarifications", "url": "https://apcentral.collegeboard.org/media/pdf/ap-calculus-ab-and-bc-course-and-exam-description.pdf"},
        description="The BC-only topics: series and convergence tests, Taylor polynomials and error, parametric and polar curves, integration by parts, logistic growth, Euler's method.",
        instructions="Two parts, as on the exam: no calculator, then a graphing calculator.",
        tags=["series", "taylor", "parametric", "polar", "euler's method", "logistic"],
        prefix="bc",
    )
    n = sp.symbols("n", integer=True, nonnegative=True)
    a = p.section("nocalc", "Part A: No calculator", 25, "none")
    s = sp.summation(sp.Rational(2, 3) ** n, (n, 0, sp.oo))
    assert s == 3
    a.num("Find the sum $\\displaystyle\\sum_{n=0}^{\\infty}\\left(\\tfrac{2}{3}\\right)^n$.", 3, explanation="Geometric series with ratio $\\frac23$: $\\frac{1}{1-2/3} = 3$.")
    coef = sp.series(sp.exp(2 * x), x, 0, 5).removeO().coeff(x, 3)
    assert coef == sp.Rational(4, 3)
    a.mc("What is the coefficient of $x^3$ in the Maclaurin series for $e^{2x}$?", "$\\tfrac{4}{3}$", ["$\\tfrac{1}{6}$", "$8$", "$\\tfrac{2}{3}$"],
         "$e^{u} = \\sum u^n/n!$ with $u = 2x$ gives $\\frac{(2x)^3}{3!} = \\frac{8}{6}x^3$.")
    a.mc("For which $x$ does $\\displaystyle\\sum_{n=1}^{\\infty}\\frac{x^n}{n}$ converge?", "$-1 \\le x < 1$", ["$-1 < x < 1$", "$-1 < x \\le 1$", "$-1 \\le x \\le 1$"],
         "The ratio test gives radius $1$. At $x = 1$ it is the harmonic series (diverges); at $x = -1$ it is the alternating harmonic series (converges).")
    a.mc("Which is $\\displaystyle\\int x e^{x}\\,dx$?", "$xe^x - e^x + C$", ["$xe^x + e^x + C$", "$\\tfrac{1}{2}x^2e^x + C$", "$e^x - xe^x + C$"],
         "By parts with $u = x$, $dv = e^x dx$: $xe^x - \\int e^x dx$.")
    assert sp.simplify(sp.integrate(x * sp.exp(x), x) - (x * sp.exp(x) - sp.exp(x))) == 0
    a.num("A curve is given by $x = t^2$, $y = t^3$. Find $\\dfrac{dy}{dx}$ when $t = 2$.", 3, explanation="$\\frac{dy/dt}{dx/dt} = \\frac{3t^2}{2t} = \\frac{3t}{2} = 3$ at $t=2$.")
    th = sp.symbols("theta")
    area = sp.integrate(sp.Rational(1, 2) * (1 + sp.cos(th)) ** 2, (th, 0, 2 * sp.pi))
    assert sp.simplify(area - 3 * sp.pi / 2) == 0
    a.mc("What is the area enclosed by the polar curve $r = 1 + \\cos\\theta$?", "$\\tfrac{3\\pi}{2}$", ["$\\pi$", "$2\\pi$", "$\\tfrac{\\pi}{2}$"],
         "$\\frac12\\int_0^{2\\pi}(1+\\cos\\theta)^2 d\\theta = \\frac12(2\\pi + 0 + \\pi) = \\frac{3\\pi}{2}$.")
    # Euler
    yv, xv = 1.0, 0.0
    for _ in range(2):
        yv += 0.5 * (xv + yv)
        xv += 0.5
    assert yv == 2.5
    a.num("Use Euler's method with step $0.5$ to approximate $y(1)$ for $\\dfrac{dy}{dx} = x + y$, $y(0) = 1$.", 2.5,
          explanation="$y(0.5) \\approx 1 + 0.5(0+1) = 1.5$; $y(1) \\approx 1.5 + 0.5(0.5+1.5) = 2.5$.")
    a.mc("A population satisfies $\\dfrac{dP}{dt} = 0.4P\\left(1 - \\dfrac{P}{500}\\right)$ with $P(0) = 40$. At what population is it growing fastest?",
         "$250$", ["$500$", "$40$", "$200$"], "For logistic growth the rate $kP(1-P/L)$ is largest at half the carrying capacity, $L/2 = 250$.")
    a.mc("Which describes $\\displaystyle\\sum_{n=1}^{\\infty}\\frac{n!}{10^n}$?", "It diverges", ["It converges absolutely", "It converges conditionally", "The ratio test is inconclusive"],
         "Ratio test: $\\frac{(n+1)!/10^{n+1}}{n!/10^n} = \\frac{n+1}{10} \\to \\infty > 1$.")

    b = p.section("calc", "Part B: Graphing calculator", 20, "graphing")
    assert sp.integrate(1 / x**2, (x, 1, sp.oo)) == 1
    b.num("Evaluate $\\displaystyle\\int_1^{\\infty}\\frac{1}{x^2}\\,dx$.", 1, explanation="$\\lim_{b\\to\\infty}\\left[-\\frac1x\\right]_1^b = 0 - (-1) = 1$.")
    L = sp.integrate(sp.sqrt(1 + sp.diff(sp.Rational(2, 3) * x ** sp.Rational(3, 2), x) ** 2), (x, 0, 3))
    assert sp.simplify(L - sp.Rational(14, 3)) == 0
    b.num("Find the arc length of $y = \\tfrac{2}{3}x^{3/2}$ from $x = 0$ to $x = 3$. Round to three decimal places.", round(14 / 3, 3), tolerance=0.002,
          explanation="$y' = x^{1/2}$, so $L = \\int_0^3\\sqrt{1+x}\\,dx = \\frac23(4^{3/2} - 1) = \\frac{14}{3} \\approx 4.667$.")
    bound = 0.2**5 / 120
    b.mc("The polynomial $x - \\tfrac{x^3}{6}$ is used to approximate $\\sin(0.2)$. Which is the best bound on the error from the Lagrange error bound?",
         "$\\dfrac{0.2^5}{5!} \\approx 2.7\\times10^{-6}$", ["$\\dfrac{0.2^3}{3!} \\approx 1.3\\times10^{-3}$", "$\\dfrac{0.2^4}{4!} \\approx 6.7\\times10^{-5}$", "$0.2^5 \\approx 3.2\\times10^{-4}$"],
         "The next non-zero term is the $x^5$ term, and every derivative of $\\sin$ is at most $1$ in size, so the error is at most $\\frac{0.2^5}{5!}$.")
    assert abs(bound - 2.6667e-6) < 1e-9
    return p


def precalc():
    p = Pack(
        "ap/precalculus.en.json", "community.ap.precalculus", "AP Precalculus: functions and models", "Precalculus", "AP Precalculus",
        "AP", "secondary",
        syllabus={"body": CB, "name": "AP Precalculus Course and Exam Description", "version": "current edition with fall 2026 clarifications", "url": "https://apcentral.collegeboard.org/media/pdf/ap-precalculus-course-and-exam-description.pdf"},
        description="Polynomial and rational functions, exponential and logarithmic models, and trigonometric and polar functions (the three units on the exam).",
        instructions="A no-calculator part, then a graphing-calculator part.",
        tags=["functions", "rational functions", "exponential", "logarithms", "trigonometry", "polar"],
        prefix="pc",
    )
    a = p.section("nocalc", "Part A: No calculator", 20, "none")
    a.mc("The rational function $r(x) = \\dfrac{2x^2 - 8}{x^2 - x - 2}$ has a hole at which $x$-value?", "$x = 2$", ["$x = -1$", "$x = -2$", "It has no hole"],
         "$\\frac{2(x-2)(x+2)}{(x-2)(x+1)}$: the factor $x-2$ cancels, leaving a hole at $x=2$ and a vertical asymptote at $x=-1$.")
    a.mc("What is the horizontal asymptote of $r(x) = \\dfrac{2x^2 - 8}{x^2 - x - 2}$?", "$y = 2$", ["$y = 0$", "$y = 4$", "$x = -1$"],
         "The degrees are equal, so the asymptote is the ratio of leading coefficients, $2/1$.")
    a.num("Solve $\\log_2(x) + \\log_2(x - 2) = 3$.", 4, explanation="$\\log_2(x(x-2)) = 3$, so $x^2 - 2x - 8 = 0$, $x = 4$ or $x=-2$; only $x = 4$ is in the domain.")
    assert sp.solve(sp.Eq(sp.log(x, 2) + sp.log(x - 2, 2), 3), x) == [4]
    a.mc("A function $f$ satisfies $f(x + 1) = 1.5\\,f(x)$ for every $x$. Which kind of function could $f$ be?", "Exponential", ["Linear", "Quadratic", "Logarithmic"],
         "Equal steps in input multiply the output by the same factor: that is the defining property of exponential functions.")
    a.num("What is the period of $y = 3\\sin\\!\\left(\\tfrac{\\pi}{4}x\\right) - 1$?", 8, explanation="Period $= \\frac{2\\pi}{\\pi/4} = 8$.")
    a.mc("Which point in rectangular coordinates has polar coordinates $(r, \\theta) = \\left(4, \\tfrac{2\\pi}{3}\\right)$?", "$(-2,\\ 2\\sqrt3)$",
         ["$(2,\\ -2\\sqrt3)$", "$(-2\\sqrt3,\\ 2)$", "$(2\\sqrt3,\\ -2)$"], "$x = 4\\cos\\frac{2\\pi}{3} = -2$, $y = 4\\sin\\frac{2\\pi}{3} = 2\\sqrt3$.")
    a.mc("On which interval is $g(x) = -x^3 + 3x$ increasing?", "$(-1, 1)$", ["$(-\\infty, -1)$", "$(1, \\infty)$", "$(-\\sqrt3, \\sqrt3)$"],
         "The graph rises between its turning points at $x = -1$ and $x = 1$ (where $g$ changes from decreasing to increasing and back).")
    b = p.section("calc", "Part B: Graphing calculator", 15, "graphing")
    k = math.log(2) / 5
    b.num("A culture doubles every 5 hours and starts with 300 cells. How many cells are there after 12 hours? Round to the nearest whole number.", round(300 * 2 ** (12 / 5)), tolerance=1,
          explanation=f"$300\\cdot 2^{{12/5}} \\approx {300 * 2 ** (12 / 5):.1f}$.")
    b.num("Solve $5e^{0.3x} = 40$. Round to three decimal places.", round(math.log(8) / 0.3, 3), tolerance=0.002,
          explanation=f"$e^{{0.3x}} = 8$, so $x = \\frac{{\\ln 8}}{{0.3}} \\approx {math.log(8) / 0.3:.3f}$.")
    b.mc("The table shows a quantity at equally spaced times: 6, 9, 13.5, 20.25. Which model fits exactly?", "$y = 6(1.5)^t$", ["$y = 6 + 3t$", "$y = 6t^{1.5}$", "$y = 1.5(6)^t$"],
         "Each value is $1.5$ times the one before, starting from $6$.")
    assert [6 * 1.5**i for i in range(4)] == [6, 9, 13.5, 20.25]
    return p


def statistics():
    p = Pack(
        "ap/statistics.en.json", "community.ap.statistics", "AP Statistics: data, probability and inference", "Statistics", "AP Statistics",
        "AP", "secondary",
        syllabus={"body": CB, "name": "AP Statistics Course and Exam Description", "version": "2026-27 revision (first exam May 2027)", "url": "https://apcentral.collegeboard.org/media/pdf/ap-statistics-course-and-exam-description.pdf"},
        description="Exploring data, study design, probability, sampling distributions, and confidence intervals and tests.",
        instructions="A graphing calculator with statistics functions is available throughout, as on the exam. Round as each question asks.",
        tags=["statistics", "probability", "inference", "regression", "sampling"],
        prefix="st",
    )
    import statistics as stats
    s = p.section("mcq", "Multiple choice and numeric", 35, "graphing",
                  reference="**Standard normal:** $P(Z<1.645)=0.95$, $P(Z<1.96)=0.975$, $P(Z<2.576)=0.995$\n\n**Proportion interval:** $\\hat p \\pm z^*\\sqrt{\\hat p(1-\\hat p)/n}$\n\n**Mean of a binomial:** $np$, **SD:** $\\sqrt{np(1-p)}$")
    data = [4, 7, 7, 8, 10, 12, 15]
    s.num(f"Find the median of {', '.join(map(str, data))}.", stats.median(data),
          explanation=f"The {len(data)} values are already in order, so the median is the middle (4th) value: {stats.median(data)}.")
    s.mc("A distribution has mean 52 and median 45. Which shape is most likely?", "Skewed right", ["Skewed left", "Symmetric", "Uniform"],
         "A long right tail pulls the mean above the median.")
    s.mc("A researcher randomly assigns 60 volunteers to a new or standard sleep routine and compares test scores. What kind of study is this?", "A randomized experiment",
         ["An observational study", "A sample survey", "A census"], "The researcher imposes the treatment and assigns it at random.")
    s.mc("In a regression of exam score on hours studied, the slope is 4.2. Which is the correct interpretation?",
         "For each additional hour studied, the predicted score increases by 4.2 points.",
         ["Each hour of study causes a 4.2-point gain.", "Students who study score 4.2 points higher on average.", "4.2% of the variation in scores is explained by hours studied."],
         "Slope is the predicted change in $y$ per unit increase in $x$; regression alone doesn't show cause.")
    pa, pb = 0.3, 0.5
    s.num("Events $A$ and $B$ are independent with $P(A) = 0.3$ and $P(B) = 0.5$. Find $P(A \\text{ or } B)$.", round(pa + pb - pa * pb, 2), tolerance=0.001,
          explanation="$0.3 + 0.5 - (0.3)(0.5) = 0.65$.")
    from math import comb
    pb3 = comb(10, 3) * 0.2**3 * 0.8**7
    s.num("A quiz has 10 multiple-choice questions, each with 5 options. A student guesses on all of them. Find the probability of exactly 3 correct. Round to four decimal places.",
          round(pb3, 4), tolerance=0.0002, explanation=f"$\\binom{{10}}{{3}}(0.2)^3(0.8)^7 \\approx {pb3:.4f}$.")
    s.num("For the same quiz, what is the expected number of correct answers?", 2, explanation="$np = 10 \\times 0.2 = 2$.")
    se = math.sqrt(0.4 * 0.6 / 200)
    me = 1.96 * se
    s.num("In a random sample of 200 students, 80 walk to school. Find the margin of error for a 95% confidence interval for the proportion who walk. Round to three decimal places.",
          round(me, 3), tolerance=0.002, explanation=f"$\\hat p = 0.4$; $1.96\\sqrt{{0.4(0.6)/200}} \\approx {me:.3f}$.")
    s.mc("A 95% confidence interval for a mean is (12.1, 15.7). Which statement is correct?",
         "If we repeated the sampling many times, about 95% of intervals built this way would capture the true mean.",
         ["There is a 95% chance the true mean is between 12.1 and 15.7.", "95% of the data lie between 12.1 and 15.7.", "The sample mean is between 12.1 and 15.7 with probability 0.95."],
         "The 95% describes the method's long-run capture rate, not the probability for one computed interval.")
    s.mc("A test of $H_0: p = 0.5$ against $H_a: p > 0.5$ gives a p-value of 0.03. At $\\alpha = 0.05$, what should you conclude?",
         "Reject $H_0$: there is convincing evidence that $p > 0.5$.", ["Accept $H_0$: $p = 0.5$.", "Fail to reject $H_0$.", "Reject $H_0$: $p$ is exactly 0.53."],
         "The p-value is below $\\alpha$, so the data give convincing evidence for $H_a$. We never 'accept' $H_0$.")
    s.mc("Which change makes a confidence interval narrower, all else equal?", "A larger sample size", ["A higher confidence level", "More variable data", "A smaller sample size"],
         "The margin of error shrinks like $1/\\sqrt{n}$.")
    w = p.section("frq", "Free response", 15, "graphing")
    w.long(
        "A school wants to know whether a new reading app raises reading scores. 40 volunteers are available.\n\n**(a)** Describe how to carry out a completely randomized experiment with these students.\n\n**(b)** Explain why random assignment matters here.\n\n**(c)** Can the results be generalized to all students in the school? Explain.",
        [
            rubric3("(a) Design", "No random assignment or no comparison group.", "Random assignment described but vague (no method or no response variable).", "Randomly assigns 20 to the app and 20 to the usual routine with a clear method (names drawn, random numbers), and compares mean reading scores after a set time."),
            rubric3("(b) Purpose of randomization", "Missing or confuses random assignment with random sampling.", "Says it makes groups 'fair' without saying why.", "Balances other variables (motivation, prior ability) across groups, so a difference can be attributed to the app."),
            rubric3("(c) Scope", "Missing or says yes without reason.", "Says no but gives a weak reason.", "No: the students were volunteers, not a random sample of the school, so results apply only to students like these volunteers."),
        ],
        model="**(a)** Number the 40 students, use a random number generator to pick 20 for the app; the other 20 keep their usual reading routine. After six weeks give both groups the same reading test and compare mean scores.\n\n**(b)** Random assignment spreads other influences, such as motivation or prior reading level, roughly evenly between groups, so a large difference in scores can be attributed to the app.\n\n**(c)** No. The students volunteered, so they are not a random sample of the school. The conclusion applies to students similar to these volunteers.",
    )
    return p


def build():
    return [calc_ab(), calc_bc(), precalc(), statistics()]
