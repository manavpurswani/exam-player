"""University (undergraduate) subjects. Syllabus records point to public MIT OpenCourseWare course pages as
reference outlines; questions are original and answers computed."""
import math
from fractions import Fraction as F

import numpy as np
import sympy as sp

from packlib import Pack, rubric3

x, y, z, t, n = sp.symbols("x y z t n")
OCW = "https://ocw.mit.edu/courses/"


def syl(code, title, sem, slug):
    return {"body": "MIT OpenCourseWare", "name": f"{code} {title} (course outline used as a reference syllabus)", "version": sem, "url": OCW + slug + "/"}


def pack(path, pid, title, subject, level, s, desc, instr, tags, prefix):
    return Pack(f"university/{path}.en.json", f"community.uni.{pid}", title, subject, level, "University", "university", syllabus=s, description=desc, instructions=instr, tags=tags, prefix=prefix)


def calculus1():
    p = pack("calculus-1", "calculus-1", "Calculus I: single-variable calculus", "Mathematics", "First-year university", syl("18.01", "Single Variable Calculus", "Fall 2006", "18-01-single-variable-calculus-fall-2006"),
             "Limits, derivatives and their applications, integrals, techniques of integration and improper integrals.", "No calculator. Give exact answers.", ["limits", "derivatives", "integration", "series"], "c1")
    s = p.section("ex", "Exam", 50, "none")
    s.num("Evaluate $\\displaystyle\\lim_{x\\to\\infty} \\left(1 + \\frac{3}{x}\\right)^{x}$ to 4 decimal places.", round(math.e**3, 4), tolerance=0.0005, explanation="The limit is $e^3 \\approx 20.0855$.")
    s.math("Differentiate $f(x) = \\arctan(x^2)$.", ["\\frac{2x}{1+x^4}"], sp.diff(sp.atan(x**2), x))
    s.math("Find $\\dfrac{dy}{dx}$ for $y = x^{x}$, $x > 0$.", ["x^x(\\ln x+1)", "x^{x}(\\ln(x)+1)"], sp.diff(x**x, x))
    s.math("Evaluate $\\displaystyle\\int x^2 e^{x}\\,dx$. Omit the constant.", ["(x^2-2x+2)e^x", "e^x(x^2-2x+2)"], sp.integrate(x**2 * sp.exp(x), x))
    s.math("Evaluate $\\displaystyle\\int_0^{\\pi/2} \\sin^2 x\\,dx$ exactly.", ["\\frac{\\pi}{4}"], sp.integrate(sp.sin(x)**2, (x, 0, sp.pi / 2)), variables=())
    s.mc("Does $\\displaystyle\\int_1^{\\infty} \\frac{dx}{x^{p}}$ converge for $p = 1$?", "No, it diverges", ["Yes, to 1", "Yes, to $\\ln 2$", "Yes, to $\\infty$"], "$\\int_1^R \\frac{dx}{x} = \\ln R \\to \\infty$.")
    s.math("Find the second-order Taylor polynomial of $\\sqrt{1 + x}$ about $x = 0$.", ["1+\\frac{x}{2}-\\frac{x^2}{8}"], sp.series(sp.sqrt(1 + x), x, 0, 3).removeO())
    s.num("A rectangle is inscribed under $y = 12 - x^2$ with its base on the $x$-axis, symmetric about the $y$-axis. Find its maximum area.", 32,
          explanation="Area $A = 2x(12 - x^2)$; $A' = 24 - 6x^2 = 0$ at $x = 2$, giving $A = 4 \\cdot 8 = 32$.")
    a = 2 * x * (12 - x**2)
    assert sp.diff(a, x).subs(x, 2) == 0 and a.subs(x, 2) == 32
    s.long("State the Mean Value Theorem and use it to show that $|\\sin a - \\sin b| \\le |a - b|$ for all real $a$, $b$.",
           [rubric3("Statement", "Missing or wrong.", "Missing a hypothesis.", "If $f$ is continuous on $[a, b]$ and differentiable on $(a, b)$, some $c \\in (a, b)$ has $f'(c) = \\frac{f(b) - f(a)}{b - a}$."),
            rubric3("Application", "No valid argument.", "Applies MVT but doesn't bound the derivative.", "$\\sin a - \\sin b = \\cos c\\,(a - b)$ and $|\\cos c| \\le 1$, so the inequality follows (trivial if $a = b$).")],
           model="**MVT:** if $f$ is continuous on $[a,b]$ and differentiable on $(a,b)$, there is $c \\in (a,b)$ with $f'(c) = \\frac{f(b)-f(a)}{b-a}$.\n\nFor $a \\ne b$, apply it to $\\sin$: $\\sin a - \\sin b = \\cos(c)(a - b)$ for some $c$ between them. Since $|\\cos c| \\le 1$, $|\\sin a - \\sin b| \\le |a - b|$. For $a = b$ both sides are 0.", math=True)
    return p


def multivariable():
    p = pack("multivariable-calculus", "multivariable-calculus", "Multivariable calculus", "Mathematics", "First or second-year university", syl("18.02", "Multivariable Calculus", "Fall 2007", "18-02-multivariable-calculus-fall-2007"),
             "Vectors, partial derivatives, gradients, Lagrange multipliers, multiple integrals and vector calculus.", "No calculator. Give exact answers.", ["partial derivatives", "gradient", "double integrals", "line integrals", "divergence"], "mv")
    s = p.section("ex", "Exam", 50, "none")
    f = x**2 * y + sp.sin(x * y)
    s.math("Find $\\dfrac{\\partial f}{\\partial x}$ for $f(x, y) = x^2y + \\sin(xy)$.", ["2xy+y\\cos(xy)"], sp.diff(f, x), variables=("x", "y"))
    g = x**2 + 3 * y**2
    grad = [sp.diff(g, v).subs({x: 1, y: 1}) for v in (x, y)]
    dd = (grad[0] * 3 + grad[1] * 4) / 5
    s.num("Find the directional derivative of $g(x, y) = x^2 + 3y^2$ at $(1, 1)$ in the direction of $\\langle 3, 4 \\rangle$.", float(dd), tolerance=1e-9, explanation="$\\nabla g(1,1) = \\langle 2, 6 \\rangle$; $\\frac{2\\cdot3 + 6\\cdot4}{5} = 6$.")
    I = sp.integrate(sp.integrate(x * y, (y, 0, x)), (x, 0, 2))
    s.num("Evaluate $\\displaystyle\\int_0^2\\int_0^x xy\\,dy\\,dx$.", float(I), tolerance=1e-9)
    r, th = sp.symbols("r theta", positive=True)
    A = sp.integrate(sp.integrate(sp.exp(-r**2) * r, (r, 0, sp.oo)), (th, 0, 2 * sp.pi))
    s.math("Evaluate $\\displaystyle\\iint_{\\mathbb{R}^2} e^{-(x^2 + y^2)}\\,dA$ using polar coordinates.", ["\\pi"], A, variables=())
    s.num("Find the maximum of $f(x, y) = xy$ subject to $x + y = 10$.", 25, explanation="Lagrange: $y = \\lambda$, $x = \\lambda$, so $x = y = 5$.")
    F_ = sp.Matrix([x**2, x * y, z])
    div = sum(sp.diff(F_[i], v) for i, v in enumerate((x, y, z)))
    s.math("Find the divergence of $\\mathbf{F} = \\langle x^2, xy, z \\rangle$.", ["3x+1"], div, variables=("x",))
    tt = sp.symbols("t")
    W = sp.integrate((-sp.sin(tt)) * sp.diff(sp.cos(tt), tt) + sp.cos(tt) * sp.diff(sp.sin(tt), tt), (tt, 0, 2 * sp.pi))
    s.math("Evaluate $\\oint_C (-y\\,dx + x\\,dy)$ where $C$ is the unit circle traversed counterclockwise.", ["2\\pi"], W, variables=())
    s.mc("Green's theorem relates a line integral around a simple closed curve $C$ to", "a double integral over the region $C$ encloses", ["a triple integral over a solid", "a surface integral over a sphere", "the arc length of $C$"])
    return p


def linear_algebra():
    p = pack("linear-algebra", "linear-algebra", "Linear algebra", "Mathematics", "First or second-year university", syl("18.06", "Linear Algebra", "Spring 2010", "18-06-linear-algebra-spring-2010"),
             "Systems of equations, vector spaces, rank, determinants, eigenvalues, diagonalisation, orthogonality and least squares.", "A calculator is allowed but every question works by hand.", ["matrices", "rank", "eigenvalues", "orthogonality", "least squares"], "la")
    s = p.section("ex", "Exam", 50, "scientific")
    A = sp.Matrix([[1, 2, 3], [2, 4, 6], [1, 0, 1]])
    s.num("Find the rank of $\\begin{pmatrix}1&2&3\\\\2&4&6\\\\1&0&1\\end{pmatrix}$.", A.rank())
    s.num("For the same matrix, what is the dimension of its null space?", 3 - A.rank())
    B = sp.Matrix([[4, 1], [2, 3]])
    ev = sorted(B.eigenvals().keys())
    s.mc("What are the eigenvalues of $\\begin{pmatrix}4&1\\\\2&3\\end{pmatrix}$?", "$2$ and $5$", ["$1$ and $6$", "$3$ and $4$", "$-2$ and $5$"])
    assert ev == [2, 5]
    C = sp.Matrix([[2, 0, 1], [1, 3, 2], [1, 1, 1]])
    s.num("Find $\\det\\begin{pmatrix}2&0&1\\\\1&3&2\\\\1&1&1\\end{pmatrix}$.", int(C.det()))
    s.mc("If $A$ is a $4\\times 4$ matrix with $\\det A = 3$, then $\\det(2A)$ is", "48", ["6", "24", "12"], "$\\det(cA) = c^n\\det A = 16 \\times 3$.")
    u = sp.Matrix([1, 2, 2]); v = sp.Matrix([3, 0, 4])
    proj = (u.dot(v) / v.dot(v)) * v
    s.mc("Find the projection of $\\mathbf u = (1, 2, 2)$ onto $\\mathbf v = (3, 0, 4)$.", "$\\left(\\tfrac{33}{25}, 0, \\tfrac{44}{25}\\right)$", ["$\\left(\\tfrac{11}{9}, \\tfrac{22}{9}, \\tfrac{22}{9}\\right)$", "$(3, 0, 4)$", "$\\left(\\tfrac{11}{5}, 0, \\tfrac{11}{5}\\right)$"])
    assert proj == sp.Matrix([sp.Rational(33, 25), 0, sp.Rational(44, 25)])
    X = np.array([[1, 0], [1, 1], [1, 2]]); yv = np.array([1, 2, 4])
    beta = np.linalg.lstsq(X, yv, rcond=None)[0]
    s.num("Fit the least-squares line $y = a + bx$ to the points $(0, 1)$, $(1, 2)$, $(2, 4)$. Give the slope $b$.", round(float(beta[1]), 4), tolerance=0.0005)
    s.mc("A square matrix is diagonalisable over $\\mathbb{R}$ if", "it has $n$ linearly independent real eigenvectors", ["its determinant is nonzero", "it is upper triangular", "all its entries are positive"])
    s.long("Let $A$ be a real symmetric matrix. Prove that eigenvectors of $A$ for distinct eigenvalues are orthogonal.",
           [rubric3("Setup", "Missing.", "States the goal only.", "Takes $A\\mathbf u = \\lambda\\mathbf u$, $A\\mathbf v = \\mu\\mathbf v$ with $\\lambda \\ne \\mu$."),
            rubric3("Argument", "Invalid.", "Uses symmetry but the algebra has a gap.", "$\\lambda\\,\\mathbf u\\cdot\\mathbf v = (A\\mathbf u)\\cdot\\mathbf v = \\mathbf u\\cdot(A\\mathbf v) = \\mu\\,\\mathbf u\\cdot\\mathbf v$, so $(\\lambda - \\mu)\\,\\mathbf u\\cdot\\mathbf v = 0$ and $\\mathbf u\\cdot\\mathbf v = 0$.")],
           model="Let $A\\mathbf u = \\lambda\\mathbf u$ and $A\\mathbf v = \\mu\\mathbf v$ with $\\lambda \\ne \\mu$. Since $A = A^T$, $(A\\mathbf u)\\cdot\\mathbf v = \\mathbf u^TA^T\\mathbf v = \\mathbf u\\cdot(A\\mathbf v)$. So $\\lambda(\\mathbf u\\cdot\\mathbf v) = \\mu(\\mathbf u\\cdot\\mathbf v)$, i.e. $(\\lambda - \\mu)(\\mathbf u\\cdot\\mathbf v) = 0$. As $\\lambda \\ne \\mu$, $\\mathbf u\\cdot\\mathbf v = 0$.", math=True)
    return p


def odes():
    p = pack("differential-equations", "differential-equations", "Ordinary differential equations", "Mathematics", "Second-year university", syl("18.03", "Differential Equations", "Spring 2010", "18-03-differential-equations-spring-2010"),
             "First-order equations, linear equations with constant coefficients, resonance, Laplace transforms and linear systems.", "No calculator.", ["first-order", "second-order", "Laplace transform", "systems"], "ode")
    s = p.section("ex", "Exam", 45, "none")
    yf = sp.Function("y")
    sol = sp.dsolve(yf(x).diff(x) + 2 * yf(x) - sp.exp(x), yf(x), ics={yf(0): 1})
    s.math("Solve $y' + 2y = e^{x}$ with $y(0) = 1$.", ["\\frac{e^x}{3}+\\frac{2}{3}e^{-2x}"], sol.rhs)
    sol2 = sp.dsolve(yf(x).diff(x, 2) - 3 * yf(x).diff(x) + 2 * yf(x), yf(x), ics={yf(0): 0, yf(x).diff(x).subs(x, 0): 1})
    s.math("Solve $y'' - 3y' + 2y = 0$ with $y(0) = 0$, $y'(0) = 1$.", ["e^{2x}-e^x"], sol2.rhs)
    s.mc("The equation $y'' + 9y = \\cos(3t)$ shows", "resonance: solutions grow without bound", ["critical damping", "exponential decay", "no particular solution"], "The forcing frequency equals the natural frequency $\\omega = 3$.")
    s.math("Find the Laplace transform of $t e^{2t}$, as a function of $s$.", ["\\frac{1}{(s-2)^2}"], sp.laplace_transform(t * sp.exp(2 * t), t, sp.Symbol("s"), noconds=True), variables=("s",))
    s.mc("The system $\\mathbf x' = \\begin{pmatrix}-1 & 0\\\\0 & -3\\end{pmatrix}\\mathbf x$ has an equilibrium at the origin that is", "a stable node", ["a saddle", "an unstable node", "a centre"])
    s.mc("Which equation is exact?", "$(2xy + 1)\\,dx + x^2\\,dy = 0$", ["$y\\,dx - x\\,dy = 0$", "$(x + y)\\,dx + (x - y)^2\\,dy = 0$", "$xy\\,dx + dy = 0$"], "$\\partial_y(2xy + 1) = 2x = \\partial_x(x^2)$.")
    s.num("A population follows the logistic equation $P' = 0.5P\\left(1 - \\frac{P}{100}\\right)$. What value does $P$ approach for any positive starting value?", 100)
    return p


def probability():
    from scipy import stats
    p = pack("probability-statistics", "probability-statistics", "Probability and statistics", "Statistics", "First or second-year university", syl("18.05", "Introduction to Probability and Statistics", "Spring 2022", "18-05-introduction-to-probability-and-statistics-spring-2022"),
             "Counting, conditional probability, random variables, expectation, common distributions, the central limit theorem, estimation and hypothesis tests.", "A scientific calculator is allowed.", ["probability", "distributions", "CLT", "confidence intervals", "hypothesis tests"], "ps")
    s = p.section("ex", "Exam", 50, "scientific")
    s.num("Two cards are drawn without replacement from a standard 52-card deck. Find the probability both are hearts, to 4 decimal places.", round(13 / 52 * 12 / 51, 4), tolerance=0.0001)
    s.num("$X$ has density $f(x) = 3x^2$ on $[0, 1]$. Find $E[X]$.", float(sp.integrate(x * 3 * x**2, (x, 0, 1))), tolerance=1e-9)
    s.num("For the same $X$, find $\\operatorname{Var}(X)$ to 4 decimal places.", round(float(sp.integrate(x**2 * 3 * x**2, (x, 0, 1)) - sp.Rational(3, 4)**2), 4), tolerance=0.0001)
    pp = stats.poisson.pmf(0, 3)
    s.num("Calls arrive as a Poisson process with rate 3 per hour. Find the probability of no calls in an hour, to 4 decimal places.", round(pp, 4), tolerance=0.0001)
    pclt = 1 - stats.norm.cdf((52 - 50) / (10 / math.sqrt(100)))
    s.num("A population has mean 50 and standard deviation 10. Using the CLT, approximate the probability that the mean of a sample of 100 exceeds 52. Give 4 decimal places.", round(pclt, 4), tolerance=0.0002)
    lo = 72 - stats.t.ppf(0.975, 15) * 8 / 4
    s.num("A sample of 16 has mean 72 and standard deviation 8. Find the lower end of a 95% $t$-confidence interval for the mean, to 2 decimal places.", round(lo, 2), tolerance=0.02,
          explanation=f"$72 - t_{{0.975,15}} \\cdot \\frac{{8}}{{4}} = 72 - 2.131 \\times 2 \\approx {lo:.2f}$.")
    s.mc("A test has significance level 0.05. Which statement is correct?", "If the null hypothesis is true, the test rejects it 5% of the time", ["The null hypothesis is true with probability 0.95", "The alternative is true with probability 0.05", "The p-value is always 0.05"])
    pb = 0.01 * 0.9 / (0.01 * 0.9 + 0.99 * 0.05)
    s.num("A disease affects 1% of people. A test detects it 90% of the time and gives false positives 5% of the time. Given a positive test, find the probability of disease, to 4 decimal places.", round(pb, 4), tolerance=0.0002)
    s.mc("The maximum likelihood estimate of $p$ from 7 successes in 20 Bernoulli trials is", "0.35", ["0.5", "0.7", "0.2"])
    return p


def discrete():
    p = pack("discrete-mathematics", "discrete-mathematics", "Discrete mathematics", "Mathematics", "First-year university (computer science)", syl("6.042J", "Mathematics for Computer Science", "Fall 2010", "6-042j-mathematics-for-computer-science-fall-2010"),
             "Logic and proof, induction, number theory, counting, graphs and recurrences.", "No calculator.", ["logic", "induction", "modular arithmetic", "combinatorics", "graphs"], "dm")
    s = p.section("ex", "Exam", 45, "none")
    s.mc("Which is logically equivalent to $\\neg(p \\to q)$?", "$p \\wedge \\neg q$", ["$\\neg p \\to \\neg q$", "$\\neg p \\vee q$", "$q \\to p$"])
    s.num("Find $7^{100} \\bmod 5$.", pow(7, 100, 5))
    s.num("Find $\\gcd(462, 1071)$.", math.gcd(462, 1071))
    s.num("Find the inverse of 3 modulo 11 (a number between 0 and 10).", pow(3, -1, 11))
    s.num("How many bit strings of length 8 contain exactly three 1s?", math.comb(8, 3))
    s.num("How many edges does the complete graph $K_7$ have?", math.comb(7, 2))
    s.mc("A connected graph has an Euler circuit exactly when", "every vertex has even degree", ["it has no cycles", "it has exactly two vertices of odd degree", "every vertex has degree 2"])
    rec = [0, 1]
    for _ in range(10):
        rec.append(rec[-1] + 2 * rec[-2])
    s.num("$a_0 = 0$, $a_1 = 1$ and $a_n = a_{n-1} + 2a_{n-2}$. Find $a_{10}$.", rec[10], explanation="Closed form $a_n = \\frac{2^n - (-1)^n}{3}$.")
    assert rec[10] == (2**10 - 1) // 3
    s.num("How many ways can 10 identical balls go into 4 distinct boxes?", math.comb(13, 3), explanation="Stars and bars: $\\binom{13}{3} = 286$.")
    return p


def real_analysis():
    p = pack("real-analysis", "real-analysis", "Real analysis", "Mathematics", "Second or third-year university", syl("18.100A", "Real Analysis", "Fall 2020", "18-100a-real-analysis-fall-2020"),
             "Completeness, sequences and series, continuity, differentiability, Riemann integration and uniform convergence.", "Write complete proofs where asked.", ["sequences", "series", "continuity", "uniform convergence", "epsilon-delta"], "ra")
    s = p.section("ex", "Exam", 60, "none")
    s.mc("What is $\\sup\\{1 - \\frac{1}{n} : n \\in \\mathbb{N}\\}$?", "$1$", ["$0$", "$\\frac12$", "It does not exist"])
    s.mc("Which series converges?", "$\\displaystyle\\sum \\frac{(-1)^n}{n}$", ["$\\displaystyle\\sum \\frac{1}{n}$", "$\\displaystyle\\sum \\frac{1}{\\sqrt n}$", "$\\displaystyle\\sum \\frac{n}{n + 1}$"], "Alternating series test; the others fail the $p$-test or the divergence test.")
    s.mc("The sequence of functions $f_n(x) = x^n$ on $[0, 1]$ converges", "pointwise but not uniformly", ["uniformly to 0", "uniformly to a continuous limit", "nowhere"], "The pointwise limit is discontinuous at $x = 1$, so the convergence can't be uniform.")
    s.mc("Which function is uniformly continuous on $(0, 1)$?", "$f(x) = x^2$", ["$f(x) = \\frac1x$", "$f(x) = \\sin\\frac1x$", "$f(x) = \\ln x$"])
    s.mc("Which statement is the Bolzano-Weierstrass theorem?", "Every bounded sequence in $\\mathbb{R}$ has a convergent subsequence", ["Every Cauchy sequence is bounded", "Every continuous function on $[a,b]$ is bounded", "Every monotone sequence converges"])
    s.long("Prove directly from the definition that $\\displaystyle\\lim_{n\\to\\infty} \\frac{2n + 1}{n + 3} = 2$.",
           [rubric3("Estimate", "Missing.", "Computes the difference but bounds it poorly.", "$\\left|\\frac{2n+1}{n+3} - 2\\right| = \\frac{5}{n+3} < \\frac5n$."),
            rubric3("Choice of N", "Missing.", "Chooses $N$ but doesn't justify.", "Given $\\varepsilon > 0$, take $N > 5/\\varepsilon$; then $n \\ge N$ gives the bound below $\\varepsilon$."),
            rubric3("Write-up", "Disorganised.", "Logic order unclear.", "States $\\forall\\varepsilon\\,\\exists N\\,\\forall n \\ge N$ clearly.")],
           model="Let $\\varepsilon > 0$. Note $\\left|\\frac{2n+1}{n+3} - 2\\right| = \\left|\\frac{-5}{n+3}\\right| = \\frac{5}{n+3} < \\frac{5}{n}$. Choose $N \\in \\mathbb{N}$ with $N > 5/\\varepsilon$ (Archimedean property). For $n \\ge N$, $\\frac{5}{n} \\le \\frac{5}{N} < \\varepsilon$. So the limit is 2.", math=True)
    return p


def abstract_algebra():
    p = pack("abstract-algebra", "abstract-algebra", "Abstract algebra", "Mathematics", "Third-year university", syl("18.701", "Algebra I", "Fall 2010", "18-701-algebra-i-fall-2010"),
             "Groups, subgroups, cosets, homomorphisms, quotient groups, group actions and an introduction to rings.", "Justify your answers.", ["groups", "Lagrange's theorem", "homomorphisms", "rings"], "aa")
    s = p.section("ex", "Exam", 50, "none")
    s.num("What is the order of the element 6 in the additive group $\\mathbb{Z}_{15}$?", 15 // math.gcd(6, 15))
    s.num("How many elements does the symmetric group $S_5$ have?", math.factorial(5))
    s.mc("Which could be the order of a subgroup of a group of order 30?", "6", ["4", "7", "9"], "Lagrange: subgroup orders divide 30.")
    s.num("How many generators does the cyclic group $\\mathbb{Z}_{12}$ have?", sum(1 for k in range(12) if math.gcd(k, 12) == 1))
    s.mc("The kernel of a group homomorphism is always", "a normal subgroup", ["the whole group", "cyclic", "abelian but not necessarily normal"])
    s.mc("The permutation $(1\\,2\\,3)(4\\,5)$ in $S_5$ has order", "6", ["5", "3", "2"], "The lcm of the cycle lengths 3 and 2.")
    s.mc("Which ring is a field?", "$\\mathbb{Z}_7$", ["$\\mathbb{Z}_8$", "$\\mathbb{Z}$", "$\\mathbb{Z}_{12}$"])
    s.long("Prove that every group of prime order $p$ is cyclic.",
           [rubric3("Lagrange", "Missing.", "Cites Lagrange without applying it.", "Takes $g \\ne e$; the order of $\\langle g\\rangle$ divides $p$ and is greater than 1."),
            rubric3("Conclusion", "Missing.", "Incomplete.", "So $|\\langle g\\rangle| = p$, hence $\\langle g\\rangle = G$ and $G$ is cyclic.")],
           model="Let $|G| = p$ and pick $g \\ne e$ (possible since $p \\ge 2$). By Lagrange, $|\\langle g \\rangle|$ divides $p$, so it is 1 or $p$. It isn't 1 because $g \\ne e$. Hence $\\langle g \\rangle = G$, and $G$ is cyclic.", math=True)
    return p


def mechanics():
    p = pack("classical-mechanics", "classical-mechanics", "Classical mechanics (introductory)", "Physics", "First-year university", syl("8.01SC", "Classical Mechanics", "Fall 2016", "8-01sc-classical-mechanics-fall-2016"),
             "Kinematics, Newton's laws, work and energy, momentum, rotation, angular momentum, gravitation and oscillations.", "Use $g = 9.8$ m/s². A calculator is allowed.", ["Newton's laws", "energy", "momentum", "rotation", "oscillations"], "cm")
    s = p.section("ex", "Exam", 50, "scientific")
    a = 9.8 * (math.sin(math.radians(30)) - 0.2 * math.cos(math.radians(30)))
    s.num("A block slides down a 30° incline with $\\mu_k = 0.20$. Taking $g = 9.8$ m/s², find its acceleration to 3 significant figures.", round(a, 2), tolerance=0.02, unit="m/s²")
    v = math.sqrt(2 * 9.8 * 5 * (1 / (1 + 0.5)))
    s.num("A solid cylinder rolls without slipping from rest down a height of 5.0 m. Taking $g = 9.8$ m/s², find its speed at the bottom, to 3 significant figures.", round(v, 2), tolerance=0.02, unit="m/s",
          explanation=f"$mgh = \\tfrac12mv^2 + \\tfrac12\\cdot\\tfrac12mR^2\\cdot\\frac{{v^2}}{{R^2}}$, so $v = \\sqrt{{4gh/3}} \\approx {v:.2f}$ m/s.")
    s.num("A 0.20 kg ball moving at 10 m/s bounces straight back at 8 m/s. Find the magnitude of the impulse.", 0.2 * 18, tolerance=0.01, unit="N·s")
    T = 2 * math.pi * math.sqrt((6.37e6 + 3.6e5)**3 / (6.67e-11 * 5.97e24))
    s.num("Find the period of a satellite in circular orbit 360 km above Earth's surface, in minutes. Use $G = 6.67\\times10^{-11}$, $M_E = 5.97\\times10^{24}$ kg, $R_E = 6.37\\times10^6$ m.", round(T / 60, 1), tolerance=0.3, unit="min")
    s.mc("A physical pendulum is a uniform rod of length $L$ pivoted at one end. Its small-oscillation period is", "$2\\pi\\sqrt{\\dfrac{2L}{3g}}$", ["$2\\pi\\sqrt{\\dfrac{L}{g}}$", "$2\\pi\\sqrt{\\dfrac{L}{2g}}$", "$2\\pi\\sqrt{\\dfrac{3L}{2g}}$"], "$T = 2\\pi\\sqrt{I/(mgd)}$ with $I = \\frac13mL^2$, $d = L/2$.")
    s.num("A 3.0 kg mass moving at 4.0 m/s collides elastically head-on with a 1.0 kg mass at rest. Find the speed of the 1.0 kg mass afterwards.", 2 * 3 / 4 * 4, unit="m/s", explanation="$v_2 = \\frac{2m_1}{m_1 + m_2}u_1 = \\frac{6}{4}\\times4 = 6$ m/s.")
    s.mc("Which quantity is conserved for a planet in an elliptical orbit around a star (ignoring other bodies)?", "Angular momentum about the star", ["Linear momentum of the planet", "Kinetic energy", "Speed"])
    return p


def em():
    p = pack("electricity-magnetism", "electricity-magnetism", "Electricity and magnetism", "Physics", "First or second-year university", syl("8.02", "Physics II: Electricity and Magnetism", "Spring 2007", "8-02-physics-ii-electricity-and-magnetism-spring-2007"),
             "Electrostatics, Gauss's law, potential, capacitance, circuits, magnetic fields, induction and Maxwell's equations.", "A calculator is allowed. $k = 8.99\\times10^9$ N m²/C², $\\varepsilon_0 = 8.85\\times10^{-12}$ F/m, $\\mu_0 = 4\\pi\\times10^{-7}$ T m/A.", ["Gauss's law", "potential", "circuits", "induction", "Maxwell"], "em")
    s = p.section("ex", "Exam", 50, "scientific")
    E = 8.99e9 * 2e-6 / 0.3**2
    s.num("Find the electric field 0.30 m from a 2.0 µC point charge, in units of $10^5$ N/C, to 3 significant figures.", round(E / 1e5, 1), tolerance=0.02)
    s.mc("Inside a uniformly charged solid sphere, the field at distance $r$ from the centre is proportional to", "$r$", ["$1/r^2$", "$1/r$", "$r^2$"])
    C = 8.85e-12 * 0.01 / 1e-3
    s.num("A parallel-plate capacitor has plates of area 0.010 m² separated by 1.0 mm. Find its capacitance in pF, to 3 significant figures.", round(C * 1e12, 1), tolerance=0.1, unit="pF")
    B = 4 * math.pi * 1e-7 * 5 / (2 * math.pi * 0.02)
    s.num("Find the magnetic field 2.0 cm from a long straight wire carrying 5.0 A, in µT.", round(B * 1e6, 1), tolerance=0.1, unit="µT")
    emf = 0.5 * 0.2 * 3
    s.num("A 0.20 m rod moves at 3.0 m/s perpendicular to a 0.50 T field. Find the induced emf.", emf, tolerance=0.005, unit="V")
    s.mc("Which of Maxwell's equations expresses that there are no magnetic monopoles?", "$\\nabla\\cdot\\mathbf B = 0$", ["$\\nabla\\cdot\\mathbf E = \\rho/\\varepsilon_0$", "$\\nabla\\times\\mathbf E = -\\partial\\mathbf B/\\partial t$", "$\\nabla\\times\\mathbf B = \\mu_0\\mathbf J$"])
    tau = 2e3 * 50e-6
    s.num("An RC circuit has $R = 2.0$ kΩ and $C = 50$ µF. Find the time for the capacitor to charge to 63% of its final voltage.", tau, tolerance=0.001, unit="s")
    return p


def quantum():
    p = pack("quantum-mechanics", "quantum-mechanics", "Quantum mechanics (introductory)", "Physics", "Second or third-year university", syl("8.04", "Quantum Physics I", "Spring 2016", "8-04-quantum-physics-i-spring-2016"),
             "Wave functions, the Schrödinger equation, the infinite well, the harmonic oscillator, operators, uncertainty and measurement.", "Use $\\hbar$ and other symbols as given.", ["Schrödinger equation", "infinite well", "harmonic oscillator", "operators"], "qm")
    s = p.section("ex", "Exam", 45, "scientific")
    s.mc("The energy levels of a particle in a 1D infinite well of width $L$ are proportional to", "$n^2$", ["$n$", "$n + \\tfrac12$", "$1/n^2$"])
    s.mc("The energy levels of the quantum harmonic oscillator are", "$\\hbar\\omega\\left(n + \\tfrac12\\right)$", ["$\\hbar\\omega n$", "$\\hbar\\omega n^2$", "$\\hbar\\omega/n^2$"])
    s.mc("$[\\hat x, \\hat p]$ equals", "$i\\hbar$", ["$0$", "$-i\\hbar$", "$\\hbar$"])
    L = sp.symbols("L", positive=True)
    psi = sp.sqrt(2 / L) * sp.sin(sp.pi * x / L)
    pr = sp.integrate(psi**2, (x, 0, L / 4))
    s.num("For the ground state of an infinite well on $[0, L]$, find the probability of finding the particle in $[0, L/4]$, to 4 decimal places.", round(float(pr), 4), tolerance=0.0002,
          explanation=f"$\\int_0^{{L/4}} \\frac2L\\sin^2\\frac{{\\pi x}}{{L}}dx = \\frac14 - \\frac{{1}}{{2\\pi}} \\approx {float(pr):.4f}$.")
    s.mc("A state is $\\psi = \\frac{1}{\\sqrt3}\\phi_1 + \\sqrt{\\frac23}\\phi_2$ in terms of normalised energy eigenstates. The probability of measuring $E_2$ is", "$\\frac23$", ["$\\frac13$", "$\\sqrt{\\frac23}$", "$\\frac12$"])
    E1 = (6.63e-34)**2 / (8 * 9.11e-31 * (1e-9)**2) / 1.602e-19
    s.num("Find the ground-state energy of an electron in a 1.0 nm infinite well, in eV, to 3 significant figures. ($h = 6.63\\times10^{-34}$ J s, $m_e = 9.11\\times10^{-31}$ kg, $e = 1.602\\times10^{-19}$ C)", round(E1, 3), tolerance=0.002, unit="eV")
    return p


def gen_chem():
    p = pack("general-chemistry", "general-chemistry", "General chemistry", "Chemistry", "First-year university", syl("5.111SC", "Principles of Chemical Science", "Fall 2014", "5-111sc-principles-of-chemical-science-fall-2014"),
             "Atomic structure, bonding, thermodynamics, equilibrium, acid-base chemistry, electrochemistry and kinetics.", "A calculator is allowed. $R = 8.314$ J/(mol K), $F = 96\\,485$ C/mol.", ["atomic structure", "bonding", "thermodynamics", "equilibrium", "kinetics"], "gc")
    s = p.section("ex", "Exam", 45, "scientific")
    lam = 1 / (1.097e7 * (1 / 4 - 1 / 9))
    s.num("Find the wavelength of the hydrogen emission line for $n = 3 \\to 2$, in nm, using $R_H = 1.097\\times10^7$ m⁻¹.", round(lam * 1e9), tolerance=1, unit="nm")
    s.mc("How many unpaired electrons does a ground-state Fe atom have?", "4", ["2", "6", "0"], "[Ar]3d⁶4s²: four of the five d orbitals hold single electrons.")
    s.mc("Which molecule has a bond order of 3?", "N₂", ["O₂", "F₂", "B₂"], "MO theory gives bond orders N₂ 3, O₂ 2, F₂ 1 and B₂ 1.")
    K = math.exp(-(-20000) / (8.314 * 298))
    s.num("A reaction has $\\Delta G^\\circ = -20.0$ kJ/mol at 298 K. Find $K$, to 3 significant figures, in units of $10^3$.", round(K / 1e3, 2), tolerance=0.05)
    Ea = 8.314 * math.log(2) / (1 / 300 - 1 / 310)
    s.num("A rate constant doubles when the temperature rises from 300 K to 310 K. Find the activation energy in kJ/mol, to 3 significant figures.", round(Ea / 1000, 1), tolerance=0.2, unit="kJ/mol")
    dg = -2 * 96485 * 1.10 / 1000
    s.num("Find $\\Delta G^\\circ$ for a cell with $E^\\circ = 1.10$ V and $n = 2$, in kJ/mol, to 3 significant figures.", round(dg), tolerance=1, unit="kJ/mol")
    s.mc("Which has the largest lattice energy?", "MgO", ["NaCl", "KBr", "CsI"], "Small ions with charges ±2.")
    return p


def organic():
    p = pack("organic-chemistry", "organic-chemistry", "Organic chemistry", "Chemistry", "Second-year university", syl("5.12", "Organic Chemistry I", "Spring 2003", "5-12-organic-chemistry-i-spring-2003"),
             "Structure and bonding, stereochemistry, substitution and elimination, alkenes, alcohols, carbonyl chemistry and spectroscopy.", "No calculator.", ["stereochemistry", "SN1 SN2", "E1 E2", "carbonyls", "spectroscopy"], "oc")
    s = p.section("ex", "Exam", 40, "none")
    s.mc("Which substrate reacts fastest by the SN2 mechanism?", "CH₃Br", ["(CH₃)₃CBr", "(CH₃)₂CHBr", "CH₃CH₂CH(CH₃)Br"], "SN2 is slowed by steric hindrance at the carbon attacked.")
    s.mc("An SN1 reaction at a chiral centre usually gives", "a mostly racemic product", ["complete inversion", "complete retention", "no product"], "The planar carbocation can be attacked from either face.")
    s.mc("Treating 2-bromo-2-methylbutane with a strong, bulky base such as potassium tert-butoxide mainly gives", "the less substituted (Hofmann) alkene", ["the more substituted alkene only", "an ether by SN2", "an alcohol"])
    s.mc("How many stereoisomers does 2,3-dibromobutane have?", "3", ["4", "2", "1"], "Two enantiomers plus one meso form.")
    s.mc("A strong IR absorption near 1715 cm⁻¹ suggests", "a ketone C=O", ["an O–H stretch", "a C≡N", "an aromatic C–H"])
    s.mc("Markovnikov addition of HBr to propene gives", "2-bromopropane", ["1-bromopropane", "1,2-dibromopropane", "propan-2-ol"])
    s.mc("Which reagent reduces a ketone to a secondary alcohol but leaves an ester untouched?", "NaBH₄", ["LiAlH₄", "H₂O₂", "KMnO₄"])
    s.mc("The ¹H NMR spectrum of ethyl ethanoate shows the CH₂ signal as a", "quartet", ["singlet", "triplet", "doublet"], "It has three neighbouring CH₃ protons: $n + 1 = 4$.")
    return p


def biochem():
    p = pack("biochemistry", "biochemistry", "Biochemistry", "Biology", "Second-year university", syl("5.07SC", "Biological Chemistry I", "Fall 2013", "5-07sc-biological-chemistry-i-fall-2013"),
             "Protein structure, enzyme kinetics, metabolism (glycolysis, TCA cycle, oxidative phosphorylation), lipids and nucleic acids.", "A calculator is allowed.", ["proteins", "enzyme kinetics", "metabolism", "bioenergetics"], "bc")
    s = p.section("ex", "Exam", 40, "scientific")
    v = 100 * 2 / (5 + 2)
    s.num("An enzyme has $V_{max} = 100$ µmol/min and $K_m = 5$ mM. Find the rate at $[S] = 2$ mM, to 3 significant figures.", round(v, 1), tolerance=0.1, unit="µmol/min")
    s.mc("At $[S] = K_m$, the reaction rate is", "half of $V_{max}$", ["equal to $V_{max}$", "a quarter of $V_{max}$", "zero"])
    s.mc("Which bond stabilises an α-helix?", "Hydrogen bonds between backbone C=O and N–H groups four residues apart", ["Disulfide bonds", "Ionic bonds between side chains only", "Peptide bonds between adjacent turns"])
    s.num("How many net ATP are produced per glucose by glycolysis alone?", 2)
    s.mc("Which enzyme catalyses the committed step of glycolysis?", "Phosphofructokinase-1", ["Hexokinase", "Pyruvate kinase", "Aldolase"])
    s.mc("Cyanide blocks oxidative phosphorylation by inhibiting", "cytochrome c oxidase (complex IV)", ["ATP synthase", "complex I", "the citrate synthase step"])
    pi = (2.34 + 9.69) / 2
    s.num("Alanine has $pK_a$ values 2.34 and 9.69. Find its isoelectric point.", round(pi, 3), tolerance=0.01)
    return p


def algorithms():
    p = pack("data-structures-algorithms", "data-structures-algorithms", "Data structures and algorithms (Python)", "Computer science", "Second-year university", syl("6.006", "Introduction to Algorithms", "Spring 2020", "6-006-introduction-to-algorithms-spring-2020"),
             "Asymptotic analysis, sorting, hashing, trees, heaps, graph search and dynamic programming, with Python code questions run in the browser.", "Code runs on this device in Python. Visible tests show what is checked; hidden tests run when you submit.",
             ["complexity", "sorting", "graphs", "dynamic programming", "python"], "dsa")
    s = p.section("theory", "Analysis", 15, "none")
    s.mc("What is the worst-case time of quicksort with a fixed first-element pivot?", "$\\Theta(n^2)$", ["$\\Theta(n\\log n)$", "$\\Theta(n)$", "$\\Theta(\\log n)$"])
    s.mc("Solve the recurrence $T(n) = 2T(n/2) + n$.", "$\\Theta(n\\log n)$", ["$\\Theta(n)$", "$\\Theta(n^2)$", "$\\Theta(\\log n)$"])
    s.mc("Which structure supports insert and extract-min in $O(\\log n)$ time?", "A binary heap", ["A sorted array", "An unsorted linked list", "A hash table"])
    s.mc("Dijkstra's algorithm can fail when the graph has", "negative edge weights", ["cycles", "more than 1000 vertices", "undirected edges"])
    c = p.section("code", "Code", 35, "none")
    c.code("Write `binary_search(xs, target)` that returns an index of `target` in the sorted list `xs`, or `-1` if it is absent. It should run in $O(\\log n)$ time.",
           "def binary_search(xs, target):\n    lo, hi = 0, len(xs) - 1\n    while lo <= hi:\n        mid = (lo + hi) // 2\n        if xs[mid] == target:\n            return mid\n        if xs[mid] < target:\n            lo = mid + 1\n        else:\n            hi = mid - 1\n    return -1\n",
           [("finds a middle value", "assert binary_search([1, 3, 5, 7, 9], 7) == 3"), ("returns -1 when absent", "assert binary_search([1, 3, 5], 4) == -1"),
            ("handles an empty list", "assert binary_search([], 1) == -1", True), ("finds the first and last items", "xs = list(range(0, 1000, 2))\nassert binary_search(xs, 0) == 0 and binary_search(xs, 998) == 499", True)],
           starter="def binary_search(xs, target):\n    # your code here\n    pass\n")
    c.code("Write `balanced(s)` that returns `True` if every bracket in the string `s` (`()[]{}`) is closed in the right order, and `False` otherwise. Ignore other characters.",
           "def balanced(s):\n    pairs = {')': '(', ']': '[', '}': '{'}\n    stack = []\n    for ch in s:\n        if ch in '([{':\n            stack.append(ch)\n        elif ch in pairs:\n            if not stack or stack.pop() != pairs[ch]:\n                return False\n    return not stack\n",
           [("nested brackets", "assert balanced('{[()]}')"), ("wrong order", "assert not balanced('([)]')"), ("ignores letters", "assert balanced('f(a[1]) + {b}')", True),
            ("an unclosed opener", "assert not balanced('((')", True), ("an extra closer", "assert not balanced('())')", True)],
           starter="def balanced(s):\n    # your code here\n    pass\n")
    c.code("Write `min_coins(coins, amount)` that returns the fewest coins from the list `coins` (unlimited supply of each) adding up to `amount`, or `-1` if it can't be done. Use dynamic programming.",
           "def min_coins(coins, amount):\n    INF = float('inf')\n    best = [0] + [INF] * amount\n    for a in range(1, amount + 1):\n        for c in coins:\n            if c <= a and best[a - c] + 1 < best[a]:\n                best[a] = best[a - c] + 1\n    return best[amount] if best[amount] != INF else -1\n",
           [("greedy works here", "assert min_coins([1, 5, 10], 18) == 5"), ("greedy fails here", "assert min_coins([1, 3, 4], 6) == 2"), ("zero amount", "assert min_coins([2], 0) == 0", True),
            ("impossible", "assert min_coins([2], 3) == -1", True), ("larger amount", "assert min_coins([1, 7, 10], 14) == 2", True)],
           starter="def min_coins(coins, amount):\n    # your code here\n    pass\n")
    c.code("Write `shortest_path_length(graph, start, goal)` for an unweighted graph given as a dict of adjacency lists. Return the number of edges on a shortest path, or `-1` if `goal` can't be reached.",
           "from collections import deque\n\ndef shortest_path_length(graph, start, goal):\n    if start == goal:\n        return 0\n    seen = {start}\n    q = deque([(start, 0)])\n    while q:\n        node, d = q.popleft()\n        for nxt in graph.get(node, []):\n            if nxt == goal:\n                return d + 1\n            if nxt not in seen:\n                seen.add(nxt)\n                q.append((nxt, d + 1))\n    return -1\n",
           [("a short path", "g = {'a': ['b', 'c'], 'b': ['d'], 'c': ['d'], 'd': []}\nassert shortest_path_length(g, 'a', 'd') == 2"),
            ("unreachable", "assert shortest_path_length({'a': ['b'], 'b': [], 'c': []}, 'a', 'c') == -1"),
            ("start is goal", "assert shortest_path_length({'a': []}, 'a', 'a') == 0", True),
            ("handles cycles", "g = {1: [2], 2: [3, 1], 3: [4], 4: [1]}\nassert shortest_path_length(g, 1, 4) == 3", True)],
           starter="def shortest_path_length(graph, start, goal):\n    # your code here\n    pass\n")
    return p


def intro_programming():
    p = pack("intro-programming", "intro-programming", "Introduction to programming (Python)", "Computer science", "First-year university", syl("6.0001", "Introduction to Computer Science and Programming in Python", "Fall 2016", "6-0001-introduction-to-computer-science-and-programming-in-python-fall-2016"),
             "Variables, control flow, functions, strings, lists and dictionaries, recursion and simple classes, with code run in the browser.", "Code runs on this device in Python.", ["python", "functions", "loops", "recursion", "dictionaries"], "ip")
    s = p.section("read", "Reading code", 10, "none")
    s.text("What does this print?\n\n```python\nxs = [3, 1, 2]\nxs.sort()\nprint(xs[-1] * 2)\n```", ["6"])
    s.text("What does this print?\n\n```python\ndef f(n):\n    return 1 if n <= 1 else n * f(n - 1)\nprint(f(5))\n```", ["120"])
    s.mc("What is the value of `'banana'.count('an')`?", "2", ["1", "3", "0"])
    assert 'banana'.count('an') == 2
    c = p.section("code", "Writing code", 30, "none")
    c.code("Write `word_counts(text)` that returns a dict mapping each lowercase word to how many times it appears. Words are separated by spaces; ignore case.",
           "def word_counts(text):\n    counts = {}\n    for w in text.lower().split():\n        counts[w] = counts.get(w, 0) + 1\n    return counts\n",
           [("counts repeats", "assert word_counts('the cat the hat') == {'the': 2, 'cat': 1, 'hat': 1}"), ("ignores case", "assert word_counts('Go go GO') == {'go': 3}"),
            ("empty text", "assert word_counts('') == {}", True), ("extra spaces", "assert word_counts('  a  b a ') == {'a': 2, 'b': 1}", True)],
           starter="def word_counts(text):\n    # your code here\n    pass\n")
    c.code("Write `flatten(xs)` that takes a list that may contain nested lists and returns one flat list of all the non-list items, in order. Use recursion.",
           "def flatten(xs):\n    out = []\n    for x in xs:\n        if isinstance(x, list):\n            out.extend(flatten(x))\n        else:\n            out.append(x)\n    return out\n",
           [("one level", "assert flatten([1, [2, 3], 4]) == [1, 2, 3, 4]"), ("deep nesting", "assert flatten([[[1]], [2, [3, [4]]]]) == [1, 2, 3, 4]"),
            ("empty lists", "assert flatten([[], [[]], 5]) == [5]", True), ("keeps strings whole", "assert flatten(['ab', ['cd']]) == ['ab', 'cd']", True)],
           starter="def flatten(xs):\n    # your code here\n    pass\n")
    c.code("Write a class `BankAccount` with a `balance` attribute starting at 0, a `deposit(amount)` method, and a `withdraw(amount)` method that raises `ValueError` if the amount is more than the balance.",
           "class BankAccount:\n    def __init__(self):\n        self.balance = 0\n\n    def deposit(self, amount):\n        self.balance += amount\n\n    def withdraw(self, amount):\n        if amount > self.balance:\n            raise ValueError('insufficient funds')\n        self.balance -= amount\n",
           [("deposit and withdraw", "a = BankAccount()\na.deposit(50)\na.withdraw(20)\nassert a.balance == 30"),
            ("overdraw raises", "a = BankAccount()\ntry:\n    a.withdraw(1)\n    assert False, 'no error'\nexcept ValueError:\n    pass"),
            ("exact withdrawal", "a = BankAccount()\na.deposit(10)\na.withdraw(10)\nassert a.balance == 0", True)],
           starter="class BankAccount:\n    # your code here\n    pass\n")
    return p


def microeconomics():
    p = pack("microeconomics", "microeconomics", "Microeconomics (intermediate)", "Economics", "First or second-year university", syl("14.01", "Principles of Microeconomics", "Fall 2023", "14-01-principles-of-microeconomics-fall-2023"),
             "Consumer choice, production and costs, competitive markets, monopoly, game theory, externalities and public goods.", "A calculator is allowed.", ["utility", "costs", "monopoly", "game theory", "externalities"], "mi")
    s = p.section("ex", "Exam", 45, "scientific")
    s.num("A consumer has utility $U = xy$, income 100, and prices $p_x = 2$, $p_y = 5$. How many units of $x$ does the consumer buy?", 25, explanation="With Cobb-Douglas $U = xy$, half of income goes to each good: $x = 50/2 = 25$.")
    s.num("A monopolist faces demand $P = 100 - 2Q$ and has constant marginal cost 20. Find the profit-maximising quantity.", 20, explanation="$MR = 100 - 4Q = 20$ gives $Q = 20$ (price 60).")
    s.num("For the same monopolist, find the deadweight loss.", 0.5 * (40 - 20) * (60 - 20), explanation="Competitive output: $100 - 2Q = 20$, $Q = 40$. DWL $= \\frac12(40 - 20)(60 - 20) = 400$.")
    s.mc("In the prisoner's dilemma, the Nash equilibrium is", "both players defect, even though both cooperating would be better for each", ["both cooperate", "one cooperates and one defects", "there is no equilibrium"])
    s.mc("A firm's cost is $C(q) = 50 + 2q^2$. Its average cost is minimised at", "$q = 5$", ["$q = 25$", "$q = \\sqrt{50}$", "$q = 2$"], "$AC = 50/q + 2q$; $AC' = -50/q^2 + 2 = 0$.")
    s.mc("A Pigouvian tax corrects a negative externality by", "making producers pay the external cost per unit", ["banning the good", "subsidising consumers", "fixing the price at zero"])
    s.mc("A good that is non-rival and non-excludable is", "a public good", ["a club good", "a common resource", "a private good"])
    return p


def macroeconomics():
    p = pack("macroeconomics", "macroeconomics", "Macroeconomics (intermediate)", "Economics", "First or second-year university", syl("14.02", "Principles of Macroeconomics", "Spring 2023", "14-02-principles-of-macroeconomics-spring-2023"),
             "National accounts, the IS-LM model, the labour market and Phillips curve, open-economy macro, growth (Solow) and policy.", "A calculator is allowed.", ["GDP", "IS-LM", "Phillips curve", "Solow model", "exchange rates"], "ma")
    s = p.section("ex", "Exam", 45, "scientific")
    s.num("If the marginal propensity to consume is 0.8, what is the simple spending multiplier?", 1 / (1 - 0.8), tolerance=1e-9)
    s.mc("In the IS-LM model, an increase in government spending (money supply fixed) causes", "output and the interest rate to rise", ["output to rise and the interest rate to fall", "both to fall", "no change in output"])
    s.mc("In the Solow model with no technological progress, the steady state has", "constant capital and output per worker", ["output per worker growing at the saving rate", "zero investment", "falling capital per worker"])
    ss = (0.2 / (0.05 + 0.02)) ** (1 / (1 - 1 / 3))
    s.num("With $y = k^{1/3}$, saving rate 0.2, depreciation 0.05 and population growth 0.02, find steady-state capital per worker $k^*$ to 3 significant figures.", round(ss, 2), tolerance=0.02,
          explanation=f"$sk^{{1/3}} = (\\delta + n)k$ gives $k^* = (s/(\\delta + n))^{{3/2}} \\approx {ss:.2f}$.")
    s.mc("Under a flexible exchange rate, a rise in domestic interest rates tends to", "appreciate the domestic currency", ["depreciate the domestic currency", "leave the currency unchanged", "fix the currency's value"])
    s.mc("An expectations-augmented Phillips curve implies that keeping unemployment below its natural rate leads to", "steadily rising inflation", ["permanently lower inflation", "deflation", "no change in inflation"])
    return p


def econometrics():
    from scipy import stats
    p = pack("econometrics", "econometrics", "Econometrics", "Economics", "Third-year university", syl("14.32", "Econometrics", "Spring 2007", "14-32-econometrics-spring-2007"),
             "OLS and its assumptions, inference, omitted variable bias, heteroskedasticity, instrumental variables and panel data.", "A calculator is allowed.", ["OLS", "omitted variable bias", "heteroskedasticity", "instrumental variables"], "ecm")
    s = p.section("ex", "Exam", 45, "scientific")
    xs = np.array([1, 2, 3, 4, 5]); ys = np.array([2, 4, 5, 4, 5])
    b1 = np.cov(xs, ys, bias=True)[0, 1] / np.var(xs)
    s.num("For data $x = (1, 2, 3, 4, 5)$ and $y = (2, 4, 5, 4, 5)$, find the OLS slope.", round(float(b1), 4), tolerance=0.0005)
    s.num("A coefficient estimate is 0.84 with standard error 0.35. Find the $t$-statistic for $H_0: \\beta = 0$.", 0.84 / 0.35, tolerance=0.005)
    s.mc("If a relevant variable positively correlated with $x$ and with a positive effect on $y$ is omitted, the OLS estimate of $x$'s coefficient is", "biased upward", ["biased downward", "unbiased but inefficient", "always zero"])
    s.mc("Heteroskedasticity in a linear regression makes OLS", "unbiased but the usual standard errors wrong", ["biased and inconsistent", "impossible to compute", "more efficient than GLS"])
    s.mc("A valid instrument $Z$ for $X$ must be", "correlated with $X$ and uncorrelated with the error term", ["uncorrelated with $X$", "correlated with the error term", "the same as $Y$"])
    s.mc("Fixed-effects panel regression removes bias from", "unobserved factors that are constant over time within each unit", ["all omitted variables", "measurement error in $Y$", "reverse causality"])
    r2 = 1 - 30 / 120
    s.num("A regression has residual sum of squares 30 and total sum of squares 120. Find $R^2$.", r2, tolerance=1e-9)
    return p


def accounting():
    p = pack("financial-accounting", "financial-accounting", "Financial accounting and corporate finance", "Business", "First or second-year university", syl("15.501", "Introduction to Financial and Managerial Accounting", "Spring 2004", "15-501-introduction-to-financial-and-managerial-accounting-spring-2004"),
             "The accounting equation, accruals, the three statements, depreciation, ratios and time value of money.", "A calculator is allowed.", ["balance sheet", "accruals", "depreciation", "ratios", "NPV"], "acc")
    s = p.section("ex", "Exam", 40, "scientific")
    s.num("A company has assets of \\$500 000 and liabilities of \\$320 000. What is its equity, in dollars?", 180000)
    s.num("Equipment costs \\$50 000, has a 5-year life and a \\$5000 salvage value. What is the annual straight-line depreciation?", (50000 - 5000) / 5)
    s.mc("A firm delivers services in December but is paid in January. Under accrual accounting, the revenue is recorded in", "December", ["January", "in the period the invoice is sent", "the next fiscal year only"])
    s.num("Current assets are \\$240 000 and current liabilities \\$160 000. Find the current ratio.", 1.5, tolerance=1e-9)
    npv = -1000 + sum(400 / 1.1**k for k in range(1, 4))
    s.num("A project costs \\$1000 now and returns \\$400 at the end of each of the next 3 years. At a 10% discount rate, find its NPV to the nearest cent.", round(npv, 2), tolerance=0.01)
    s.mc("Depreciation expense appears in the cash-flow statement (indirect method) as", "an amount added back to net income", ["a cash outflow from investing", "a financing inflow", "it does not appear"])
    return p


def psychology():
    p = pack("psychology", "psychology", "Introduction to psychology", "Psychology", "First-year university", syl("9.00SC", "Introduction to Psychology", "Fall 2011", "9-00sc-introduction-to-psychology-fall-2011"),
             "Research methods, neuroscience, perception, learning, memory, development, social psychology and mental health.", "Choose the best answer.", ["research methods", "learning", "memory", "social psychology"], "psy")
    s = p.section("ex", "Exam", 25, "none")
    s.mc("Researchers randomly assign participants to a caffeine or placebo group and measure reaction time. Reaction time is the", "dependent variable", ["independent variable", "confound", "control group"])
    s.mc("A correlation of $r = -0.8$ between hours of sleep loss and test score means", "a strong negative linear relationship", ["sleep loss causes low scores", "a weak relationship", "no relationship"])
    s.mc("In classical conditioning, a tone that comes to produce salivation after being paired with food is the", "conditioned stimulus", ["unconditioned stimulus", "unconditioned response", "neutral response"])
    s.mc("Forgetting old information because new learning interferes with it is", "retroactive interference", ["proactive interference", "decay", "repression"])
    s.mc("Piaget's stage in which children understand conservation is the", "concrete operational stage", ["sensorimotor stage", "preoperational stage", "formal operational stage"])
    s.mc("The bystander effect describes", "people being less likely to help when others are present", ["people helping more in groups", "obedience to authority", "conformity to group norms"])
    s.mc("A double-blind study is one in which", "neither participants nor experimenters know who receives the treatment", ["two groups get the treatment", "the study is repeated twice", "participants rate each other"])
    return p


def logic():
    p = pack("logic", "logic", "Logic (introductory formal logic)", "Philosophy", "First-year university", syl("24.241", "Logic I", "Fall 2009", "24-241-logic-i-fall-2009"),
             "Truth tables, validity, natural deduction, quantifiers and translation into first-order logic.", "Choose the best answer.", ["propositional logic", "validity", "quantifiers", "translation"], "lg")
    s = p.section("ex", "Exam", 25, "none")
    s.mc("Which argument form is valid?", "If P then Q; not Q; therefore not P", ["If P then Q; Q; therefore P", "If P then Q; not P; therefore not Q", "P or Q; P; therefore not Q"], "Modus tollens.")
    s.num("How many rows does the truth table for a formula with 4 distinct sentence letters have?", 16)
    s.mc("Which formula is a tautology?", "$P \\vee \\neg P$", ["$P \\wedge \\neg P$", "$P \\to \\neg P$", "$(P \\to Q) \\to P$"])
    s.mc("'Not every student passed' is best translated as", "$\\neg\\forall x\\,(Sx \\to Px)$", ["$\\forall x\\,(Sx \\to \\neg Px)$", "$\\neg\\exists x\\,(Sx \\wedge Px)$", "$\\exists x\\,(Sx \\wedge Px)$"])
    s.mc("$\\neg\\exists x\\, Fx$ is equivalent to", "$\\forall x\\,\\neg Fx$", ["$\\exists x\\,\\neg Fx$", "$\\neg\\forall x\\, Fx$", "$\\forall x\\, Fx$"])
    s.mc("A set of sentences is consistent when", "some assignment makes them all true at once", ["they are all tautologies", "they share a sentence letter", "each is false"])
    return p


def biology():
    p = pack("introductory-biology", "introductory-biology", "Introductory biology", "Biology", "First-year university", syl("7.016", "Introductory Biology", "Fall 2018", "7-016-introductory-biology-fall-2018"),
             "Biochemistry, genetics, molecular biology, cell biology, recombinant DNA and an introduction to immunology and cancer.", "A calculator is allowed.", ["genetics", "molecular biology", "cell biology", "recombinant DNA"], "bio")
    s = p.section("ex", "Exam", 35, "scientific")
    s.mc("A restriction enzyme that cuts at a 6-base-pair site cuts random DNA on average once every", "4096 base pairs", ["64 base pairs", "1024 base pairs", "16 384 base pairs"], "$4^6 = 4096$.")
    assert 4**6 == 4096
    s.num("Two genes are 12 map units apart. What percent of offspring from a test cross are expected to be recombinant?", 12, unit="%")
    s.mc("During PCR, the step at about 95 °C", "separates the DNA strands", ["lets primers anneal", "extends new strands", "ligates fragments"])
    s.mc("A loss-of-function mutation in a tumour suppressor gene usually has to occur", "in both copies to cause loss of control", ["in one copy only, acting dominantly", "only in mitochondria", "only in germ cells"])
    s.mc("Which molecule carries amino acids to the ribosome?", "tRNA", ["mRNA", "rRNA", "snRNA"])
    s.mc("A cross between a carrier female and an affected male for an X-linked recessive trait ($X^AX^a \\times X^aY$) gives affected offspring in the proportion", "1/2", ["1/4", "3/4", "0"], "Half of daughters ($X^aX^a$) and half of sons ($X^aY$).")
    return p


def build():
    return [calculus1(), multivariable(), linear_algebra(), odes(), probability(), discrete(), real_analysis(), abstract_algebra(), mechanics(), em(), quantum(),
            gen_chem(), organic(), biochem(), biology(), algorithms(), intro_programming(), microeconomics(), macroeconomics(), econometrics(), accounting(), psychology(), logic()]
