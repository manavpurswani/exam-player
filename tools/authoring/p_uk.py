"""England: GCSE Maths (Foundation, Higher), GCSE Combined Science, A-level Maths, Further Maths, Physics, Chemistry. Original questions."""
import math
from fractions import Fraction as F

import sympy as sp

from packlib import Pack, rubric3

x, t = sp.symbols("x t")
DFE = "Department for Education"
GOV = "https://www.gov.uk/government/publications/"
GCSE_MATHS = {"body": DFE, "name": "GCSE (9 to 1) mathematics subject content and assessment objectives", "version": "reformed GCSE, first taught 2015", "url": GOV + "gcse-mathematics-subject-content-and-assessment-objectives"}
AL_MATHS = {"body": DFE, "name": "GCE AS and A level mathematics subject content", "version": "first taught 2017", "url": GOV + "gce-as-and-a-level-mathematics"}
AL_FM = {"body": DFE, "name": "GCE AS and A level further mathematics subject content", "version": "first taught 2017", "url": GOV + "gce-as-and-a-level-further-mathematics"}
AL_SCI = {"body": DFE, "name": "GCE AS and A level subject content for biology, chemistry, physics and psychology", "version": "first taught 2015", "url": GOV + "gce-as-and-a-level-for-science"}
GCSE_SCI = {"body": DFE, "name": "GCSE combined science subject content", "version": "reformed GCSE, first taught 2016", "url": GOV + "gcse-combined-science"}
BOARDS = "Exam boards (AQA, Pearson Edexcel, OCR, WJEC Eduqas) set their own papers on this shared content."


def gcse_foundation():
    p = Pack("gcse/maths-foundation.en.json", "community.gcse.maths-foundation", "GCSE Maths Foundation: mixed practice", "Mathematics", "GCSE Foundation tier", "GCSE", "secondary",
             syllabus=GCSE_MATHS, description="Number, algebra, ratio, geometry and statistics at Foundation tier (grades 1 to 5). " + BOARDS,
             instructions="Paper 1 is non-calculator; Paper 2 allows a calculator, as on the real papers.", tags=["number", "fractions", "percentages", "ratio", "area", "probability"], prefix="gcf")
    a = p.section("p1", "Paper 1 (non-calculator)", 20, "none")
    a.num("Work out $\\frac{2}{3} + \\frac{1}{4}$. Give your answer as a decimal to 3 decimal places.", round(float(F(2, 3) + F(1, 4)), 3), tolerance=0.0005,
          explanation="$\\frac{8}{12} + \\frac{3}{12} = \\frac{11}{12} \\approx 0.917$.")
    a.num("Work out $15\\%$ of 240.", 0.15 * 240, explanation="$10\\%$ of 240 is 24 and $5\\%$ is half of that, 12, so $15\\%$ is $24 + 12 = 36$.")
    a.num("Share £45 in the ratio $2 : 7$. How much is the larger share, in pounds?", 45 * 7 / 9, explanation="9 parts, each £5; the larger share is $7 \\times 5 = £35$.")
    a.num("Solve $4x - 7 = 21$.", 7, explanation="Add 7 to both sides to get $4x = 28$, then divide both sides by 4: $x = 7$.")
    a.num("Write 3.6 hours in minutes.", 3.6 * 60, explanation=f"There are 60 minutes in an hour, so $3.6 \\times 60 = {3.6 * 60:g}$ minutes. 3.6 hours is 3 hours 36 minutes, not 3 hours 6 minutes.")
    a.mc("Which is the next term of the sequence 5, 9, 13, 17, …?", "21", ["20", "22", "25"], "The terms go up by 4 each time, so the next term is $17 + 4 = 21$.")
    a.num("A bag holds 3 red, 5 blue and 2 green counters. One is taken at random. Find the probability it is blue, as a decimal.", 0.5,
          explanation="There are $3 + 5 + 2 = 10$ counters and 5 of them are blue, so $P(\\text{blue}) = \\frac{5}{10} = 0.5$.")
    a.num("Find the size of each interior angle of a regular hexagon, in degrees.", 180 * 4 / 6,
          explanation="The interior angles of a hexagon add up to $(6 - 2) \\times 180° = 720°$. In a regular hexagon they are equal, so each is $720° \\div 6 = 120°$.")
    b = p.section("p2", "Paper 2 (calculator)", 20, "scientific")
    b.num("A laptop costs £480 plus VAT at 20%. Find the total cost in pounds.", 480 * 1.2, explanation="$20\\%$ of £480 is £96, so the total is $480 + 96 = £576$. In one step: $480 \\times 1.2 = 576$.")
    ar = math.pi * 4.5**2
    b.num("Find the area of a circle with radius 4.5 cm. Give your answer to 1 decimal place.", round(ar, 1), tolerance=0.05, unit="cm²",
          explanation=f"$A = \\pi r^2 = \\pi \\times 4.5^2 = 20.25\\pi \\approx {ar:.1f}$ cm². Use the radius, not the diameter, and square it before multiplying by $\\pi$.")
    b.num("A car travels 156 miles in 2 hours 24 minutes. Find its average speed in miles per hour.", 156 / 2.4,
          explanation=f"24 minutes is $\\frac{{24}}{{60}} = 0.4$ hours, so the time is 2.4 hours (not 2.24) and the speed is $156 \\div 2.4 = {156 / 2.4:g}$ mph.")
    hyp = math.hypot(6, 8)
    b.num("A right-angled triangle has shorter sides 6 cm and 8 cm. Find the length of the longest side.", hyp, unit="cm",
          explanation=f"Pythagoras: $c^2 = 6^2 + 8^2 = 36 + 64 = 100$, so $c = \\sqrt{{100}} = {hyp:g}$ cm.")
    data = [4, 7, 7, 9, 12, 15]
    b.num("Find the mean of 4, 7, 7, 9, 12, 15.", sum(data) / len(data), explanation=f"The six values add up to {sum(data)}, and ${sum(data)} \\div 6 = {sum(data) / len(data):g}$.")
    b.num("Find the median of 4, 7, 7, 9, 12, 15.", (7 + 9) / 2, explanation="The values are already in order. With six values the median is halfway between the 3rd and 4th: $\\frac{7 + 9}{2} = 8$.")
    return p


def gcse_higher():
    p = Pack("gcse/maths-higher.en.json", "community.gcse.maths-higher", "GCSE Maths Higher: mixed practice", "Mathematics", "GCSE Higher tier", "GCSE", "secondary",
             syllabus=GCSE_MATHS, description="Higher tier (grades 4 to 9): surds, indices, quadratics, simultaneous equations, trigonometry, vectors, proof and statistics. " + BOARDS,
             instructions="Paper 1 is non-calculator; Paper 2 allows a calculator.", tags=["surds", "quadratics", "trigonometry", "vectors", "proof", "histograms"], prefix="gch")
    a = p.section("p1", "Paper 1 (non-calculator)", 25, "none")
    a.mc("Simplify $\\sqrt{50} + \\sqrt{18}$.", "$8\\sqrt2$", ["$\\sqrt{68}$", "$2\\sqrt{17}$", "$15\\sqrt2$"],
         "$\\sqrt{50} = \\sqrt{25}\\sqrt2 = 5\\sqrt2$ and $\\sqrt{18} = \\sqrt9\\sqrt2 = 3\\sqrt2$, so the sum is $8\\sqrt2$. Square roots cannot be added by adding the numbers inside: $\\sqrt{50} + \\sqrt{18}$ is not $\\sqrt{68}$.")
    assert sp.sqrt(50) + sp.sqrt(18) == 8 * sp.sqrt(2)
    a.num("Evaluate $27^{-\\frac{2}{3}}$ as a decimal to 3 decimal places.", round(27 ** (-2 / 3), 3), tolerance=0.0005, explanation="$27^{\\frac13} = 3$, so $27^{-\\frac23} = \\frac{1}{9} \\approx 0.111$.")
    a.mc("Rationalise $\\dfrac{6}{\\sqrt3}$.", "$2\\sqrt3$", ["$6\\sqrt3$", "$\\sqrt3$", "$3\\sqrt2$"],
         "Multiply the top and bottom by $\\sqrt3$: $\\frac{6\\sqrt3}{3} = 2\\sqrt3$. Since $\\sqrt3 \\times \\sqrt3 = 3$, the denominator becomes a whole number.")
    sol = sp.solve([3 * x + sp.Symbol("y") - 11, x - 2 * sp.Symbol("y") + 1], [x, sp.Symbol("y")])
    a.num("Solve $3x + y = 11$ and $x - 2y = -1$. Give the value of $x$.", int(sol[x]),
          explanation=f"From the first equation $y = 11 - 3x$. Substitute into the second: $x - 2(11 - 3x) = -1$, so $7x - 22 = -1$, $7x = 21$ and $x = {int(sol[x])}$ (then $y = {int(sol[sp.Symbol('y')])}$).")
    a.mc("Which is the solution of $x^2 - 2x - 15 < 0$?", "$-3 < x < 5$", ["$x < -3$ or $x > 5$", "$-5 < x < 3$", "$x < -5$ or $x > 3$"],
         "Factorise: $(x + 3)(x - 5) < 0$, with roots $-3$ and $5$. The graph is a U-shaped parabola, so it is below the $x$-axis between the roots: $-3 < x < 5$. The region $x < -3$ or $x > 5$ is where the expression is positive.")
    assert sorted(sp.solve(x**2 - 2 * x - 15, x)) == [-3, 5]
    a.mc("$f(x) = 2x + 1$ and $g(x) = x^2$. Which is $fg(x)$?", "$2x^2 + 1$", ["$(2x + 1)^2$", "$4x^2 + 1$", "$2x^2 + 2x$"],
         "$fg(x)$ means apply $g$ first, then $f$: $f(x^2) = 2x^2 + 1$. $(2x + 1)^2$ is $gf(x)$, the composition in the other order.")
    a.long("Prove that the sum of any three consecutive integers is a multiple of 3.",
           [rubric3("Algebra", "No algebra.", "Uses numerical examples only, or one expression.", "Writes the integers as $n$, $n+1$, $n+2$ and adds to $3n + 3$."),
            rubric3("Conclusion", "Missing.", "States 'multiple of 3' without the factor.", "$3n + 3 = 3(n + 1)$, which is a multiple of 3 for any integer $n$.")],
           model="Let the integers be $n$, $n+1$ and $n+2$. Their sum is $3n + 3 = 3(n+1)$. Since $n+1$ is an integer, the sum is a multiple of 3.", math=True)
    b = p.section("p2", "Paper 2 (calculator)", 25, "scientific")
    r = sorted(sp.solve(2 * x**2 + 3 * x - 7, x), key=float)
    b.num("Solve $2x^2 + 3x - 7 = 0$. Give the positive solution to 2 decimal places.", round(float(r[1]), 2), tolerance=0.005,
          explanation=f"Quadratic formula: $x = \\frac{{-3 \\pm \\sqrt{{65}}}}{{4}}$, so $x \\approx {float(r[1]):.2f}$ or $x \\approx {float(r[0]):.2f}$.")
    ang = math.degrees(math.asin(8 * math.sin(math.radians(40)) / 11))
    b.num("In triangle ABC, $a = 11$ cm, $b = 8$ cm and angle $A = 40°$. Find angle $B$ to 1 decimal place.", round(ang, 1), tolerance=0.05,
          explanation=f"Sine rule: $\\sin B = \\frac{{8 \\sin 40°}}{{11}}$, so $B \\approx {ang:.1f}°$.")
    v = 1200 * 1.025**5
    b.num("£1200 is invested at 2.5% compound interest per year. Find its value after 5 years, to the nearest penny.", round(v, 2), tolerance=0.005,
          explanation=f"Each year the amount is multiplied by $1.025$, so after 5 years it is $1200 \\times 1.025^5 \\approx £{v:.2f}$. Simple interest ($5 \\times 2.5\\%$ of £1200) would give only £1350.")
    b.num("A cone has radius 5 cm and height 12 cm. Find its volume to 1 decimal place.", round(math.pi * 25 * 12 / 3, 1), tolerance=0.05, unit="cm³",
          explanation=f"$V = \\frac13\\pi r^2 h = \\frac13 \\times \\pi \\times 5^2 \\times 12 = 100\\pi \\approx {math.pi * 25 * 12 / 3:.1f}$ cm³. Use the perpendicular height (12 cm), not the slant height.")
    b.num("$y$ is inversely proportional to $x^2$. When $x = 2$, $y = 9$. Find $y$ when $x = 3$.", 4, explanation="$y = k/x^2$ with $k = 36$, so $y = 36/9 = 4$.")
    p.stimulus("hist", "| Time, $t$ (minutes) | Frequency |\n|---|---|\n| $0 < t \\le 10$ | 8 |\n| $10 < t \\le 15$ | 12 |\n| $15 < t \\le 30$ | 18 |\n| $30 < t \\le 60$ | 9 |", "Commute times")
    b.num("A histogram is drawn for the commute times. Find the frequency density of the $15 < t \\le 30$ class.", 18 / 15, stimulus="hist", explanation="Frequency density $=$ frequency $\\div$ class width $= 18 / 15 = 1.2$.")
    return p


def gcse_science():
    p = Pack("gcse/combined-science.en.json", "community.gcse.combined-science", "GCSE Combined Science: mixed practice", "Science", "GCSE Higher tier", "GCSE", "secondary",
             syllabus=GCSE_SCI, description="Biology, chemistry and physics content shared by the combined science (double award) courses. " + BOARDS,
             instructions="A calculator is allowed. Equations you need to recall are not given, as on the real papers.", tags=["biology", "chemistry", "physics", "required practicals"], prefix="gcsci")
    s = p.section("mix", "Biology, chemistry and physics", 25, "scientific")
    s.mc("Which part of a plant cell is the site of photosynthesis?", "Chloroplast", ["Mitochondrion", "Ribosome", "Vacuole"],
         "Chloroplasts contain chlorophyll, which absorbs the light energy used in photosynthesis. Mitochondria are where aerobic respiration happens, and ribosomes make proteins.")
    s.mc("Which blood vessels carry blood away from the heart?", "Arteries", ["Veins", "Capillaries", "Lymph vessels"],
         "Arteries carry blood away from the heart under high pressure, so they have thick muscular walls. Veins return blood to the heart, and capillaries exchange substances with the tissues.")
    s.mc("What type of cell division produces gametes?", "Meiosis", ["Mitosis", "Binary fission", "Budding"],
         "Meiosis halves the chromosome number and produces four genetically different cells, which is what gametes need. Mitosis makes genetically identical body cells for growth and repair.")
    s.mc("An atom has 11 protons and 12 neutrons. What is its mass number?", "23", ["11", "12", "1"],
         "The mass number is the number of protons plus neutrons: $11 + 12 = 23$. The atomic number, 11, counts the protons only.")
    s.num("Find the relative formula mass of CaCO₃ (Ca = 40, C = 12, O = 16).", 40 + 12 + 48,
          explanation=f"Add the relative atomic masses, counting three oxygen atoms: $40 + 12 + 3 \\times 16 = {40 + 12 + 48}$.")
    s.mc("Which ion makes a solution acidic?", "H⁺", ["OH⁻", "Na⁺", "Cl⁻"],
         "Acids release hydrogen ions, H⁺, in water, and the more H⁺ there is the lower the pH. Hydroxide ions, OH⁻, make a solution alkaline.")
    s.mc("Group 1 metals become more reactive down the group because the outer electron is", "further from the nucleus and more easily lost", ["closer to the nucleus", "in a full shell", "more strongly attracted"],
         "Going down the group, atoms have more electron shells, so the single outer electron is further from the nucleus and more shielded by inner electrons. It is attracted less strongly, so it is lost more easily in reactions.")
    s.num("A car of mass 900 kg travels at 20 m/s. Find its kinetic energy in kJ.", 0.5 * 900 * 400 / 1000, unit="kJ",
          explanation=f"$E_k = \\frac12 mv^2 = \\frac12 \\times 900 \\times 20^2 = 180\\,000$ J, which is ${0.5 * 900 * 400 / 1000:g}$ kJ. Remember to square the speed.")
    s.num("A 12 V supply drives a current of 0.5 A through a resistor. Find the resistance.", 24, unit="Ω",
          explanation="$V = IR$, so $R = \\frac{V}{I} = \\frac{12}{0.5} = 24$ Ω.")
    s.num("A kettle of power 2.2 kW is on for 3 minutes. How much energy does it transfer, in kJ?", 2.2 * 180, unit="kJ",
          explanation=f"$E = Pt$ with the time in seconds: 3 minutes is 180 s, so $E = 2.2 \\text{{ kW}} \\times 180 \\text{{ s}} = {2.2 * 180:g}$ kJ. Using $t = 3$ would give an answer 60 times too small.")
    s.mc("Which type of radiation is stopped by a sheet of paper?", "Alpha", ["Beta", "Gamma", "X-rays"],
         "Alpha particles are large and strongly ionising, so they lose their energy quickly and are absorbed by paper or a few centimetres of air. Beta needs a few millimetres of aluminium, and gamma rays are only reduced by thick lead or concrete.")
    s.long("Describe how you would investigate the effect of temperature on the rate of reaction between sodium thiosulfate and hydrochloric acid.",
           [rubric3("Method", "Unworkable.", "Some steps, missing timing or temperatures.", "Warm the thiosulfate to set temperatures, add acid, time how long until a cross under the flask disappears."),
            rubric3("Control variables", "None.", "One.", "Same volumes and concentrations of both solutions, same cross and flask."),
            rubric3("Results", "Missing.", "Records time only.", "Rate taken as $1/\\text{time}$; repeat each temperature and take a mean.")],
           model="Put a measured volume of sodium thiosulfate solution in a conical flask over a cross drawn on paper. Warm it in a water bath to a set temperature (for example 20, 30, 40, 50 °C). Add a fixed volume of hydrochloric acid, start a stopwatch and time how long until the cross can no longer be seen. Keep volumes, concentrations, the cross and the flask the same. Repeat each temperature three times, take a mean and calculate rate as 1/time.")
    return p


def a_maths():
    p = Pack("a-level/maths.en.json", "community.alevel.maths", "A-level Maths: pure, statistics and mechanics", "Mathematics", "A-level", "A-level", "secondary",
             syllabus=AL_MATHS, description="Pure (proof, algebra, calculus, trigonometry, exponentials), statistics (distributions, hypothesis testing) and mechanics (kinematics, forces, moments). " + BOARDS,
             instructions="A calculator is allowed on every paper. Use $g = 9.8$ m s⁻².", tags=["pure", "calculus", "statistics", "hypothesis testing", "mechanics"], prefix="alm")
    pu = p.section("pure", "Pure", 30, "scientific")
    pu.math("Differentiate $y = e^{3x}\\cos x$.", ["3e^{3x}\\cos x-e^{3x}\\sin x", "e^{3x}(3\\cos x-\\sin x)"], sp.diff(sp.exp(3 * x) * sp.cos(x), x),
            explanation="Product rule with $u = e^{3x}$ and $v = \\cos x$: $u' = 3e^{3x}$ by the chain rule and $v' = -\\sin x$, so $\\frac{dy}{dx} = 3e^{3x}\\cos x - e^{3x}\\sin x = e^{3x}(3\\cos x - \\sin x)$.")
    pu.math("Find $\\displaystyle\\int \\frac{2x}{x^2 + 1}\\,dx$. Omit the constant.", ["\\ln(x^2+1)"], sp.integrate(2 * x / (x**2 + 1), x),
            explanation="The numerator $2x$ is the derivative of the denominator $x^2 + 1$, and $\\int \\frac{f'(x)}{f(x)}\\,dx = \\ln|f(x)|$. Since $x^2 + 1 > 0$, the answer is $\\ln(x^2 + 1)$.")
    I = sp.integrate(x * sp.sin(x), (x, 0, sp.pi))
    pu.math("Evaluate $\\displaystyle\\int_0^{\\pi} x\\sin x\\,dx$ exactly.", ["\\pi"], I, variables=(),
            explanation="By parts with $u = x$ and $\\frac{dv}{dx} = \\sin x$: $\\int x\\sin x\\,dx = -x\\cos x + \\sin x$. Between the limits, $(-\\pi\\cos\\pi + \\sin\\pi) - (0 + 0) = \\pi$.")
    pu.num("A geometric series has first term 3 and common ratio $\\frac12$. Find the sum to infinity.", 6,
           explanation="$S_\\infty = \\frac{a}{1 - r} = \\frac{3}{1 - \\frac12} = 6$. The formula applies because $|r| < 1$.")
    pu.num("Solve $2^{x} = 20$, giving $x$ to 3 significant figures.", round(math.log(20, 2), 2), tolerance=0.005,
           explanation=f"Take logarithms of both sides: $x\\ln 2 = \\ln 20$, so $x = \\frac{{\\ln 20}}{{\\ln 2}} \\approx {math.log(20, 2):.3g}$.")
    pu.mc("Express $3\\sin\\theta + 4\\cos\\theta$ in the form $R\\sin(\\theta + \\alpha)$. What is $R$?", "$5$", ["$7$", "$1$", "$\\sqrt7$"],
          "Expanding gives $R\\cos\\alpha = 3$ and $R\\sin\\alpha = 4$. Squaring and adding, $R^2 = 3^2 + 4^2 = 25$, so $R = 5$. Adding the coefficients to get 7 ignores that they combine like perpendicular sides of a triangle.")
    pf = sp.apart(5 / ((x - 1) * (x + 4)))
    pu.math("Express $\\dfrac{5}{(x - 1)(x + 4)}$ in partial fractions.", ["\\frac{1}{x-1}-\\frac{1}{x+4}"], pf,
            explanation="Write $\\frac{5}{(x-1)(x+4)} = \\frac{A}{x-1} + \\frac{B}{x+4}$, so $5 = A(x + 4) + B(x - 1)$. Putting $x = 1$ gives $5 = 5A$, so $A = 1$; putting $x = -4$ gives $5 = -5B$, so $B = -1$.")
    pu.num("Use one step of the Newton-Raphson method on $f(x) = x^3 - 2x - 5$ starting from $x_0 = 2$. Give $x_1$ to 3 decimal places.", round(2 - (8 - 4 - 5) / (12 - 2), 3), tolerance=0.0005,
           explanation="$f(2) = -1$, $f'(2) = 10$, so $x_1 = 2 + 0.1 = 2.1$.")
    st = p.section("stats", "Statistics", 20, "scientific")
    from scipy.stats import binom, norm
    pr = binom.cdf(2, 20, 0.25)
    st.num("$X \\sim B(20, 0.25)$. Find $P(X \\le 2)$ to 4 decimal places.", round(pr, 4), tolerance=0.0001,
           explanation=f"$P(X \\le 2) = P(X = 0) + P(X = 1) + P(X = 2) = 0.75^{{20}} + 20(0.25)(0.75)^{{19}} + \\binom{{20}}{{2}}(0.25)^2(0.75)^{{18}} \\approx {pr:.4f}$. Include $X = 0$: $\\le 2$ means 0, 1 or 2.")
    crit = max(k for k in range(21) if binom.cdf(k, 20, 0.25) <= 0.05)
    st.num("A spinner is claimed to land on 'win' with probability 0.25. To test at the 5% level whether it lands on 'win' less often, it is spun 20 times. Find the largest value in the critical region (one-tailed, lower tail).", crit,
           explanation=f"$P(X \\le {crit}) = {binom.cdf(crit, 20, 0.25):.4f} \\le 0.05$ but $P(X \\le {crit + 1}) = {binom.cdf(crit + 1, 20, 0.25):.4f} > 0.05$.")
    pn = norm.cdf(55, 50, 4) - norm.cdf(45, 50, 4)
    st.num("$Y \\sim N(50, 4^2)$. Find $P(45 < Y < 55)$ to 4 decimal places.", round(pn, 4), tolerance=0.0002,
           explanation=f"The standard deviation is 4 (the variance is 16). Standardising, $P(45 < Y < 55) = P(-1.25 < Z < 1.25) = 2\\Phi(1.25) - 1 \\approx {pn:.4f}$.")
    st.mc("Large data sets are often sampled systematically. Which describes a systematic sample?", "Choosing every $k$th item from an ordered list after a random start",
          ["Choosing items so each subgroup is represented in proportion", "Asking whoever is available", "Numbering items and picking with random numbers"],
          "A systematic sample takes every $k$th item from an ordered list, starting at a randomly chosen point. Representing subgroups in proportion is stratified sampling, asking whoever is available is opportunity sampling, and picking with random numbers is simple random sampling.")
    me = p.section("mech", "Mechanics", 20, "scientific")
    s_ = 0 * 5 + 0.5 * 2 * 5**2
    me.num("A particle starts from rest and accelerates uniformly at 2 m s⁻² for 5 s. How far does it travel?", s_, unit="m",
           explanation=f"Use $s = ut + \\frac12 at^2$ with $u = 0$: $s = \\frac12 \\times 2 \\times 5^2 = {s_:g}$ m.")
    acc = (8 * 9.8 - 5 * 9.8) / (8 + 5)
    me.num("Particles of mass 8 kg and 5 kg hang on either side of a smooth pulley, connected by a light inextensible string. Find the acceleration, to 3 significant figures.", round(acc, 2), tolerance=0.01, unit="m s⁻²",
           explanation=f"$a = \\frac{{(8 - 5)g}}{{13}} \\approx {acc:.2f}$ m s⁻².")
    vt = sp.diff(t**3 - 6 * t**2 + 9 * t, t)
    ts = sorted(sp.solve(vt, t))
    me.mc("A particle moves with displacement $s = t^3 - 6t^2 + 9t$ metres. At which times is it instantaneously at rest?", "$t = 1$ and $t = 3$", ["$t = 0$ and $t = 3$", "$t = 2$ only", "$t = 1$ only"],
          "The particle is at rest when the velocity is zero: $v = \\frac{ds}{dt} = 3t^2 - 12t + 9 = 3(t - 1)(t - 3) = 0$, so $t = 1$ and $t = 3$. The times $t = 0$ and $t = 3$ are where the displacement, not the velocity, is zero.")
    assert ts == [1, 3]
    me.num("A uniform 4 m plank of mass 20 kg rests on supports at each end. A 30 kg child stands 1 m from the left end. Find the reaction at the left support, in newtons, to 3 significant figures.",
           (20 * 9.8 * 2 + 30 * 9.8 * 3) / 4, tolerance=0.6,
           explanation="Moments about the right end: $4R_L = 20g(2) + 30g(3)$, so $R_L = \\frac{130g}{4} \\approx 319$ N.")
    return p



def further():
    p = Pack("a-level/further-maths.en.json", "community.alevel.further-maths", "A-level Further Maths: core pure", "Mathematics", "A-level Further Mathematics", "A-level", "secondary",
             syllabus=AL_FM, description="Complex numbers, matrices, proof by induction, series, polar coordinates, hyperbolic functions and differential equations. " + BOARDS,
             instructions="A calculator is allowed, but give exact answers where you can.", tags=["complex numbers", "matrices", "induction", "polar", "hyperbolic", "differential equations"], prefix="alfm")
    s = p.section("cp", "Core pure", 35, "scientific")
    M = sp.Matrix([[2, 1], [5, 3]])
    s.num("Find the determinant of $\\begin{pmatrix}2 & 1\\\\5 & 3\\end{pmatrix}$.", int(M.det()),
          explanation=f"$\\det\\begin{{pmatrix}}a & b\\\\c & d\\end{{pmatrix}} = ad - bc = 2 \\times 3 - 1 \\times 5 = {int(M.det())}$.")
    s.mc("Find the inverse of $\\begin{pmatrix}2 & 1\\\\5 & 3\\end{pmatrix}$.", "$\\begin{pmatrix}3 & -1\\\\-5 & 2\\end{pmatrix}$",
         ["$\\begin{pmatrix}2 & -1\\\\-5 & 3\\end{pmatrix}$", "$\\begin{pmatrix}-3 & 1\\\\5 & -2\\end{pmatrix}$", "$\\begin{pmatrix}3 & 5\\\\1 & 2\\end{pmatrix}$"],
         "The inverse of $\\begin{pmatrix}a & b\\\\c & d\\end{pmatrix}$ is $\\frac{1}{ad - bc}\\begin{pmatrix}d & -b\\\\-c & a\\end{pmatrix}$. Here $ad - bc = 1$, so swap the 2 and 3 on the leading diagonal and change the signs of the 1 and 5.")
    assert M.inv() == sp.Matrix([[3, -1], [-5, 2]])
    s.mc("Which is $(1 + i)^8$?", "$16$", ["$-16$", "$16i$", "$256$"],
         "$(1 + i)^2 = 1 + 2i + i^2 = 2i$, so $(1 + i)^8 = (2i)^4 = 16i^4 = 16$. In modulus-argument form, $(\\sqrt2)^8 = 16$ and the argument $8 \\times \\frac{\\pi}{4} = 2\\pi$ points along the positive real axis.")
    assert sp.expand((1 + sp.I)**8) == 16
    s.mc("The roots of $z^3 = 8$ are", "$2,\\ 2e^{2\\pi i/3},\\ 2e^{-2\\pi i/3}$", ["$2$ only", "$2, -2, 2i$", "$2,\\ 2e^{\\pi i/3},\\ 2e^{-\\pi i/3}$"],
         "Write $8 = 8e^{2k\\pi i}$, so $z = 2e^{2k\\pi i/3}$ for $k = 0, 1, -1$: three roots of modulus 2, spaced $\\frac{2\\pi}{3}$ apart. Arguments of $\\pm\\frac{\\pi}{3}$ give cube roots of $-8$, not $8$.")
    r = sp.symbols("r", integer=True, positive=True); nn = sp.symbols("n", integer=True, positive=True)
    tot = sp.factor(sp.summation(r * (r + 2), (r, 1, nn)))
    s.math("Find $\\displaystyle\\sum_{r=1}^{n} r(r+2)$ in terms of $n$, fully factorised.", ["\\frac{n(n+1)(2n+7)}{6}"], tot, variables=("n",),
           explanation="Split the sum: $\\sum r^2 + 2\\sum r = \\frac{n(n+1)(2n+1)}{6} + n(n+1)$. Take out the common factor $\\frac{n(n+1)}{6}$: $\\frac{n(n+1)}{6}(2n + 1 + 6) = \\frac{n(n+1)(2n+7)}{6}$.")
    s.math("Find $\\dfrac{d}{dx}\\left(\\sinh 2x\\right)$.", ["2\\cosh(2x)", "2\\cosh 2x"], sp.diff(sp.sinh(2 * x), x),
           explanation="$\\frac{d}{dx}\\sinh u = \\cosh u \\cdot \\frac{du}{dx}$, so by the chain rule with $u = 2x$ the derivative is $2\\cosh 2x$.")
    th = sp.symbols("theta")
    area = sp.integrate(sp.Rational(1, 2) * (2 * (1 + sp.cos(th)))**2, (th, 0, 2 * sp.pi))
    s.math("Find the area enclosed by the polar curve $r = 2(1 + \\cos\\theta)$, $0 \\le \\theta < 2\\pi$, exactly.", ["6\\pi"], area, variables=(),
           explanation="Area $= \\frac12\\int_0^{2\\pi} r^2\\,d\\theta = 2\\int_0^{2\\pi} (1 + 2\\cos\\theta + \\cos^2\\theta)\\,d\\theta$. Over a full turn, $\\int \\cos\\theta\\,d\\theta = 0$ and $\\int \\cos^2\\theta\\,d\\theta = \\pi$, so the area is $2(2\\pi + 0 + \\pi) = 6\\pi$.")
    y = sp.Function("y")
    gen = sp.dsolve(y(x).diff(x, 2) + 4 * y(x), y(x))
    s.mc("What is the general solution of $y'' + 4y = 0$?", "$y = A\\cos 2x + B\\sin 2x$", ["$y = Ae^{2x} + Be^{-2x}$", "$y = (A + Bx)e^{2x}$", "$y = A\\cos 4x + B\\sin 4x$"],
         "The auxiliary equation $m^2 + 4 = 0$ has roots $m = \\pm 2i$, so $y = A\\cos 2x + B\\sin 2x$. Real roots $\\pm 2$, giving $Ae^{2x} + Be^{-2x}$, would come from $y'' - 4y = 0$.")
    assert "cos(2*x)" in str(gen.rhs)
    s.math("Find $\\displaystyle\\int_0^{1} \\frac{1}{\\sqrt{4 - x^2}}\\,dx$ exactly.", ["\\frac{\\pi}{6}"], sp.integrate(1 / sp.sqrt(4 - x**2), (x, 0, 1)), variables=(),
           explanation="$\\int \\frac{1}{\\sqrt{a^2 - x^2}}\\,dx = \\arcsin\\frac{x}{a}$, here with $a = 2$. So the value is $\\arcsin\\frac12 - \\arcsin 0 = \\frac{\\pi}{6}$.")
    return p


def a_physics():
    p = Pack("a-level/physics.en.json", "community.alevel.physics", "A-level Physics: mixed practice", "Physics", "A-level", "A-level", "secondary",
             syllabus=AL_SCI, description="Mechanics, materials, electricity, waves, fields, thermal and nuclear physics. " + BOARDS,
             instructions="A calculator and the data given in the Reference panel are allowed.", tags=["mechanics", "electricity", "waves", "fields", "thermal", "nuclear"], prefix="alph")
    ref = "$g = 9.81$ N kg⁻¹, $\\ e = 1.60\\times10^{-19}$ C, $\\ h = 6.63\\times10^{-34}$ J s, $\\ c = 3.00\\times10^8$ m s⁻¹, $\\ \\varepsilon_0 = 8.85\\times10^{-12}$ F m⁻¹, $\\ R = 8.31$ J mol⁻¹ K⁻¹"
    s = p.section("mix", "Mixed", 30, "scientific", reference=ref)
    s.num("A wire of length 2.0 m and cross-sectional area $1.0\\times10^{-6}$ m² has resistance 0.034 Ω. Find its resistivity in units of $10^{-8}$ Ω m.", 0.034 * 1e-6 / 2.0 / 1e-8, tolerance=0.01,
          explanation=f"$\\rho = \\frac{{RA}}{{L}} = \\frac{{0.034 \\times 1.0\\times10^{{-6}}}}{{2.0}} = {0.034 * 1e-6 / 2.0 / 1e-8:.2g}\\times10^{{-8}}$ Ω m.")
    s.num("Two 6.0 Ω resistors in parallel are connected in series with a 3.0 Ω resistor. Find the total resistance.", 3 + 3, unit="Ω",
          explanation="In parallel, $\\frac{1}{R} = \\frac{1}{6.0} + \\frac{1}{6.0}$, so $R = 3.0$ Ω (two equal resistors give half of one). Adding the 3.0 Ω in series gives $6.0$ Ω.")
    s.num("A capacitor of 470 µF is charged to 12 V. Find the energy stored, in mJ, to 3 significant figures.", round(0.5 * 470e-6 * 144 * 1000, 1), tolerance=0.1, unit="mJ",
          explanation=f"$E = \\frac12 CV^2 = \\frac12 \\times 470\\times10^{{-6}} \\times 12^2 \\approx {0.5 * 470e-6 * 144:.4f}$ J, which is ${0.5 * 470e-6 * 144 * 1000:.1f}$ mJ.")
    tau = 470e-6 * 10e3
    s.num("The same capacitor discharges through a 10 kΩ resistor. Find the time constant.", round(tau, 2), tolerance=0.01, unit="s",
          explanation=f"$\\tau = RC = 10\\times10^3 \\times 470\\times10^{{-6}} = {tau:.2g}$ s. Convert kΩ to Ω and µF to F first.")
    s.num("A stationary wave on a string of length 1.2 m has three loops. Find the wavelength.", 0.8, unit="m",
          explanation="Each loop is half a wavelength, so $3 \\times \\frac{\\lambda}{2} = 1.2$ m and $\\lambda = 0.8$ m.")
    th = math.degrees(math.asin(2 * 589e-9 * 300e3))
    s.num("Light of wavelength 589 nm falls on a grating with 300 lines per mm. Find the angle of the second-order maximum, in degrees to 1 decimal place.", round(th, 1), tolerance=0.1,
          explanation=f"$d = 1/300\\,000$ m; $\\sin\\theta = 2\\lambda/d$, so $\\theta \\approx {th:.1f}°$.")
    v = math.sqrt(2 * 1.6e-19 * 1000 / 9.11e-31)
    s.num("An electron ($m = 9.11\\times10^{-31}$ kg) is accelerated from rest through 1000 V. Find its speed in units of $10^7$ m s⁻¹, to 3 significant figures.", round(v / 1e7, 2), tolerance=0.01,
          explanation=f"The work done by the field becomes kinetic energy: $eV = \\frac12 mv^2$, so $v = \\sqrt{{\\frac{{2eV}}{{m}}}} = \\sqrt{{\\frac{{2 \\times 1.60\\times10^{{-19}} \\times 1000}}{{9.11\\times10^{{-31}}}}}} \\approx {v / 1e7:.2f}\\times10^7$ m s⁻¹.")
    s.num("Find the internal energy change when 2.0 mol of ideal monatomic gas is heated by 50 K ($\\Delta U = \\frac32 nR\\Delta T$), in joules to 3 significant figures.", 1.5 * 2 * 8.31 * 50, tolerance=4, unit="J",
          explanation=f"Only the temperature change matters: $\\Delta U = \\frac32 nR\\Delta T = 1.5 \\times 2.0 \\times 8.31 \\times 50 = {1.5 * 2 * 8.31 * 50:g}$ J, which is 1250 J to 3 significant figures.")
    s.mc("The gravitational field strength at a distance $2R$ from the centre of a planet of radius $R$ is", "one quarter of the surface value", ["half the surface value", "the same as at the surface", "one eighth of the surface value"],
         "Outside the planet $g = \\frac{GM}{r^2}$, an inverse-square law, so doubling $r$ from $R$ to $2R$ divides $g$ by $2^2 = 4$. Half would be right only if $g$ fell as $\\frac{1}{r}$.")
    lam = math.log(2) / (5730 * 365.25 * 24 * 3600)
    s.num("Carbon-14 has a half-life of 5730 years. Find its decay constant in units of $10^{-12}$ s⁻¹, to 3 significant figures.", round(lam / 1e-12, 2), tolerance=0.01,
          explanation=f"$\\lambda = \\frac{{\\ln 2}}{{t_{{1/2}}}}$ with the half-life in seconds: $5730 \\times 365.25 \\times 24 \\times 3600 \\approx 1.81\\times10^{{11}}$ s, so $\\lambda \\approx {lam / 1e-12:.3g}\\times10^{{-12}}$ s⁻¹.")
    return p


def a_chemistry():
    p = Pack("a-level/chemistry.en.json", "community.alevel.chemistry", "A-level Chemistry: mixed practice", "Chemistry", "A-level", "A-level", "secondary",
             syllabus=AL_SCI, description="Physical, inorganic and organic chemistry: amount of substance, energetics, kinetics, equilibria, acids, redox, transition metals and reaction mechanisms. " + BOARDS,
             instructions="A calculator is allowed. Use $R = 8.31$ J mol⁻¹ K⁻¹ and $K_w = 1.00\\times10^{-14}$ mol² dm⁻⁶.", tags=["moles", "equilibria", "acids", "kinetics", "organic mechanisms"], prefix="alch")
    s = p.section("mix", "Mixed", 30, "scientific")
    n = 101000 * 2.40e-3 / (8.31 * 298)
    s.num("Find the amount of gas in 2.40 dm³ at 101 kPa and 298 K. Give 3 significant figures.", round(n, 4), tolerance=0.0005, unit="mol",
          explanation=f"Use $pV = nRT$ in SI units, with $V = 2.40\\times10^{{-3}}$ m³: $n = \\frac{{101\\,000 \\times 2.40\\times10^{{-3}}}}{{8.31 \\times 298}} \\approx {n:.3g}$ mol. Leaving the volume in dm³ would give an answer 1000 times too big.")
    s.num("Find the pH of 0.025 mol dm⁻³ NaOH at 298 K. Give 2 decimal places.", round(14 + math.log10(0.025), 2), tolerance=0.01,
          explanation=f"NaOH is a strong base, so $[\\text{{OH}}^-] = 0.025$ and $[\\text{{H}}^+] = \\frac{{K_w}}{{0.025}} = 4.0\\times10^{{-13}}$ mol dm⁻³. Then pH $= -\\log_{{10}}(4.0\\times10^{{-13}}) \\approx {14 + math.log10(0.025):.2f}$.")
    ka = 10**-4.76
    h = math.sqrt(ka * 0.20)
    s.num("Ethanoic acid has $pK_a = 4.76$. Find the pH of 0.20 mol dm⁻³ ethanoic acid. Give 2 decimal places.", round(-math.log10(h), 2), tolerance=0.02,
          explanation=f"For a weak acid, $[\\text{{H}}^+] \\approx \\sqrt{{K_a c}} = \\sqrt{{10^{{-4.76}} \\times 0.20}} \\approx {h * 1000:.2f}\\times10^{{-3}}$ mol dm⁻³, so pH $\\approx {-math.log10(h):.2f}$. Treating it as fully dissociated would wrongly give pH $0.70$.")
    kc = (0.80**2) / (0.20 * 0.40)
    s.num("For $\\text{H}_2 + \\text{I}_2 \\rightleftharpoons 2\\text{HI}$ at equilibrium, $[\\text{H}_2] = 0.20$, $[\\text{I}_2] = 0.40$ and $[\\text{HI}] = 0.80$ mol dm⁻³. Find $K_c$.", kc, tolerance=0.01,
          explanation=f"$K_c = \\frac{{[\\text{{HI}}]^2}}{{[\\text{{H}}_2][\\text{{I}}_2]}} = \\frac{{0.80^2}}{{0.20 \\times 0.40}} = \\frac{{0.64}}{{0.08}} = {kc:g}$. The HI concentration is squared because its coefficient in the equation is 2.")
    dg = 178 - 298 * 0.161
    s.num("For $\\text{CaCO}_3 \\to \\text{CaO} + \\text{CO}_2$, $\\Delta H = +178$ kJ mol⁻¹ and $\\Delta S = +161$ J K⁻¹ mol⁻¹. Find the minimum temperature for feasibility, in K to 3 significant figures.", round(178 / 0.161, -1), tolerance=5, unit="K",
          explanation=f"Feasible when $\\Delta G \\le 0$: $T \\ge \\Delta H / \\Delta S = 178\\,000 / 161 \\approx {178000 / 161:.0f}$ K. (At 298 K $\\Delta G \\approx {dg:.1f}$ kJ mol⁻¹, not feasible.)")
    s.mc("What is the mechanism for the reaction of bromoethane with aqueous hydroxide ions?", "Nucleophilic substitution", ["Electrophilic addition", "Free-radical substitution", "Electrophilic substitution"],
         "The hydroxide ion is a nucleophile: its lone pair attacks the $\\delta+$ carbon bonded to bromine, and the bromide ion leaves, so OH replaces Br. Addition needs a C=C double bond, which bromoethane does not have.")
    s.mc("What is the mechanism for the reaction of ethene with bromine?", "Electrophilic addition", ["Nucleophilic substitution", "Nucleophilic addition", "Elimination"],
         "The electron-rich C=C double bond polarises the bromine molecule, and the $\\delta+$ bromine atom acts as an electrophile. Both bromine atoms add across the double bond to give 1,2-dibromoethane; ethene has no leaving group, so substitution cannot happen.")
    s.mc("Which reagent distinguishes an aldehyde from a ketone?", "Tollens' reagent", ["Bromine water", "Sodium hydrogencarbonate", "Universal indicator"],
         "Aldehydes are easily oxidised, so they reduce Tollens' reagent and form a silver mirror; ketones are not oxidised and give no change. Bromine water tests for C=C, and sodium hydrogencarbonate fizzes with carboxylic acids.")
    s.mc("What is the shape of the $[\\text{CuCl}_4]^{2-}$ complex ion?", "Tetrahedral", ["Octahedral", "Square pyramidal", "Linear"],
         "Chloride ions are large, so only four fit around the Cu²⁺ ion, and four ligands arrange themselves tetrahedrally. Smaller ligands such as water give six-coordinate octahedral complexes like $[\\text{Cu(H}_2\\text{O)}_6]^{2+}$.")
    s.mc("A reaction's rate triples when [A] triples, with everything else constant. The order with respect to A is", "1", ["0", "2", "3"],
         "If rate $\\propto [\\text{A}]^n$, tripling [A] multiplies the rate by $3^n$. The rate triples, so $3^n = 3$ and $n = 1$; second order would make the rate nine times faster.")
    return p


def build():
    return [gcse_foundation(), gcse_higher(), gcse_science(), a_maths(), further(), a_physics(), a_chemistry()]
