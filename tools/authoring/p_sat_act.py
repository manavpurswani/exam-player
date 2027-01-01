"""SAT and ACT practice. Every passage and question is original; answers are computed where they can be."""
from fractions import Fraction as F
import math

import sympy as sp

from packlib import Pack

x = sp.symbols("x")
SAT_SYL = {"body": "College Board", "name": "Digital SAT Suite of Assessments specifications", "version": "digital SAT, current format",
           "url": "https://satsuite.collegeboard.org/media/pdf/digital-sat-test-spec-overview.pdf"}
ACT_SYL = {"body": "ACT", "name": "Enhanced ACT test blueprint and FAQs", "version": "enhanced ACT (from 2025)",
           "url": "https://www.act.org/content/act/en/products-and-services/the-act-educator/the-act-test/enhancements-k12/faqs.html"}


def no_change(sec, prompt, options, correct, explanation, stimulus):
    """ACT-style item: options in the given order, NO CHANGE first."""
    assert options[0] == "NO CHANGE" and correct in options and len(set(options)) == len(options)
    ids = "abcd"
    q = {"type": "choice", "prompt": prompt, "options": [{"id": ids[i], "text": t} for i, t in enumerate(options)], "answer": [ids[options.index(correct)]]}
    return sec._q(q, stimulus, explanation)


def sat_math():
    p = Pack("sat/math.en.json", "community.sat.math", "SAT Math: two-module practice", "Mathematics", "SAT", "SAT", "admissions",
             syllabus=SAT_SYL, description="Algebra, advanced maths, problem solving and data, and geometry and trigonometry, in two modules like the digital test.",
             instructions="Two modules of ten questions. A graphing calculator is available throughout, as on the digital test. For typed answers, enter a number; fractions and decimals both work.",
             tags=["algebra", "linear equations", "quadratics", "percentages", "statistics", "geometry"], prefix="satm")
    ref = "Circle: $A = \\pi r^2$, $C = 2\\pi r$\n\nSphere: $V = \\tfrac43\\pi r^3$, $\\ S = 4\\pi r^2$\n\nRight triangle: $a^2 + b^2 = c^2$\n\nSpecial triangles: $30$-$60$-$90$ sides $x, x\\sqrt3, 2x$; $45$-$45$-$90$ sides $s, s, s\\sqrt2$\n\nA circle has $360°$, or $2\\pi$ radians."
    m1 = p.section("m1", "Module 1", 16, "graphing", reference=ref)
    xs = sp.solve(3 * x + 7 - 22, x)[0]
    m1.num("If $3x + 7 = 22$, what is the value of $6x - 1$?", int(6 * xs - 1), explanation="$x = 5$, so $6x - 1 = 29$.")
    m1.mc("A line passes through $(0, 4)$ and $(2, 10)$. Which equation describes it?", "$y = 3x + 4$", ["$y = 4x + 3$", "$y = 3x + 10$", "$y = 6x + 4$"],
          "Slope $= (10-4)/(2-0) = 3$; the $y$-intercept is $4$.")
    m1.num("A plumber charges a \\$65 call-out fee plus \\$40 per hour. A job cost \\$225 in total. How many hours did it take?", (225 - 65) / 40, explanation="$65 + 40h = 225$, so $h = 4$.")
    m1.num("If $x + y = 12$ and $x - y = 4$, what is $xy$?", 8 * 4, explanation="Adding gives $x = 8$, so $y = 4$ and $xy = 32$.")
    final = 80 * 1.15 * 0.85
    m1.num("A jacket costs \\$80. Its price rises by 15%, then the new price falls by 15%. What is the final price in dollars?", round(final, 2), tolerance=0.005,
           explanation=f"$80 \\times 1.15 \\times 0.85 = {final:.2f}$. The two changes don't cancel because the second applies to a larger amount.")
    m1.num("The mean of $12$, $15$, $x$ and $20$ is $16$. What is $x$?", 16 * 4 - 12 - 15 - 20,
           explanation=f"Four values with mean 16 add up to $16 \\times 4 = 64$, so $x = 64 - 12 - 15 - 20 = {16 * 4 - 12 - 15 - 20}$.")
    m1.mc("A circle in the $xy$-plane has equation $(x-2)^2 + (y+3)^2 = 49$. What is its radius?", "$7$", ["$49$", "$\\sqrt{7}$", "$14$"],
          "In $(x - h)^2 + (y - k)^2 = r^2$ the right side is $r^2$, so $r = \\sqrt{49} = 7$. 49 is $r^2$, and 14 is the diameter.")
    roots = sp.solve(x**2 - 5 * x + 6, x)
    m1.num("What is the sum of the solutions of $x^2 - 5x + 6 = 0$?", int(sum(roots)), explanation="The solutions are $2$ and $3$.")
    m1.mc("A town has 2,000 residents and its population grows by 3% each year. Which expression gives the population after $t$ years?",
          "$2000(1.03)^t$", ["$2000(0.03)^t$", "$2000 + 0.03t$", "$2000(1.3)^t$"], "Growing by 3% means multiplying by $1.03$ each year.")
    m1.num("A right triangle has legs of length $9$ and $12$. How long is the hypotenuse?", math.hypot(9, 12),
           explanation=f"By the Pythagorean theorem, $\\sqrt{{9^2 + 12^2}} = \\sqrt{{225}} = {math.hypot(9, 12):g}$.")
    m2 = p.section("m2", "Module 2", 16, "graphing", reference=ref, instructions="The second module is harder, as it would be after a strong first module.")
    k = sp.symbols("k")
    # 2x+3y=5 and 4x+ky=11 have no solution when the lines are parallel but distinct.
    kk = sp.solve(sp.Eq(2 * k, 4 * 3), k)[0]
    assert sp.Rational(5, 2) != sp.Rational(11, 4)
    m2.num("For what value of $k$ does the system $2x + 3y = 5$ and $4x + ky = 11$ have no solution?", int(kk),
           explanation="No solution means parallel lines: $\\frac{4}{2} = \\frac{k}{3}$, so $k = 6$. Then the left sides are proportional but $11 \\neq 2 \\times 5$.")
    c = sp.symbols("c")
    cval = sp.solve((x**2 - 4 * x + c).subs(x, 2) + 1, c)[0]
    m2.num("The graph of $f(x) = x^2 - 4x + c$ has its vertex at $(2, -1)$. What is $c$?", int(cval), explanation="$f(2) = 4 - 8 + c = -1$, so $c = 3$.")
    m2.num("In a right triangle, $\\sin x° = \\cos 40°$ and $0 < x < 90$. What is $x$?", 50, explanation="$\\sin x° = \\cos(90 - x)°$, so $90 - x = 40$.")
    b = sp.symbols("b", positive=True)
    bval = sp.solve(b**2 - 4 * 2 * 8, b)[0]
    m2.num("The equation $2x^2 + bx + 8 = 0$ has exactly one real solution, and $b > 0$. What is $b$?", int(bval), explanation="One solution means the discriminant is zero: $b^2 - 64 = 0$.")
    r = 3
    assert sp.Rational(4, 3) * r**3 == 36
    m2.mc("A sphere has volume $36\\pi$ cubic centimeters. What is its surface area?", "$36\\pi$ cm²", ["$9\\pi$ cm²", "$12\\pi$ cm²", "$108\\pi$ cm²"],
          "$\\tfrac43\\pi r^3 = 36\\pi$ gives $r = 3$, and $4\\pi r^2 = 36\\pi$.")
    p.stimulus("survey", "| | Plays an instrument | Doesn't play | Total |\n|---|---|---|---|\n| Grade 10 | 34 | 66 | 100 |\n| Grade 11 | 27 | 73 | 100 |\n| **Total** | 61 | 139 | 200 |",
               "Survey of 200 students")
    pr = F(27, 61)
    m2.num("Using the survey table, a student who plays an instrument is picked at random. What is the probability that the student is in grade 11? Round to two decimal places.",
           round(float(pr), 2), tolerance=0.005, stimulus="survey", explanation="27 of the 61 instrument players are in grade 11: $27/61 \\approx 0.44$.")
    xv = sp.solve(sp.Eq((x + 2) / (x - 1), 3), x)[0]
    m2.num("If $\\dfrac{x+2}{x-1} = 3$, what is $x$?", float(xv), tolerance=0.001, explanation="$x + 2 = 3x - 3$, so $x = 5/2$.")
    a, bb = 5, 3
    assert a * bb**2 == 45
    m2.num("For $f(x) = a \\cdot b^x$ with $b > 0$, $f(0) = 5$ and $f(2) = 45$. What is $f(3)$?", a * bb**3, explanation="$a = 5$ and $b^2 = 9$, so $b = 3$ and $f(3) = 5 \\cdot 27 = 135$.")
    import statistics as st
    sets = {"$\\{10, 10, 10, 10\\}$": [10] * 4, "$\\{8, 9, 11, 12\\}$": [8, 9, 11, 12], "$\\{2, 10, 10, 18\\}$": [2, 10, 10, 18], "$\\{9, 10, 10, 11\\}$": [9, 10, 10, 11]}
    big = max(sets, key=lambda s: st.pstdev(sets[s]))
    m2.mc("Each data set has a mean of 10. Which has the largest standard deviation?", big, [s for s in sets if s != big],
          "Its values sit furthest from the mean on average.")
    assert sp.simplify((x**2 - 9) / (x + 3) - (x - 3)) == 0
    m2.mc("For $x \\neq -3$, which expression is equivalent to $\\dfrac{x^2 - 9}{x + 3}$?", "$x - 3$", ["$x + 3$", "$x - 9$", "$x^2 - 3$"], "Difference of squares: $x^2 - 9 = (x+3)(x-3)$.")
    return p


def sat_rw():
    p = Pack("sat/reading-writing.en.json", "community.sat.reading-writing", "SAT Reading and Writing: two-module practice", "English", "SAT", "SAT", "admissions",
             syllabus=SAT_SYL, description="Short passages with one question each: words in context, structure and purpose, evidence, inference, punctuation, grammar, transitions and notes.",
             instructions="Each question has its own short passage. All passages were written for this pack.", tags=["reading", "grammar", "punctuation", "vocabulary", "evidence"], prefix="satrw")
    m1 = p.section("m1", "Module 1", 12, "none")
    m1.mc("Although the new footbridge looked fragile in the architect's drawings, testing showed the design was remarkably ______: it withstood gusts twice as strong as any recorded in the valley.\n\nWhich choice completes the text with the most logical and precise word?",
          "resilient", ["ornate", "temporary", "costly"], "The bridge survived extreme wind, which shows strength under stress: resilient.")
    m1.mc("Bee researcher Tomás Rivera noticed that hives near wildflower strips produced more honey than hives near single-crop fields. He did not assume the flowers caused the difference. Instead, he moved twenty hives from crop fields to wildflower strips and tracked them for two seasons; their output rose to match the others.\n\nWhich choice best states the main purpose of the text?",
          "To describe how a researcher tested an explanation for a pattern he observed", ["To argue that single-crop farming should be banned", "To explain why bees prefer some flowers over others", "To compare two methods of measuring honey production"],
          "The text moves from an observation to a test of its cause.")
    p.stimulus("trains", "| Line | Average delay (minutes) | Trains per day |\n|---|---|---|\n| North | 4.2 | 120 |\n| Harbor | 1.8 | 64 |\n| Valley | 6.5 | 96 |", "City rail delays, one week")
    m1.mc("A student is writing about a city's rail service and claims that the busiest line is not the one with the longest delays.\n\nWhich choice most effectively uses data from the table to support the claim?",
          "The North line runs the most trains each day, but the Valley line has the longest average delay.",
          ["The Harbor line has the shortest average delay of the three lines.", "The Valley line runs 96 trains each day.", "The North line's average delay is 4.2 minutes."],
          "Only this choice compares the busiest line (North, 120 trains) with the most delayed line (Valley, 6.5 minutes).", stimulus="trains")
    m1.mc("Some early printed maps show islands that do not exist. Historians once blamed careless copying. But letters from the period show that mapmakers sometimes added a fake island on purpose, so that if a rival's map showed the same island, the rival had clearly ______\n\nWhich choice most logically completes the text?",
          "copied the original map", ["explored the area personally", "corrected an earlier error", "used better instruments"],
          "A fake island can only appear on a second map if it was copied from the first.")
    m1.mc("The museum's newest exhibit features work by three ______ a weaver from Oaxaca, a potter from Kyoto and a glassblower from Murano.\n\nWhich choice completes the text so that it conforms to the conventions of Standard English?",
          "artists:", ["artists,", "artists;", "artists"], "A colon introduces the list that explains 'three artists'. A semicolon would need a full clause after it.")
    m1.mc("The collection of letters, which spans four decades, ______ new light on the poet's early years.\n\nWhich choice completes the text so that it conforms to the conventions of Standard English?",
          "sheds", ["shed", "have shed", "are shedding"], "The subject is the singular 'collection', not 'letters'.")
    m2 = p.section("m2", "Module 2", 12, "none")
    m2.mc("Octopuses can change color in a fraction of a second. ______ their skin contains no color-sensing cells like those in eyes, some species still seem to match their surroundings closely.\n\nWhich choice completes the text with the most logical transition?",
          "Although", ["Because", "Since", "Therefore"], "The second idea is surprising given the first fact: 'Although' signals that contrast.")
    m2.mc("While researching a topic, a student has taken these notes:\n\n- Cork comes from the bark of the cork oak.\n- The bark can be stripped without cutting the tree down.\n- A tree can be harvested about every nine years.\n- Plastic stoppers are made from petroleum.\n\nThe student wants to emphasize a difference between cork and plastic stoppers. Which choice best uses the notes to do this?",
          "Cork is stripped from living cork oaks every nine years or so, while plastic stoppers are made from petroleum.",
          ["Cork comes from the bark of the cork oak.", "A cork oak can be harvested about every nine years without being cut down.", "Plastic stoppers and cork stoppers are both used to seal bottles."],
          "Only this choice states where each material comes from, which makes the contrast.")
    m2.mc("When the river finally froze, the villagers ______ across it to the market on the far bank, saving a two-hour walk around the lake.\n\nWhich choice completes the text so that it conforms to the conventions of Standard English?",
          "walked", ["walk", "will walk", "have walked"], "The passage is in the past ('froze'), so the verb is simple past.")
    m2.mc("In her essay, the critic praises the novel's dialogue but finds its plot thin. She concludes that the book is worth reading for its characters' voices even though little happens to them.\n\nBased on the text, how would the critic most likely respond to a reader who disliked the novel because of its plot?",
          "She would agree the plot is weak but say the dialogue makes up for it.", ["She would argue the plot is the novel's main strength.", "She would say the novel is not worth reading.", "She would claim the dialogue and the plot are equally weak."],
          "She calls the plot thin yet recommends the book for its voices.")
    m2.mc("Glaciologist Ana Lindqvist measures how fast a glacier flows by planting stakes in the ice and recording their positions each month. Stakes near the center move farther than stakes near the edges, which she attributes to ______\n\nWhich choice most logically completes the text?",
          "friction with the valley walls slowing the ice at the edges", ["the center of the glacier being colder", "the stakes near the edges being heavier", "the monthly measurements being taken at different times"],
          "The edges touch rock, which drags on the ice; the center does not.")
    m2.mc("The term 'citizen science' describes research in which ______ not trained scientists collect data that professionals then analyze.\n\nWhich choice completes the text so that it conforms to the conventions of Standard English?",
          "people who are", ["people, who are", "people who, are", "people; who are"],
          "The clause 'who are not trained scientists' says which people are meant, so it is essential and takes no commas.")
    return p


def act():
    p = Pack("act/act-practice.en.json", "community.act.practice", "ACT: English, Math, Reading and Science", "Mixed", "ACT", "ACT", "admissions",
             syllabus=ACT_SYL, description="A short set for each part of the enhanced ACT, timed at the real test's pace per question. Science is optional on the real test.",
             instructions="Four timed sections. A calculator is allowed in Math only. Math questions have four answer choices, as on the enhanced ACT.",
             tags=["english", "math", "reading", "science"], prefix="act")
    p.stimulus("eng", "**The Lighthouse Keeper's Log**\n\nFor ninety years, the keepers of Pell Point wrote in the same leather-bound **[1] logbook, each** entry noting the weather, passing ships and the state of the lamp. Most entries are short. A few, however, are surprisingly **[2] personal, one** keeper describes teaching his daughter to read by lamplight.\n\nThe logbook **[3] have stayed** in the town library since the lighthouse was automated. Volunteers are now copying it into a searchable archive. **[4]** They hope historians will use it to study how storms along the coast have changed.",
               "Passage for English")
    e = p.section("english", "English", 5, "none", instructions="Choose the best version of each numbered part, or NO CHANGE.")
    no_change(e, "At **[1]**, which choice is best?", ["NO CHANGE", "logbook each", "logbook; each", "logbook. Each"], "NO CHANGE",
              "The comma joins the phrase 'each entry noting...' to the sentence. A semicolon or period would leave that phrase as a fragment.", "eng")
    no_change(e, "At **[2]**, which choice is best?", ["NO CHANGE", "personal; one", "personal one", "personal, and, one"], "personal; one",
              "Both sides are complete sentences. A comma alone makes a comma splice; a semicolon joins them correctly.", "eng")
    no_change(e, "At **[3]**, which choice is best?", ["NO CHANGE", "has stayed", "were staying", "stay"], "has stayed",
              "The subject is the singular 'logbook', and 'since' calls for the present perfect: 'has stayed'.", "eng")
    e.mc("The writer wants to add a sentence at **[4]** explaining why the copying matters. Which choice does that best?",
         "The original pages are fading, and some are already hard to read.", ["The library opens at nine every morning.", "Lighthouses were once common along the coast.", "Leather was a popular binding material."],
         "Fading pages give a reason to make a copy now.", stimulus="eng")
    mth = p.section("math", "Math", 9, "scientific")
    mth.num("What is the value of $2x^2 - 3x$ when $x = -2$?", 2 * 4 + 6,
             explanation=f"$2(-2)^2 - 3(-2) = 2(4) + 6 = {2 * 4 + 6}$. Square first, so $(-2)^2 = 4$ is positive, and $-3 \\times (-2) = +6$.")
    mth.mc("A shirt is on sale for 30% off its original price of \\$40. What is the sale price?", "\\$28", ["\\$12", "\\$30", "\\$37"],
             "30% off leaves 70% of the price: $0.70 \\times 40 = 28$. The choice \\$12 is the discount itself, not the sale price.")
    sl = F(7 - 1, 5 - 2)
    mth.num("What is the slope of the line through $(2, 1)$ and $(5, 7)$?", int(sl),
             explanation=f"Slope $= \\frac{{7 - 1}}{{5 - 2}} = \\frac{{6}}{{3}} = {int(sl)}$.")
    xr = sp.symbols("xr", real=True); sol = sp.solve(sp.Abs(xr - 3) - 5, xr)
    mth.mc("Which values of $x$ satisfy $|x - 3| = 5$?", "$x = -2$ or $x = 8$", ["$x = 8$ only", "$x = -8$ or $x = 2$", "$x = 2$ or $x = 8$"],
             "$|x - 3| = 5$ means $x - 3 = 5$ or $x - 3 = -5$, so $x = 8$ or $x = -2$. Both check, so \"8 only\" misses the negative case.")
    assert sorted(sol) == [-2, 8]
    mth.num("A rectangle has perimeter 30 and length 9. What is its area?", 9 * (15 - 9),
             explanation=f"Length plus width is half the perimeter, 15, so the width is $15 - 9 = 6$ and the area is $9 \\times 6 = {9 * (15 - 9)}$.")
    mth.mc("What is $\\log_2 32$?", "$5$", ["$4$", "$16$", "$6$"],
             "$\\log_2 32$ asks which power of 2 gives 32; $2^5 = 32$, so it is 5. The choice 16 is $32 \\div 2$.")
    deg = math.degrees(math.acos(0.5))
    mth.num("For $0° \\le \\theta \\le 90°$, $\\cos\\theta = 0.5$. What is $\\theta$ in degrees?", round(deg), explanation="$\\cos 60° = \\tfrac12$.")
    mth.mc("The number of possible 3-letter codes using the letters A to E, if no letter may repeat, is", "60", ["125", "10", "15"], "$5 \\times 4 \\times 3 = 60$.")
    assert math.perm(5, 3) == 60
    p.stimulus("read", "Most people picture a seed bank as a vault of frozen seeds kept safe for the distant future. That picture is accurate but incomplete. Seeds kept too long, even in cold storage, slowly lose the ability to sprout, so curators must regularly test samples and grow fresh plants to renew the stock.\n\nThis work is slow. A single variety of bean may need a full season in a field, protected from cross-pollination, before it yields seed worth storing again. Curators also keep records of where each sample was collected and what the farmers who grew it said about it: which varieties resisted drought, which tasted best, which were used for festivals.\n\nThose records can matter as much as the seeds. A drought-tolerant wheat is only useful if someone knows it is drought-tolerant. For that reason, some curators describe their job less as storing objects than as keeping a conversation going between past growers and future ones.",
               "Passage for Reading")
    rd = p.section("reading", "Reading", 5, "none")
    rd.mc("The main purpose of the passage is to", "show that seed banks require ongoing work and record keeping", ["argue that seed banks are a waste of money", "explain how seeds are frozen", "describe a festival that uses beans"],
           "The passage corrects the picture of a seed bank as a freezer: it describes the regular testing and regrowing of seeds and the records kept about each sample. Freezing and festivals are only mentioned in passing.", stimulus="read")
    rd.mc("According to the passage, why must curators grow fresh plants?", "Stored seeds gradually lose the ability to sprout", ["Frozen seeds become poisonous", "Farmers demand new varieties every year", "Records are lost unless plants are grown"],
           "The first paragraph says seeds kept too long, even in cold storage, \"slowly lose the ability to sprout,\" so curators grow fresh plants to renew the stock.", stimulus="read")
    rd.mc("The example of drought-tolerant wheat mainly supports the idea that", "information about a sample adds to its value", ["wheat is the most important crop", "droughts are becoming more common", "curators prefer wheat to beans"],
           "The passage says the wheat \"is only useful if someone knows it is drought-tolerant,\" right after claiming the records \"can matter as much as the seeds.\" The example shows that information about a sample adds to its value.", stimulus="read")
    rd.mc("As used in the last paragraph, 'keeping a conversation going' most nearly means", "passing knowledge between generations of growers", ["talking with visitors to the seed bank", "arguing about which seeds to store", "recording interviews for broadcast"],
           "The \"conversation\" is between \"past growers and future ones\": the curators pass on what earlier farmers knew about each seed. It is a figure of speech, not literal talk.", stimulus="read")
    temps = [20, 30, 40, 50, 60]
    rate = [12, 21, 30, 24, 8]
    p.stimulus("sci", "A student measured how much oxygen gas (mL per 5 min) an enzyme released from hydrogen peroxide at five temperatures.\n\n| Temperature (°C) | Oxygen released (mL) |\n|---|---|\n" + "\n".join(f"| {t} | {r} |" for t, r in zip(temps, rate)), "Experiment for Science")
    sc = p.section("science", "Science", 4, "none")
    best = temps[rate.index(max(rate))]
    sc.num("At which temperature, in °C, did the enzyme release the most oxygen?", best, stimulus="sci",
           explanation=f"The largest reading in the table is {max(rate)} mL, recorded at {best} °C.")
    sc.mc("Based on the data, as temperature rose from 40 °C to 60 °C, the amount of oxygen released", "decreased", ["increased", "stayed the same", "first decreased, then increased"],
           f"From 40 °C to 60 °C the readings go {rate[2]}, {rate[3]}, {rate[4]} mL, falling at each step.", stimulus="sci")
    assert rate[2] > rate[3] > rate[4]
    sc.mc("If the student had tested 35 °C, the oxygen released would most likely have been", "between 21 and 30 mL", ["less than 12 mL", "between 12 and 21 mL", "more than 30 mL"],
          "35 °C lies between 30 °C (21 mL) and 40 °C (30 mL), where the trend is rising.", stimulus="sci")
    sc.mc("Which variable did the student change on purpose?", "Temperature", ["Oxygen released", "Type of enzyme", "Time of each trial"],
           "The student set the temperature to five chosen values, so it is the independent variable. The oxygen released is what was measured (the dependent variable), and the enzyme and trial time were kept the same.", stimulus="sci")
    return p


def build():
    return [sat_math(), sat_rw(), act()]
