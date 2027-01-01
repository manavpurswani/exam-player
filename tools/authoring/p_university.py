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
    s.math("Differentiate $f(x) = \\arctan(x^2)$.", ["\\frac{2x}{1+x^4}"], sp.diff(sp.atan(x**2), x), explanation="Chain rule: $\\frac{d}{dx}\\arctan u = \\frac{u'}{1 + u^2}$ with $u = x^2$ and $u' = 2x$, giving $\\frac{2x}{1 + x^4}$.")
    s.math("Find $\\dfrac{dy}{dx}$ for $y = x^{x}$, $x > 0$.", ["x^x(\\ln x+1)", "x^{x}(\\ln(x)+1)"], sp.diff(x**x, x), explanation="Take logs: $\\ln y = x\\ln x$, so $\\frac{y'}{y} = \\ln x + 1$ and $y' = x^x(\\ln x + 1)$. The power rule does not apply because the exponent varies.")
    s.math("Evaluate $\\displaystyle\\int x^2 e^{x}\\,dx$. Omit the constant.", ["(x^2-2x+2)e^x", "e^x(x^2-2x+2)"], sp.integrate(x**2 * sp.exp(x), x), explanation="Integrate by parts twice: $\\int x^2e^x\\,dx = x^2e^x - 2\\int xe^x\\,dx$ and $\\int xe^x\\,dx = (x - 1)e^x$, so the result is $(x^2 - 2x + 2)e^x$.")
    s.math("Evaluate $\\displaystyle\\int_0^{\\pi/2} \\sin^2 x\\,dx$ exactly.", ["\\frac{\\pi}{4}"], sp.integrate(sp.sin(x)**2, (x, 0, sp.pi / 2)), variables=(), explanation="Use $\\sin^2 x = \\frac{1 - \\cos 2x}{2}$: the integral is $\\left[\\frac{x}{2} - \\frac{\\sin 2x}{4}\\right]_0^{\\pi/2} = \\frac{\\pi}{4}$.")
    s.mc("Does $\\displaystyle\\int_1^{\\infty} \\frac{dx}{x^{p}}$ converge for $p = 1$?", "No, it diverges", ["Yes, to 1", "Yes, to $\\ln 2$", "Yes, to $\\infty$"], "$\\int_1^R \\frac{dx}{x} = \\ln R \\to \\infty$.")
    s.math("Find the second-order Taylor polynomial of $\\sqrt{1 + x}$ about $x = 0$.", ["1+\\frac{x}{2}-\\frac{x^2}{8}"], sp.series(sp.sqrt(1 + x), x, 0, 3).removeO(), explanation="For $f(x) = (1 + x)^{1/2}$: $f(0) = 1$, $f'(0) = \\frac12$ and $f''(0) = -\\frac14$, so the $x^2$ coefficient is $\\frac{f''(0)}{2!} = -\\frac18$.")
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
    s.math("Find $\\dfrac{\\partial f}{\\partial x}$ for $f(x, y) = x^2y + \\sin(xy)$.", ["2xy+y\\cos(xy)"], sp.diff(f, x), variables=("x", "y"), explanation="Treat $y$ as a constant: $\\partial_x(x^2y) = 2xy$ and, by the chain rule, $\\partial_x \\sin(xy) = y\\cos(xy)$.")
    g = x**2 + 3 * y**2
    grad = [sp.diff(g, v).subs({x: 1, y: 1}) for v in (x, y)]
    dd = (grad[0] * 3 + grad[1] * 4) / 5
    s.num("Find the directional derivative of $g(x, y) = x^2 + 3y^2$ at $(1, 1)$ in the direction of $\\langle 3, 4 \\rangle$.", float(dd), tolerance=1e-9, explanation="$\\nabla g(1,1) = \\langle 2, 6 \\rangle$; $\\frac{2\\cdot3 + 6\\cdot4}{5} = 6$.")
    I = sp.integrate(sp.integrate(x * y, (y, 0, x)), (x, 0, 2))
    s.num("Evaluate $\\displaystyle\\int_0^2\\int_0^x xy\\,dy\\,dx$.", float(I), tolerance=1e-9, explanation=f"The inner integral is $\\int_0^x xy\\,dy = \\frac{{x^3}}{{2}}$. Then $\\int_0^2 \\frac{{x^3}}{{2}}\\,dx = \\left[\\frac{{x^4}}{{8}}\\right]_0^2 = {I}$.")
    r, th = sp.symbols("r theta", positive=True)
    A = sp.integrate(sp.integrate(sp.exp(-r**2) * r, (r, 0, sp.oo)), (th, 0, 2 * sp.pi))
    s.math("Evaluate $\\displaystyle\\iint_{\\mathbb{R}^2} e^{-(x^2 + y^2)}\\,dA$ using polar coordinates.", ["\\pi"], A, variables=(), explanation="In polar coordinates $dA = r\\,dr\\,d\\theta$, so the integral is $\\int_0^{2\\pi}\\int_0^\\infty e^{-r^2}r\\,dr\\,d\\theta = 2\\pi \\cdot \\frac12 = \\pi$. The extra factor $r$ is what makes the inner integral elementary.")
    s.num("Find the maximum of $f(x, y) = xy$ subject to $x + y = 10$.", 25, explanation="Lagrange: $y = \\lambda$, $x = \\lambda$, so $x = y = 5$.")
    F_ = sp.Matrix([x**2, x * y, z])
    div = sum(sp.diff(F_[i], v) for i, v in enumerate((x, y, z)))
    s.math("Find the divergence of $\\mathbf{F} = \\langle x^2, xy, z \\rangle$.", ["3x+1"], div, variables=("x",), explanation="$\\nabla\\cdot\\mathbf F = \\partial_x(x^2) + \\partial_y(xy) + \\partial_z(z) = 2x + x + 1 = 3x + 1$.")
    tt = sp.symbols("t")
    W = sp.integrate((-sp.sin(tt)) * sp.diff(sp.cos(tt), tt) + sp.cos(tt) * sp.diff(sp.sin(tt), tt), (tt, 0, 2 * sp.pi))
    s.math("Evaluate $\\oint_C (-y\\,dx + x\\,dy)$ where $C$ is the unit circle traversed counterclockwise.", ["2\\pi"], W, variables=(), explanation="With $x = \\cos t$, $y = \\sin t$ the integrand is $(\\sin^2 t + \\cos^2 t)\\,dt = dt$, so the integral is $2\\pi$. Green's theorem agrees: it is twice the area of the unit disc.")
    s.mc("Green's theorem relates a line integral around a simple closed curve $C$ to", "a double integral over the region $C$ encloses", ["a triple integral over a solid", "a surface integral over a sphere", "the arc length of $C$"], "$\\oint_C P\\,dx + Q\\,dy = \\iint_D \\left(\\frac{\\partial Q}{\\partial x} - \\frac{\\partial P}{\\partial y}\\right)dA$, where $D$ is the region inside $C$. Surface integrals belong to Stokes' theorem and triple integrals to the divergence theorem.")
    return p


def linear_algebra():
    p = pack("linear-algebra", "linear-algebra", "Linear algebra", "Mathematics", "First or second-year university", syl("18.06", "Linear Algebra", "Spring 2010", "18-06-linear-algebra-spring-2010"),
             "Systems of equations, vector spaces, rank, determinants, eigenvalues, diagonalisation, orthogonality and least squares.", "A calculator is allowed but every question works by hand.", ["matrices", "rank", "eigenvalues", "orthogonality", "least squares"], "la")
    s = p.section("ex", "Exam", 50, "scientific")
    A = sp.Matrix([[1, 2, 3], [2, 4, 6], [1, 0, 1]])
    s.num("Find the rank of $\\begin{pmatrix}1&2&3\\\\2&4&6\\\\1&0&1\\end{pmatrix}$.", A.rank(), explanation=f"Row 2 is twice row 1, and rows 1 and 3 are not multiples of each other, so the matrix has {A.rank()} independent rows.")
    s.num("For the same matrix, what is the dimension of its null space?", 3 - A.rank(), explanation=f"Rank-nullity: nullity $= n - \\operatorname{{rank}} = 3 - {A.rank()} = {3 - A.rank()}$.")
    B = sp.Matrix([[4, 1], [2, 3]])
    ev = sorted(B.eigenvals().keys())
    s.mc("What are the eigenvalues of $\\begin{pmatrix}4&1\\\\2&3\\end{pmatrix}$?", "$2$ and $5$", ["$1$ and $6$", "$3$ and $4$", "$-2$ and $5$"], "The characteristic polynomial is $\\lambda^2 - 7\\lambda + 10 = (\\lambda - 2)(\\lambda - 5)$ (trace 7, determinant 10). The diagonal entries 4 and 3 would be the eigenvalues only if the matrix were triangular.")
    assert ev == [2, 5]
    C = sp.Matrix([[2, 0, 1], [1, 3, 2], [1, 1, 1]])
    s.num("Find $\\det\\begin{pmatrix}2&0&1\\\\1&3&2\\\\1&1&1\\end{pmatrix}$.", int(C.det()), explanation=f"Expand along row 1: $2(3 \\cdot 1 - 2 \\cdot 1) - 0 + 1(1 \\cdot 1 - 3 \\cdot 1) = 2 - 2 = {int(C.det())}$.")
    s.mc("If $A$ is a $4\\times 4$ matrix with $\\det A = 3$, then $\\det(2A)$ is", "48", ["6", "24", "12"], "$\\det(cA) = c^n\\det A = 16 \\times 3$.")
    u = sp.Matrix([1, 2, 2]); v = sp.Matrix([3, 0, 4])
    proj = (u.dot(v) / v.dot(v)) * v
    s.mc("Find the projection of $\\mathbf u = (1, 2, 2)$ onto $\\mathbf v = (3, 0, 4)$.", "$\\left(\\tfrac{33}{25}, 0, \\tfrac{44}{25}\\right)$", ["$\\left(\\tfrac{11}{9}, \\tfrac{22}{9}, \\tfrac{22}{9}\\right)$", "$(3, 0, 4)$", "$\\left(\\tfrac{11}{5}, 0, \\tfrac{11}{5}\\right)$"], "$\\operatorname{proj}_{\\mathbf v}\\mathbf u = \\frac{\\mathbf u\\cdot\\mathbf v}{\\mathbf v\\cdot\\mathbf v}\\mathbf v = \\frac{11}{25}(3, 0, 4)$. Dividing by $\\mathbf u\\cdot\\mathbf u = 9$ and scaling $\\mathbf u$ instead gives the projection of $\\mathbf v$ onto $\\mathbf u$.")
    assert proj == sp.Matrix([sp.Rational(33, 25), 0, sp.Rational(44, 25)])
    X = np.array([[1, 0], [1, 1], [1, 2]]); yv = np.array([1, 2, 4])
    beta = np.linalg.lstsq(X, yv, rcond=None)[0]
    s.num("Fit the least-squares line $y = a + bx$ to the points $(0, 1)$, $(1, 2)$, $(2, 4)$. Give the slope $b$.", round(float(beta[1]), 4), tolerance=0.0005, explanation=f"With $\\bar x = 1$ and $\\bar y = \\frac73$: $b = \\frac{{\\sum(x - \\bar x)(y - \\bar y)}}{{\\sum(x - \\bar x)^2}} = \\frac32 = {round(float(beta[1]), 4):g}$.")
    s.mc("A square matrix is diagonalisable over $\\mathbb{R}$ if", "it has $n$ linearly independent real eigenvectors", ["its determinant is nonzero", "it is upper triangular", "all its entries are positive"], "$A = PDP^{-1}$ needs an invertible $P$ whose columns are eigenvectors, so $n$ independent eigenvectors are required. A nonzero determinant is not enough: $\\begin{pmatrix}1&1\\\\0&1\\end{pmatrix}$ is invertible and upper triangular but has only one independent eigenvector.")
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
    s.math("Solve $y' + 2y = e^{x}$ with $y(0) = 1$.", ["\\frac{e^x}{3}+\\frac{2}{3}e^{-2x}"], sol.rhs, explanation="Try $y_p = Ae^x$: $A + 2A = 1$, so $A = \\frac13$. Add the homogeneous solution $Ce^{-2x}$ and use $y(0) = 1$ to get $C = \\frac23$.")
    sol2 = sp.dsolve(yf(x).diff(x, 2) - 3 * yf(x).diff(x) + 2 * yf(x), yf(x), ics={yf(0): 0, yf(x).diff(x).subs(x, 0): 1})
    s.math("Solve $y'' - 3y' + 2y = 0$ with $y(0) = 0$, $y'(0) = 1$.", ["e^{2x}-e^x"], sol2.rhs, explanation="The characteristic equation $r^2 - 3r + 2 = 0$ has roots 1 and 2, so $y = Ae^x + Be^{2x}$. Then $A + B = 0$ and $A + 2B = 1$ give $B = 1$, $A = -1$.")
    s.mc("The equation $y'' + 9y = \\cos(3t)$ shows", "resonance: solutions grow without bound", ["critical damping", "exponential decay", "no particular solution"], "The forcing frequency equals the natural frequency $\\omega = 3$.")
    s.math("Find the Laplace transform of $t e^{2t}$, as a function of $s$.", ["\\frac{1}{(s-2)^2}"], sp.laplace_transform(t * sp.exp(2 * t), t, sp.Symbol("s"), noconds=True), variables=("s",), explanation="$\\mathcal L\\{t\\} = \\frac{1}{s^2}$, and multiplying by $e^{2t}$ shifts $s$ to $s - 2$, giving $\\frac{1}{(s - 2)^2}$.")
    s.mc("The system $\\mathbf x' = \\begin{pmatrix}-1 & 0\\\\0 & -3\\end{pmatrix}\\mathbf x$ has an equilibrium at the origin that is", "a stable node", ["a saddle", "an unstable node", "a centre"], "The eigenvalues $-1$ and $-3$ are real, distinct and both negative, so every solution decays into the origin. A saddle needs eigenvalues of opposite sign, and a centre needs purely imaginary ones.")
    s.mc("Which equation is exact?", "$(2xy + 1)\\,dx + x^2\\,dy = 0$", ["$y\\,dx - x\\,dy = 0$", "$(x + y)\\,dx + (x - y)^2\\,dy = 0$", "$xy\\,dx + dy = 0$"], "$\\partial_y(2xy + 1) = 2x = \\partial_x(x^2)$.")
    s.num("A population follows the logistic equation $P' = 0.5P\\left(1 - \\frac{P}{100}\\right)$. What value does $P$ approach for any positive starting value?", 100, explanation="The equilibria are $P = 0$ and $P = 100$. $P' > 0$ for $0 < P < 100$ and $P' < 0$ for $P > 100$, so every positive solution tends to the carrying capacity 100.")
    return p


def probability():
    from scipy import stats
    p = pack("probability-statistics", "probability-statistics", "Probability and statistics", "Statistics", "First or second-year university", syl("18.05", "Introduction to Probability and Statistics", "Spring 2022", "18-05-introduction-to-probability-and-statistics-spring-2022"),
             "Counting, conditional probability, random variables, expectation, common distributions, the central limit theorem, estimation and hypothesis tests.", "A scientific calculator is allowed.", ["probability", "distributions", "CLT", "confidence intervals", "hypothesis tests"], "ps")
    s = p.section("ex", "Exam", 50, "scientific")
    s.num("Two cards are drawn without replacement from a standard 52-card deck. Find the probability both are hearts, to 4 decimal places.", round(13 / 52 * 12 / 51, 4), tolerance=0.0001, explanation=f"$\\frac{{13}}{{52}} \\times \\frac{{12}}{{51}} = \\frac{{1}}{{17}} \\approx {13 / 52 * 12 / 51:.4f}$. The second factor is $\\frac{{12}}{{51}}$ because after one heart is drawn, 12 hearts remain among 51 cards.")
    s.num("$X$ has density $f(x) = 3x^2$ on $[0, 1]$. Find $E[X]$.", float(sp.integrate(x * 3 * x**2, (x, 0, 1))), tolerance=1e-9, explanation="$E[X] = \\int_0^1 x \\cdot 3x^2\\,dx = \\left[\\frac{3x^4}{4}\\right]_0^1 = \\frac34$.")
    s.num("For the same $X$, find $\\operatorname{Var}(X)$ to 4 decimal places.", round(float(sp.integrate(x**2 * 3 * x**2, (x, 0, 1)) - sp.Rational(3, 4)**2), 4), tolerance=0.0001, explanation="$E[X^2] = \\int_0^1 3x^4\\,dx = \\frac35$, so $\\operatorname{Var}(X) = E[X^2] - E[X]^2 = \\frac35 - \\frac{9}{16} = \\frac{3}{80} = 0.0375$.")
    pp = stats.poisson.pmf(0, 3)
    s.num("Calls arrive as a Poisson process with rate 3 per hour. Find the probability of no calls in an hour, to 4 decimal places.", round(pp, 4), tolerance=0.0001, explanation=f"$P(N = 0) = \\frac{{e^{{-3}}3^0}}{{0!}} = e^{{-3}} \\approx {pp:.4f}$.")
    pclt = 1 - stats.norm.cdf((52 - 50) / (10 / math.sqrt(100)))
    s.num("A population has mean 50 and standard deviation 10. Using the CLT, approximate the probability that the mean of a sample of 100 exceeds 52. Give 4 decimal places.", round(pclt, 4), tolerance=0.0002, explanation=f"The sample mean has standard error $\\frac{{10}}{{\\sqrt{{100}}}} = 1$, so $z = \\frac{{52 - 50}}{{1}} = 2$ and $P(Z > 2) \\approx {pclt:.4f}$. Using the population standard deviation 10 instead of the standard error is the usual slip.")
    lo = 72 - stats.t.ppf(0.975, 15) * 8 / 4
    s.num("A sample of 16 has mean 72 and standard deviation 8. Find the lower end of a 95% $t$-confidence interval for the mean, to 2 decimal places.", round(lo, 2), tolerance=0.02,
          explanation=f"$72 - t_{{0.975,15}} \\cdot \\frac{{8}}{{4}} = 72 - 2.131 \\times 2 \\approx {lo:.2f}$.")
    s.mc("A test has significance level 0.05. Which statement is correct?", "If the null hypothesis is true, the test rejects it 5% of the time", ["The null hypothesis is true with probability 0.95", "The alternative is true with probability 0.05", "The p-value is always 0.05"], "The significance level is $P(\\text{reject } H_0 \\mid H_0 \\text{ true})$, the type I error rate. It is not the probability that either hypothesis is true.")
    pb = 0.01 * 0.9 / (0.01 * 0.9 + 0.99 * 0.05)
    s.num("A disease affects 1% of people. A test detects it 90% of the time and gives false positives 5% of the time. Given a positive test, find the probability of disease, to 4 decimal places.", round(pb, 4), tolerance=0.0002, explanation=f"Bayes: $P(D \\mid +) = \\frac{{0.01 \\times 0.9}}{{0.01 \\times 0.9 + 0.99 \\times 0.05}} = \\frac{{0.009}}{{0.0585}} \\approx {pb:.4f}$. False positives from the large healthy group outnumber the true positives.")
    s.mc("The maximum likelihood estimate of $p$ from 7 successes in 20 Bernoulli trials is", "0.35", ["0.5", "0.7", "0.2"], "The likelihood $p^7(1 - p)^{13}$ is maximised at the sample proportion, $\\hat p = \\frac{7}{20} = 0.35$.")
    return p


def discrete():
    p = pack("discrete-mathematics", "discrete-mathematics", "Discrete mathematics", "Mathematics", "First-year university (computer science)", syl("6.042J", "Mathematics for Computer Science", "Fall 2010", "6-042j-mathematics-for-computer-science-fall-2010"),
             "Logic and proof, induction, number theory, counting, graphs and recurrences.", "No calculator.", ["logic", "induction", "modular arithmetic", "combinatorics", "graphs"], "dm")
    s = p.section("ex", "Exam", 45, "none")
    s.mc("Which is logically equivalent to $\\neg(p \\to q)$?", "$p \\wedge \\neg q$", ["$\\neg p \\to \\neg q$", "$\\neg p \\vee q$", "$q \\to p$"], "$p \\to q$ is false only when $p$ is true and $q$ is false, so its negation is $p \\wedge \\neg q$. $\\neg p \\to \\neg q$ is the inverse, another conditional, not a negation.")
    s.num("Find $7^{100} \\bmod 5$.", pow(7, 100, 5), explanation=f"$7 \\equiv 2 \\pmod 5$ and $2^4 = 16 \\equiv 1$, so $7^{{100}} \\equiv (2^4)^{{25}} \\equiv {pow(7, 100, 5)}$.")
    s.num("Find $\\gcd(462, 1071)$.", math.gcd(462, 1071), explanation=f"Euclid's algorithm: $1071 = 2 \\cdot 462 + 147$, $462 = 3 \\cdot 147 + 21$, $147 = 7 \\cdot 21$, so the gcd is {math.gcd(462, 1071)}.")
    s.num("Find the inverse of 3 modulo 11 (a number between 0 and 10).", pow(3, -1, 11), explanation=f"$3 \\times {pow(3, -1, 11)} = {3 * pow(3, -1, 11)} \\equiv 1 \\pmod{{11}}$.")
    s.num("How many bit strings of length 8 contain exactly three 1s?", math.comb(8, 3), explanation=f"Choose which 3 of the 8 positions hold the 1s: $\\binom{{8}}{{3}} = {math.comb(8, 3)}$.")
    s.num("How many edges does the complete graph $K_7$ have?", math.comb(7, 2), explanation=f"Each pair of the 7 vertices is joined by one edge: $\\binom{{7}}{{2}} = {math.comb(7, 2)}$.")
    s.mc("A connected graph has an Euler circuit exactly when", "every vertex has even degree", ["it has no cycles", "it has exactly two vertices of odd degree", "every vertex has degree 2"], "Each visit to a vertex uses one edge in and one edge out, so a closed trail needs every degree even, and Euler's theorem gives the converse for connected graphs. Exactly two odd vertices gives an Euler path that is not closed.")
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
    s.mc("What is $\\sup\\{1 - \\frac{1}{n} : n \\in \\mathbb{N}\\}$?", "$1$", ["$0$", "$\\frac12$", "It does not exist"], "The terms $0, \\frac12, \\frac23, \\dots$ are all below 1, and for any $\\varepsilon > 0$ some $1 - \\frac1n$ exceeds $1 - \\varepsilon$. So 1 is the least upper bound even though no term equals it; 0 is the infimum.")
    s.mc("Which series converges?", "$\\displaystyle\\sum \\frac{(-1)^n}{n}$", ["$\\displaystyle\\sum \\frac{1}{n}$", "$\\displaystyle\\sum \\frac{1}{\\sqrt n}$", "$\\displaystyle\\sum \\frac{n}{n + 1}$"], "Alternating series test; the others fail the $p$-test or the divergence test.")
    s.mc("The sequence of functions $f_n(x) = x^n$ on $[0, 1]$ converges", "pointwise but not uniformly", ["uniformly to 0", "uniformly to a continuous limit", "nowhere"], "The pointwise limit is discontinuous at $x = 1$, so the convergence can't be uniform.")
    s.mc("Which function is uniformly continuous on $(0, 1)$?", "$f(x) = x^2$", ["$f(x) = \\frac1x$", "$f(x) = \\sin\\frac1x$", "$f(x) = \\ln x$"], "$x^2$ extends continuously to the closed interval $[0, 1]$, so it is uniformly continuous there and on $(0, 1)$. $\\frac1x$ and $\\ln x$ are unbounded near 0, and $\\sin\\frac1x$ oscillates ever faster, so none of them is.")
    s.mc("Which statement is the Bolzano-Weierstrass theorem?", "Every bounded sequence in $\\mathbb{R}$ has a convergent subsequence", ["Every Cauchy sequence is bounded", "Every continuous function on $[a,b]$ is bounded", "Every monotone sequence converges"], "Bolzano-Weierstrass is about subsequences of bounded sequences. 'Every Cauchy sequence is bounded' is a true but different lemma, the statement about $[a, b]$ is the boundedness theorem, and a monotone sequence converges only if it is bounded.")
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
    s.num("What is the order of the element 6 in the additive group $\\mathbb{Z}_{15}$?", 15 // math.gcd(6, 15), explanation=f"In $\\mathbb{{Z}}_n$ the element $k$ has order $\\frac{{n}}{{\\gcd(k, n)}} = \\frac{{15}}{{3}} = {15 // math.gcd(6, 15)}$; check: $5 \\times 6 = 30 \\equiv 0$.")
    s.num("How many elements does the symmetric group $S_5$ have?", math.factorial(5), explanation=f"$S_n$ contains every permutation of $n$ objects, so $|S_5| = 5! = {math.factorial(5)}$.")
    s.mc("Which could be the order of a subgroup of a group of order 30?", "6", ["4", "7", "9"], "Lagrange: subgroup orders divide 30.")
    s.num("How many generators does the cyclic group $\\mathbb{Z}_{12}$ have?", sum(1 for k in range(12) if math.gcd(k, 12) == 1), explanation="$k$ generates $\\mathbb{Z}_{12}$ exactly when $\\gcd(k, 12) = 1$, that is $k = 1, 5, 7, 11$, so there are $\\varphi(12) = 4$ generators.")
    s.mc("The kernel of a group homomorphism is always", "a normal subgroup", ["the whole group", "cyclic", "abelian but not necessarily normal"], "If $\\phi(k) = e$ then $\\phi(gkg^{-1}) = \\phi(g)\\phi(g)^{-1} = e$, so the kernel is closed under conjugation and hence normal.")
    s.mc("The permutation $(1\\,2\\,3)(4\\,5)$ in $S_5$ has order", "6", ["5", "3", "2"], "The lcm of the cycle lengths 3 and 2.")
    s.mc("Which ring is a field?", "$\\mathbb{Z}_7$", ["$\\mathbb{Z}_8$", "$\\mathbb{Z}$", "$\\mathbb{Z}_{12}$"], "$\\mathbb{Z}_n$ is a field exactly when $n$ is prime. In $\\mathbb{Z}_8$, $2 \\cdot 4 \\equiv 0$ and in $\\mathbb{Z}_{12}$, $3 \\cdot 4 \\equiv 0$, so those rings have zero divisors; in $\\mathbb{Z}$ the element 2 has no inverse.")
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
    s.num("A block slides down a 30° incline with $\\mu_k = 0.20$. Taking $g = 9.8$ m/s², find its acceleration to 3 significant figures.", round(a, 2), tolerance=0.02, unit="m/s²", explanation=f"Along the slope, $a = g(\\sin 30^\\circ - \\mu_k\\cos 30^\\circ) = 9.8(0.5 - 0.20 \\times 0.866) \\approx {a:.2f}$ m/s². Friction acts up the slope, so it subtracts.")
    v = math.sqrt(2 * 9.8 * 5 * (1 / (1 + 0.5)))
    s.num("A solid cylinder rolls without slipping from rest down a height of 5.0 m. Taking $g = 9.8$ m/s², find its speed at the bottom, to 3 significant figures.", round(v, 2), tolerance=0.02, unit="m/s",
          explanation=f"$mgh = \\tfrac12mv^2 + \\tfrac12\\cdot\\tfrac12mR^2\\cdot\\frac{{v^2}}{{R^2}}$, so $v = \\sqrt{{4gh/3}} \\approx {v:.2f}$ m/s.")
    s.num("A 0.20 kg ball moving at 10 m/s bounces straight back at 8 m/s. Find the magnitude of the impulse.", 0.2 * 18, tolerance=0.01, unit="N·s", explanation="Impulse is the change in momentum. Taking the rebound direction as positive, $0.20 \\times 8 - 0.20 \\times (-10) = 3.6$ N·s; subtracting the speeds (giving 0.4) ignores the reversal.")
    T = 2 * math.pi * math.sqrt((6.37e6 + 3.6e5)**3 / (6.67e-11 * 5.97e24))
    s.num("Find the period of a satellite in circular orbit 360 km above Earth's surface, in minutes. Use $G = 6.67\\times10^{-11}$, $M_E = 5.97\\times10^{24}$ kg, $R_E = 6.37\\times10^6$ m.", round(T / 60, 1), tolerance=0.3, unit="min", explanation=f"$T = 2\\pi\\sqrt{{r^3/(GM_E)}}$ with $r = R_E + h = 6.73\\times10^6$ m, measured from Earth's centre, giving $T \\approx {T / 60:.1f}$ min.")
    s.mc("A physical pendulum is a uniform rod of length $L$ pivoted at one end. Its small-oscillation period is", "$2\\pi\\sqrt{\\dfrac{2L}{3g}}$", ["$2\\pi\\sqrt{\\dfrac{L}{g}}$", "$2\\pi\\sqrt{\\dfrac{L}{2g}}$", "$2\\pi\\sqrt{\\dfrac{3L}{2g}}$"], "$T = 2\\pi\\sqrt{I/(mgd)}$ with $I = \\frac13mL^2$, $d = L/2$.")
    s.num("A 3.0 kg mass moving at 4.0 m/s collides elastically head-on with a 1.0 kg mass at rest. Find the speed of the 1.0 kg mass afterwards.", 2 * 3 / 4 * 4, unit="m/s", explanation="$v_2 = \\frac{2m_1}{m_1 + m_2}u_1 = \\frac{6}{4}\\times4 = 6$ m/s.")
    s.mc("Which quantity is conserved for a planet in an elliptical orbit around a star (ignoring other bodies)?", "Angular momentum about the star", ["Linear momentum of the planet", "Kinetic energy", "Speed"], "The star's gravity is a central force, so it exerts no torque about the star and angular momentum stays constant. The planet speeds up near the star, so its speed and kinetic energy vary, and its momentum changes direction.")
    return p


def em():
    p = pack("electricity-magnetism", "electricity-magnetism", "Electricity and magnetism", "Physics", "First or second-year university", syl("8.02", "Physics II: Electricity and Magnetism", "Spring 2007", "8-02-physics-ii-electricity-and-magnetism-spring-2007"),
             "Electrostatics, Gauss's law, potential, capacitance, circuits, magnetic fields, induction and Maxwell's equations.", "A calculator is allowed. $k = 8.99\\times10^9$ N m²/C², $\\varepsilon_0 = 8.85\\times10^{-12}$ F/m, $\\mu_0 = 4\\pi\\times10^{-7}$ T m/A.", ["Gauss's law", "potential", "circuits", "induction", "Maxwell"], "em")
    s = p.section("ex", "Exam", 50, "scientific")
    E = 8.99e9 * 2e-6 / 0.3**2
    s.num("Find the electric field 0.30 m from a 2.0 µC point charge, in units of $10^5$ N/C, to 3 significant figures.", round(E / 1e5, 1), tolerance=0.02, explanation=f"$E = \\frac{{kq}}{{r^2}} = \\frac{{8.99\\times10^9 \\times 2.0\\times10^{{-6}}}}{{0.30^2}} \\approx {E / 1e5:.2f}\\times10^5$ N/C.")
    s.mc("Inside a uniformly charged solid sphere, the field at distance $r$ from the centre is proportional to", "$r$", ["$1/r^2$", "$1/r$", "$r^2$"], "A Gaussian sphere of radius $r$ inside encloses charge $Qr^3/R^3$, so $E \\cdot 4\\pi r^2 \\propto r^3$ and $E \\propto r$. The $1/r^2$ law holds only outside the sphere.")
    C = 8.85e-12 * 0.01 / 1e-3
    s.num("A parallel-plate capacitor has plates of area 0.010 m² separated by 1.0 mm. Find its capacitance in pF, to 3 significant figures.", round(C * 1e12, 1), tolerance=0.1, unit="pF", explanation=f"$C = \\frac{{\\varepsilon_0 A}}{{d}} = \\frac{{8.85\\times10^{{-12}} \\times 0.010}}{{1.0\\times10^{{-3}}}} \\approx {C * 1e12:.1f}$ pF.")
    B = 4 * math.pi * 1e-7 * 5 / (2 * math.pi * 0.02)
    s.num("Find the magnetic field 2.0 cm from a long straight wire carrying 5.0 A, in µT.", round(B * 1e6, 1), tolerance=0.1, unit="µT", explanation=f"$B = \\frac{{\\mu_0 I}}{{2\\pi r}} = \\frac{{4\\pi\\times10^{{-7}} \\times 5.0}}{{2\\pi \\times 0.020}} \\approx {B * 1e6:.1f}$ µT.")
    emf = 0.5 * 0.2 * 3
    s.num("A 0.20 m rod moves at 3.0 m/s perpendicular to a 0.50 T field. Find the induced emf.", emf, tolerance=0.005, unit="V", explanation=f"Motional emf: $\\varepsilon = BLv = 0.50 \\times 0.20 \\times 3.0 = {emf:.2f}$ V.")
    s.mc("Which of Maxwell's equations expresses that there are no magnetic monopoles?", "$\\nabla\\cdot\\mathbf B = 0$", ["$\\nabla\\cdot\\mathbf E = \\rho/\\varepsilon_0$", "$\\nabla\\times\\mathbf E = -\\partial\\mathbf B/\\partial t$", "$\\nabla\\times\\mathbf B = \\mu_0\\mathbf J$"], "Zero divergence means every field line entering a closed surface also leaves it, so no net magnetic charge can sit inside. $\\nabla\\cdot\\mathbf E = \\rho/\\varepsilon_0$ is the electric counterpart, where charges do exist.")
    tau = 2e3 * 50e-6
    s.num("An RC circuit has $R = 2.0$ kΩ and $C = 50$ µF. Find the time for the capacitor to charge to 63% of its final voltage.", tau, tolerance=0.001, unit="s", explanation=f"$V = V_0(1 - e^{{-t/RC}})$ reaches $1 - e^{{-1}} \\approx 63\\%$ of $V_0$ at $t = RC = 2000 \\times 50\\times10^{{-6}} = {tau:g}$ s.")
    return p


def quantum():
    p = pack("quantum-mechanics", "quantum-mechanics", "Quantum mechanics (introductory)", "Physics", "Second or third-year university", syl("8.04", "Quantum Physics I", "Spring 2016", "8-04-quantum-physics-i-spring-2016"),
             "Wave functions, the Schrödinger equation, the infinite well, the harmonic oscillator, operators, uncertainty and measurement.", "Use $\\hbar$ and other symbols as given.", ["Schrödinger equation", "infinite well", "harmonic oscillator", "operators"], "qm")
    s = p.section("ex", "Exam", 45, "scientific")
    s.mc("The energy levels of a particle in a 1D infinite well of width $L$ are proportional to", "$n^2$", ["$n$", "$n + \\tfrac12$", "$1/n^2$"], "The well must hold a whole number of half-wavelengths, so $k = n\\pi/L$ and $E_n = \\frac{n^2\\pi^2\\hbar^2}{2mL^2}$. Levels going as $1/n^2$ belong to the hydrogen atom.")
    s.mc("The energy levels of the quantum harmonic oscillator are", "$\\hbar\\omega\\left(n + \\tfrac12\\right)$", ["$\\hbar\\omega n$", "$\\hbar\\omega n^2$", "$\\hbar\\omega/n^2$"], "The levels are equally spaced by $\\hbar\\omega$, starting from the zero-point energy $\\frac12\\hbar\\omega$ at $n = 0$. Dropping the $\\frac12$ would allow zero energy, which the uncertainty principle forbids.")
    s.mc("$[\\hat x, \\hat p]$ equals", "$i\\hbar$", ["$0$", "$-i\\hbar$", "$\\hbar$"], "With $\\hat p = -i\\hbar\\frac{d}{dx}$: $[\\hat x, \\hat p]f = -i\\hbar xf' + i\\hbar(f + xf') = i\\hbar f$. The sign flips to $-i\\hbar$ for $[\\hat p, \\hat x]$.")
    L = sp.symbols("L", positive=True)
    psi = sp.sqrt(2 / L) * sp.sin(sp.pi * x / L)
    pr = sp.integrate(psi**2, (x, 0, L / 4))
    s.num("For the ground state of an infinite well on $[0, L]$, find the probability of finding the particle in $[0, L/4]$, to 4 decimal places.", round(float(pr), 4), tolerance=0.0002,
          explanation=f"$\\int_0^{{L/4}} \\frac2L\\sin^2\\frac{{\\pi x}}{{L}}dx = \\frac14 - \\frac{{1}}{{2\\pi}} \\approx {float(pr):.4f}$.")
    s.mc("A state is $\\psi = \\frac{1}{\\sqrt3}\\phi_1 + \\sqrt{\\frac23}\\phi_2$ in terms of normalised energy eigenstates. The probability of measuring $E_2$ is", "$\\frac23$", ["$\\frac13$", "$\\sqrt{\\frac23}$", "$\\frac12$"], "The probability is the squared magnitude of the coefficient: $\\left|\\sqrt{\\frac23}\\right|^2 = \\frac23$. $\\sqrt{\\frac23}$ itself is the amplitude, not the probability.")
    E1 = (6.63e-34)**2 / (8 * 9.11e-31 * (1e-9)**2) / 1.602e-19
    s.num("Find the ground-state energy of an electron in a 1.0 nm infinite well, in eV, to 3 significant figures. ($h = 6.63\\times10^{-34}$ J s, $m_e = 9.11\\times10^{-31}$ kg, $e = 1.602\\times10^{-19}$ C)", round(E1, 3), tolerance=0.002, unit="eV", explanation=f"$E_1 = \\frac{{h^2}}{{8mL^2}} = \\frac{{(6.63\\times10^{{-34}})^2}}{{8 \\times 9.11\\times10^{{-31}} \\times (1.0\\times10^{{-9}})^2}}$ J; dividing by $1.602\\times10^{{-19}}$ J/eV gives ${E1:.3f}$ eV.")
    return p


def gen_chem():
    p = pack("general-chemistry", "general-chemistry", "General chemistry", "Chemistry", "First-year university", syl("5.111SC", "Principles of Chemical Science", "Fall 2014", "5-111sc-principles-of-chemical-science-fall-2014"),
             "Atomic structure, bonding, thermodynamics, equilibrium, acid-base chemistry, electrochemistry and kinetics.", "A calculator is allowed. $R = 8.314$ J/(mol K), $F = 96\\,485$ C/mol.", ["atomic structure", "bonding", "thermodynamics", "equilibrium", "kinetics"], "gc")
    s = p.section("ex", "Exam", 45, "scientific")
    lam = 1 / (1.097e7 * (1 / 4 - 1 / 9))
    s.num("Find the wavelength of the hydrogen emission line for $n = 3 \\to 2$, in nm, using $R_H = 1.097\\times10^7$ m⁻¹.", round(lam * 1e9), tolerance=1, unit="nm", explanation=f"$\\frac{{1}}{{\\lambda}} = R_H\\left(\\frac{{1}}{{2^2}} - \\frac{{1}}{{3^2}}\\right) = \\frac{{5R_H}}{{36}}$, so $\\lambda \\approx {lam * 1e9:.0f}$ nm, the red Balmer line.")
    s.mc("How many unpaired electrons does a ground-state Fe atom have?", "4", ["2", "6", "0"], "[Ar]3d⁶4s²: four of the five d orbitals hold single electrons.")
    s.mc("Which molecule has a bond order of 3?", "N₂", ["O₂", "F₂", "B₂"], "MO theory gives bond orders N₂ 3, O₂ 2, F₂ 1 and B₂ 1.")
    K = math.exp(-(-20000) / (8.314 * 298))
    s.num("A reaction has $\\Delta G^\\circ = -20.0$ kJ/mol at 298 K. Find $K$, to 3 significant figures, in units of $10^3$.", round(K / 1e3, 2), tolerance=0.05, explanation=f"$K = e^{{-\\Delta G^\\circ/RT}} = e^{{20\\,000/(8.314 \\times 298)}} = e^{{{20000 / (8.314 * 298):.2f}}} \\approx {K / 1e3:.2f}\\times10^3$. Convert kJ to J so the units match $R$.")
    Ea = 8.314 * math.log(2) / (1 / 300 - 1 / 310)
    s.num("A rate constant doubles when the temperature rises from 300 K to 310 K. Find the activation energy in kJ/mol, to 3 significant figures.", round(Ea / 1000, 1), tolerance=0.2, unit="kJ/mol", explanation=f"Arrhenius: $\\ln\\frac{{k_2}}{{k_1}} = \\frac{{E_a}}{{R}}\\left(\\frac{{1}}{{T_1}} - \\frac{{1}}{{T_2}}\\right)$, so $E_a = \\frac{{8.314\\ln 2}}{{1/300 - 1/310}} \\approx {Ea / 1000:.1f}$ kJ/mol.")
    dg = -2 * 96485 * 1.10 / 1000
    s.num("Find $\\Delta G^\\circ$ for a cell with $E^\\circ = 1.10$ V and $n = 2$, in kJ/mol, to 3 significant figures.", round(dg), tolerance=1, unit="kJ/mol", explanation=f"$\\Delta G^\\circ = -nFE^\\circ = -2 \\times 96\\,485 \\times 1.10$ J/mol $\\approx {round(dg)}$ kJ/mol. A positive $E^\\circ$ gives a negative $\\Delta G^\\circ$, a spontaneous reaction.")
    s.mc("Which has the largest lattice energy?", "MgO", ["NaCl", "KBr", "CsI"], "Small ions with charges ±2.")
    return p


def organic():
    p = pack("organic-chemistry", "organic-chemistry", "Organic chemistry", "Chemistry", "Second-year university", syl("5.12", "Organic Chemistry I", "Spring 2003", "5-12-organic-chemistry-i-spring-2003"),
             "Structure and bonding, stereochemistry, substitution and elimination, alkenes, alcohols, carbonyl chemistry and spectroscopy.", "No calculator.", ["stereochemistry", "SN1 SN2", "E1 E2", "carbonyls", "spectroscopy"], "oc")
    s = p.section("ex", "Exam", 40, "none")
    s.mc("Which substrate reacts fastest by the SN2 mechanism?", "CH₃Br", ["(CH₃)₃CBr", "(CH₃)₂CHBr", "CH₃CH₂CH(CH₃)Br"], "SN2 is slowed by steric hindrance at the carbon attacked.")
    s.mc("An SN1 reaction at a chiral centre usually gives", "a mostly racemic product", ["complete inversion", "complete retention", "no product"], "The planar carbocation can be attacked from either face.")
    s.mc("Treating 2-bromo-2-methylbutane with a strong, bulky base such as potassium tert-butoxide mainly gives", "the less substituted (Hofmann) alkene", ["the more substituted alkene only", "an ether by SN2", "an alcohol"], "The bulky tert-butoxide removes the more accessible hydrogen on the CH₃ group, giving 2-methylbut-1-ene. A small base such as ethoxide would favour the more substituted (Zaitsev) alkene, and a tertiary substrate does not undergo SN2.")
    s.mc("How many stereoisomers does 2,3-dibromobutane have?", "3", ["4", "2", "1"], "Two enantiomers plus one meso form.")
    s.mc("A strong IR absorption near 1715 cm⁻¹ suggests", "a ketone C=O", ["an O–H stretch", "a C≡N", "an aromatic C–H"], "Carbonyl stretches fall near 1700 cm⁻¹, and a simple ketone absorbs at about 1715 cm⁻¹. O–H appears at about 3200 to 3600 cm⁻¹, C≡N near 2250 cm⁻¹ and aromatic C–H just above 3000 cm⁻¹.")
    s.mc("Markovnikov addition of HBr to propene gives", "2-bromopropane", ["1-bromopropane", "1,2-dibromopropane", "propan-2-ol"], "H⁺ adds to the CH₂ end to give the more stable secondary carbocation, which Br⁻ then attacks at C2. 1-Bromopropane is the anti-Markovnikov product, formed from HBr with peroxides.")
    s.mc("Which reagent reduces a ketone to a secondary alcohol but leaves an ester untouched?", "NaBH₄", ["LiAlH₄", "H₂O₂", "KMnO₄"], "NaBH₄ is a mild hydride donor that reduces aldehydes and ketones but not esters under ordinary conditions. LiAlH₄ is strong enough to reduce both, and H₂O₂ and KMnO₄ are oxidants.")
    s.mc("The ¹H NMR spectrum of ethyl ethanoate shows the CH₂ signal as a", "quartet", ["singlet", "triplet", "doublet"], "It has three neighbouring CH₃ protons: $n + 1 = 4$.")
    return p


def biochem():
    p = pack("biochemistry", "biochemistry", "Biochemistry", "Biology", "Second-year university", syl("5.07SC", "Biological Chemistry I", "Fall 2013", "5-07sc-biological-chemistry-i-fall-2013"),
             "Protein structure, enzyme kinetics, metabolism (glycolysis, TCA cycle, oxidative phosphorylation), lipids and nucleic acids.", "A calculator is allowed.", ["proteins", "enzyme kinetics", "metabolism", "bioenergetics"], "bc")
    s = p.section("ex", "Exam", 40, "scientific")
    v = 100 * 2 / (5 + 2)
    s.num("An enzyme has $V_{max} = 100$ µmol/min and $K_m = 5$ mM. Find the rate at $[S] = 2$ mM, to 3 significant figures.", round(v, 1), tolerance=0.1, unit="µmol/min", explanation=f"Michaelis-Menten: $v = \\frac{{V_{{max}}[S]}}{{K_m + [S]}} = \\frac{{100 \\times 2}}{{5 + 2}} \\approx {v:.1f}$ µmol/min.")
    s.mc("At $[S] = K_m$, the reaction rate is", "half of $V_{max}$", ["equal to $V_{max}$", "a quarter of $V_{max}$", "zero"], "Put $[S] = K_m$ in $v = \\frac{V_{max}[S]}{K_m + [S]}$: $v = \\frac{V_{max}K_m}{2K_m} = \\frac12V_{max}$. This is the usual working definition of $K_m$.")
    s.mc("Which bond stabilises an α-helix?", "Hydrogen bonds between backbone C=O and N–H groups four residues apart", ["Disulfide bonds", "Ionic bonds between side chains only", "Peptide bonds between adjacent turns"], "The C=O of residue $i$ hydrogen-bonds to the N–H of residue $i + 4$ all along the backbone, so the helix forms whatever the side chains. Disulfide and ionic bonds involve side chains and do not define the helix.")
    s.num("How many net ATP are produced per glucose by glycolysis alone?", 2, explanation="Glycolysis spends 2 ATP (at hexokinase and phosphofructokinase-1) and makes 4 ATP (two per triose), a net gain of 2. The NADH it makes yields more ATP only later, through oxidative phosphorylation.")
    s.mc("Which enzyme catalyses the committed step of glycolysis?", "Phosphofructokinase-1", ["Hexokinase", "Pyruvate kinase", "Aldolase"], "Phosphofructokinase-1 makes fructose-1,6-bisphosphate, the first irreversible step unique to glycolysis, and is its main control point. Hexokinase's product, glucose-6-phosphate, can still enter other pathways such as glycogen synthesis.")
    s.mc("Cyanide blocks oxidative phosphorylation by inhibiting", "cytochrome c oxidase (complex IV)", ["ATP synthase", "complex I", "the citrate synthase step"], "Cyanide binds the haem iron of cytochrome a₃ in complex IV, so electrons cannot pass to O₂. The whole chain then backs up and proton pumping stops, even though ATP synthase itself is not the target.")
    pi = (2.34 + 9.69) / 2
    s.num("Alanine has $pK_a$ values 2.34 and 9.69. Find its isoelectric point.", round(pi, 3), tolerance=0.01, explanation=f"For an amino acid with no ionisable side chain, $pI = \\frac{{pK_{{a1}} + pK_{{a2}}}}{{2}} = \\frac{{2.34 + 9.69}}{{2}} = {pi:.3f}$.")
    return p


def algorithms():
    p = pack("data-structures-algorithms", "data-structures-algorithms", "Data structures and algorithms (Python)", "Computer science", "Second-year university", syl("6.006", "Introduction to Algorithms", "Spring 2020", "6-006-introduction-to-algorithms-spring-2020"),
             "Asymptotic analysis, sorting, hashing, trees, heaps, graph search and dynamic programming, with Python code questions run in the browser.", "Code runs on this device in Python. Visible tests show what is checked; hidden tests run when you submit.",
             ["complexity", "sorting", "graphs", "dynamic programming", "python"], "dsa")
    s = p.section("theory", "Analysis", 15, "none")
    s.mc("What is the worst-case time of quicksort with a fixed first-element pivot?", "$\\Theta(n^2)$", ["$\\Theta(n\\log n)$", "$\\Theta(n)$", "$\\Theta(\\log n)$"], "On already sorted input the first element is always the smallest, so each partition removes only one element and the work is $n + (n - 1) + \\dots + 1 = \\Theta(n^2)$. $\\Theta(n\\log n)$ is the average case.")
    s.mc("Solve the recurrence $T(n) = 2T(n/2) + n$.", "$\\Theta(n\\log n)$", ["$\\Theta(n)$", "$\\Theta(n^2)$", "$\\Theta(\\log n)$"], "Master theorem: $a = 2$, $b = 2$, so $n^{\\log_2 2} = n$ matches $f(n) = n$, giving $\\Theta(n\\log n)$. The recursion tree has $\\log n$ levels that each cost $n$, as in merge sort.")
    s.mc("Which structure supports insert and extract-min in $O(\\log n)$ time?", "A binary heap", ["A sorted array", "An unsorted linked list", "A hash table"], "A binary heap has height $\\log n$, and both operations move one element up or down a single path. A sorted array needs $O(n)$ insertion, an unsorted list needs $O(n)$ extract-min, and a hash table keeps no order.")
    s.mc("Dijkstra's algorithm can fail when the graph has", "negative edge weights", ["cycles", "more than 1000 vertices", "undirected edges"], "Dijkstra finalises the closest unvisited vertex, assuming no later path to it can be shorter. A negative edge found afterwards can break that assumption; Bellman-Ford handles negative weights.")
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
    s.text("What does this print?\n\n```python\nxs = [3, 1, 2]\nxs.sort()\nprint(xs[-1] * 2)\n```", ["6"], explanation="`sort()` sorts the list in place, giving `[1, 2, 3]`. `xs[-1]` is the last item, 3, and $3 \\times 2 = 6$.")
    s.text("What does this print?\n\n```python\ndef f(n):\n    return 1 if n <= 1 else n * f(n - 1)\nprint(f(5))\n```", ["120"], explanation="`f` is the recursive factorial with base case $f(1) = 1$, so $f(5) = 5 \\times 4 \\times 3 \\times 2 \\times 1 = 120$.")
    s.mc("What is the value of `'banana'.count('an')`?", "2", ["1", "3", "0"], "`'an'` occurs starting at index 1 and at index 3 of `'banana'`, and `count` counts non-overlapping occurrences, so the result is 2.")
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
    s.mc("In the prisoner's dilemma, the Nash equilibrium is", "both players defect, even though both cooperating would be better for each", ["both cooperate", "one cooperates and one defects", "there is no equilibrium"], "Whatever the other player does, defecting pays each player more, so defection is a dominant strategy and (defect, defect) is the Nash equilibrium. Mutual cooperation pays both more but is not stable, because each gains by deviating.")
    s.mc("A firm's cost is $C(q) = 50 + 2q^2$. Its average cost is minimised at", "$q = 5$", ["$q = 25$", "$q = \\sqrt{50}$", "$q = 2$"], "$AC = 50/q + 2q$; $AC' = -50/q^2 + 2 = 0$.")
    s.mc("A Pigouvian tax corrects a negative externality by", "making producers pay the external cost per unit", ["banning the good", "subsidising consumers", "fixing the price at zero"], "A per-unit tax equal to the marginal external cost makes producers face the full social cost, so output falls to the efficient level.")
    s.mc("A good that is non-rival and non-excludable is", "a public good", ["a club good", "a common resource", "a private good"], "Non-rival: one person's use doesn't reduce another's. Non-excludable: nobody can be kept from using it. A club good is excludable, and a common resource is rival.")
    return p


def macroeconomics():
    p = pack("macroeconomics", "macroeconomics", "Macroeconomics (intermediate)", "Economics", "First or second-year university", syl("14.02", "Principles of Macroeconomics", "Spring 2023", "14-02-principles-of-macroeconomics-spring-2023"),
             "National accounts, the IS-LM model, the labour market and Phillips curve, open-economy macro, growth (Solow) and policy.", "A calculator is allowed.", ["GDP", "IS-LM", "Phillips curve", "Solow model", "exchange rates"], "ma")
    s = p.section("ex", "Exam", 45, "scientific")
    s.num("If the marginal propensity to consume is 0.8, what is the simple spending multiplier?", 1 / (1 - 0.8), tolerance=1e-9, explanation="Multiplier $= \\frac{1}{1 - MPC} = \\frac{1}{0.2} = 5$: each round of spending is 80% re-spent, and $1 + 0.8 + 0.8^2 + \\dots = 5$.")
    s.mc("In the IS-LM model, an increase in government spending (money supply fixed) causes", "output and the interest rate to rise", ["output to rise and the interest rate to fall", "both to fall", "no change in output"], "Higher $G$ shifts the IS curve right along an unchanged LM curve. Higher income raises money demand, and with the money supply fixed the interest rate must rise, which partly crowds out investment.")
    s.mc("In the Solow model with no technological progress, the steady state has", "constant capital and output per worker", ["output per worker growing at the saving rate", "zero investment", "falling capital per worker"], "At the steady state, investment $sf(k)$ just covers depreciation and dilution, $(\\delta + n)k$, so $k$ and $y = f(k)$ stop changing. Total output still grows at the population growth rate $n$.")
    ss = (0.2 / (0.05 + 0.02)) ** (1 / (1 - 1 / 3))
    s.num("With $y = k^{1/3}$, saving rate 0.2, depreciation 0.05 and population growth 0.02, find steady-state capital per worker $k^*$ to 3 significant figures.", round(ss, 2), tolerance=0.02,
          explanation=f"$sk^{{1/3}} = (\\delta + n)k$ gives $k^* = (s/(\\delta + n))^{{3/2}} \\approx {ss:.2f}$.")
    s.mc("Under a flexible exchange rate, a rise in domestic interest rates tends to", "appreciate the domestic currency", ["depreciate the domestic currency", "leave the currency unchanged", "fix the currency's value"], "Higher domestic rates make domestic assets more attractive, raising demand for the currency, so it appreciates (uncovered interest parity).")
    s.mc("An expectations-augmented Phillips curve implies that keeping unemployment below its natural rate leads to", "steadily rising inflation", ["permanently lower inflation", "deflation", "no change in inflation"], "With $\\pi_t = \\pi_{t-1} - \\alpha(u_t - u_n)$, holding $u_t < u_n$ raises inflation every period as expectations catch up. Inflation is stable only at the natural rate.")
    return p


def econometrics():
    from scipy import stats
    p = pack("econometrics", "econometrics", "Econometrics", "Economics", "Third-year university", syl("14.32", "Econometrics", "Spring 2007", "14-32-econometrics-spring-2007"),
             "OLS and its assumptions, inference, omitted variable bias, heteroskedasticity, instrumental variables and panel data.", "A calculator is allowed.", ["OLS", "omitted variable bias", "heteroskedasticity", "instrumental variables"], "ecm")
    s = p.section("ex", "Exam", 45, "scientific")
    xs = np.array([1, 2, 3, 4, 5]); ys = np.array([2, 4, 5, 4, 5])
    b1 = np.cov(xs, ys, bias=True)[0, 1] / np.var(xs)
    s.num("For data $x = (1, 2, 3, 4, 5)$ and $y = (2, 4, 5, 4, 5)$, find the OLS slope.", round(float(b1), 4), tolerance=0.0005, explanation=f"With $\\bar x = 3$ and $\\bar y = 4$: $\\sum(x - \\bar x)(y - \\bar y) = 6$ and $\\sum(x - \\bar x)^2 = 10$, so $\\hat\\beta_1 = \\frac{{6}}{{10}} = {round(float(b1), 4):g}$.")
    s.num("A coefficient estimate is 0.84 with standard error 0.35. Find the $t$-statistic for $H_0: \\beta = 0$.", 0.84 / 0.35, tolerance=0.005, explanation="$t = \\frac{\\hat\\beta - 0}{\\operatorname{SE}(\\hat\\beta)} = \\frac{0.84}{0.35} = 2.4$.")
    s.mc("If a relevant variable positively correlated with $x$ and with a positive effect on $y$ is omitted, the OLS estimate of $x$'s coefficient is", "biased upward", ["biased downward", "unbiased but inefficient", "always zero"], "The bias is $\\beta_z \\cdot \\frac{\\operatorname{Cov}(x, z)}{\\operatorname{Var}(x)}$, where $z$ is the omitted variable and $\\beta_z$ its effect on $y$; both factors are positive here, so the bias is upward. The coefficient on $x$ picks up part of $z$'s effect.")
    s.mc("Heteroskedasticity in a linear regression makes OLS", "unbiased but the usual standard errors wrong", ["biased and inconsistent", "impossible to compute", "more efficient than GLS"], "Unbiasedness needs only $E[u \\mid x] = 0$, not constant variance, so the estimates stay unbiased. The usual variance formula assumes homoskedasticity, so use heteroskedasticity-robust standard errors.")
    s.mc("A valid instrument $Z$ for $X$ must be", "correlated with $X$ and uncorrelated with the error term", ["uncorrelated with $X$", "correlated with the error term", "the same as $Y$"], "Relevance ($\\operatorname{Cov}(Z, X) \\ne 0$) lets $Z$ move $X$, and exogeneity ($\\operatorname{Cov}(Z, u) = 0$) means $Z$ affects $Y$ only through $X$. An instrument uncorrelated with $X$ carries no information about its effect.")
    s.mc("Fixed-effects panel regression removes bias from", "unobserved factors that are constant over time within each unit", ["all omitted variables", "measurement error in $Y$", "reverse causality"], "Demeaning within each unit (or adding unit dummies) removes anything constant over time for that unit. Time-varying omitted variables, measurement error and reverse causality remain.")
    r2 = 1 - 30 / 120
    s.num("A regression has residual sum of squares 30 and total sum of squares 120. Find $R^2$.", r2, tolerance=1e-9, explanation=f"$R^2 = 1 - \\frac{{\\text{{RSS}}}}{{\\text{{TSS}}}} = 1 - \\frac{{30}}{{120}} = {r2}$.")
    return p


def accounting():
    p = pack("financial-accounting", "financial-accounting", "Financial accounting and corporate finance", "Business", "First or second-year university", syl("15.501", "Introduction to Financial and Managerial Accounting", "Spring 2004", "15-501-introduction-to-financial-and-managerial-accounting-spring-2004"),
             "The accounting equation, accruals, the three statements, depreciation, ratios and time value of money.", "A calculator is allowed.", ["balance sheet", "accruals", "depreciation", "ratios", "NPV"], "acc")
    s = p.section("ex", "Exam", 40, "scientific")
    s.num("A company has assets of \\$500 000 and liabilities of \\$320 000. What is its equity, in dollars?", 180000, explanation="Assets = liabilities + equity, so equity is \\$500 000 - \\$320 000 = \\$180 000.")
    s.num("Equipment costs \\$50 000, has a 5-year life and a \\$5000 salvage value. What is the annual straight-line depreciation?", (50000 - 5000) / 5, explanation="Straight-line depreciation spreads cost minus salvage value evenly: (\\$50 000 - \\$5000) / 5 = \\$9000 a year.")
    s.mc("A firm delivers services in December but is paid in January. Under accrual accounting, the revenue is recorded in", "December", ["January", "in the period the invoice is sent", "the next fiscal year only"], "Accrual accounting records revenue when it is earned, here when the service is delivered, not when the cash arrives. Recording it in January would be cash-basis accounting.")
    s.num("Current assets are \\$240 000 and current liabilities \\$160 000. Find the current ratio.", 1.5, tolerance=1e-9, explanation="Current ratio = current assets / current liabilities = 240 000 / 160 000 = 1.5.")
    npv = -1000 + sum(400 / 1.1**k for k in range(1, 4))
    s.num("A project costs \\$1000 now and returns \\$400 at the end of each of the next 3 years. At a 10% discount rate, find its NPV to the nearest cent.", round(npv, 2), tolerance=0.01, explanation=f"The returns are worth $\\frac{{400}}{{1.1}} + \\frac{{400}}{{1.1^2}} + \\frac{{400}}{{1.1^3}} \\approx {npv + 1000:.2f}$ today, so NPV $\\approx {npv + 1000:.2f} - 1000 = {npv:.2f}$. The project falls just short at 10%.")
    s.mc("Depreciation expense appears in the cash-flow statement (indirect method) as", "an amount added back to net income", ["a cash outflow from investing", "a financing inflow", "it does not appear"], "Depreciation reduced net income but used no cash, so the indirect method adds it back. The cash paid for the equipment was an investing outflow when it was bought.")
    return p


def psychology():
    p = pack("psychology", "psychology", "Introduction to psychology", "Psychology", "First-year university", syl("9.00SC", "Introduction to Psychology", "Fall 2011", "9-00sc-introduction-to-psychology-fall-2011"),
             "Research methods, neuroscience, perception, learning, memory, development, social psychology and mental health.", "Choose the best answer.", ["research methods", "learning", "memory", "social psychology"], "psy")
    s = p.section("ex", "Exam", 25, "none")
    s.mc("Researchers randomly assign participants to a caffeine or placebo group and measure reaction time. Reaction time is the", "dependent variable", ["independent variable", "confound", "control group"], "The dependent variable is the outcome that is measured. Caffeine versus placebo is the independent variable, the one the researchers manipulate.")
    s.mc("A correlation of $r = -0.8$ between hours of sleep loss and test score means", "a strong negative linear relationship", ["sleep loss causes low scores", "a weak relationship", "no relationship"], "The sign gives the direction and $|r| = 0.8$ is close to 1, so the linear relationship is strong and negative. Correlation alone does not show that sleep loss causes the low scores.")
    s.mc("In classical conditioning, a tone that comes to produce salivation after being paired with food is the", "conditioned stimulus", ["unconditioned stimulus", "unconditioned response", "neutral response"], "The tone starts neutral and gains its effect only through pairing with food, the unconditioned stimulus, so it becomes a conditioned stimulus. Salivation to the tone is the conditioned response.")
    s.mc("Forgetting old information because new learning interferes with it is", "retroactive interference", ["proactive interference", "decay", "repression"], "Retroactive interference works backward: new learning disrupts recall of older material. Proactive interference is the reverse, old learning disrupting new.")
    s.mc("Piaget's stage in which children understand conservation is the", "concrete operational stage", ["sensorimotor stage", "preoperational stage", "formal operational stage"], "Conservation, knowing that an amount stays the same when its shape changes, is mastered around age 7 in the concrete operational stage. Preoperational children are typically fooled by appearance.")
    s.mc("The bystander effect describes", "people being less likely to help when others are present", ["people helping more in groups", "obedience to authority", "conformity to group norms"], "With others present, responsibility is spread across the group (diffusion of responsibility), so each person is less likely to step in.")
    s.mc("A double-blind study is one in which", "neither participants nor experimenters know who receives the treatment", ["two groups get the treatment", "the study is repeated twice", "participants rate each other"], "Blinding both sides stops the participants' expectations (placebo effects) and the experimenters' expectations from biasing the results. In a single-blind study only the participants are unaware.")
    return p


def logic():
    p = pack("logic", "logic", "Logic (introductory formal logic)", "Philosophy", "First-year university", syl("24.241", "Logic I", "Fall 2009", "24-241-logic-i-fall-2009"),
             "Truth tables, validity, natural deduction, quantifiers and translation into first-order logic.", "Choose the best answer.", ["propositional logic", "validity", "quantifiers", "translation"], "lg")
    s = p.section("ex", "Exam", 25, "none")
    s.mc("Which argument form is valid?", "If P then Q; not Q; therefore not P", ["If P then Q; Q; therefore P", "If P then Q; not P; therefore not Q", "P or Q; P; therefore not Q"], "Modus tollens.")
    s.num("How many rows does the truth table for a formula with 4 distinct sentence letters have?", 16, explanation="Each letter can be true or false independently, so there are $2^4 = 16$ rows.")
    s.mc("Which formula is a tautology?", "$P \\vee \\neg P$", ["$P \\wedge \\neg P$", "$P \\to \\neg P$", "$(P \\to Q) \\to P$"], "$P \\vee \\neg P$ is true on both rows of its truth table. $(P \\to Q) \\to P$ is false when $P$ is false, since $P \\to Q$ is then true, and $P \\wedge \\neg P$ is a contradiction.")
    s.mc("'Not every student passed' is best translated as", "$\\neg\\forall x\\,(Sx \\to Px)$", ["$\\forall x\\,(Sx \\to \\neg Px)$", "$\\neg\\exists x\\,(Sx \\wedge Px)$", "$\\exists x\\,(Sx \\wedge Px)$"], "The sentence negates 'every student passed', which is $\\forall x\\,(Sx \\to Px)$. $\\forall x\\,(Sx \\to \\neg Px)$ says no student passed, which is stronger.")
    s.mc("$\\neg\\exists x\\, Fx$ is equivalent to", "$\\forall x\\,\\neg Fx$", ["$\\exists x\\,\\neg Fx$", "$\\neg\\forall x\\, Fx$", "$\\forall x\\, Fx$"], "'Nothing is $F$' means 'everything is not $F$': moving $\\neg$ across a quantifier swaps $\\exists$ and $\\forall$. $\\neg\\forall x\\,Fx$ matches $\\exists x\\,\\neg Fx$ instead.")
    s.mc("A set of sentences is consistent when", "some assignment makes them all true at once", ["they are all tautologies", "they share a sentence letter", "each is false"], "Consistency needs only one row of the joint truth table on which every sentence is true. The sentences need not be tautologies.")
    return p


def biology():
    p = pack("introductory-biology", "introductory-biology", "Introductory biology", "Biology", "First-year university", syl("7.016", "Introductory Biology", "Fall 2018", "7-016-introductory-biology-fall-2018"),
             "Biochemistry, genetics, molecular biology, cell biology, recombinant DNA and an introduction to immunology and cancer.", "A calculator is allowed.", ["genetics", "molecular biology", "cell biology", "recombinant DNA"], "bio")
    s = p.section("ex", "Exam", 35, "scientific")
    s.mc("A restriction enzyme that cuts at a 6-base-pair site cuts random DNA on average once every", "4096 base pairs", ["64 base pairs", "1024 base pairs", "16 384 base pairs"], "$4^6 = 4096$.")
    assert 4**6 == 4096
    s.num("Two genes are 12 map units apart. What percent of offspring from a test cross are expected to be recombinant?", 12, unit="%", explanation="One map unit (centimorgan) is defined as 1% recombinant offspring, so genes 12 map units apart give about 12% recombinants.")
    s.mc("During PCR, the step at about 95 °C", "separates the DNA strands", ["lets primers anneal", "extends new strands", "ligates fragments"], "Heating to about 95 °C breaks the hydrogen bonds between the strands (denaturation). Primers anneal at about 50 to 65 °C and the polymerase extends at about 72 °C; PCR has no ligation step.")
    s.mc("A loss-of-function mutation in a tumour suppressor gene usually has to occur", "in both copies to cause loss of control", ["in one copy only, acting dominantly", "only in mitochondria", "only in germ cells"], "Tumour suppressors are usually recessive in the cell: one working copy still makes enough protein, so both copies must be lost (the two-hit hypothesis). A single dominant mutation is typical of an oncogene.")
    s.mc("Which molecule carries amino acids to the ribosome?", "tRNA", ["mRNA", "rRNA", "snRNA"], "Each tRNA carries an amino acid and has an anticodon that pairs with a codon on the mRNA. mRNA carries the code, rRNA forms the ribosome's core and snRNA works in splicing.")
    s.mc("A cross between a carrier female and an affected male for an X-linked recessive trait ($X^AX^a \\times X^aY$) gives affected offspring in the proportion", "1/2", ["1/4", "3/4", "0"], "Half of daughters ($X^aX^a$) and half of sons ($X^aY$).")
    return p


def build():
    return [calculus1(), multivariable(), linear_algebra(), odes(), probability(), discrete(), real_analysis(), abstract_algebra(), mechanics(), em(), quantum(),
            gen_chem(), organic(), biochem(), biology(), algorithms(), intro_programming(), microeconomics(), macroeconomics(), econometrics(), accounting(), psychology(), logic()]
