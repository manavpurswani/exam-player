"""Graduate admissions tests: GRE, GMAT, LSAT, MCAT. Every passage, argument and problem is original."""
import math
from fractions import Fraction as F

import sympy as sp

from packlib import Pack, rubric3

x = sp.symbols("x")
QC = ["Quantity A is greater.", "Quantity B is greater.", "The two quantities are equal.", "The relationship cannot be determined from the information given."]
DS = [
    "Statement (1) alone is sufficient, but statement (2) alone is not.",
    "Statement (2) alone is sufficient, but statement (1) alone is not.",
    "Both statements together are sufficient, but neither alone is.",
    "Each statement alone is sufficient.",
    "The statements together are not sufficient.",
]


def gre():
    p = Pack("gre/general-test.en.json", "community.gre.general", "GRE General Test: shorter-format practice", "Mixed", "GRE General Test", "GRE", "admissions",
             syllabus={"body": "ETS", "name": "GRE General Test structure", "version": "shorter test, from 22 September 2023", "url": "https://www.ets.org/gre/test-takers/general-test/prepare/test-structure.html"},
             description="Analytical Writing (one Issue task), Verbal Reasoning and Quantitative Reasoning, at the real test's pace. A basic calculator is available in Quant only.",
             instructions="Sections follow the shorter GRE: Writing first, then Verbal and Quant. For questions with more than one answer, select every correct choice; there is no partial credit on the real test.",
             tags=["analytical writing", "text completion", "sentence equivalence", "quantitative comparison", "data interpretation"], prefix="gre")
    aw = p.section("aw", "Analytical Writing: Analyze an Issue", 30, "none")
    aw.long("**Issue:** Communities benefit more from investing in public libraries than from investing in public sports facilities.\n\nWrite a response in which you discuss the extent to which you agree or disagree with the claim. In developing and supporting your position, consider ways in which the claim might or might not hold true, and explain how these considerations shape your position.",
            [rubric3("Position and insight", "No clear position.", "Clear position, general support.", "Clear, nuanced position that weighs when the claim holds and when it fails.", pts=(0, 1, 2)),
             rubric3("Development and support", "Little or irrelevant support.", "Relevant reasons with thin examples.", "Well-chosen reasons and examples, developed logically.", pts=(0, 1, 2)),
             rubric3("Organization and language", "Hard to follow; frequent errors.", "Organized, with some lapses.", "Clear structure, precise and varied language, few errors.", pts=(0, 1, 2))],
            model="A strong response takes a qualified position: libraries often deliver broader benefits (free access to information, internet and study space for people who lack it at home, programs across all ages), but the claim fails where a community's pressing problem is health or social isolation that sports facilities address, or where libraries already exist and are underused. It might argue that the better question is which investment fills an unmet need, using examples such as a rural town without broadband (library) and a dense neighborhood without safe outdoor space (sports facility).",
            word_limit=700)
    v = p.section("verbal", "Verbal Reasoning", 18, "none")
    v.mc("Choose the word that best completes the sentence.\n\nFar from being ______, the professor's lectures were so carefully organized that even students who disliked the subject found them easy to follow.",
         "disjointed", ["lucid", "concise", "engaging", "methodical"], "'Far from being' signals the opposite of 'carefully organized': disjointed.")
    v.multi("Select the **two** words that each complete the sentence and give it the same meaning.\n\nThe committee's report was so ______ that readers struggled to find its central recommendation among the pages of qualifications and digressions.",
            ["prolix", "verbose"], ["terse", "candid", "incisive", "partisan"], "Both mean wordy; the others don't fit 'pages of qualifications and digressions' or don't match each other.")
    p.stimulus("gre-rc", "For decades, ecologists assumed that the decline of a predator would simply allow its prey to flourish. Studies of kelp forests complicated that picture. When sea otters were hunted out along parts of the Pacific coast, sea urchins, which otters eat, multiplied and grazed the kelp down to bare rock. The loss of the kelp in turn removed shelter for dozens of fish species. The otter, in other words, mattered less for the urchins it ate than for the forest that its eating protected. Ecologists now call such chains of effects trophic cascades, and they have looked for them, with mixed success, in grasslands and lakes as well.", "Passage")
    v.mc("The passage is primarily concerned with", "describing how a finding revised an earlier assumption about predators", ["arguing that sea otters should be reintroduced", "comparing kelp forests with grasslands", "explaining why sea urchins eat kelp"],
         "The passage states an old assumption (losing a predator simply helps its prey), shows how the kelp-forest studies complicated it, and ends by naming the idea that replaced it. It never argues for reintroducing otters, and grasslands and lakes get only a passing mention.", stimulus="gre-rc")
    v.mc("The author mentions fish species most likely in order to", "show that the otters' influence extended beyond their prey", ["identify the otters' main food source", "suggest that fish caused the kelp's decline", "contrast kelp forests with lakes"],
         "The fish lose their shelter when the kelp goes, so they show the otters' effect reaching past the urchins to the whole forest, which sets up the claim that the otter 'mattered less for the urchins it ate than for the forest.' Otters eat urchins, not fish, and the urchins, not the fish, destroyed the kelp.", stimulus="gre-rc")
    v.mc("It can be inferred that the search for trophic cascades in other ecosystems has", "not always found them", ["been abandoned", "confirmed the kelp findings everywhere", "focused only on otters"], "'With mixed success' implies some searches found none.", stimulus="gre-rc")
    q = p.section("quant", "Quantitative Reasoning", 21, "basic")
    q.mc_fixed("$x > 0$\n\n**Quantity A:** $\\dfrac{x}{x+1}$\n\n**Quantity B:** $\\dfrac{x+1}{x+2}$", QC, QC[1],
               "$\\frac{x+1}{x+2} - \\frac{x}{x+1} = \\frac{1}{(x+1)(x+2)} > 0$ for $x > 0$.")
    assert sp.simplify((x + 1) / (x + 2) - x / (x + 1) - 1 / ((x + 1) * (x + 2))) == 0
    assert len(sp.divisors(36)) == 9 and len(sp.divisors(40)) == 8
    q.mc_fixed("**Quantity A:** the number of positive divisors of 36\n\n**Quantity B:** the number of positive divisors of 40", QC, QC[0],
               "36 has 9 positive divisors (1, 2, 3, 4, 6, 9, 12, 18, 36); 40 has 8 (1, 2, 4, 5, 8, 10, 20, 40).")
    q.mc_fixed("$n$ is an integer.\n\n**Quantity A:** $n^2$\n\n**Quantity B:** $n$", QC, QC[3], "For $n = 0$ or $1$ they're equal; for $n = 2$, A is greater. It depends on $n$.")
    q.num("A shirt's price is reduced by 20%, and the sale price is then reduced by a further 25%. The final price is what percent of the original?", 0.8 * 0.75 * 100, unit="%",
          explanation="Successive discounts multiply: $0.80 \\times 0.75 = 0.60$, so 60%. Adding the two discounts (45% off, giving 55%) ignores that the second one applies to the already reduced price.")
    q.num("The average of five numbers is 12. When one number is removed, the average of the remaining four is 10. What number was removed?", 5 * 12 - 4 * 10,
          explanation="The five numbers sum to $5 \\times 12 = 60$ and the remaining four to $4 \\times 10 = 40$, so the removed number is $60 - 40 = 20$.")
    q.num("Working alone, pump A fills a tank in 6 hours and pump B in 3 hours. How many hours do they take together?", 1 / (1 / 6 + 1 / 3),
          explanation="Rates add, not times: $\\frac16 + \\frac13 = \\frac12$ tank per hour, so together they take 2 hours.")
    q.multi("Which of the following could be the value of $x$ if $|2x - 3| < 5$? Select all that apply.", ["$-0.5$", "$0$", "$3.9$"], ["$-1$", "$4$", "$5$"], "$-5 < 2x - 3 < 5$ gives $-1 < x < 4$.")
    p.stimulus("sales", "| Year | Units sold (thousands) | Average price (\\$) |\n|---|---|---|\n| 2022 | 40 | 25 |\n| 2023 | 50 | 24 |\n| 2024 | 45 | 28 |", "Sales of one product")
    rev = {y: u * pr for y, u, pr in [(2022, 40, 25), (2023, 50, 24), (2024, 45, 28)]}
    pct = (rev[2024] - rev[2023]) / rev[2023] * 100
    q.num("By what percent did revenue (units × price) rise from 2023 to 2024? Round to the nearest whole percent.", round(pct), tolerance=0.5, unit="%", stimulus="sales",
          explanation=f"Revenue: 2023 \\$1.2 million, 2024 \\$1.26 million; rise $= {pct:.1f}\\%$.")
    return p


def gmat():
    p = Pack("gmat/gmat-exam.en.json", "community.gmat.exam", "GMAT Exam: Quant, Verbal and Data Insights", "Mixed", "GMAT Exam", "GMAT", "admissions",
             syllabus={"body": "GMAC", "name": "GMAT Exam structure", "version": "current three-section exam (formerly Focus Edition)", "url": "https://www.mba.com/exams/gmat-exam/about/exam-structure"},
             description="Problem solving, critical reasoning and reading comprehension, and Data Insights with data sufficiency and table analysis. No calculator except in Data Insights.",
             instructions="Three 45-minute sections on the real exam; this set is shorter, at the same pace. A calculator is available only in Data Insights.", tags=["problem solving", "critical reasoning", "data sufficiency", "table analysis"], prefix="gmat")
    qn = p.section("quant", "Quantitative Reasoning", 11, "none")
    qn.mc("If $3^{x} \\cdot 9^{x+1} = 3^{14}$, what is $x$?", "$4$", ["$3$", "$5$", "$\\frac{14}{3}$", "$6$"], "$3^{x} \\cdot 3^{2x+2} = 3^{3x+2}$, so $3x + 2 = 14$.")
    qn.mc("A store marks up an item 40% over cost, then sells it at a 10% discount off the marked price. What is its profit as a percent of cost?", "26%", ["30%", "36%", "4%", "50%"], "$1.4 \\times 0.9 = 1.26$.")
    qn.mc("How many integers from 1 to 100 inclusive are divisible by 4 or 6?", "33", ["41", "25", "16", "50"], "$25 + 16 - 8 = 33$ (multiples of 12 counted twice).")
    assert len([n for n in range(1, 101) if n % 4 == 0 or n % 6 == 0]) == 33
    qn.mc("Car A leaves at 9:00 driving 60 km/h. Car B leaves the same place at 10:00 on the same road at 80 km/h. At what time does B catch A?", "1:00 p.m.", ["12:00 noon", "12:30 p.m.", "2:00 p.m.", "11:30 a.m."], "A leads by 60 km; B gains 20 km/h, so 3 hours after 10:00.")
    vb = p.section("verbal", "Verbal Reasoning", 9, "none")
    vb.mc("A city replaced its overnight bus routes with an on-demand shuttle. In the first year, late-night ridership rose 30%. The transport director concluded that the shuttle serves late-night travelers better than the buses did.\n\nWhich of the following, if true, most weakens the director's conclusion?",
          "In the same year, the city's main late-night employer added a new shift, and overnight ridership on every transit mode rose about 30%.",
          ["The shuttle costs more per rider than the buses did.", "Some riders prefer fixed routes because they are predictable.", "Shuttle drivers earn slightly more than bus drivers.", "The shuttle uses electric vehicles."],
          "If ridership rose equally everywhere, the shuttle itself may not explain the rise.")
    vb.mc("Doctors at a clinic found that patients who used a step-counting app lost more weight than those who did not. The clinic plans to recommend the app to all patients to help them lose weight.\n\nThe plan assumes which of the following?",
          "Using the app, not some difference between those who chose it and those who didn't, led to the extra weight loss.",
          ["The app is free to download.", "All patients own a smartphone already.", "Weight loss is the clinic's main goal.", "Step counting is more accurate than calorie counting."],
          "Self-selection is the gap: motivated patients may both choose the app and lose more weight.")
    p.stimulus("gm-rc", "Economists long treated a firm's decision to automate as a simple trade between the cost of machines and the cost of labor. Recent field studies suggest the decision is often driven by something else: reliability. Managers interviewed in several industries said they automated tasks not because machines were cheaper but because human output varied from shift to shift, and that variation disrupted the steps that came after. On this view, rising wages may matter less to automation than the growing complexity of production chains, where one unreliable step can stall many others.", "Passage")
    vb.mc("The passage suggests that, according to the field studies, managers automate mainly to", "reduce variation that disrupts later steps", ["cut wage costs", "comply with regulation", "speed up hiring", "make products more complex"],
         "The managers said they automated 'not because machines were cheaper but because human output varied from shift to shift,' and that variation disrupted later steps. Cutting wage costs is the motive the studies say was not the main one.", stimulus="gm-rc")
    vb.mc("The author would most likely agree that", "the cost comparison model leaves out an important factor", ["wages have no effect on automation", "machines are always more reliable than workers", "production chains are becoming simpler", "field studies are less useful than models"],
         "The author presents reliability as 'something else' driving automation beyond the trade between machine and labor costs, so the cost model misses a factor. 'Wages have no effect' goes too far: the passage says only that rising wages 'may matter less.'", stimulus="gm-rc")
    di = p.section("di", "Data Insights", 9, "basic")
    di.mc_fixed("Data sufficiency. Is the integer $n$ even?\n\n(1) $n^2 + n$ is even.\n\n(2) $3n$ is even.", DS, DS[1], "(1) is true for every integer, so it tells you nothing. (2) $3n$ even forces $n$ even. So (2) alone.")
    di.mc_fixed("Data sufficiency. What is the value of $x + y$?\n\n(1) $2x + 2y = 18$.\n\n(2) $x - y = 3$.", DS, DS[0], "(1) gives $x + y = 9$ directly; (2) alone does not fix the sum.")
    di.mc_fixed("Data sufficiency. A rectangle has area 24. What is its perimeter?\n\n(1) Its length is 2 more than its width.\n\n(2) Its diagonal is $2\\sqrt{13}$.", DS, DS[3],
                "(1): $w(w+2) = 24$ gives $w = 4$, perimeter 20. (2): $l^2 + w^2 = 52$ and $lw = 24$ give $(l + w)^2 = 100$, so perimeter 20. Each alone works.")
    p.stimulus("tab", "| Region | Stores | Revenue (\\$m) | Revenue per store (\\$m) |\n|---|---|---|---|\n| North | 12 | 30 | 2.5 |\n| South | 20 | 42 | 2.1 |\n| East | 8 | 24 | 3.0 |\n| West | 15 | 27 | 1.8 |", "Store performance")
    di.multi("Table analysis. Select every statement that is true based on the table.", ["East has the highest revenue per store.", "South has the most stores and the most revenue."],
             ["West's revenue is more than North's.", "Total revenue is over \\$130 million."], "Total revenue is \\$123m; West \\$27m < North \\$30m.", stimulus="tab")
    assert 30 + 42 + 24 + 27 == 123
    return p


def lsat():
    p = Pack("lsat/lsat.en.json", "community.lsat.practice", "LSAT: Logical Reasoning and Reading Comprehension", "Reasoning", "LSAT", "LSAT", "admissions",
             syllabus={"body": "LSAC", "name": "LSAT format (since August 2024)", "version": "two Logical Reasoning sections, one Reading Comprehension; no logic games", "url": "https://www.lsac.org/lsat/lsat-changes-coming-august-2024"},
             description="Logical Reasoning (flaws, assumptions, strengthen and weaken, inference) and Reading Comprehension, in the post-2024 format without logic games.",
             instructions="Five answer choices. Pick the best answer even when more than one seems possible.", tags=["logical reasoning", "reading comprehension", "flaws", "assumptions"], prefix="lsat")
    lr = p.section("lr", "Logical Reasoning", 12, "none")
    lr.mc("Every apprentice at the bakery has completed the safety course. Marisol has completed the safety course. So Marisol must be an apprentice at the bakery.\n\nThe reasoning is flawed because it",
          "treats a condition required of apprentices as if it were enough to make someone an apprentice",
          ["relies on the testimony of an interested party", "generalizes from a single case", "assumes what it sets out to prove in a premise", "confuses a cause with an effect"],
          "All apprentices took the course; that doesn't mean everyone who took it is an apprentice.")
    lr.mc("Columnist: The town should not build the proposed parking garage. Garages encourage people to drive downtown, and more driving downtown means more congestion.\n\nWhich of the following is an assumption on which the columnist's argument depends?",
          "The extra congestion would outweigh whatever benefits the garage brings.",
          ["Most residents oppose the garage.", "Public transit downtown is already crowded.", "No other town has built a parking garage.", "Congestion downtown is worse than anywhere else in town."],
          "To go from 'more congestion' to 'should not build', the argument needs the congestion cost to outweigh the benefits.")
    lr.mc("A study found that houses with smoke alarms had fewer fire deaths than houses without them. Researchers concluded that smoke alarms reduce fire deaths.\n\nWhich of the following, if true, most strengthens the conclusion?",
          "Among houses that were otherwise similar in age, wiring and occupants, those with working alarms still had fewer fire deaths.",
          ["Smoke alarms are inexpensive.", "Most fires start in kitchens.", "Some houses with alarms had disabled them.", "Fire deaths have fallen nationwide."],
          "Ruling out other differences between the two groups supports the causal claim.")
    lr.mc("If the museum extends its hours, it will hire more guards. If it hires more guards, its budget will rise. The museum's budget will not rise.\n\nWhich of the following must be true?",
          "The museum will not extend its hours.", ["The museum will hire more guards.", "The museum will cut its hours.", "The budget will fall.", "The museum will hire fewer guards."],
          "Contrapositive chain: no budget rise, so no new guards, so no extended hours.")
    p.stimulus("ls-rc", "Legal historians often describe the jury as a check on the power of judges. Yet in its early forms, the jury was something closer to a body of witnesses. Jurors were drawn from the neighborhood precisely because they were expected to know the parties and the events already, and they were asked to report what they knew rather than to weigh evidence presented by others. Only gradually, as communities grew and fewer jurors had personal knowledge of disputes, did the jury come to be seen as a panel of impartial strangers. The modern rule that a juror with prior knowledge of a case may be excused thus reverses the institution's original logic.", "Passage")
    rc = p.section("rc", "Reading Comprehension", 6, "none")
    rc.mc("Which of the following best states the main point of the passage?", "The jury's role shifted from supplying local knowledge to judging evidence impartially.",
          ["Juries have always been a check on judges.", "Early jurors were often biased against defendants.", "Modern courts should prefer jurors who know the parties.", "Communities grew because of changes to the jury."],
         "The passage sets the familiar view of the jury against its early form as a body of neighbors who already knew the facts, then traces how it became a panel of impartial strangers. The other choices restate the view the author qualifies, make claims about bias or modern courts that the passage never makes, or reverse the cause (growing communities changed the jury, not the other way around).", stimulus="ls-rc")
    rc.mc("The author's attitude toward the description of the jury as a check on judges is best described as", "a qualification that it overlooks the jury's earlier character",
          ["complete agreement", "outright rejection", "indifference", "amusement"],
         "The author opens with 'Yet,' so does not fully agree, but never calls the description false either: the point is that it overlooks the jury's origins as a body of witnesses. That is a qualification, not outright rejection.", stimulus="ls-rc")
    rc.mc("According to the passage, which development helped change how the jury was seen?", "Fewer jurors had personal knowledge of disputes as communities grew.",
          ["Judges gained new powers.", "Witnesses were banned from court.", "Jurors were paid for their service.", "Juries became larger."],
         "The passage says the change came 'as communities grew and fewer jurors had personal knowledge of disputes.' None of the other developments is mentioned.", stimulus="ls-rc")
    return p


def mcat():
    p = Pack("mcat/mcat.en.json", "community.mcat.practice", "MCAT: all four sections", "Mixed", "MCAT", "MCAT", "admissions",
             syllabus={"body": "AAMC", "name": "What's on the MCAT Exam? content outline", "version": "current four-section exam", "url": "https://students-residents.aamc.org/whats-mcat-exam/publication-chapters/whats-mcat-exam"},
             description="Chemical and Physical Foundations, Critical Analysis and Reasoning Skills, Biological and Biochemical Foundations, and Psychological, Social and Biological Foundations, with passage sets and discrete questions.",
             instructions="Four answer choices. No calculator, as on the real exam; numbers are chosen to work by hand.", tags=["chemistry", "physics", "biochemistry", "biology", "psychology", "sociology", "CARS"], prefix="mcat")
    p.stimulus("cp", "A student studies a buffer made by mixing 0.10 mol of a weak acid HA ($pK_a = 4.8$) with 0.10 mol of its sodium salt NaA in 1.0 L of water. She then adds 0.020 mol of HCl and measures the pH again.", "Passage 1")
    cp = p.section("cp", "Chemical and Physical Foundations", 8, "none")
    cp.mc("What was the pH of the buffer before HCl was added?", "4.8", ["7.0", "2.4", "9.2"],
         "With equal amounts of HA and A$^-$, Henderson-Hasselbalch gives pH $= pK_a + \\log 1 = pK_a = 4.8$. A buffer of a weak acid is acidic, so 7.0 and 9.2 are out, and 2.4 comes from wrongly halving $pK_a$.", stimulus="cp")
    ph2 = 4.8 + math.log10(0.08 / 0.12)
    cp.mc("After the HCl is added, the pH is closest to", "4.6", ["4.8", "3.8", "5.0"], f"$[A^-] = 0.08$, $[HA] = 0.12$: pH $= 4.8 + \\log(2/3) \\approx {ph2:.2f}$.", stimulus="cp")
    assert abs(ph2 - 4.62) < 0.01
    cp.mc("A 2.0 kg object moving at 3.0 m/s is brought to rest over 0.50 s. The average force on it has magnitude", "12 N", ["3 N", "6 N", "24 N"], "$F = \\Delta p / \\Delta t = 6 / 0.5 = 12$ N.")
    cp.mc("Which change increases the rate of a reaction without changing its equilibrium constant?", "Adding a catalyst", ["Raising the temperature", "Adding more product", "Changing the solvent's polarity"],
         "A catalyst lowers the activation energy of the forward and reverse reactions equally, so it speeds both without moving the equilibrium. Raising the temperature also speeds the reaction but changes $K$ for any reaction with nonzero $\\Delta H^\\circ$.")
    p.stimulus("cars", "Museums are often praised for preserving objects, but preservation is only half of what they do. The other half is selection. Every collection reflects choices about what was worth keeping, and those choices tell us as much about the collectors as about the past. A gallery of medieval armor, for instance, may say little about how most medieval people lived, since most of them never owned armor; it says a great deal about which objects later collectors found glamorous. To read a museum well, then, a visitor must look not only at what is displayed but at what is missing.", "Passage 2")
    cars = p.section("cars", "Critical Analysis and Reasoning Skills", 5, "none")
    cars.mc("The author's main point is that", "museum collections reflect the choices of collectors as well as the past", ["armor was common in medieval life", "museums should stop collecting armor", "preservation matters more than selection"],
         "The author says selection is 'the other half' of what museums do and that collections reveal 'as much about the collectors as about the past.' The medieval gallery is an example supporting that point, and the passage argues the opposite of 'armor was common.'", stimulus="cars")
    cars.mc("The example of medieval armor is used to show that", "displayed objects can give a skewed picture of ordinary life", ["armor is hard to preserve", "most visitors dislike armor", "collectors always choose fairly"],
         "Most medieval people never owned what that gallery displays, so it reflects what later collectors found glamorous rather than how people lived. The passage says nothing about preservation difficulty or visitors' tastes.", stimulus="cars")
    cars.mc("Which new finding would most challenge the author's view?", "A museum's holdings closely match a careful survey of what ordinary people owned", ["A gallery adds more armor", "Visitors spend more time at popular exhibits", "Some museums lack storage space"],
         "The author claims that selection skews collections toward collectors' tastes. A collection that closely matches what ordinary people actually owned would show that selection need not distort the picture. Adding more of a glamorous type of object would, if anything, support the author.", stimulus="cars")
    bb = p.section("bb", "Biological and Biochemical Foundations", 8, "none")
    bb.mc("Which amino acid has a side chain that is positively charged at physiological pH?", "Lysine", ["Aspartate", "Serine", "Leucine"],
         "Lysine's side-chain amino group has a $pK_a$ near 10.5, so it is protonated ($-\\text{NH}_3^+$) at pH 7.4. Aspartate's carboxylate is negative, serine is polar but uncharged, and leucine is nonpolar.")
    bb.mc("A competitive inhibitor changes an enzyme's kinetics by", "raising the apparent $K_m$ while leaving $V_{max}$ unchanged", ["lowering $V_{max}$ and leaving $K_m$ unchanged", "lowering both $K_m$ and $V_{max}$", "raising $V_{max}$"],
         "The inhibitor competes with substrate for the active site, so more substrate is needed for half-maximal rate (higher apparent $K_m$), but enough substrate outcompetes it, so $V_{max}$ is unchanged. Lower $V_{max}$ with unchanged $K_m$ describes noncompetitive inhibition.")
    bb.mc("Where in the cell does the citric acid cycle take place in eukaryotes?", "Mitochondrial matrix", ["Cytosol", "Inner mitochondrial membrane", "Endoplasmic reticulum"],
         "The cycle's enzymes sit in the matrix; the one exception, succinate dehydrogenase, is bound to the inner membrane, where the electron transport chain runs. Glycolysis, not the citric acid cycle, takes place in the cytosol.")
    bb.mc("A mutation changes a codon from UAU to UAA. This is a", "nonsense mutation", ["silent mutation", "missense mutation", "frameshift mutation"], "UAA is a stop codon.")
    ps = p.section("ps", "Psychological, Social and Biological Foundations", 5, "none")
    ps.mc("A student studies better after being praised for effort. Praise here acts as", "positive reinforcement", ["negative reinforcement", "positive punishment", "extinction"],
         "Praise is added (positive) and the studying increases (reinforcement). Negative reinforcement would increase the behavior by removing something unpleasant, and punishment would decrease it.")
    ps.mc("Believing that one's own success comes from skill while others' success comes from luck is an example of", "self-serving bias", ["the bystander effect", "groupthink", "cognitive dissonance"],
         "Crediting your own success to an internal trait like skill while writing off others' success as luck protects self-esteem, which is the self-serving bias. Cognitive dissonance is the discomfort of holding conflicting beliefs, a different idea.")
    ps.mc("Which part of the brain is most associated with forming new long-term declarative memories?", "Hippocampus", ["Cerebellum", "Medulla", "Occipital lobe"],
         "The hippocampus consolidates new declarative (episodic and semantic) memories, which is why damage to it, as in patient H.M., prevents forming new ones. The cerebellum supports motor and procedural learning instead.")
    return p


def build():
    return [gre(), gmat(), lsat(), mcat()]
