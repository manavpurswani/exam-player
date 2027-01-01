"""AP sciences: Physics 1, Physics C: Mechanics, Chemistry, Biology. Original questions, answers computed."""
import math

import sympy as sp

from packlib import Pack, rubric3

CB = "College Board"
G = 9.8
CED = "https://apcentral.collegeboard.org/media/pdf/"


def physics1():
    p = Pack(
        "ap/physics-1.en.json", "community.ap.physics-1", "AP Physics 1: mechanics and fluids", "Physics", "AP Physics 1 (algebra-based)", "AP", "secondary",
        syllabus={"body": CB, "name": "AP Physics 1: Algebra-Based Course and Exam Description", "version": "2024-25 redesign, with May 2027 exam updates", "url": CED + "ap-physics-1-course-and-exam-description.pdf"},
        description="Kinematics, forces, energy, momentum, rotation, oscillations and fluids (fluids joined the course in the 2024-25 redesign).",
        instructions="Use $g = 9.8$ m/s². A calculator is allowed throughout, as on the exam. Round to three significant figures unless asked otherwise.",
        tags=["kinematics", "forces", "energy", "momentum", "rotation", "fluids"], prefix="p1",
    )
    ref = "$g = 9.8$ m/s²\n\n$v = v_0 + at$, $\\quad x = x_0 + v_0t + \\tfrac12at^2$\n\n$F_{net} = ma$, $\\quad f_k = \\mu_k N$, $\\quad a_c = v^2/r$\n\n$K = \\tfrac12mv^2$, $\\quad U_s = \\tfrac12kx^2$, $\\quad p = mv$\n\n$\\tau = rF\\sin\\theta$, $\\quad T_p = 2\\pi\\sqrt{L/g}$\n\n$\\rho = m/V$, $\\quad F_b = \\rho V g$, $\\quad A_1v_1 = A_2v_2$"
    s = p.section("mcq", "Multiple choice and numeric", 40, "scientific", reference=ref)
    s.num("A car speeds up uniformly from rest to 24 m/s in 6.0 s. How far does it travel in that time?", 72, tolerance=0.5, unit="m",
          explanation="Average velocity is 12 m/s for 6.0 s: $12 \\times 6 = 72$ m.")
    tf = math.sqrt(2 * 20 / G)
    s.num("A ball is thrown horizontally at 12 m/s from the top of a 20 m cliff. How far from the base does it land?", round(12 * tf, 1), tolerance=0.2, unit="m",
          explanation=f"Fall time $t = \\sqrt{{2h/g}} = {tf:.3f}$ s, so the horizontal distance is $12t \\approx {12 * tf:.1f}$ m.")
    a3 = (30 - 0.20 * 5 * G) / 5
    s.num("A 5.0 kg block is pulled across a level floor by a 30 N horizontal force. The coefficient of kinetic friction is 0.20. Find its acceleration.", round(a3, 2), tolerance=0.03, unit="m/s²",
          explanation=f"Friction $= 0.20 \\times 5.0 \\times 9.8 = 9.8$ N, so $a = (30 - 9.8)/5.0 \\approx {a3:.2f}$ m/s².")
    s.mc("A person stands on a scale in an elevator that is moving **upward at constant speed**. How does the scale reading compare with their weight?",
         "Equal to their weight", ["Greater than their weight", "Less than their weight", "Zero"],
         "Constant velocity means zero acceleration, so the net force is zero and the normal force equals the weight.")
    ke_lost = 0.5 * 2 * 3**2 - 0.5 * 3 * 2**2
    s.num("A 2.0 kg cart moving at 3.0 m/s hits a 1.0 kg cart at rest and they stick together. How much kinetic energy is lost?", ke_lost, tolerance=0.05, unit="J",
          explanation="Momentum: $6 = 3v$, so $v = 2.0$ m/s. $K$ goes from $9.0$ J to $6.0$ J: $3.0$ J is lost.")
    v6 = math.sqrt(200 * 0.10**2 / 0.050)
    s.num("A spring with $k = 200$ N/m is compressed 0.10 m and launches a 0.050 kg ball on a frictionless level surface. Find the ball's speed.", round(v6, 2), tolerance=0.03, unit="m/s",
          explanation=f"$\\tfrac12kx^2 = \\tfrac12mv^2$ gives $v = \\sqrt{{kx^2/m}} = \\sqrt{{40}} \\approx {v6:.2f}$ m/s.")
    s.num("A 1200 kg car rounds a flat curve of radius 50 m at 15 m/s. What friction force must the road provide?", 1200 * 15**2 / 50, tolerance=10, unit="N",
          explanation="$F = mv^2/r = 1200 \\times 225 / 50 = 5400$ N.")
    s.num("A light rod balances on a pivot. A 2.0 kg mass hangs 0.30 m to the left of the pivot. How far to the right must a 3.0 kg mass hang to balance it?", 0.20, tolerance=0.005, unit="m",
          explanation="Torques balance: $2.0 \\times 0.30 = 3.0 \\times d$, so $d = 0.20$ m.")
    s.mc("A solid disk and a hoop of equal mass and radius are released together from rest at the top of the same ramp and roll without slipping. Which reaches the bottom first?",
         "The disk", ["The hoop", "They arrive together", "It depends on their mass"],
         "The disk has the smaller rotational inertia ($\\tfrac12MR^2$ against $MR^2$), so less of its energy goes into spinning and it moves faster.")
    s.mc("A simple pendulum's length is made four times longer. What happens to its period?", "It doubles", ["It quadruples", "It halves", "It stays the same"],
         "$T = 2\\pi\\sqrt{L/g}$, so $T$ scales with $\\sqrt{L}$: $\\sqrt4 = 2$.")
    s.num("A wooden block floats in fresh water ($\\rho = 1000$ kg/m³) with 60% of its volume under the surface. What is the block's density?", 600, tolerance=1, unit="kg/m³",
          explanation="Floating: weight = buoyant force, so $\\rho_{block}V = \\rho_{water}(0.60V)$.")
    s.num("Water flows at 2.0 m/s through a pipe with cross-section 4.0 cm². The pipe narrows to 1.0 cm². What is the speed in the narrow part?", 8.0, tolerance=0.05, unit="m/s",
          explanation="Continuity: $A_1v_1 = A_2v_2$, so $v_2 = 4.0 \\times 2.0 / 1.0 = 8.0$ m/s.")
    w = p.section("frq", "Free response: experimental design", 15, "scientific")
    w.long(
        "You have a wooden block, a long board that can be set level, a spring scale, a set of masses that can be stacked on the block, and a balance.\n\n**(a)** Describe an experiment to find the coefficient of kinetic friction between the block and the board. Say what you measure and how.\n\n**(b)** Explain how you would use a graph of your data to find the coefficient.\n\n**(c)** Name one source of error and its effect on your result.",
        [
            rubric3("(a) Procedure", "No usable method.", "Measures a force but doesn't keep the speed constant or vary the normal force.", "Pulls the block at constant speed with the spring scale, reads the force, repeats with added masses, and measures each total mass on the balance."),
            rubric3("(b) Analysis", "No graph or wrong axes.", "Plots force against mass without explaining the slope.", "Plots friction force against normal force $mg$; the slope of the best-fit line is $\\mu_k$."),
            rubric3("(c) Error", "Missing or irrelevant.", "Names a source but not its effect.", "Names a real source and its direction, e.g. speeding up during the pull makes the reading exceed friction, so $\\mu_k$ comes out too high."),
        ],
        model="**(a)** Set the board level. Weigh the block with the balance. Pull it with the spring scale held horizontal so it slides at a steady speed, and read the force. Add masses in steps, weighing each time, and repeat several pulls per load.\n\n**(b)** At constant speed the pull equals kinetic friction. Plot friction force (y) against normal force $N = mg$ (x). The points should lie on a line through the origin; its slope is $\\mu_k$.\n\n**(c)** If the block speeds up during a pull, the scale reads more than the friction force, so the calculated $\\mu_k$ comes out too high. Any well-argued source and its effect earns the marks.",
    )
    return p


def physics_c_mech():
    p = Pack(
        "ap/physics-c-mechanics.en.json", "community.ap.physics-c-mechanics", "AP Physics C: Mechanics", "Physics", "AP Physics C: Mechanics (calculus-based)", "AP", "secondary",
        syllabus={"body": CB, "name": "AP Physics C: Mechanics Course and Exam Description", "version": "2024-25 redesign, with May 2027 exam updates", "url": CED + "ap-physics-c-mechanics-course-and-exam-description.pdf"},
        description="Calculus-based kinematics, work and energy, momentum and impulse, rotation, oscillations and gravitation.",
        instructions="Use $g = 9.8$ m/s². A calculator is allowed. Equation answers use the variables named in the question.",
        tags=["calculus", "mechanics", "rotation", "gravitation", "oscillations"], prefix="pcm",
    )
    tt, xx, L, b, m, v0 = sp.symbols("t x L b m v_0", positive=True)
    s = p.section("mcq", "Multiple choice and numeric", 35, "graphing")
    pos = 4 * tt**3 - 2 * tt
    acc = sp.diff(pos, tt, 2).subs(tt, 3)
    s.num("A particle's position is $x(t) = 4t^3 - 2t$ (meters, seconds). Find its acceleration at $t = 3$ s.", int(acc), unit="m/s²", explanation="$a = x''(t) = 24t = 72$ m/s².")
    s.num("A force $F(x) = 3x^2$ N acts along the $x$-axis. How much work does it do moving an object from $x = 0$ to $x = 2$ m?", int(sp.integrate(3 * xx**2, (xx, 0, 2))), unit="J",
          explanation="$W = \\int_0^2 3x^2\\,dx = 8$ J.")
    s.mc("An object falls from rest with air resistance $F = -bv$. What is its terminal speed?", "$\\dfrac{mg}{b}$", ["$\\dfrac{b}{mg}$", "$\\sqrt{\\dfrac{mg}{b}}$", "$\\dfrac{mg}{2b}$"],
         "At terminal speed the net force is zero: $mg = bv$.")
    s.mc("What is the moment of inertia of a thin uniform rod of mass $M$ and length $L$ about an axis through one end, perpendicular to the rod?",
         "$\\tfrac13ML^2$", ["$\\tfrac1{12}ML^2$", "$\\tfrac12ML^2$", "$ML^2$"], "$\\int_0^L \\frac{M}{L}x^2\\,dx = \\frac13ML^2$.")
    assert sp.integrate(sp.Symbol("M") / L * xx**2, (xx, 0, L)) == sp.Symbol("M") * L**2 / 3
    alpha = (2.0 * G * 0.6) / (2.0 * 1.2**2 / 3)
    s.num("A uniform 2.0 kg rod, 1.2 m long, is pivoted at one end and released from rest in a horizontal position. Find its angular acceleration at the moment of release.", round(alpha, 2), tolerance=0.05, unit="rad/s²",
          explanation=f"$\\tau = mg\\frac{{L}}{{2}}$, $I = \\frac13mL^2$, so $\\alpha = \\frac{{3g}}{{2L}} \\approx {alpha:.2f}$ rad/s².")
    s.num("A spinning skater pulls in her arms, reducing her moment of inertia from 4.0 to 1.6 kg·m². She was spinning at 2.0 rad/s. Find her new angular speed.", 5.0, tolerance=0.02, unit="rad/s",
          explanation="Angular momentum is conserved: $4.0 \\times 2.0 = 1.6\\,\\omega$, so $\\omega = 5.0$ rad/s.")
    s.mc("A satellite's circular orbit radius is made 4 times larger. By what factor does its period change?", "8", ["4", "2", "16"],
         "Kepler's third law: $T^2 \\propto r^3$, so $T \\propto r^{3/2} = 4^{3/2} = 8$.")
    s.mc("Which is the escape speed from the surface of a planet of mass $M$ and radius $R$?", "$\\sqrt{\\dfrac{2GM}{R}}$", ["$\\sqrt{\\dfrac{GM}{R}}$", "$\\dfrac{2GM}{R}$", "$\\sqrt{\\dfrac{GM}{2R}}$"],
         "Set $\\tfrac12mv^2 - \\frac{GMm}{R} = 0$.")
    T = 2 * math.pi * math.sqrt(0.50 / 50)
    s.num("A 0.50 kg mass on a spring with $k = 50$ N/m oscillates. Find the period. Round to three decimal places.", round(T, 3), tolerance=0.002, unit="s",
          explanation=f"$T = 2\\pi\\sqrt{{m/k}} = 2\\pi(0.1) \\approx {T:.3f}$ s.")
    k = sp.symbols("k", positive=True)
    xcm = sp.integrate(k * xx**2, (xx, 0, L)) / sp.integrate(k * xx, (xx, 0, L))
    s.math("A rod of length $L$ lies along the $x$-axis from $0$ to $L$. Its linear density is $\\lambda = kx$. Find the position of its center of mass in terms of $L$.",
           ["\\frac{2L}{3}", "\\frac{2}{3}L"], xcm, variables=("L",), explanation="$x_{cm} = \\frac{\\int_0^L kx^2\\,dx}{\\int_0^L kx\\,dx} = \\frac{L^3/3}{L^2/2} = \\frac{2L}{3}$.")
    s.num("A force $F(t) = 6t$ N acts on an object from $t = 0$ to $t = 2$ s. What impulse does it deliver?", int(sp.integrate(6 * tt, (tt, 0, 2))), unit="N·s",
          explanation="$J = \\int_0^2 6t\\,dt = 12$ N·s.")
    w = p.section("frq", "Free response", 15, "graphing")
    sol = sp.dsolve(sp.Eq(m * sp.Function("v")(tt).diff(tt), -b * sp.Function("v")(tt)), ics={sp.Function("v")(0): v0})
    assert sp.simplify(sol.rhs - v0 * sp.exp(-b * tt / m)) == 0
    w.long(
        "A boat of mass $m$ coasts with its engine off. Water exerts a resistive force $F = -bv$. At $t = 0$ its speed is $v_0$.\n\n**(a)** Write the differential equation for $v(t)$.\n\n**(b)** Solve it to find $v(t)$.\n\n**(c)** Find the total distance the boat travels before it stops.",
        [
            rubric3("(a) Equation", "Missing or wrong sign.", "Correct idea, missing mass or sign slip.", "$m\\frac{dv}{dt} = -bv$."),
            rubric3("(b) Solution", "No valid method.", "Separates variables but errors in integrating or the constant.", "$v(t) = v_0e^{-bt/m}$."),
            rubric3("(c) Distance", "Missing.", "Sets up $\\int_0^\\infty v\\,dt$ but doesn't finish.", "$\\int_0^\\infty v_0e^{-bt/m}dt = \\frac{mv_0}{b}$."),
        ],
        model="**(a)** Newton's second law: $m\\dfrac{dv}{dt} = -bv$.\n\n**(b)** $\\dfrac{dv}{v} = -\\dfrac{b}{m}dt$, so $\\ln v = -\\dfrac{b}{m}t + C$; with $v(0) = v_0$, $v(t) = v_0e^{-bt/m}$.\n\n**(c)** $x = \\int_0^\\infty v_0e^{-bt/m}\\,dt = \\dfrac{mv_0}{b}$. The speed never quite reaches zero, but the distance is finite.",
        math=True,
    )
    assert sp.integrate(v0 * sp.exp(-b * tt / m), (tt, 0, sp.oo)) == m * v0 / b
    return p


def chemistry():
    p = Pack(
        "ap/chemistry.en.json", "community.ap.chemistry", "AP Chemistry: mixed practice", "Chemistry", "AP Chemistry", "AP", "secondary",
        syllabus={"body": CB, "name": "AP Chemistry Course and Exam Description", "version": "effective fall 2024", "url": CED + "ap-chemistry-course-and-exam-description.pdf"},
        description="Stoichiometry, gases, bonding and intermolecular forces, kinetics, equilibrium, acids and bases, thermodynamics and electrochemistry.",
        instructions="A scientific calculator and a short data sheet are available. Use molar masses H = 1.008, C = 12.01, O = 16.00 g/mol.",
        tags=["stoichiometry", "gases", "equilibrium", "acids and bases", "kinetics", "thermodynamics", "electrochemistry"], prefix="ch",
    )
    ref = "$R = 0.08206$ L·atm/(mol·K) $= 8.314$ J/(mol·K)\n\n$PV = nRT$, $\\quad \\Delta G = \\Delta H - T\\Delta S$\n\n$\\text{pH} = -\\log[\\text{H}^+]$, $\\quad t_{1/2} = \\dfrac{0.693}{k}$ (first order)\n\n$E^\\circ_{cell} = E^\\circ_{cathode} - E^\\circ_{anode}$\n\n| Half-reaction | $E^\\circ$ (V) |\n|---|---|\n| $\\text{Cu}^{2+} + 2e^- \\to \\text{Cu}$ | $+0.34$ |\n| $\\text{Zn}^{2+} + 2e^- \\to \\text{Zn}$ | $-0.76$ |"
    s = p.section("mcq", "Multiple choice and numeric", 40, "scientific", reference=ref)
    MH2O = 2 * 1.008 + 16.00
    s.num("How many moles of water are in 9.00 g of water? Give three significant figures.", round(9.00 / MH2O, 3), tolerance=0.002, unit="mol",
          explanation=f"$M = 18.02$ g/mol, so $9.00 / 18.02 = {9 / MH2O:.3f}$ mol.")
    nH2, nO2 = 4.0 / (2 * 1.008), 16.0 / 32.00
    water = min(nH2, 2 * nO2) * MH2O
    assert 2 * nO2 < nH2
    s.num("4.0 g of H₂ reacts with 16.0 g of O₂: $2\\text{H}_2 + \\text{O}_2 \\to 2\\text{H}_2\\text{O}$. What mass of water can form?", round(water, 1), tolerance=0.2, unit="g",
          explanation=f"H₂: {nH2:.2f} mol; O₂: 0.500 mol, which needs only 1.00 mol H₂. O₂ limits, giving 1.00 mol water $= {water:.1f}$ g.")
    P = 2.00 * 0.08206 * 300 / 10.0
    s.num("2.00 mol of an ideal gas is held at 300 K in a 10.0 L container. Find its pressure.", round(P, 2), tolerance=0.02, unit="atm",
          explanation=f"$P = nRT/V = {P:.2f}$ atm.")
    s.num("What is the pH of 0.010 M HCl?", 2.0, tolerance=0.01, explanation="A strong acid ionizes completely: $[\\text{H}^+] = 10^{-2}$.")
    h = math.sqrt(1.8e-5 * 0.10)
    s.num("Find the pH of 0.10 M acetic acid ($K_a = 1.8\\times10^{-5}$). Give two decimal places.", round(-math.log10(h), 2), tolerance=0.02,
          explanation=f"$[\\text{{H}}^+] \\approx \\sqrt{{K_a C}} = {h:.2e}$ M, pH $\\approx {-math.log10(h):.2f}$.")
    s.mc("A buffer contains equal concentrations of acetic acid and sodium acetate ($pK_a = 4.74$). What is its pH?", "4.74", ["7.00", "2.37", "9.26"],
         "Henderson-Hasselbalch: $\\text{pH} = pK_a + \\log\\frac{[A^-]}{[HA]} = pK_a + \\log 1$.")
    dG = -92.0 - 298 * (-0.199)
    s.num("For a reaction, $\\Delta H = -92.0$ kJ/mol and $\\Delta S = -199$ J/(mol·K). Find $\\Delta G$ at 298 K. Give one decimal place.", round(dG, 1), tolerance=0.3, unit="kJ/mol",
          explanation=f"$\\Delta G = -92.0 - 298(-0.199) = {dG:.1f}$ kJ/mol.")
    s.mc("For the same reaction ($\\Delta H < 0$, $\\Delta S < 0$), when is it thermodynamically favorable?", "Below about 462 K", ["Above about 462 K", "At all temperatures", "At no temperature"],
         "$\\Delta G < 0$ while $T < \\Delta H/\\Delta S = 92000/199 \\approx 462$ K.")
    s.mc("A reaction has rate law rate $= k[\\text{A}]^2$. If $[\\text{A}]$ is doubled, the rate", "increases by a factor of 4", ["doubles", "stays the same", "increases by a factor of 8"],
         "Second order in A: $2^2 = 4$.")
    s.num("A first-order reaction has $k = 0.0231$ min⁻¹. What is its half-life?", round(math.log(2) / 0.0231, 1), tolerance=0.2, unit="min",
          explanation="$t_{1/2} = \\ln 2 / k \\approx 30.0$ min.")
    s.num("Using the table, find $E^\\circ_{cell}$ for a galvanic cell built from zinc and copper.", 1.10, tolerance=0.005, unit="V",
          explanation="Copper is reduced (cathode), zinc oxidized (anode): $0.34 - (-0.76) = 1.10$ V.")
    s.mc("Which atom has the largest first ionization energy?", "F", ["O", "N", "C"], "Ionization energy rises across period 2; fluorine has the greatest effective nuclear charge of these.")
    s.mc("Which substance has the highest boiling point?", "H₂O", ["HF", "NH₃", "CH₄"], "Water forms two hydrogen bonds per molecule on average, more than HF or NH₃; CH₄ has only dispersion forces.")
    s.mc("What is the molecular shape of NH₃?", "Trigonal pyramidal", ["Trigonal planar", "Tetrahedral", "Bent"], "Three bonding pairs and one lone pair on N.")
    s.mc("For $\\text{N}_2 + 3\\text{H}_2 \\rightleftharpoons 2\\text{NH}_3$ (exothermic), what does raising the temperature do?",
         "Shifts the equilibrium left and decreases $K$", ["Shifts it right and increases $K$", "Shifts it left with no change in $K$", "Has no effect"],
         "For an exothermic reaction, heat acts like a product; raising $T$ favors the reverse reaction and lowers $K$.")
    return p


def biology():
    p = Pack(
        "ap/biology.en.json", "community.ap.biology", "AP Biology: mixed practice", "Biology", "AP Biology", "AP", "secondary",
        syllabus={"body": CB, "name": "AP Biology Course and Exam Description", "version": "effective fall 2025", "url": CED + "ap-biology-course-and-exam-description.pdf"},
        description="Chemistry of life, cells, energetics, signaling and the cell cycle, heredity, gene expression, evolution and ecology.",
        instructions="A calculator is allowed. A few questions use the formulas in the Reference panel.",
        tags=["cells", "genetics", "evolution", "ecology", "hardy-weinberg", "enzymes"], prefix="bio",
    )
    ref = "**Hardy-Weinberg:** $p + q = 1$, $\\ p^2 + 2pq + q^2 = 1$\n\n**Chi-square:** $\\chi^2 = \\sum\\frac{(o-e)^2}{e}$, degrees of freedom = classes − 1\n\n**Water potential:** $\\Psi = \\Psi_P + \\Psi_S$, $\\ \\Psi_S = -iCRT$, $R = 0.0831$ L·bar/(mol·K)"
    s = p.section("mcq", "Multiple choice and numeric", 40, "scientific", reference=ref)
    s.mc("A competitive inhibitor is added to an enzyme reaction. What happens to the maximum rate and to the substrate concentration needed for half that rate?",
         "Maximum rate unchanged; more substrate needed", ["Maximum rate falls; same substrate needed", "Both fall", "Maximum rate rises; less substrate needed"],
         "A competitive inhibitor competes for the active site; enough substrate outcompetes it, so $V_{max}$ is reachable but $K_m$ rises.")
    s.mc("What directly powers ATP synthase in mitochondria?", "A proton gradient across the inner membrane", ["Glucose splitting in the matrix", "Electrons binding to ATP synthase", "Oxygen diffusing into the matrix"],
         "Electron transport pumps H⁺ into the intermembrane space; H⁺ flowing back through ATP synthase drives ATP formation.")
    s.mc("In photosynthesis, where do the oxygen atoms in released O₂ come from?", "Water", ["Carbon dioxide", "Glucose", "Both water and carbon dioxide equally"],
         "O₂ is released when water is split at photosystem II.")
    s.num("Two heterozygous parents ($Aa \\times Aa$) have offspring. What fraction is expected to be $aa$? Give a decimal.", 0.25, tolerance=0.001,
          explanation="Each parent passes on $a$ with probability $\\frac12$, so $P(aa) = \\frac12 \\times \\frac12 = 0.25$. A Punnett square shows the same thing: 1 of its 4 boxes is $aa$.")
    s.num("For $AaBb \\times AaBb$ with independent assortment and complete dominance, what fraction of offspring is expected to show both dominant traits? Give a decimal.", 9 / 16, tolerance=0.001,
          explanation="$\\frac34 \\times \\frac34 = \\frac{9}{16} = 0.5625$.")
    q = math.sqrt(0.09)
    s.num("In a population in Hardy-Weinberg equilibrium, 9% of individuals show the recessive phenotype. What fraction are heterozygous? Give a decimal.", round(2 * q * (1 - q), 2), tolerance=0.002,
          explanation="$q^2 = 0.09$, so $q = 0.3$, $p = 0.7$ and $2pq = 0.42$.")
    s.num("A cross produces four phenotype classes. How many degrees of freedom does the chi-square test have?", 3,
          explanation="Degrees of freedom are the number of classes minus one: $4 - 1 = 3$.")
    s.mc("When does crossing over occur?", "Prophase I of meiosis", ["Prophase of mitosis", "Anaphase II of meiosis", "Interphase"], "Homologous chromosomes pair and exchange segments in prophase I.")
    s.mc("In *E. coli*, lactose is present and glucose is absent. What is the state of the *lac* operon?", "Transcribed at a high rate",
         ["Not transcribed", "Transcribed at a low rate", "Transcribed only if tryptophan is present"],
         "Lactose (as allolactose) removes the repressor, and low glucose raises cAMP so CAP boosts transcription.")
    psi = -1 * 0.1 * 0.0831 * 295
    s.num("Find the solute potential of a 0.10 M sucrose solution at 295 K. Give two decimal places.", round(psi, 2), tolerance=0.02, unit="bar",
          explanation=f"$\\Psi_S = -iCRT = -(1)(0.10)(0.0831)(295) \\approx {psi:.2f}$ bar (sucrose doesn't ionize, so $i = 1$).")
    s.num("Producers in a food chain store 10 000 kcal. Assuming 10% is passed on at each step, how much reaches the tertiary consumers?", 10, unit="kcal",
          explanation="Primary 1000, secondary 100, tertiary 10 kcal.")
    s.mc("The forelimbs of a bat, a whale and a human share the same bone layout. These are", "homologous structures, evidence of common ancestry",
         ["analogous structures, evidence of convergent evolution", "vestigial structures with no function", "the result of acquired characteristics"],
         "Same underlying structure with different functions points to inheritance from a common ancestor.")
    s.mc("Which molecule often acts as a second messenger in signal transduction?", "cAMP", ["DNA polymerase", "Glycogen", "tRNA"],
         "When a signal binds a receptor, adenylyl cyclase makes cAMP, which carries the signal inside the cell, for example by activating protein kinase A. DNA polymerase copies DNA, glycogen stores glucose and tRNA brings amino acids to the ribosome.")
    w = p.section("frq", "Free response", 15, "scientific")
    w.long(
        "A student thinks a plant fertilizer increases the growth of bean seedlings.\n\n**(a)** State a null hypothesis for an experiment testing this.\n\n**(b)** Identify the independent and dependent variables, and two variables that should be held constant.\n\n**(c)** Describe the control group.",
        [
            rubric3("(a) Null hypothesis", "Missing or a prediction of an effect.", "Vague (e.g. 'fertilizer does nothing').", "The fertilizer has no effect on seedling growth (for example, mean height after 3 weeks is the same with and without it)."),
            rubric3("(b) Variables", "Wrong or missing.", "IV and DV right but constants weak or only one.", "IV: fertilizer (presence or amount). DV: growth (height or dry mass). Two constants, e.g. light, water, soil, temperature, seed variety."),
            rubric3("(c) Control", "Missing.", "Mentions a control without detail.", "Seedlings treated identically but given no fertilizer (or plain water instead)."),
        ],
        model="**(a)** Fertilizer has no effect on the growth of bean seedlings.\n\n**(b)** Independent: whether fertilizer is added (or its concentration). Dependent: growth, measured as height or dry mass after a fixed time. Held constant: light, volume of water, soil type, temperature, seed variety, pot size.\n\n**(c)** A group of seedlings grown in the same conditions but watered without fertilizer.",
    )
    return p


def build():
    return [physics1(), physics_c_mech(), chemistry(), biology()]
