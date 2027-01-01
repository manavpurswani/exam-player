"""More AP courses: Computer Science A, Computer Science Principles, Psychology, Microeconomics,
Macroeconomics and Environmental Science. Original questions. Java snippets are compiled and run
(when a JDK is on the machine) so the stated outputs are checked, not assumed."""
import math
import shutil
import subprocess
import tempfile
from pathlib import Path

from packlib import Pack, rubric3

CB = "College Board"
CED = "https://apcentral.collegeboard.org/media/pdf/"
CHECKED = "2026-12-27"


def java_output(body: str) -> str:
    """Run a Java snippet inside main() and return what it prints, or None without a JDK."""
    if not shutil.which("javac"):
        return None
    with tempfile.TemporaryDirectory() as d:
        src = Path(d) / "Main.java"
        src.write_text("import java.util.*;\npublic class Main {\n" + HELPERS + "\npublic static void main(String[] args) {\n" + body + "\n}\n}\n")
        subprocess.run(["javac", str(src)], check=True, capture_output=True)
        return subprocess.run(["java", "-cp", d, "Main"], check=True, capture_output=True, text=True).stdout.strip()


HELPERS = """
static int mystery(int n) { if (n <= 1) return 1; return n + mystery(n - 2); }
static int countEven(int[] a) { int c = 0; for (int v : a) if (v % 2 == 0) c++; return c; }
"""


def java_mc(s, code, correct, wrong, explanation=None, prompt="What is printed when this code runs?", run=None):
    out = java_output(run if run is not None else code)
    if out is not None and out != correct.strip("`"):
        raise AssertionError(f"Java printed {out!r}, expected {correct!r} for:\n{code}")
    s.mc(f"{prompt}\n\n```java\n{code}\n```", correct, wrong, explanation)


def csa():
    p = Pack("ap/computer-science-a.en.json", "community.ap.csa", "AP Computer Science A: Java", "Computer science", "AP Computer Science A", "AP", "secondary",
             syllabus={"body": CB, "name": "AP Computer Science A Course and Exam Description", "version": "revised course effective fall 2025 (four units)", "url": CED + "ap-computer-science-a-course-and-exam-description.pdf", "checked": CHECKED},
             description="Objects and methods, selection and iteration, class creation and data collections (arrays, ArrayList, 2D arrays), with a free-response method to write.",
             instructions="Java code. Assume needed imports are present. The real exam has 42 multiple-choice questions in 90 minutes and 4 free-response questions in 90 minutes; this set is shorter.",
             tags=["java", "loops", "arrays", "ArrayList", "2D arrays", "classes"], prefix="csa")
    s = p.section("mc", "Multiple choice", 25, "none")
    java_mc(s, 'int x = 7;\nint y = 2;\nSystem.out.println(x / y + x % y);', "4", ["4.5", "3", "5"], "Integer division gives 3 and the remainder is 1.")
    java_mc(s, 'String s = "computer";\nSystem.out.println(s.substring(3, 6));', "put", ["pute", "mpu", "omp"], "Characters at indices 3, 4 and 5.")
    java_mc(s, 'int total = 0;\nfor (int i = 1; i <= 10; i += 3) {\n    total += i;\n}\nSystem.out.println(total);', "22", ["15", "12", "35"], "$i$ takes 1, 4, 7, 10.")
    java_mc(s, 'int[] a = {4, 7, 2, 9, 6};\nSystem.out.println(countEven(a));', "3", ["2", "5", "4"], "4, 2 and 6 are even.", prompt="`countEven` returns how many values in its array argument are even. What is printed?")
    java_mc(s, 'System.out.println(mystery(7));', "16", ["28", "7", "13"], "$7 + 5 + 3 + 1 = 16$.",
            prompt="Consider\n\n```java\npublic static int mystery(int n) {\n    if (n <= 1) return 1;\n    return n + mystery(n - 2);\n}\n```\n\nWhat does `mystery(7)` return?", run='System.out.println(mystery(7));')
    java_mc(s, 'ArrayList<Integer> list = new ArrayList<>(List.of(5, 3, 8, 1));\nlist.remove(1);\nlist.add(1, 4);\nSystem.out.println(list);', "[5, 4, 8, 1]", ["[5, 3, 4, 1]", "[4, 5, 8, 1]", "[5, 4, 3, 8, 1]"],
            "`remove(1)` removes the element at index 1 (the 3); `add(1, 4)` inserts 4 there.")
    java_mc(s, 'int[][] g = {{1, 2, 3}, {4, 5, 6}};\nint sum = 0;\nfor (int c = 0; c < g[0].length; c++) {\n    sum += g[1][c];\n}\nSystem.out.println(sum);', "15", ["6", "21", "12"], "Row 1 holds 4, 5 and 6.")
    java_mc(s, 'int n = 0;\nint k = 1;\nwhile (k < 50) {\n    k *= 2;\n    n++;\n}\nSystem.out.println(n);', "6", ["5", "7", "50"], "$k$ goes 2, 4, 8, 16, 32, 64.")
    java_mc(s, 'boolean a = true, b = false;\nSystem.out.println(!(a && b) || b);', "true", ["false", "a compile error", "null"], "$a \\land b$ is false, so $\\lnot(a \\land b)$ is true.")
    java_mc(s, 'String w = "level";\nboolean same = true;\nfor (int i = 0; i < w.length() / 2; i++) {\n    if (w.charAt(i) != w.charAt(w.length() - 1 - i)) same = false;\n}\nSystem.out.println(same);', "true", ["false", "an index error", "level"], "The loop checks whether the word reads the same backward.")
    s.mc("A class `Point` has private fields `x` and `y`. Which is the best way for other classes to read `x`?", "Provide a public accessor method `getX()`", ["Make `x` public", "Make `x` static", "Read it with `Point.x`"])
    s.mc("Which loop header visits every element of `int[] arr` in reverse order?", "`for (int i = arr.length - 1; i >= 0; i--)`", ["`for (int i = arr.length; i > 0; i--)`", "`for (int i = arr.length - 1; i > 0; i--)`", "`for (int i = 0; i < arr.length; i--)`"],
         "The other headers go out of bounds, skip index 0, or never end.")
    f = p.section("frq", "Free response", 20, "none")
    f.long("Write the static method `longestRun`, which returns the length of the longest run of consecutive equal values in the nonempty array `nums`.\n\nFor `{2, 2, 5, 5, 5, 1, 5}` it returns 3; for `{4}` it returns 1.\n\n```java\npublic static int longestRun(int[] nums)\n```",
           [rubric3("Traversal", "No loop over the array.", "Loop has an off-by-one error or index out of bounds.", "Compares each element with its neighbor, staying in bounds."),
            rubric3("Run tracking", "No run counter.", "Counter not reset when the value changes.", "Increments on equal neighbors and resets to 1 otherwise."),
            rubric3("Result", "Doesn't return a length.", "Misses a run at the end or returns 0 for one element.", "Tracks the maximum and returns it, including a run that ends the array.")],
           model="```java\npublic static int longestRun(int[] nums) {\n    int best = 1, run = 1;\n    for (int i = 1; i < nums.length; i++) {\n        if (nums[i] == nums[i - 1]) run++;\n        else run = 1;\n        best = Math.max(best, run);\n    }\n    return best;\n}\n```")
    run = java_output("int[] a = {2, 2, 5, 5, 5, 1, 5}; int best = 1, run = 1; for (int i = 1; i < a.length; i++) { if (a[i] == a[i-1]) run++; else run = 1; best = Math.max(best, run); } System.out.println(best);")
    assert run in (None, "3")
    return p


CSP_REF = """AP-style pseudocode used here:

- `a ← expression` assigns a value
- `DISPLAY(x)` shows a value
- `REPEAT n TIMES { }` and `REPEAT UNTIL (condition) { }` are loops
- `FOR EACH item IN list { }` visits each element
- Lists start at index **1**; `LENGTH(list)` is the number of elements
- `APPEND(list, value)` adds to the end
- `a MOD b` is the remainder"""


def csp():
    p = Pack("ap/computer-science-principles.en.json", "community.ap.csp", "AP Computer Science Principles", "Computer science", "AP Computer Science Principles", "AP", "secondary",
             syllabus={"body": CB, "name": "AP Computer Science Principles Course and Exam Description", "version": "current course; College Board has announced a redesign for 2027-28", "url": CED + "ap-computer-science-principles-course-and-exam-description.pdf", "checked": CHECKED},
             description="Creative development, data, algorithms and programming, computer systems and networks, and the impact of computing, in the exam's four-option format with pseudocode.",
             instructions="The real end-of-course exam has 70 multiple-choice questions in 120 minutes, including some that need two answers. The Create performance task is done in class and isn't simulated here.",
             tags=["pseudocode", "data", "internet", "algorithms", "impact of computing"], prefix="csp")
    s = p.section("mc", "Multiple choice", 25, "none", reference=CSP_REF)
    s.mc("What is displayed?\n\n```\nx ← 3\ny ← x + 2\nx ← y * 2\nDISPLAY(x)\n```", "10", ["6", "5", "3"])
    s.mc("What is displayed?\n\n```\ncount ← 0\nREPEAT 4 TIMES\n{\n    count ← count + 3\n}\nDISPLAY(count)\n```", "12", ["7", "4", "3"])
    s.mc("What is displayed?\n\n```\nnums ← [4, 9, 2, 7]\ntotal ← 0\nFOR EACH n IN nums\n{\n    IF (n MOD 2 = 1)\n    {\n        total ← total + n\n    }\n}\nDISPLAY(total)\n```", "16", ["6", "22", "2"], "9 and 7 are odd.")
    s.mc("What is displayed?\n\n```\nlist ← [10, 20, 30]\nAPPEND(list, 40)\nDISPLAY(list[2] + LENGTH(list))\n```", "24", ["23", "34", "14"], "Lists start at index 1, so `list[2]` is 20, and the length is now 4.")
    s.mc("How many different values can be represented with 6 bits?", "64", ["6", "32", "36"])
    assert 2**6 == 64
    s.mc("What is the binary number 101101 in decimal?", "45", ["43", "54", "90"])
    assert int("101101", 2) == 45
    s.multi("Which **two** are examples of lossless compression? Select two answers.", ["Run-length encoding of a text file", "A ZIP archive of a spreadsheet"],
            ["Lowering a photo's resolution", "Saving audio at a lower bit rate"])
    s.mc("A sorted list has 1000 elements. What is the largest number of elements binary search may need to examine?", "10", ["1000", "500", "100"], "$2^{10} = 1024 \\ge 1000$.")
    s.mc("Which best describes how packets travel across the internet?", "Packets of one message may take different routes and arrive out of order", ["Every packet follows one fixed path", "Packets are always delivered in order", "Each message is sent as a single packet"])
    s.mc("A fault-tolerant network is one that", "keeps working when some devices or connections fail, using redundant paths", ["never has any failures", "uses only one path between devices", "encrypts every message"])
    s.mc("Which problem is an example of one that is **undecidable**?", "Deciding, for every program and input, whether the program halts", ["Sorting a list of numbers", "Finding the largest value in a list", "Checking whether a number is even"])
    s.mc("A model trained mostly on photos of one group of people performs worse on others. This is an example of", "bias in the training data", ["a hardware failure", "lossless compression", "a phishing attack"])
    return p


def psychology():
    p = Pack("ap/psychology.en.json", "community.ap.psychology", "AP Psychology", "Psychology", "AP Psychology", "AP", "secondary",
             syllabus={"body": CB, "name": "AP Psychology Course and Exam Description", "version": "revised course (five units), first exam May 2025", "url": CED + "ap-psychology-course-and-exam-description.pdf", "checked": CHECKED},
             description="Biological bases of behavior, cognition, development and learning, social psychology and personality, and mental and physical health, with an Article Analysis Question.",
             instructions="The real exam has 75 multiple-choice questions in 90 minutes and two free-response questions (an Article Analysis Question and an Evidence-Based Question) in 70 minutes. The study below is invented for practice.",
             tags=["research methods", "neuroscience", "cognition", "learning", "social psychology", "disorders"], prefix="psy")
    s = p.section("mc", "Multiple choice", 15, "none")
    s.mc("Damage to Broca's area is most likely to impair a person's ability to", "produce fluent speech", ["understand spoken language", "recognize faces", "form new long-term memories"])
    s.mc("Which neurotransmitter is most closely linked to muscle movement at the neuromuscular junction?", "Acetylcholine", ["Serotonin", "GABA", "Endorphins"])
    s.mc("A student remembers the first and last items on a list better than the middle ones. This is the", "serial position effect", ["misinformation effect", "spacing effect", "testing effect"])
    s.mc("A rat presses a lever more often after it learns that pressing removes a loud noise. This is", "negative reinforcement", ["positive punishment", "negative punishment", "extinction"])
    s.mc("A researcher finds that people who sleep more report higher mood, with $r = 0.45$. The most accurate conclusion is that", "sleep and mood are moderately and positively related", ["more sleep causes better mood", "better mood causes more sleep", "sleep explains 45% of mood"], "$r^2 \\approx 0.20$, and correlation alone doesn't show causation.")
    s.mc("A participant gives an obviously wrong answer after hearing several others give it first. This shows", "conformity", ["obedience", "social facilitation", "deindividuation"])
    s.mc("Assuming a coworker is late because she is lazy, while blaming your own lateness on traffic, is an example of", "the fundamental attribution error (actor-observer bias)", ["the halo effect", "cognitive dissonance", "the mere-exposure effect"])
    s.mc("According to Erikson, the main challenge of adolescence is", "identity versus role confusion", ["trust versus mistrust", "intimacy versus isolation", "industry versus inferiority"])
    s.mc("Persistent low mood for at least two years, less severe than major depression, describes", "persistent depressive disorder", ["bipolar I disorder", "generalized anxiety disorder", "seasonal affective disorder"])
    s.mc("In a double-blind drug trial, who does not know which participants receive the drug?", "Both the participants and the researchers who interact with them", ["Only the participants", "Only the researchers", "Neither group; everyone knows"])
    s.mc("Which is a heuristic that judges likelihood by how easily examples come to mind?", "Availability heuristic", ["Representativeness heuristic", "Algorithm", "Functional fixedness"])
    s.mc("The part of the brain most involved in forming new explicit memories is the", "hippocampus", ["cerebellum", "medulla", "occipital lobe"])
    a = p.section("aaq", "Article Analysis Question", 25, "none")
    p.stimulus("psy-study", "**Invented study summary.** Researchers recruited 120 university students and randomly assigned them to study a list of 40 words either in silence (control) or while instrumental music played. One week later, all students recalled as many words as they could in a quiet room. The music group recalled a mean of 14.2 words (SD 3.1) and the silent group 16.8 words (SD 3.4); the difference was statistically significant ($p < .01$). All students gave informed consent and were debriefed.", "Study")
    a.long("Using the study above:\n\n(a) Identify the research method used.\n(b) State the operational definition of the dependent variable.\n(c) Describe what the means and standard deviations show.\n(d) Identify one ethical guideline the researchers followed.\n(e) Explain one limit on generalizing the findings.\n(f) Explain how the encoding specificity principle could account for the result.",
           [("Research method", [(0, "Not identified."), (1, "Experiment, justified by random assignment to conditions.")]),
            ("Dependent variable", [(0, "Missing or vague."), (1, "Number of words recalled one week later.")]),
            ("Statistics", [(0, "Missing or wrong."), (1, "Music group recalled fewer words on average; the spreads were similar.")]),
            ("Ethics", [(0, "Missing."), (1, "Informed consent or debriefing.")]),
            ("Generalizability", [(0, "Missing."), (1, "University students only, or one word-list task, so results may not apply to other people or material.")]),
            ("Argument", [(0, "Missing."), (1, "Names encoding specificity: recall is better when retrieval context matches encoding."), (2, "Applies it: music at study but silence at recall is a context mismatch, which lowers recall.")])],
           model="(a) An experiment: participants were randomly assigned to conditions. (b) The number of words each student recalled after one week. (c) The music group's mean (14.2) was lower than the silent group's (16.8), with similar standard deviations, so the groups varied about equally around different centers. (d) Informed consent (or debriefing). (e) The sample is all university students, so the effect may differ for younger or older people. (f) Encoding specificity says memory works best when the retrieval context matches the encoding context; the music group learned with music but recalled in silence, a mismatch, so their recall suffered.",
           stimulus="psy-study")
    return p


ECON_OPTS = 5


def micro():
    p = Pack("ap/microeconomics.en.json", "community.ap.micro", "AP Microeconomics", "Economics", "AP Microeconomics", "AP", "secondary",
             syllabus={"body": CB, "name": "AP Microeconomics Course and Exam Description", "version": "current edition (six units)", "url": CED + "ap-microeconomics-course-and-exam-description.pdf", "checked": CHECKED},
             description="Scarcity, supply and demand, costs and perfect competition, imperfect competition, factor markets and market failure, with a graphing-free long question.",
             instructions="The real exam has 60 multiple-choice questions in 70 minutes and three free-response questions in 60 minutes (including 10 minutes of reading). A four-function calculator is allowed on the free response.",
             tags=["supply and demand", "elasticity", "costs", "monopoly", "factor markets", "externalities"], prefix="mic")
    s = p.section("mc", "Multiple choice", 20, "none")
    s.mc("If the price of a good rises from \\$10 to \\$12 and quantity demanded falls from 100 to 90, demand over this range is (using the simple percentage method)", "inelastic", ["elastic", "unit elastic", "perfectly elastic", "perfectly inelastic"], "$-10\\% / 20\\% = -0.5$, so $|E_d| < 1$.")
    s.mc("A decrease in the price of a substitute good, other things equal, causes the demand for a good to", "decrease", ["increase", "stay the same", "become perfectly elastic", "shift only if supply also shifts"])
    s.mc("A price ceiling set below the equilibrium price causes", "a shortage", ["a surplus", "no change in quantity", "an increase in quantity supplied", "lower deadweight loss"])
    s.mc("A perfectly competitive firm maximizes profit where", "price equals marginal cost", ["price equals average total cost", "total revenue is largest", "average variable cost is lowest", "marginal revenue exceeds marginal cost"])
    s.mc("In the short run, a perfectly competitive firm should shut down when price falls below the minimum of", "average variable cost", ["average total cost", "marginal cost", "average fixed cost", "marginal revenue"])
    s.mc("Compared with a perfectly competitive industry with the same costs, a single-price monopoly produces", "less output at a higher price", ["more output at a lower price", "the same output at a higher price", "less output at a lower price", "more output at a higher price"])
    s.mc("A firm hires workers until the marginal revenue product of labor equals", "the wage, in a competitive labor market", ["the price of the product", "the marginal product of labor", "average revenue", "zero"])
    mp, price = 4, 15
    s.mc(f"A worker adds {mp} units of output per hour, and each unit sells for \\${price} in a competitive market. The marginal revenue product of that worker is", f"\\${mp * price}", [f"\\${mp + price}", f"\\${price}", f"\\${mp}", f"\\${price // mp}"])
    s.mc("A factory's pollution harms nearby residents. Without intervention, the market produces", "more than the socially optimal quantity", ["less than the socially optimal quantity", "exactly the socially optimal quantity", "no output", "a public good"])
    s.mc("Which is an example of a public good?", "A lighthouse's warning light", ["A sandwich", "A seat on a train", "A cable TV subscription", "A private gym membership"])
    s.mc("Two firms each choose a high or low price. Each earns more by choosing low no matter what the other does. Choosing low is", "a dominant strategy for each firm", ["never a Nash equilibrium", "collusion", "a natural monopoly outcome", "price discrimination"])
    s.mc("A per-unit tax on a good with perfectly inelastic demand is paid", "entirely by buyers", ["entirely by sellers", "equally by buyers and sellers", "by neither", "by the government"])
    f = p.section("frq", "Free response", 25, "basic")
    f.long("A monopolist faces the demand schedule below and has a constant marginal cost of \\$4.\n\n| Price (\\$) | 12 | 10 | 8 | 6 | 4 |\n|---|---|---|---|---|---|\n| Quantity | 1 | 2 | 3 | 4 | 5 |\n\n(a) Calculate total revenue and marginal revenue at each quantity.\n(b) Identify the profit-maximizing quantity and price.\n(c) Identify the allocatively efficient quantity and explain why the monopolist doesn't produce it.\n(d) If the firm could practice perfect price discrimination, what quantity would it produce?",
           [rubric3("Revenue", "Missing or mostly wrong.", "Total revenue right but marginal revenue wrong.", "TR: 12, 20, 24, 24, 20; MR: 12, 8, 4, 0, −4."),
            rubric3("Profit maximum", "Missing.", "Right rule, wrong row.", "MR = MC at $Q = 3$, so price \\$8. Also full credit: $Q = 2$ at \\$10, justified by equal profit of \\$12 at $Q = 2$ and $Q = 3$."),
            rubric3("Efficiency", "Missing.", "Right quantity, no explanation.", "Efficient at $P = MC$: $Q = 5$. The monopolist stops where MR = MC because selling more means cutting the price on every unit."),
            rubric3("Price discrimination", "Missing.", "Answer without reason.", "$Q = 5$: with each unit sold at its own price, MR equals price, so it produces where $P = MC$.")],
           model="(a) TR = 12, 20, 24, 24, 20; MR = 12, 8, 4, 0, −4. (b) MR = MC = 4 at $Q = 3$; price \\$8. (Profit is \\$12 at both $Q = 2$ and $Q = 3$, so $Q = 2$ at \\$10 is also accepted with that reasoning; the MR = MC rule picks $Q = 3$.) (c) Allocative efficiency is where $P = MC$: $Q = 5$ at \\$4. The monopolist produces less because to sell more it must lower the price on all units, so MR falls below price. (d) Under perfect price discrimination MR equals the demand price, so it produces $Q = 5$.")
    tr = [pp * q for pp, q in zip([12, 10, 8, 6, 4], [1, 2, 3, 4, 5])]
    assert tr == [12, 20, 24, 24, 20] and [b - a for a, b in zip([0] + tr, tr)] == [12, 8, 4, 0, -4]
    return p


def macro():
    p = Pack("ap/macroeconomics.en.json", "community.ap.macro", "AP Macroeconomics", "Economics", "AP Macroeconomics", "AP", "secondary",
             syllabus={"body": CB, "name": "AP Macroeconomics Course and Exam Description", "version": "current edition (six units)", "url": CED + "ap-macroeconomics-course-and-exam-description.pdf", "checked": CHECKED},
             description="Economic indicators, national income and price determination, the financial sector, stabilization policy and the open economy.",
             instructions="The real exam has 60 multiple-choice questions in 70 minutes and three free-response questions in 60 minutes (including 10 minutes of reading).",
             tags=["GDP", "inflation", "AD-AS", "money", "fiscal policy", "monetary policy", "exchange rates"], prefix="mac")
    s = p.section("mc", "Multiple choice", 20, "none")
    s.mc("Which is counted in this year's GDP?", "A new car produced and sold this year", ["A used car sold this year", "A government transfer payment", "The purchase of shares of stock", "Unpaid household work"])
    s.mc("Nominal GDP is \\$1200 billion and the GDP deflator is 120. Real GDP is", "\\$1000 billion", ["\\$1440 billion", "\\$1200 billion", "\\$100 billion", "\\$10 billion"])
    s.mc("A worker who loses a job because a robot now does it is", "structurally unemployed", ["frictionally unemployed", "cyclically unemployed", "seasonally unemployed", "not in the labor force"])
    s.mc("If the marginal propensity to save is 0.25, an increase in government spending of \\$20 billion can increase real GDP by at most", "\\$80 billion", ["\\$20 billion", "\\$5 billion", "\\$25 billion", "\\$100 billion"], "Multiplier $= 1/0.25 = 4$.")
    s.mc("A reserve requirement of 10% and new deposits of \\$500 give a maximum change in the money supply through bank lending of", "\\$4500", ["\\$5000", "\\$500", "\\$450", "\\$50"], "Excess reserves \\$450 times the money multiplier 10.")
    s.mc("To fight a recession, a central bank with ample reserves would most likely", "lower its administered rates, such as the interest on reserves", ["sell government bonds", "raise the discount rate", "raise interest on reserves", "increase taxes"])
    s.mc("In the short run, a negative supply shock such as a sharp rise in oil prices causes", "higher price level and lower real output", ["lower price level and higher output", "higher price level and higher output", "lower price level and lower output", "no change in output"])
    s.mc("In the long run, an increase in aggregate demand from an output level at full employment leads to", "a higher price level with output back at potential", ["permanently higher real output", "a lower price level", "higher unemployment", "a recession"])
    s.mc("The crowding-out effect describes how government borrowing can", "raise interest rates and reduce private investment", ["lower interest rates", "increase net exports", "reduce the price level", "increase the money supply"])
    s.mc("If a country's real interest rates rise relative to other countries, its currency tends to", "appreciate", ["depreciate", "stay fixed", "be devalued by law", "become worthless"])
    s.mc("On the long-run Phillips curve, the unemployment rate is", "the natural rate, at any inflation rate", ["zero", "inversely related to inflation", "always rising", "equal to the inflation rate"])
    s.mc("A nominal interest rate of 7% with expected inflation of 3% gives a real interest rate of about", "4%", ["10%", "3%", "7%", "21%"])
    f = p.section("frq", "Free response", 25, "basic")
    f.long("An economy is in a short-run equilibrium with real output below full employment.\n\n(a) Describe the output gap and the state of unemployment.\n(b) Identify one fiscal policy that could close the gap and explain its effect on aggregate demand, real output and the price level.\n(c) If the government finances the policy by borrowing, explain the effect on the real interest rate in the loanable funds market.\n(d) Explain how the change in (c) could affect long-run economic growth.",
           [rubric3("Gap", "Missing.", "Names a gap but not the unemployment effect.", "Negative (recessionary) gap; unemployment is above the natural rate."),
            rubric3("Fiscal policy", "Missing or wrong direction.", "Right policy, incomplete chain.", "Raise government spending or cut taxes: AD shifts right, real output and the price level rise."),
            rubric3("Loanable funds", "Missing.", "Right direction, no reason.", "Government borrowing raises demand for loanable funds (or cuts supply), so the real interest rate rises."),
            rubric3("Growth", "Missing.", "Vague.", "Higher real rates crowd out private investment, slowing growth of the capital stock and long-run growth.")],
           model="(a) A negative output gap: real GDP is below potential and unemployment is above the natural rate. (b) Increase government spending (or cut taxes). AD shifts right, so real output and the price level both rise. (c) Borrowing increases the demand for loanable funds, raising the real interest rate. (d) A higher real interest rate reduces private investment (crowding out), so the capital stock grows more slowly and long-run growth is lower than it would otherwise be.")
    return p


def apes():
    p = Pack("ap/environmental-science.en.json", "community.ap.apes", "AP Environmental Science", "Environmental science", "AP Environmental Science", "AP", "secondary",
             syllabus={"body": CB, "name": "AP Environmental Science Course and Exam Description", "version": "current edition with 2026-27 clarifications", "url": CED + "ap-environmental-science-course-and-exam-description.pdf", "checked": CHECKED},
             description="Ecosystems, biodiversity, populations, earth systems, land and water use, energy, pollution and global change, with a calculation question.",
             instructions="The real exam has 80 multiple-choice questions in 90 minutes and three free-response questions in 70 minutes. A calculator is allowed. Show your working on calculations.",
             tags=["ecosystems", "populations", "energy", "pollution", "climate change", "calculations"], prefix="es")
    s = p.section("mc", "Multiple choice and numeric", 25, "scientific")
    s.mc("Roughly what percentage of energy passes from one trophic level to the next?", "10%", ["1%", "50%", "90%"])
    s.num("Producers in an ecosystem capture 50 000 kcal. Using the 10% rule, how much energy reaches tertiary consumers?", 50, unit="kcal", explanation="$50\\,000 \\to 5000 \\to 500 \\to 50$.")
    s.num("A population grows at 3.5% per year. Using the rule of 70, how many years does it take to double?", 70 / 3.5, tolerance=0.01, unit="years")
    s.mc("A species with many offspring, little parental care and early maturity is", "r-selected", ["K-selected", "a keystone species", "an indicator species"])
    s.mc("Which process converts atmospheric N₂ into ammonia?", "Nitrogen fixation", ["Denitrification", "Nitrification", "Assimilation"])
    s.mc("A country with high birth rates and falling death rates is in which stage of the demographic transition?", "Stage 2", ["Stage 1", "Stage 3", "Stage 4"])
    s.mc("Which gas is mainly responsible for the formation of acid rain?", "Sulfur dioxide", ["Carbon monoxide", "Methane", "Ozone"])
    s.mc("Excess nitrogen and phosphorus running off farms into a lake most often leads to", "eutrophication and low dissolved oxygen", ["higher biodiversity", "lower algae growth", "colder water"])
    s.mc("Which energy source produces electricity without directly emitting CO₂ during operation but creates long-lived radioactive waste?", "Nuclear fission", ["Natural gas", "Coal", "Biomass"])
    kwh = 60 * 5 * 365 / 1000
    s.num("A 60 W bulb runs 5 hours a day for a year (365 days). How many kWh does it use?", kwh, tolerance=0.1, unit="kWh")
    s.num("At \\$0.15 per kWh, what does that cost per year, in dollars?", round(kwh * 0.15, 2), tolerance=0.02)
    f = p.section("frq", "Free response", 20, "scientific")
    f.long("A town's coal power plant emits 2.0 million tonnes of CO₂ a year. The town proposes replacing half its output with wind turbines.\n\n(a) Calculate the CO₂ emissions avoided per year if the plan works as described.\n(b) Describe one environmental benefit of the switch other than lower CO₂.\n(c) Identify one drawback of wind power and propose a way to reduce it.\n(d) Explain how lower CO₂ emissions affect ocean acidity.",
           [rubric3("Calculation", "Missing.", "Right method, arithmetic slip or no units.", "1.0 million tonnes of CO₂ per year, with working."),
            rubric3("Benefit", "Missing.", "Vague.", "Less SO₂/NOₓ/particulates (less acid rain, smog or respiratory illness), or less mining and fly ash."),
            rubric3("Drawback and fix", "Missing.", "Drawback without a fix.", "E.g. intermittency, fixed with storage or a mixed grid; or bird and bat deaths, reduced by siting or curtailment at peak migration."),
            rubric3("Ocean chemistry", "Missing.", "States less acidity without the mechanism.", "Less CO₂ dissolving forms less carbonic acid, so pH falls more slowly (acidification slows).")],
           model="(a) Half of 2.0 million tonnes: 1.0 million tonnes of CO₂ a year avoided. (b) Less sulfur dioxide and nitrogen oxides, so less acid rain and fewer respiratory problems. (c) Wind is intermittent; pair it with battery storage or other low-carbon sources. (d) Oceans absorb CO₂, which forms carbonic acid and lowers pH; emitting less CO₂ slows ocean acidification.")
    return p


def build():
    return [csa(), csp(), psychology(), micro(), macro(), apes()]
