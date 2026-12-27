"""Graduate (Masters and first-year PhD) subjects, written to public MIT OpenCourseWare graduate course outlines.
Questions are original; numeric answers are computed here."""
import math

import numpy as np
import sympy as sp
from scipy import integrate

from packlib import Pack, rubric3

x, y = sp.symbols("x y")
OCW = "https://ocw.mit.edu/courses/"
LEVEL = "Masters / first-year PhD"


def syl(code, title, sem, slug):
    return {"body": "MIT OpenCourseWare", "name": f"{code} {title} (graduate course outline used as a reference syllabus)", "version": sem, "url": OCW + slug + "/"}


def pack(path, pid, title, subject, s, desc, instr, tags, prefix):
    return Pack(f"graduate/{path}.en.json", f"community.grad.{pid}", title, subject, LEVEL, "Postgraduate", "graduate", syllabus=s, description=desc, instructions=instr, tags=tags, prefix=prefix)


def measure():
    p = pack("measure-integration", "measure-integration", "Measure and integration", "Mathematics", syl("18.125", "Measure and Integration", "Fall 2003", "18-125-measure-and-integration-fall-2003"),
             "Lebesgue measure, measurable functions, the convergence theorems, Fubini-Tonelli and L^p spaces, at qualifying-exam depth.", "Justify your answers. Write proofs in full.", ["Lebesgue measure", "convergence theorems", "Fubini", "Lp spaces"], "mi")
    s = p.section("ex", "Exam", 60, "none")
    s.num("What is the Lebesgue measure of the middle-thirds Cantor set?", 0, explanation="Its complement in $[0,1]$ has measure $\\sum_{k\\ge0} 2^k/3^{k+1} = 1$.")
    assert sp.summation(sp.Rational(1, 3) * (sp.Rational(2, 3))**sp.Symbol("k"), (sp.Symbol("k"), 0, sp.oo)) == 1
    s.math("Let $f(x) = 1$ for rational $x$ and $f(x) = x^2$ otherwise. Find $\\int_{[0,1]} f\\,d\\lambda$.", ["\\frac{1}{3}"], sp.Rational(1, 3), variables=(), explanation="The rationals are null, so $f = x^2$ almost everywhere.")
    k = sp.symbols("n", positive=True)
    lim = sp.limit(sp.integrate(k * x**k, (x, 0, 1)), k, sp.oo)
    s.num("Let $f_n(x) = n x^n$ on $[0, 1]$. Find $\\displaystyle\\lim_{n\\to\\infty}\\int_0^1 f_n\\,dx$.", int(lim), explanation="$\\int_0^1 nx^n\\,dx = \\frac{n}{n+1} \\to 1$, although $f_n \\to 0$ almost everywhere.")
    s.mc("For the same $f_n$, why doesn't the dominated convergence theorem give $\\lim\\int f_n = 0$?", "No integrable function dominates every $f_n$", ["$f_n$ is not measurable", "$f_n$ does not converge almost everywhere", "$[0,1]$ has infinite measure"],
         "$\\sup_n nx^n$ behaves like $\\frac{1}{e\\,(1-x)}$ near 1, which is not integrable.")
    s.mc("On $[0, 1]$ with Lebesgue measure, which inclusion holds?", "$L^2 \\subset L^1$", ["$L^1 \\subset L^2$", "$L^1 \\subset L^\\infty$", "$L^2 \\subset L^\\infty$"], "On a finite measure space, Hölder gives $\\|f\\|_1 \\le \\|f\\|_2$.")
    f = lambda yy, xx: (xx**2 - yy**2) / (xx**2 + yy**2)**2
    a = integrate.quad(lambda xx: integrate.quad(lambda yy: f(yy, xx), 0, 1)[0], 0, 1)[0]
    assert abs(a - math.pi / 4) < 1e-6
    s.mc("For $g(x,y) = \\dfrac{x^2 - y^2}{(x^2 + y^2)^2}$ on $(0,1]^2$, the iterated integrals are $\\frac{\\pi}{4}$ ($dy$ first) and $-\\frac{\\pi}{4}$ ($dx$ first). Why is there no contradiction with Fubini's theorem?",
         "$\\iint |g|\\,dA = \\infty$, so Fubini's hypothesis fails", ["$g$ is not measurable", "Fubini needs a compact domain", "Tonelli applies instead and gives 0"])
    s.mc("Which statement is Fatou's lemma, for nonnegative measurable $f_n$?", "$\\int \\liminf f_n \\le \\liminf \\int f_n$", ["$\\int \\liminf f_n \\ge \\liminf \\int f_n$", "$\\int \\lim f_n = \\lim \\int f_n$", "$\\int \\sup f_n \\le \\sup \\int f_n$"])
    s.long("Prove that every countable subset of $\\mathbb{R}$ has Lebesgue outer measure zero.",
           [rubric3("Cover", "Missing.", "Covers the points but the lengths don't sum correctly.", "Given $\\varepsilon > 0$, covers $x_k$ by an interval of length $\\varepsilon 2^{-k}$."),
            rubric3("Conclusion", "Missing.", "Bound stated without justification.", "Outer measure $\\le \\sum_k \\varepsilon 2^{-k} = \\varepsilon$ for every $\\varepsilon$, hence 0.")],
           model="Let $A = \\{x_1, x_2, \\dots\\}$ and $\\varepsilon > 0$. Cover $x_k$ by $I_k = (x_k - \\varepsilon 2^{-k-1}, x_k + \\varepsilon 2^{-k-1})$, of length $\\varepsilon 2^{-k}$. Then $\\lambda^*(A) \\le \\sum_{k\\ge1} \\varepsilon 2^{-k} = \\varepsilon$. As $\\varepsilon$ is arbitrary, $\\lambda^*(A) = 0$.", math=True)
    return p


def probability_theory():
    p = pack("probability-theory", "probability-theory", "Probability theory", "Mathematics", syl("18.175", "Theory of Probability", "Spring 2014", "18-175-theory-of-probability-spring-2014"),
             "Measure-theoretic probability: modes of convergence, Borel-Cantelli, laws of large numbers, characteristic functions, the CLT, martingales and random walks.", "A calculator is allowed. Justify proofs.", ["Borel-Cantelli", "LLN", "CLT", "martingales", "random walks"], "pt")
    s = p.section("ex", "Exam", 60, "scientific")
    s.mc("Events $A_n$ have $P(A_n) = 1/n^2$. The probability that infinitely many occur is", "0, by the first Borel-Cantelli lemma", ["1, by the second Borel-Cantelli lemma", "$\\pi^2/6$", "it depends on whether they are independent"])
    s.mc("Independent events $A_n$ have $P(A_n) = 1/n$. The probability that infinitely many occur is", "1", ["0", "$\\frac12$", "it can't be determined"], "$\\sum 1/n = \\infty$ and the events are independent: second Borel-Cantelli lemma.")
    s.mc("Which implication always holds?", "Almost sure convergence implies convergence in probability", ["Convergence in probability implies almost sure convergence", "Convergence in distribution implies convergence in $L^1$", "Convergence in probability implies convergence in $L^2$"])
    s.mc("The characteristic function of a standard normal random variable is", "$e^{-t^2/2}$", ["$e^{-t^2}$", "$\\frac{1}{1 + t^2}$", "$e^{-|t|}$"])
    s.num("A fair simple random walk starts at 3 and stops on hitting 0 or 10. Find the probability it hits 10 first.", 0.3, tolerance=1e-9, explanation="$S_n$ is a martingale and optional stopping gives $3 = 10\\,p$.")
    q_ = 0.4 / 0.6
    pb = (1 - q_**3) / (1 - q_**10)
    s.num("Now the walk steps up with probability 0.6 and down with probability 0.4, still from 3 with barriers 0 and 10. Find the probability it hits 10 first, to 4 decimal places.", round(pb, 4), tolerance=0.0002,
          explanation=f"With $r = q/p = 2/3$, $P = \\frac{{1 - r^3}}{{1 - r^{{10}}}} \\approx {pb:.4f}$.")
    s.num("For the fair walk (start 3, barriers 0 and 10), find the expected number of steps until it stops.", 21, explanation="$S_n^2 - n$ is a martingale, so $E\\tau = 3 \\times 7 = 21$.")
    s.mc("For a fair simple random walk $S_n$, which process is a martingale?", "$S_n^2 - n$", ["$S_n^2$", "$S_n + n$", "$|S_n|$"])
    s.long("Let $X_1, X_2, \\dots$ be i.i.d. with mean $\\mu$ and finite variance $\\sigma^2$. Prove the weak law of large numbers: $\\bar X_n \\to \\mu$ in probability.",
           [rubric3("Variance of the mean", "Missing.", "States it without independence.", "$\\operatorname{Var}(\\bar X_n) = \\sigma^2/n$, using independence."),
            rubric3("Chebyshev", "Missing.", "Applied with an error.", "$P(|\\bar X_n - \\mu| > \\varepsilon) \\le \\frac{\\sigma^2}{n\\varepsilon^2} \\to 0$.")],
           model="By independence $\\operatorname{Var}(\\bar X_n) = \\frac{1}{n^2}\\sum \\operatorname{Var}(X_i) = \\frac{\\sigma^2}{n}$, and $E\\bar X_n = \\mu$. Chebyshev's inequality gives, for each $\\varepsilon > 0$, $P(|\\bar X_n - \\mu| > \\varepsilon) \\le \\frac{\\sigma^2}{n\\varepsilon^2} \\to 0$.", math=True)
    return p


def math_stats():
    p = pack("mathematical-statistics", "mathematical-statistics", "Mathematical statistics", "Statistics", syl("18.655", "Mathematical Statistics", "Spring 2016", "18-655-mathematical-statistics-spring-2016"),
             "Sufficiency, maximum likelihood, Fisher information and the Cramér-Rao bound, hypothesis testing and Bayesian estimation.", "A calculator is allowed.", ["MLE", "Fisher information", "sufficiency", "Neyman-Pearson", "Bayes"], "ms")
    s = p.section("ex", "Exam", 50, "scientific")
    data = [0.8, 1.6, 0.4, 2.2, 1.0]
    s.num(f"An exponential sample is {', '.join(map(str, data))}. Find the maximum likelihood estimate of the rate $\\lambda$, to 4 decimal places.", round(1 / np.mean(data), 4), tolerance=0.0002, explanation="$\\hat\\lambda = 1/\\bar x = 1/1.2$.")
    s.num("Find the Fisher information in one Bernoulli($p$) observation at $p = 0.2$.", 1 / (0.2 * 0.8), tolerance=1e-9, explanation="$I(p) = \\frac{1}{p(1-p)}$.")
    s.num("Find the Cramér-Rao lower bound for the variance of an unbiased estimator of $p$ from 50 Bernoulli($0.2$) observations.", 0.2 * 0.8 / 50, tolerance=1e-9)
    s.mc("For an i.i.d. Poisson($\\lambda$) sample $X_1, \\dots, X_n$, a sufficient statistic for $\\lambda$ is", "$\\sum X_i$", ["$X_1$", "$\\max X_i$", "the sample median"])
    s.mc("For a Uniform$(0, \\theta)$ sample of size $n$, which estimator of $\\theta$ is unbiased?", "$\\frac{n+1}{n}\\max X_i$", ["$\\max X_i$", "$\\bar X$", "$\\frac{n}{n+1}\\max X_i$"], "$E[\\max X_i] = \\frac{n}{n+1}\\theta$.")
    s.mc("For testing a simple null against a simple alternative at level $\\alpha$, the most powerful test", "rejects when the likelihood ratio exceeds a threshold", ["rejects when the sample mean is large", "is always two-sided", "does not exist in general"])
    post = (2 + 7) / (2 + 2 + 10)
    s.num("With a Beta(2, 2) prior on $p$ and 7 successes in 10 Bernoulli trials, find the posterior mean of $p$, to 4 decimal places.", round(post, 4), tolerance=0.0002)
    s.long("For an i.i.d. sample from $N(\\mu, \\sigma^2)$, derive the maximum likelihood estimators of $\\mu$ and $\\sigma^2$, and show that the estimator of $\\sigma^2$ is biased.",
           [rubric3("Log-likelihood", "Missing.", "Minor error.", "$\\ell = -\\frac n2\\log(2\\pi\\sigma^2) - \\frac{1}{2\\sigma^2}\\sum(x_i - \\mu)^2$."),
            rubric3("Estimators", "Missing.", "One correct.", "$\\hat\\mu = \\bar x$ and $\\hat\\sigma^2 = \\frac1n\\sum(x_i - \\bar x)^2$."),
            rubric3("Bias", "Missing.", "Claims bias without computing.", "$E\\hat\\sigma^2 = \\frac{n-1}{n}\\sigma^2 \\ne \\sigma^2$.")],
           model="$\\ell(\\mu, \\sigma^2) = -\\frac n2\\log(2\\pi\\sigma^2) - \\frac{1}{2\\sigma^2}\\sum(x_i-\\mu)^2$. Setting $\\partial_\\mu\\ell = 0$ gives $\\hat\\mu = \\bar x$; $\\partial_{\\sigma^2}\\ell = 0$ gives $\\hat\\sigma^2 = \\frac1n\\sum(x_i - \\bar x)^2$. Since $\\sum(X_i - \\bar X)^2/\\sigma^2 \\sim \\chi^2_{n-1}$, $E\\hat\\sigma^2 = \\frac{n-1}{n}\\sigma^2$: biased downward.", math=True)
    return p


def quantum_grad():
    p = pack("quantum-theory", "quantum-theory", "Quantum theory (graduate)", "Physics", syl("8.321", "Quantum Theory I", "Fall 2017", "8-321-quantum-theory-i-fall-2017"),
             "Dirac notation, angular momentum and spin, addition of angular momenta, perturbation theory and symmetries.", "Symbols have their usual meanings.", ["spin", "angular momentum", "perturbation theory", "harmonic oscillator"], "qt")
    s = p.section("ex", "Exam", 50, "scientific")
    sx = np.array([[0, 1], [1, 0]]); sy = np.array([[0, -1j], [1j, 0]]); sz = np.array([[1, 0], [0, -1]])
    assert np.allclose(sx @ sy, 1j * sz)
    s.mc("For the Pauli matrices, $\\sigma_x\\sigma_y$ equals", "$i\\sigma_z$", ["$-i\\sigma_z$", "$\\sigma_z$", "$0$"])
    s.mc("$[\\hat L_x, \\hat L_y]$ equals", "$i\\hbar\\hat L_z$", ["$-i\\hbar\\hat L_z$", "$0$", "$\\hbar\\hat L_z$"])
    s.mc("Adding angular momenta $j_1 = 1$ and $j_2 = \\tfrac12$ gives total $j$ values", "$\\tfrac32$ and $\\tfrac12$", ["$\\tfrac32$ only", "$1$ and $0$", "$2$, $1$ and $0$"])
    s.num("How many states does the combined system of $j_1 = 1$ and $j_2 = \\tfrac12$ have in total?", 3 * 2)
    s.mc("A harmonic oscillator is perturbed by $H' = \\lambda\\hat x$. The first-order shift in each energy level is", "zero", ["$\\lambda\\sqrt{\\hbar/(2m\\omega)}$", "$-\\frac{\\lambda^2}{2m\\omega^2}$", "$\\lambda\\hbar\\omega$"], "$\\langle n|\\hat x|n\\rangle = 0$. The exact shift, $-\\lambda^2/(2m\\omega^2)$, appears at second order.")
    s.mc("For the harmonic oscillator ground state, $\\langle \\hat x^2 \\rangle$ equals", "$\\dfrac{\\hbar}{2m\\omega}$", ["$\\dfrac{\\hbar}{m\\omega}$", "$\\dfrac{\\hbar\\omega}{2}$", "$0$"])
    s.num("Including electron spin, how many states does the $n = 3$ level of hydrogen have (no fine structure)?", 2 * 3**2)
    s.long("Prove Ehrenfest's theorem: for an operator $\\hat A$ with no explicit time dependence, $\\dfrac{d}{dt}\\langle \\hat A \\rangle = \\dfrac{i}{\\hbar}\\langle[\\hat H, \\hat A]\\rangle$.",
           [rubric3("Time derivative", "Missing.", "Uses the Schrödinger equation for one side only.", "Differentiates $\\langle\\psi|\\hat A|\\psi\\rangle$ using $i\\hbar\\partial_t|\\psi\\rangle = \\hat H|\\psi\\rangle$ and its adjoint."),
            rubric3("Result", "Missing.", "Sign error.", "Collects terms into $\\frac{i}{\\hbar}\\langle\\psi|(\\hat H\\hat A - \\hat A\\hat H)|\\psi\\rangle$, using $\\hat H^\\dagger = \\hat H$.")],
           model="$\\frac{d}{dt}\\langle\\psi|\\hat A|\\psi\\rangle = \\langle\\dot\\psi|\\hat A|\\psi\\rangle + \\langle\\psi|\\hat A|\\dot\\psi\\rangle$. With $|\\dot\\psi\\rangle = -\\frac{i}{\\hbar}\\hat H|\\psi\\rangle$ and $\\langle\\dot\\psi| = \\frac{i}{\\hbar}\\langle\\psi|\\hat H$ (as $\\hat H$ is Hermitian), this is $\\frac{i}{\\hbar}\\langle\\psi|\\hat H\\hat A - \\hat A\\hat H|\\psi\\rangle = \\frac{i}{\\hbar}\\langle[\\hat H, \\hat A]\\rangle$.", math=True)
    return p


def stat_mech():
    p = pack("statistical-mechanics", "statistical-mechanics", "Statistical mechanics (graduate)", "Physics", syl("8.333", "Statistical Mechanics I", "Fall 2013", "8-333-statistical-mechanics-i-statistical-mechanics-of-particles-fall-2013"),
             "Thermodynamics, ensembles, partition functions, quantum statistics, phase transitions and mean-field theory.", "A calculator is allowed. $k_B$ is Boltzmann's constant.", ["ensembles", "partition function", "quantum statistics", "phase transitions"], "sm")
    s = p.section("ex", "Exam", 50, "scientific")
    U = 1 / (math.e + 1)
    s.num("A two-level system has energies $0$ and $\\varepsilon$. At $k_BT = \\varepsilon$, find the mean energy in units of $\\varepsilon$, to 4 decimal places.", round(U, 4), tolerance=0.0002,
          explanation="$\\langle E\\rangle = \\frac{\\varepsilon e^{-\\beta\\varepsilon}}{1 + e^{-\\beta\\varepsilon}} = \\frac{\\varepsilon}{e^{\\beta\\varepsilon} + 1} = \\frac{\\varepsilon}{e + 1}$.")
    s.mc("Near room temperature, the molar heat capacity at constant volume of an ideal diatomic gas is about", "$\\tfrac52 R$", ["$\\tfrac32 R$", "$\\tfrac72 R$", "$3R$"], "Three translational and two rotational degrees of freedom; vibrations are frozen out.")
    s.num("Four distinguishable spin-½ particles have exactly two spins up. How many microstates is that?", math.comb(4, 2))
    s.mc("In Fermi-Dirac statistics, the mean occupation of a level with energy equal to the chemical potential is", "$\\tfrac12$ at any temperature", ["1", "0", "$1/e$"])
    s.mc("An ideal Bose gas undergoes Bose-Einstein condensation at nonzero temperature in", "three dimensions, but not two", ["two dimensions, but not three", "both two and three dimensions", "neither"])
    s.mc("In mean-field theory, the Ising model on a lattice with coordination number $z$ and coupling $J$ has $k_BT_c$ equal to", "$zJ$", ["$J$", "$2J/z$", "$J/z$"])
    s.mc("The mean energy of a classical one-dimensional harmonic oscillator in equilibrium at temperature $T$ is", "$k_BT$", ["$\\tfrac12 k_BT$", "$\\tfrac32 k_BT$", "$\\hbar\\omega/2$"])
    s.long("A small system is in contact with a large heat reservoir at temperature $T$. Starting from the microcanonical ensemble for system plus reservoir, derive the Boltzmann distribution $p_i \\propto e^{-E_i/k_BT}$.",
           [rubric3("Counting", "Missing.", "Idea present but vague.", "$p_i \\propto \\Omega_R(E_{tot} - E_i)$, all joint microstates being equally likely."),
            rubric3("Expansion", "Missing.", "Expands $\\Omega_R$ instead of its log.", "$\\ln\\Omega_R(E_{tot} - E_i) \\approx \\ln\\Omega_R(E_{tot}) - E_i\\,\\partial_E\\ln\\Omega_R$, with $\\partial_E S_R = 1/T$."),
            rubric3("Result", "Missing.", "Missing normalisation.", "$p_i = e^{-E_i/k_BT}/Z$ with $Z = \\sum_j e^{-E_j/k_BT}$.")],
           model="All microstates of system plus reservoir at total energy $E$ are equally likely, so $p_i \\propto \\Omega_R(E - E_i)$. Since $E_i \\ll E$, expand $S_R = k_B\\ln\\Omega_R$: $S_R(E - E_i) \\approx S_R(E) - E_i\\,\\partial S_R/\\partial E = S_R(E) - E_i/T$. Hence $p_i \\propto e^{-E_i/k_BT}$, normalised by $Z = \\sum_j e^{-E_j/k_BT}$.", math=True)
    return p


def electrodynamics():
    p = pack("electromagnetic-theory", "electromagnetic-theory", "Electromagnetic theory (graduate)", "Physics", syl("8.311", "Electromagnetic Theory", "Spring 2004", "8-311-electromagnetic-theory-spring-2004"),
             "Boundary-value problems, multipoles, fields in matter, waves and waveguides, radiation and relativistic electrodynamics.", "A calculator is allowed. SI units. $c = 3.00\\times10^8$ m/s, $\\mu_0 = 4\\pi\\times10^{-7}$ H/m.", ["boundary-value problems", "multipoles", "waveguides", "radiation", "relativity"], "et")
    s = p.section("ex", "Exam", 50, "scientific")
    s.mc("A point charge $q$ sits a distance $d$ from an infinite grounded conducting plane. The force on it has magnitude", "$\\dfrac{q^2}{16\\pi\\varepsilon_0 d^2}$", ["$\\dfrac{q^2}{4\\pi\\varepsilon_0 d^2}$", "$\\dfrac{q^2}{8\\pi\\varepsilon_0 d^2}$", "zero"], "The image charge $-q$ is at distance $2d$.")
    s.mc("Far from a pure electric dipole, the potential falls off as", "$1/r^2$", ["$1/r$", "$1/r^3$", "$e^{-r}$"])
    delta = math.sqrt(2 / (4 * math.pi * 1e-7 * 5.96e7 * 2 * math.pi * 60))
    s.num("Find the skin depth in copper ($\\sigma = 5.96\\times10^7$ S/m) at 60 Hz, in mm, to 2 significant figures.", round(delta * 1000, 1), tolerance=0.1, unit="mm")
    fc = 3e8 / (2 * 0.0229)
    s.num("A rectangular waveguide has inner width $a = 2.29$ cm (and smaller height). Find the cutoff frequency of the TE$_{10}$ mode, in GHz, to 3 significant figures.", round(fc / 1e9, 2), tolerance=0.02, unit="GHz")
    s.mc("The power radiated by an oscillating electric dipole, per unit solid angle, varies with angle $\\theta$ from the dipole axis as", "$\\sin^2\\theta$", ["$\\cos^2\\theta$", "$\\sin\\theta$", "it is isotropic"])
    s.mc("Which quantity is the same in every inertial frame?", "$E^2 - c^2B^2$", ["$E^2 + c^2B^2$", "$|\\mathbf E|$", "$\\mathbf E \\times \\mathbf B$"])
    s.mc("The Larmor formula says a nonrelativistic accelerating charge radiates power proportional to", "the square of its acceleration", ["its speed", "its acceleration", "the square of its speed"])
    s.long("Starting from Maxwell's equations in vacuum with no charges or currents, derive the wave equation for $\\mathbf E$ and identify the wave speed.",
           [rubric3("Curl of Faraday", "Missing.", "Takes the curl but mishandles the identity.", "$\\nabla\\times(\\nabla\\times\\mathbf E) = \\nabla(\\nabla\\cdot\\mathbf E) - \\nabla^2\\mathbf E = -\\nabla^2\\mathbf E$."),
            rubric3("Substitution", "Missing.", "Sign or factor error.", "$-\\partial_t(\\nabla\\times\\mathbf B) = -\\mu_0\\varepsilon_0\\partial_t^2\\mathbf E$, giving $\\nabla^2\\mathbf E = \\mu_0\\varepsilon_0\\partial_t^2\\mathbf E$."),
            rubric3("Speed", "Missing.", "Formula only.", "$c = 1/\\sqrt{\\mu_0\\varepsilon_0} \\approx 3\\times10^8$ m/s.")],
           model="Take the curl of $\\nabla\\times\\mathbf E = -\\partial_t\\mathbf B$: $\\nabla(\\nabla\\cdot\\mathbf E) - \\nabla^2\\mathbf E = -\\partial_t(\\nabla\\times\\mathbf B)$. In vacuum $\\nabla\\cdot\\mathbf E = 0$ and $\\nabla\\times\\mathbf B = \\mu_0\\varepsilon_0\\partial_t\\mathbf E$, so $\\nabla^2\\mathbf E = \\mu_0\\varepsilon_0\\,\\partial_t^2\\mathbf E$: a wave equation with speed $c = 1/\\sqrt{\\mu_0\\varepsilon_0}$.", math=True)
    return p


def machine_learning():
    p = pack("machine-learning", "machine-learning", "Machine learning (graduate)", "Computer science", syl("6.867", "Machine Learning", "Fall 2006", "6-867-machine-learning-fall-2006"),
             "Regression and regularisation, classification, support vector machines, decision trees, unsupervised learning and model selection, with one Python question.", "A calculator is allowed. Code runs on this device in Python (standard library only).", ["regularisation", "logistic regression", "SVM", "decision trees", "PCA"], "ml")
    s = p.section("ex", "Exam", 45, "scientific")
    X = np.array([[1.0], [2.0], [3.0]]); yv = np.array([1.0, 2.0, 2.0])
    w = np.linalg.solve(X.T @ X + np.eye(1), X.T @ yv)[0]
    s.num("Fit ridge regression with no intercept, $\\lambda = 1$, to the points $(1, 1)$, $(2, 2)$, $(3, 2)$, minimising $\\sum (y_i - wx_i)^2 + \\lambda w^2$. Find $w$ to 4 decimal places.", round(float(w), 4), tolerance=0.0002,
          explanation="$w = \\frac{\\sum x_iy_i}{\\sum x_i^2 + \\lambda} = \\frac{11}{15}$.")
    s.num("A linear SVM has weight vector $\\mathbf w = (3, 4)$. Find the width of its margin, $2/\\|\\mathbf w\\|$.", 2 / 5, tolerance=1e-9)
    H = lambda q: -(q * math.log2(q) + (1 - q) * math.log2(1 - q))
    ig = 1 - (0.5 * H(0.75) + 0.5 * H(0.25))
    s.num("A node has 8 positive and 8 negative examples. A split sends 6 positive and 2 negative left and 2 positive and 6 negative right. Find the information gain in bits, to 4 decimal places.", round(ig, 4), tolerance=0.0002)
    s.mc("For logistic regression with $\\hat y = \\sigma(\\mathbf w^\\top\\mathbf x)$ and cross-entropy loss, the gradient for one example is", "$(\\hat y - y)\\,\\mathbf x$", ["$(y - \\hat y)^2\\,\\mathbf x$", "$\\hat y(1 - \\hat y)\\,\\mathbf x$", "$y\\,\\mathbf x$"])
    s.mc("Increasing the regularisation strength in ridge regression typically", "increases bias and decreases variance", ["decreases bias and increases variance", "decreases both", "has no effect on either"])
    s.mc("The first principal component of centred data is", "the eigenvector of the covariance matrix with the largest eigenvalue", ["the feature with the largest mean", "the direction of the first data point", "the eigenvector with the smallest eigenvalue"])
    c = p.section("code", "Code", 15, "none")
    c.code("Write `knn_predict(train, point, k)`. `train` is a list of `(features, label)` pairs where `features` is a tuple of numbers. Return the most common label among the `k` training examples closest to `point` by Euclidean distance. Tests use odd `k` and two labels, so there are no ties.",
           "import math\nfrom collections import Counter\n\ndef knn_predict(train, point, k):\n    nearest = sorted(train, key=lambda ex: math.dist(ex[0], point))[:k]\n    return Counter(label for _, label in nearest).most_common(1)[0][0]\n",
           [("one neighbour", "train = [((0, 0), 'a'), ((5, 5), 'b')]\nassert knn_predict(train, (1, 1), 1) == 'a'"),
            ("majority of three", "train = [((0, 0), 'a'), ((0, 1), 'b'), ((1, 0), 'b'), ((9, 9), 'a')]\nassert knn_predict(train, (0.2, 0.2), 3) == 'b'"),
            ("three dimensions", "train = [((0, 0, 0), 0), ((1, 1, 1), 1), ((2, 2, 2), 1), ((-1, 0, 0), 0), ((0, -1, 0), 0)]\nassert knn_predict(train, (1.6, 1.6, 1.6), 3) == 1", True),
            ("k equals the whole set", "train = [((0,), 'x'), ((1,), 'y'), ((2,), 'y')]\nassert knn_predict(train, (0,), 3) == 'y'", True)],
           starter="def knn_predict(train, point, k):\n    # your code here\n    pass\n")
    return p


def inference():
    p = pack("probabilistic-inference", "probabilistic-inference", "Probabilistic graphical models and inference", "Computer science", syl("6.438", "Algorithms for Inference", "Fall 2014", "6-438-algorithms-for-inference-fall-2014"),
             "Directed and undirected graphical models, conditional independence, belief propagation, hidden Markov models and Markov chains.", "A calculator is allowed.", ["Bayesian networks", "d-separation", "belief propagation", "HMMs"], "pi")
    s = p.section("ex", "Exam", 40, "scientific")
    s.mc("In the chain $A \\to B \\to C$, which statement holds for every distribution that factorises over the graph?", "$A \\perp C \\mid B$", ["$A \\perp C$", "$A \\perp B \\mid C$", "$B \\perp C$"])
    s.mc("In the v-structure $A \\to C \\leftarrow B$, $A$ and $B$ are", "independent, but generally dependent given $C$", ["dependent, but independent given $C$", "always independent", "always dependent"])
    s.num("How many free parameters does an unrestricted joint distribution over 5 binary variables have?", 2**5 - 1)
    s.num("A naive Bayes model has a binary class and 5 binary features. How many free parameters does it have?", 1 + 2 * 5)
    T = np.array([[0.9, 0.1], [0.5, 0.5]])
    vals, vecs = np.linalg.eig(T.T)
    pi = np.real(vecs[:, np.argmin(abs(vals - 1))]); pi = pi / pi.sum()
    s.num("A two-state Markov chain moves from state 1 to state 2 with probability 0.1 and from state 2 to state 1 with probability 0.5. Find the stationary probability of state 1, to 4 decimal places.", round(float(pi[0]), 4), tolerance=0.0002)
    s.mc("The forward algorithm for an HMM with $K$ hidden states and $T$ observations runs in time", "$O(TK^2)$", ["$O(K^T)$", "$O(T^2K)$", "$O(TK)$"])
    s.mc("Sum-product belief propagation computes exact marginals when the graph is", "a tree", ["any graph with cycles", "fully connected", "bipartite with cycles"])
    return p


def micro_theory():
    p = pack("microeconomic-theory", "microeconomic-theory", "Microeconomic theory (graduate)", "Economics", syl("14.121", "Microeconomic Theory I", "Fall 2015", "14-121-microeconomic-theory-i-fall-2015"),
             "Preferences and choice, utility maximisation and duality, welfare measures, producer theory and choice under uncertainty.", "A calculator is allowed.", ["duality", "Slutsky", "welfare", "producer theory", "expected utility"], "mt")
    s = p.section("ex", "Exam", 50, "scientific")
    s.mc("With $u(x, y) = x^{a}y^{1-a}$, income $m$ and prices $p_x$, $p_y$, Marshallian demand for $x$ is", "$\\dfrac{am}{p_x}$", ["$\\dfrac{m}{2p_x}$", "$\\dfrac{a p_x}{m}$", "$\\dfrac{(1-a)m}{p_x}$"])
    V = math.sqrt(50 * 12.5)
    s.num("For $u = \\sqrt{xy}$ with $m = 100$, $p_x = 1$, $p_y = 4$, find the maximised utility.", V, tolerance=1e-9, explanation="$x = 50$, $y = 12.5$, $u = \\sqrt{625} = 25$.")
    px, py, u = sp.symbols("p_x p_y u", positive=True)
    e = 2 * u * sp.sqrt(px * py)
    cv = float(e.subs({u: 25, px: 4, py: 4}) - 100)
    s.num("The price of $x$ in the previous question rises from 1 to 4. Find the compensating variation, using the expenditure function $e(p, u) = 2u\\sqrt{p_xp_y}$.", cv, tolerance=1e-9, explanation="$e(4, 4, 25) - 100 = 200 - 100 = 100$.")
    s.mc("Roy's identity recovers Marshallian demand from", "the indirect utility function", ["the expenditure function", "the cost function", "the profit function"])
    s.num("A firm has production $q = \\sqrt{KL}$ with wage $w = 4$ and rental rate $r = 1$. Find the minimum cost of producing $q = 10$.", float(2 * 10 * math.sqrt(4 * 1)), tolerance=1e-9, explanation="$c(w, r, q) = 2q\\sqrt{wr} = 40$.")
    ce = (0.5 * math.sqrt(0) + 0.5 * math.sqrt(100))**2
    s.num("An agent with $u(w) = \\sqrt w$ faces a 50/50 lottery over 0 and 100. Find the certainty equivalent.", ce, tolerance=1e-9)
    s.mc("The Slutsky equation decomposes the effect of a price change into", "a substitution effect and an income effect", ["a short-run and a long-run effect", "a price effect and a quantity effect", "a demand effect and a supply effect"])
    s.long("Show that Marshallian demand $x(p, m)$ is homogeneous of degree zero in $(p, m)$.",
           [rubric3("Budget set", "Missing.", "Asserted without reason.", "$\\{x : (tp)\\cdot x \\le tm\\} = \\{x : p\\cdot x \\le m\\}$ for $t > 0$."),
            rubric3("Conclusion", "Missing.", "Incomplete.", "The same set and the same preferences give the same maximiser: $x(tp, tm) = x(p, m)$.")],
           model="For $t > 0$, $(tp)\\cdot x \\le tm \\iff p\\cdot x \\le m$, so the budget set is unchanged. Preferences don't depend on prices, so the utility-maximising bundle is unchanged: $x(tp, tm) = x(p, m)$.", math=True)
    return p


def grad_econometrics():
    p = pack("econometrics-graduate", "econometrics-graduate", "Econometrics (graduate)", "Economics", syl("14.382", "Econometrics", "Spring 2017", "14-382-econometrics-spring-2017"),
             "Asymptotic theory, instrumental variables and GMM, panel data, limited dependent variables, quantile regression and causal designs.", "A calculator is allowed.", ["IV", "GMM", "difference-in-differences", "RDD", "bootstrap"], "eg")
    s = p.section("ex", "Exam", 45, "scientific")
    s.num("In a just-identified IV model, $\\operatorname{Cov}(Z, Y) = 3$ and $\\operatorname{Cov}(Z, X) = 1.5$. Find the IV estimate of $\\beta$.", 3 / 1.5, tolerance=1e-9)
    s.num("Average outcomes: treated group 10 before and 16 after; control group 8 before and 11 after. Find the difference-in-differences estimate.", (16 - 10) - (11 - 8))
    s.mc("A common rule of thumb flags weak instruments when the first-stage $F$-statistic is below", "10", ["1", "100", "0.05"])
    s.mc("Hansen's $J$-test in GMM checks", "the validity of overidentifying moment conditions", ["whether the model is just identified", "for heteroskedasticity only", "the normality of errors"])
    s.mc("Under heteroskedasticity, a consistent estimator of the OLS variance has the form", "$(X^\\top X)^{-1}\\left(\\sum \\hat u_i^2 x_ix_i^\\top\\right)(X^\\top X)^{-1}$", ["$\\hat\\sigma^2(X^\\top X)^{-1}$", "$(X^\\top X)$", "$\\hat\\sigma^2 I$"])
    s.mc("A sharp regression discontinuity design identifies the treatment effect", "at the cutoff, assuming potential outcomes are continuous there", ["for the whole population", "only if treatment is randomly assigned everywhere", "without any continuity assumption"])
    s.mc("Quantile regression at quantile $\\tau$ minimises the sum of", "check-function losses $\\rho_\\tau(u) = u(\\tau - \\mathbb 1\\{u < 0\\})$", ["squared residuals", "absolute residuals weighted equally for every $\\tau$", "log-likelihood terms of a normal model"])
    return p


def build():
    return [measure(), probability_theory(), math_stats(), quantum_grad(), stat_mech(), electrodynamics(), machine_learning(), inference(), micro_theory(), grad_econometrics()]
