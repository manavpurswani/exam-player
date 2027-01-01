"""National systems: Spain PAU, Argentina, France bac, Germany Abitur, India CBSE/JEE/NEET, China gaokao, Brazil ENEM.
Original questions in each system's language; answers computed."""
import math
from fractions import Fraction as F

import sympy as sp

from packlib import Pack, rubric3

x, y, t = sp.symbols("x y t")


def dc(v, n):
    """A number with n decimals and a decimal comma, for LaTeX in the Spanish, French and German packs."""
    return f"{v:.{n}f}".replace(".", "{,}")


def pau():
    p = Pack("es/pau-matematicas-ii.es.json", "community.es.pau-matematicas-ii", "PAU Matemáticas II: práctica", "Matemáticas", "2.º de Bachillerato (Ciencias y Tecnología)", "PAU (Spain)", "secondary", language="es",
             syllabus={"body": "Ministerio de Educación, Formación Profesional y Deportes", "name": "Real Decreto 243/2022 (Bachillerato), Matemáticas II",
                       "version": "LOMLOE; PAU según el RD 534/2024, modificado por el RD 482/2025", "url": "https://www.boe.es/buscar/act.php?id=BOE-A-2022-5521"},
             description="Álgebra, análisis, geometría y probabilidad de Matemáticas II, con preguntas de contexto como en la PAU desde 2025. Cada comunidad publica su propio examen.",
             instructions="Un único ejercicio de 90 minutos, como en la PAU. Puedes usar una calculadora científica no programable. Justifica tus respuestas.",
             tags=["matrices", "sistemas", "derivadas", "integrales", "geometría", "probabilidad"], prefix="pau")
    s = p.section("ej", "Ejercicio de Matemáticas II", 90, "scientific")
    A = sp.Matrix([[1, 2, 0], [0, 1, 3], [2, 0, 1]])
    s.num("Calcula el determinante de $A = \\begin{pmatrix}1 & 2 & 0\\\\0 & 1 & 3\\\\2 & 0 & 1\\end{pmatrix}$.", int(A.det()),
          explanation=f"Desarrollando por la primera fila: $1 \\cdot (1 \\cdot 1 - 3 \\cdot 0) - 2 \\cdot (0 \\cdot 1 - 3 \\cdot 2) + 0 = 1 + 12 = {int(A.det())}$.")
    a = sp.symbols("a")
    M = sp.Matrix([[1, 1, 1], [1, a, 1], [1, 1, a]])
    crit = sorted(sp.solve(M.det(), a))
    s.mc("Para el sistema $\\begin{cases} x + y + z = 1 \\\\ x + ay + z = 2 \\\\ x + y + az = 3 \\end{cases}$, ¿para qué valor de $a$ el sistema es incompatible?", "$a = 1$", ["$a = 0$", "$a = -1$", "Para ningún valor de $a$"],
         "El determinante es $(a-1)^2$; se anula solo en $a = 1$. Entonces la primera y la segunda ecuación tienen el mismo primer miembro y distinto término independiente.")
    assert crit == [1]
    lim = sp.limit((sp.exp(x) - 1 - x) / x**2, x, 0)
    s.num("Calcula $\\displaystyle\\lim_{x\\to 0}\\frac{e^x - 1 - x}{x^2}$. Da el resultado en forma decimal.", float(lim), tolerance=1e-9, explanation="Aplicando L'Hôpital dos veces: $\\frac{e^x}{2} \\to \\frac12$.")
    s.math("Calcula la derivada de $f(x) = \\ln(x^2 + 4)$.", ["\\frac{2x}{x^2+4}"], sp.diff(sp.log(x**2 + 4), x),
           explanation="Regla de la cadena: $(\\ln u)' = \\frac{u'}{u}$ con $u = x^2 + 4$ y $u' = 2x$.")
    area = sp.integrate((4 - x**2), (x, -2, 2))
    s.num("Calcula el área del recinto limitado por la parábola $y = 4 - x^2$ y el eje $OX$. Da el resultado con dos decimales.", round(float(area), 2), tolerance=0.01, unit="u²",
          explanation="$\\int_{-2}^{2}(4 - x^2)\\,dx = \\frac{32}{3} \\approx 10{,}67$.")
    d = abs(2 * 1 - 2 * 3 + 1 * (-1) - 4) / math.sqrt(4 + 4 + 1)
    s.num("Calcula la distancia del punto $P(1, 3, -1)$ al plano $\\pi: 2x - 2y + z = 4$.", d, tolerance=0.001, unit="u",
          explanation="$d = \\frac{|2 - 6 - 1 - 4|}{\\sqrt{9}} = \\frac{9}{3} = 3$.")
    pd = 0.02 * 0.95 / (0.02 * 0.95 + 0.98 * 0.03)
    s.num("Una prueba detecta una enfermedad que tiene el 2 % de la población. Si la persona está enferma, da positivo el 95 % de las veces; si está sana, da positivo (falso positivo) el 3 %. Una persona da positivo. ¿Cuál es la probabilidad de que esté enferma? Da tres decimales.",
          round(pd, 3), tolerance=0.001, explanation=f"Teorema de Bayes: $\\frac{{0{{,}}02 \\cdot 0{{,}}95}}{{0{{,}}02 \\cdot 0{{,}}95 + 0{{,}}98 \\cdot 0{{,}}03}} \\approx {dc(pd, 3)}$.")
    from scipy.stats import norm
    pz = norm.cdf(1.5) - norm.cdf(-1)
    s.num("El tiempo que tarda un autobús en hacer su recorrido sigue una normal de media 40 min y desviación típica 4 min. ¿Qué probabilidad hay de que tarde entre 36 y 46 min? Da cuatro decimales.", round(pz, 4), tolerance=0.0005,
          explanation=f"Tipificando, $z = \\frac{{36 - 40}}{{4}} = -1$ y $z = \\frac{{46 - 40}}{{4}} = 1{{,}}5$, así que $P(-1 < Z < 1{{,}}5) = \\Phi(1{{,}}5) - \\Phi(-1) \\approx {dc(norm.cdf(1.5), 4)} - {dc(norm.cdf(-1), 4)} = {dc(pz, 4)}$.")
    s.long("Una empresa fabrica cajas sin tapa a partir de láminas cuadradas de cartón de 30 cm de lado, recortando un cuadrado de lado $x$ en cada esquina y doblando los bordes.\n\n**a)** Expresa el volumen $V(x)$ de la caja e indica su dominio.\n\n**b)** Halla el valor de $x$ que hace máximo el volumen y justifica que es un máximo.\n\n**c)** Calcula ese volumen máximo.",
           [rubric3("a) Función y dominio", "Incorrecta.", "Función correcta sin dominio, o al revés.", "$V(x) = x(30 - 2x)^2$ con $0 < x < 15$."),
            rubric3("b) Máximo", "Sin método.", "Deriva bien pero no justifica o no descarta $x = 15$.", "$V'(x) = (30-2x)(30-6x) = 0$; en el dominio, $x = 5$; $V''(5) < 0$ o cambio de signo, máximo."),
            rubric3("c) Volumen", "Falta.", "Error de cálculo.", "$V(5) = 5 \\cdot 20^2 = 2000$ cm³.")],
           model="**a)** La base mide $30 - 2x$ y la altura $x$: $V(x) = x(30 - 2x)^2$, con $0 < x < 15$.\n\n**b)** $V'(x) = (30 - 2x)^2 - 4x(30 - 2x) = (30 - 2x)(30 - 6x)$. Se anula en $x = 15$ (fuera del dominio) y en $x = 5$. $V'$ pasa de positiva a negativa en $x = 5$, luego es un máximo.\n\n**c)** $V(5) = 5 \\cdot 20^2 = 2000$ cm³.", math=True)
    V = x * (30 - 2 * x)**2
    assert 5 in sp.solve(sp.diff(V, x), x) and V.subs(x, 5) == 2000 and sp.diff(V, x, 2).subs(x, 5) < 0
    return p


def argentina():
    p = Pack("ar/matematica-secundaria.es.json", "community.ar.matematica-secundaria", "Matemática para el final de la secundaria", "Matemática", "Ciclo orientado de la secundaria", "Argentina", "secondary", language="es",
             syllabus={"body": "Consejo Federal de Educación", "name": "Núcleos de Aprendizajes Prioritarios (NAP) de Matemática, ciclo orientado",
                       "version": "NAP vigentes; cada jurisdicción define su diseño curricular", "url": "https://www.argentina.gob.ar/nucleos-de-aprendizaje-prioritarios"},
             description="Funciones, ecuaciones, trigonometría, estadística y probabilidad del ciclo orientado. No es un examen nacional: practica los contenidos comunes de los NAP.",
             instructions="Puedes usar calculadora científica. Escribe los decimales con coma o con punto; los dos valen.", tags=["funciones", "ecuaciones", "trigonometría", "estadística", "probabilidad"], prefix="ar")
    s = p.section("ej", "Ejercitación", 40, "scientific")
    assert sp.solve(3 * (x - 2) - (2 * x + 5), x) == [11]
    s.num("Resuelve la ecuación $3(x - 2) = 2x + 5$.", 11,
          explanation="Aplica la distributiva: $3x - 6 = 2x + 5$. Restando $2x$ y sumando 6 en ambos miembros queda $x = 11$.")
    s.mc("¿Cuál es la pendiente de la recta que pasa por $(1, 2)$ y $(4, 11)$?", "$3$", ["$\\frac13$", "$9$", "$-3$"],
         "$m = \\frac{11 - 2}{4 - 1} = \\frac{9}{3} = 3$. La opción $\\frac13$ sale de dividir al revés, la variación de $x$ entre la de $y$.")
    v = (-(-6) / 2, (3**2) - 6 * 3 + 5)
    s.mc("¿Cuál es el vértice de la parábola $y = x^2 - 6x + 5$?", "$(3, -4)$", ["$(-3, 32)$", "$(6, 5)$", "$(3, 4)$"],
         "$x_v = -\\frac{b}{2a} = \\frac{6}{2} = 3$, y sustituyendo, $y_v = 3^2 - 6 \\cdot 3 + 5 = -4$. El punto $(-3, 32)$ aparece si olvidas el signo menos de $-\\frac{b}{2a}$.")
    assert v == (3, -4)
    s.num("Resuelve $2^{x+1} = 32$.", 4, explanation="Escribe $32 = 2^5$. Con la misma base, los exponentes son iguales: $x + 1 = 5$, así que $x = 4$.")
    s.num("En un triángulo rectángulo, la hipotenusa mide 10 cm y un ángulo agudo mide 30°. ¿Cuánto mide el cateto opuesto a ese ángulo?", 5, unit="cm",
          explanation="$\\operatorname{sen} 30° = \\frac{\\text{opuesto}}{\\text{hipotenusa}}$, así que el cateto opuesto mide $10 \\cdot \\frac12 = 5$ cm.")
    s.num("Un celular cuesta \\$240 000 y tiene un 15 % de descuento. ¿Cuánto se paga, en pesos?", 240000 * 0.85,
          explanation="Con un 15 % de descuento pagas el 85 % del precio: $240\\,000 \\cdot 0{,}85 = 204\\,000$ pesos.")
    assert 240000 * 0.85 == 204000
    datos = [6, 7, 7, 8, 9, 10, 10, 10]
    s.num("Las notas de un grupo son 6, 7, 7, 8, 9, 10, 10, 10. ¿Cuál es el promedio? Da dos decimales.", round(sum(datos) / len(datos), 2), tolerance=0.005,
          explanation=f"Las notas suman {sum(datos)} y son {len(datos)}: $\\frac{{{sum(datos)}}}{{{len(datos)}}} = {dc(sum(datos) / len(datos), 3)} \\approx {dc(round(sum(datos) / len(datos), 2), 2)}$.")
    s.mc("Con los mismos datos, ¿cuál es la moda?", "$10$", ["$7$", "$8{,}375$", "$8{,}5$"],
         "La moda es el valor que más se repite: el 10 aparece tres veces. $8{,}375$ es el promedio y $8{,}5$ la mediana.")
    s.num("Se tiran dos dados comunes. ¿Cuál es la probabilidad de que la suma sea 7? Da tres decimales.", round(6 / 36, 3), tolerance=0.001,
          explanation=f"Hay 6 casos favorables, $(1, 6), (2, 5), \\ldots, (6, 1)$, entre 36 igualmente probables: $\\frac{{6}}{{36}} \\approx {dc(6 / 36, 3)}$.")
    s.long("La población de una ciudad era de 50 000 habitantes en 2020 y crece un 2 % por año.\n\n**a)** Escribe una fórmula para la población $P(t)$, con $t$ en años desde 2020.\n\n**b)** Estima la población en 2030.\n\n**c)** ¿En qué año supera los 70 000 habitantes por primera vez? Explica cómo lo calculas.",
           [rubric3("a) Modelo", "Lineal o incorrecto.", "Exponencial con un error en la base.", "$P(t) = 50\\,000 \\cdot 1{,}02^t$."),
            rubric3("b) Estimación", "Incorrecta.", "Planteo correcto, error de cuenta.", "$P(10) \\approx 60\\,950$ habitantes."),
            rubric3("c) Año", "Sin método.", "Usa logaritmos o tanteo pero se equivoca de año.", "$1{,}02^t > 1{,}4 \\Rightarrow t > 16{,}99$, así que en 2037.")],
           model="**a)** $P(t) = 50\\,000 \\cdot 1{,}02^t$.\n\n**b)** $P(10) = 50\\,000 \\cdot 1{,}02^{10} \\approx 60\\,950$ habitantes.\n\n**c)** $50\\,000 \\cdot 1{,}02^t > 70\\,000 \\iff t > \\frac{\\ln 1{,}4}{\\ln 1{,}02} \\approx 16{,}99$. Con $t = 17$ se supera: año 2037.", math=True)
    assert round(50000 * 1.02**10) == 60950 and 16 < math.log(1.4) / math.log(1.02) < 17
    return p


def bac():
    p = Pack("fr/bac-specialite-maths.fr.json", "community.fr.bac-specialite-maths", "Bac spécialité mathématiques : entraînement", "Mathématiques", "Terminale générale, spécialité mathématiques", "Baccalauréat", "secondary", language="fr",
             syllabus={"body": "Ministère de l'Éducation nationale", "name": "Programme de spécialité de mathématiques de terminale générale",
                       "version": "arrêté du 19-7-2019, en vigueur jusqu'en 2026-2027 (remplacé à la rentrée 2027)", "url": "https://www.education.gouv.fr/bo/19/Special8/MENE1921246A.htm"},
             description="Suites, limites, fonctions, logarithme, intégration, géométrie dans l'espace et probabilités du programme de terminale.",
             instructions="Calculatrice autorisée en mode examen. Justifiez vos réponses dans les questions rédigées.", tags=["suites", "logarithme", "intégrales", "géométrie dans l'espace", "loi binomiale"], prefix="bac")
    s = p.section("ex", "Exercices", 60, "graphing")
    s.num("La suite $(u_n)$ est géométrique de premier terme $u_0 = 3$ et de raison $2$. Calculez $u_5$.", 3 * 2**5,
          explanation=f"Pour une suite géométrique, $u_n = u_0 \\times q^n$, donc $u_5 = 3 \\times 2^5 = {3 * 2**5}$.")
    s.mc("Quelle est la limite de $\\dfrac{3n^2 + 1}{n^2 - n}$ quand $n \\to +\\infty$ ?", "$3$", ["$+\\infty$", "$0$", "$1$"],
         "En factorisant par $n^2$ : $\\dfrac{3 + 1/n^2}{1 - 1/n} \\to \\dfrac{3}{1} = 3$. Numérateur et dénominateur ont le même degré, donc la limite est le quotient des coefficients dominants, et non $+\\infty$.")
    assert sp.limit((3 * x**2 + 1) / (x**2 - x), x, sp.oo) == 3
    s.math("Dérivez $f(x) = x\\ln x - x$ sur $]0 ; +\\infty[$.", ["\\ln x", "\\ln(x)"], sp.diff(x * sp.log(x) - x, x),
           explanation="Dérivée d'un produit : $(x\\ln x)' = 1 \\times \\ln x + x \\times \\frac1x = \\ln x + 1$. On retranche la dérivée de $x$, qui vaut $1$ : $f'(x) = \\ln x$.")
    s.num("Résolvez $\\ln(2x - 1) = 0$.", 1, explanation="$\\ln(2x - 1) = 0 \\iff 2x - 1 = e^0 = 1$, soit $x = 1$, qui vérifie bien la condition $2x - 1 > 0$.")
    I = sp.integrate(sp.exp(2 * x), (x, 0, 1))
    s.num("Calculez $\\displaystyle\\int_0^1 e^{2x}\\,dx$. Donnez une valeur arrondie au centième.", round(float(I), 2), tolerance=0.005, explanation="$\\left[\\tfrac12 e^{2x}\\right]_0^1 = \\frac{e^2 - 1}{2} \\approx 3{,}19$.")
    from scipy.stats import binom
    pb = 1 - binom.cdf(1, 10, 0.1)
    s.num("Une machine produit 10 % de pièces défectueuses. On prélève 10 pièces (tirages indépendants). Quelle est la probabilité d'obtenir au moins 2 pièces défectueuses ? Arrondissez au millième.", round(pb, 3), tolerance=0.001,
          explanation=f"Le nombre $X$ de pièces défectueuses suit $\\mathcal{{B}}(10 ; 0{{,}}1)$. On passe par l'événement contraire : $P(X \\ge 2) = 1 - P(X = 0) - P(X = 1) = 1 - 0{{,}}9^{{10}} - 10 \\times 0{{,}}1 \\times 0{{,}}9^9 \\approx {dc(pb, 3)}$.")
    s.mc("Dans un repère orthonormé de l'espace, les vecteurs $\\vec u(1 ; 2 ; -1)$ et $\\vec v(3 ; -1 ; 1)$ sont", "orthogonaux", ["colinéaires", "de même norme", "égaux"], "$\\vec u \\cdot \\vec v = 3 - 2 - 1 = 0$.")
    s.mc("Une équation cartésienne du plan passant par $A(1 ; 0 ; 2)$ et de vecteur normal $\\vec n(2 ; -1 ; 3)$ est", "$2x - y + 3z - 8 = 0$", ["$2x - y + 3z + 8 = 0$", "$x + 2z - 5 = 0$", "$2x - y + 3z = 0$"],
         "Le vecteur normal donne une équation $2x - y + 3z + d = 0$. Comme $A$ appartient au plan, $2 - 0 + 6 + d = 0$, d'où $d = -8$. Les équations avec $+8$ ou sans constante ont le bon vecteur normal mais ne passent pas par $A$.")
    assert 2 * 1 - 0 + 3 * 2 - 8 == 0
    s.long("On considère la suite définie par $u_0 = 1$ et $u_{n+1} = \\dfrac{1}{2}u_n + 3$.\n\n**1.** Démontrez par récurrence que $u_n \\le 6$ pour tout entier naturel $n$.\n\n**2.** Montrez que la suite est croissante.\n\n**3.** Déduisez-en qu'elle converge et déterminez sa limite.",
           [rubric3("1. Récurrence", "Absente.", "Initialisation ou hérédité incomplète.", "Initialisation $u_0 = 1 \\le 6$ ; si $u_n \\le 6$ alors $u_{n+1} \\le 3 + 3 = 6$ ; conclusion."),
            rubric3("2. Croissance", "Absente.", "Calcul de $u_{n+1} - u_n$ sans conclure.", "$u_{n+1} - u_n = 3 - \\frac12 u_n \\ge 0$ car $u_n \\le 6$."),
            rubric3("3. Limite", "Absente.", "Convergence affirmée sans théorème, ou limite fausse.", "Croissante et majorée donc convergente ; la limite vérifie $\\ell = \\frac12\\ell + 3$, d'où $\\ell = 6$.")],
           model="**1.** $u_0 = 1 \\le 6$. Si $u_n \\le 6$, alors $\\frac12 u_n + 3 \\le 3 + 3 = 6$. Donc $u_n \\le 6$ pour tout $n$.\n\n**2.** $u_{n+1} - u_n = 3 - \\frac12 u_n \\ge 3 - 3 = 0$.\n\n**3.** La suite est croissante et majorée par 6, donc elle converge vers $\\ell$ avec $\\ell = \\frac12\\ell + 3$, soit $\\ell = 6$.", math=True)
    return p


def abitur():
    p = Pack("de/abitur-mathematik.de.json", "community.de.abitur-mathematik", "Abitur Mathematik: Übungsaufgaben", "Mathematik", "Gymnasiale Oberstufe, erhöhtes Anforderungsniveau", "Abitur", "secondary", language="de",
             syllabus={"body": "Kultusministerkonferenz (KMK) und IQB", "name": "Bildungsstandards im Fach Mathematik für die Allgemeine Hochschulreife",
                       "version": "KMK-Standards 2012; IQB-Aufgabenpool, Prüfungsjahr 2026", "url": "https://www.iqb.hu-berlin.de/de/schule/sekundarstufe-ii/bildungsstandards-fuer-die-allgemeine-hochschulreife/"},
             description="Analysis, Analytische Geometrie und Stochastik, mit einem hilfsmittelfreien Teil A und einem Teil B mit Taschenrechner wie im IQB-Aufgabenpool. Die Länder setzen die Prüfung jeweils selbst um.",
             instructions="Teil A ohne Hilfsmittel, Teil B mit wissenschaftlichem Taschenrechner. Dezimalzahlen mit Komma oder Punkt.", tags=["Analysis", "Analytische Geometrie", "Stochastik"], prefix="abi")
    a = p.section("a", "Teil A (hilfsmittelfrei)", 30, "none")
    a.math("Bestimme die erste Ableitung von $f(x) = (2x + 1)e^{-x}$.", ["(1-2x)e^{-x}", "e^{-x}(1-2x)"], sp.diff((2 * x + 1) * sp.exp(-x), x),
           explanation="Produkt- und Kettenregel: $f'(x) = 2e^{-x} + (2x + 1) \\cdot (-e^{-x}) = (2 - 2x - 1)e^{-x} = (1 - 2x)e^{-x}$.")
    assert sp.integrate(2 / x, (x, 1, sp.E)) == 2
    a.num("Berechne $\\displaystyle\\int_1^{e} \\frac{2}{x}\\,dx$.", 2, explanation="Eine Stammfunktion ist $2\\ln x$, also $2\\ln e - 2\\ln 1 = 2 - 0 = 2$.")
    a.mc("Die Gerade $g: \\vec x = \\begin{pmatrix}1\\\\0\\\\2\\end{pmatrix} + t\\begin{pmatrix}2\\\\1\\\\-1\\end{pmatrix}$ und die Ebene $E: x_1 - x_2 + x_3 = 3$. Welche Aussage stimmt?", "$g$ liegt in $E$",
         ["$g$ schneidet $E$ in genau einem Punkt", "$g$ ist echt parallel zu $E$", "$g$ steht senkrecht auf $E$"],
         "Richtungsvektor mal Normalenvektor: $2 - 1 - 1 = 0$, also parallel; der Stützpunkt erfüllt $1 - 0 + 2 = 3$, liegt also in $E$.")
    a.num("Ein Glücksrad hat drei gleich große rote und ein blaues Feld. Es wird zweimal gedreht. Wie groß ist die Wahrscheinlichkeit für zweimal Rot? Gib eine Dezimalzahl an.", (3 / 4)**2, tolerance=1e-9,
          explanation=f"Die Drehungen sind unabhängig, und Rot hat jeweils die Wahrscheinlichkeit $\\frac34$: $\\frac34 \\cdot \\frac34 = \\frac{{9}}{{16}} = {dc((3 / 4)**2, 4)}$.")
    b = p.section("b", "Teil B (mit Taschenrechner)", 40, "scientific")
    f = x**3 - 6 * x**2 + 9 * x
    w = sp.solve(sp.diff(f, x, 2), x)[0]
    b.num("Gegeben ist $f(x) = x^3 - 6x^2 + 9x$. Bestimme die $x$-Koordinate des Wendepunkts.", int(w),
          explanation=f"$f''(x) = 6x - 12 = 0$ ergibt $x = {int(w)}$. Wegen $f'''(x) = 6 \\ne 0$ liegt dort ein Wendepunkt.")
    A = sp.integrate(f, (x, 0, 3))
    b.num("Berechne den Inhalt der Fläche, die der Graph von $f$ im Intervall $[0; 3]$ mit der $x$-Achse einschließt. Runde auf zwei Nachkommastellen.", round(float(A), 2), tolerance=0.005, explanation="$\\int_0^3 f(x)\\,dx = \\frac{27}{4} = 6{,}75$.")
    from scipy.stats import binom
    pb = binom.cdf(3, 50, 0.04)
    b.num("4 % der Bauteile einer Lieferung sind defekt. Es werden 50 Bauteile zufällig entnommen. Berechne die Wahrscheinlichkeit, dass höchstens 3 defekt sind. Runde auf drei Nachkommastellen.", round(pb, 3), tolerance=0.001,
          explanation=f"Die Anzahl $X$ defekter Teile ist binomialverteilt mit $n = 50$ und $p = 0{{,}}04$. Gesucht ist die kumulierte Wahrscheinlichkeit $P(X \\le 3) = \\sum_{{k=0}}^{{3}} \\binom{{50}}{{k}} 0{{,}}04^k \\cdot 0{{,}}96^{{50-k}} \\approx {dc(pb, 3)}$.")
    P, Q = sp.Matrix([2, -1, 3]), sp.Matrix([5, 3, 3])
    b.num("Berechne den Abstand der Punkte $P(2 \\mid -1 \\mid 3)$ und $Q(5 \\mid 3 \\mid 3)$.", float((Q - P).norm()), tolerance=1e-9,
          explanation=f"$\\vec{{PQ}} = \\begin{{pmatrix}}3\\\\4\\\\0\\end{{pmatrix}}$, also $|\\vec{{PQ}}| = \\sqrt{{3^2 + 4^2 + 0^2}} = {int((Q - P).norm())}$.")
    assert list(Q - P) == [3, 4, 0]
    b.long("Die momentane Änderungsrate der Wassermenge in einem Becken wird für $0 \\le t \\le 8$ (in Stunden) durch $r(t) = -t^2 + 6t$ (in m³/h) beschrieben. Zu Beginn befinden sich 20 m³ im Becken.\n\n**a)** Bestimme den Zeitpunkt, zu dem das Wasser am stärksten zunimmt.\n\n**b)** Berechne die Wassermenge nach 6 Stunden.\n\n**c)** Gib an, ab wann die Wassermenge abnimmt, und begründe.",
           [rubric3("a) Maximum der Rate", "Fehlt.", "Ansatz richtig, Rechenfehler.", "$r'(t) = -2t + 6 = 0 \\Rightarrow t = 3$; Maximum, da $r''<0$."),
            rubric3("b) Bestand", "Fehlt.", "Integral aufgestellt, Anfangsbestand vergessen.", "$20 + \\int_0^6 r(t)\\,dt = 20 + 36 = 56$ m³."),
            rubric3("c) Abnahme", "Fehlt.", "Zeitpunkt ohne Begründung.", "Für $t > 6$ ist $r(t) < 0$, also nimmt die Menge ab $t = 6$ ab.")],
           model="**a)** $r'(t) = -2t + 6 = 0$ ergibt $t = 3$; wegen $r''(t) = -2 < 0$ ist das ein Maximum.\n\n**b)** $W(6) = 20 + \\int_0^6 (-t^2 + 6t)\\,dt = 20 + \\left[-\\tfrac{t^3}{3} + 3t^2\\right]_0^6 = 20 + 36 = 56$ m³.\n\n**c)** $r(t) = -t(t - 6) < 0$ für $t > 6$: ab 6 Stunden nimmt die Wassermenge ab.", math=True)
    assert sp.integrate(-t**2 + 6 * t, (t, 0, 6)) == 36
    return p


def cbse():
    p = Pack("in/cbse-class-12-maths.en.json", "community.in.cbse-class-12-maths", "CBSE Class 12 Mathematics: practice", "Mathematics", "Class XII", "CBSE", "secondary",
             syllabus={"body": "Central Board of Secondary Education", "name": "Mathematics (Code 041), Classes XI-XII curriculum", "version": "2026-27",
                       "url": "https://cbseacademic.nic.in/web_material/CurriculumMain27/SecPart2/Maths_SecP2_2026-27.pdf"},
             description="Relations and functions, algebra, calculus, vectors and 3D geometry, linear programming and probability, weighted like the 2026-27 unit marks.",
             instructions="Calculators are not used in the CBSE theory paper. Give exact answers where you can.", tags=["matrices", "calculus", "vectors", "linear programming", "probability"], prefix="cbse")
    s = p.section("th", "Theory", 45, "none")
    s.mc("What is the principal value of $\\sin^{-1}\\left(-\\frac12\\right)$?", "$-\\frac{\\pi}{6}$", ["$\\frac{7\\pi}{6}$", "$\\frac{\\pi}{6}$", "$-\\frac{\\pi}{3}$"],
         "The principal value branch of $\\sin^{-1}$ is $\\left[-\\frac{\\pi}{2}, \\frac{\\pi}{2}\\right]$, and $\\sin\\left(-\\frac{\\pi}{6}\\right) = -\\frac12$. $\\frac{7\\pi}{6}$ has the same sine but lies outside that range.")
    A = sp.Matrix([[2, 3], [1, 4]])
    s.num("If $A = \\begin{pmatrix}2 & 3\\\\1 & 4\\end{pmatrix}$, find $|\\operatorname{adj} A|$.", int(A.adjugate().det()), explanation="For a 2×2 matrix, $|\\operatorname{adj}A| = |A| = 5$.")
    s.math("Find $\\dfrac{dy}{dx}$ if $y = \\sin^2(3x)$.", ["6\\sin(3x)\\cos(3x)", "3\\sin(6x)"], sp.diff(sp.sin(3 * x)**2, x),
           explanation="Chain rule twice: $\\dfrac{dy}{dx} = 2\\sin(3x) \\cdot \\cos(3x) \\cdot 3 = 6\\sin(3x)\\cos(3x)$, which is also $3\\sin(6x)$.")
    s.math("Evaluate $\\displaystyle\\int \\frac{1}{x^2 + 9}\\,dx$. Omit the constant.", ["\\frac{1}{3}\\arctan\\left(\\frac{x}{3}\\right)", "\\frac{1}{3}\\tan^{-1}\\left(\\frac{x}{3}\\right)"], sp.integrate(1 / (x**2 + 9), x),
           explanation="Use the standard result $\\displaystyle\\int \\frac{dx}{x^2 + a^2} = \\frac1a\\tan^{-1}\\frac{x}{a}$ with $a = 3$.")
    s.mc("The order and degree of $\\left(\\dfrac{d^2y}{dx^2}\\right)^3 + \\dfrac{dy}{dx} = 0$ are", "order 2, degree 3", ["order 3, degree 2", "order 2, degree 1", "order 1, degree 3"],
         "The order is that of the highest derivative, $\\frac{d^2y}{dx^2}$: 2. The degree is the power of that derivative once the equation is a polynomial in derivatives: 3.")
    a = sp.Matrix([1, -1, 2]); b = sp.Matrix([2, 1, -1])
    c = a.cross(b)
    s.num("Find $|\\vec a \\times \\vec b|^2$ for $\\vec a = \\hat i - \\hat j + 2\\hat k$ and $\\vec b = 2\\hat i + \\hat j - \\hat k$.", int(c.dot(c)),
          explanation=f"$\\vec a \\times \\vec b = -\\hat i + 5\\hat j + 3\\hat k$, so $|\\vec a \\times \\vec b|^2 = 1 + 25 + 9 = {int(c.dot(c))}$. As a check, $|\\vec a|^2|\\vec b|^2 - (\\vec a \\cdot \\vec b)^2 = 36 - 1 = 35$.")
    assert list(c) == [-1, 5, 3] and a.dot(a) * b.dot(b) - a.dot(b)**2 == 35
    pa, pb, pab = F(1, 2), F(1, 3), F(1, 6)
    s.mc("$P(A) = \\frac12$, $P(B) = \\frac13$ and $P(A \\cap B) = \\frac16$. Are $A$ and $B$ independent?", "Yes, because $P(A \\cap B) = P(A)P(B)$", ["No, because $P(A \\cap B) \\ne 0$", "No, because $P(A) \\ne P(B)$", "Yes, because $P(A) + P(B) < 1$"],
         "$P(A)P(B) = \\frac12 \\cdot \\frac13 = \\frac16 = P(A \\cap B)$, which is the definition of independence. A non-zero $P(A \\cap B)$ means the events are not mutually exclusive; it says nothing against independence.")
    assert pa * pb == pab
    s.num("Maximise $Z = 3x + 2y$ subject to $x + y \\le 4$, $x \\le 3$, $x, y \\ge 0$.", max(3 * vx + 2 * vy for vx, vy in [(0, 0), (3, 0), (3, 1), (0, 4)]),
          explanation="Corner points $(0,0)$, $(3,0)$, $(3,1)$, $(0,4)$ give $Z = 0, 9, 11, 8$.")
    s.long("Show that the function $f: \\mathbb{R} \\to \\mathbb{R}$, $f(x) = 3x - 5$, is one-one and onto, and find $f^{-1}$.",
           [rubric3("One-one", "Missing.", "Claims it without proof.", "$f(x_1) = f(x_2) \\Rightarrow 3x_1 - 5 = 3x_2 - 5 \\Rightarrow x_1 = x_2$."),
            rubric3("Onto", "Missing.", "Incomplete.", "For any $y$, $x = \\frac{y + 5}{3} \\in \\mathbb{R}$ gives $f(x) = y$."),
            rubric3("Inverse", "Missing.", "Minor error.", "$f^{-1}(y) = \\frac{y + 5}{3}$.")],
           model="**One-one:** if $3x_1 - 5 = 3x_2 - 5$ then $x_1 = x_2$.\n\n**Onto:** for any real $y$, take $x = \\frac{y+5}{3}$; then $f(x) = y$.\n\n**Inverse:** $f^{-1}(y) = \\dfrac{y + 5}{3}$.", math=True)
    return p


def jee():
    p = Pack("in/jee-main.en.json", "community.in.jee-main", "JEE Main style: Physics, Chemistry, Mathematics", "Mixed", "JEE Main (Paper 1)", "JEE Main", "admissions",
             syllabus={"body": "National Testing Agency", "name": "JEE (Main) syllabus 2027", "version": "2027 (January and April sessions)", "url": "https://jeemain.nta.nic.in/document/syllabus-2027/"},
             description="Each subject has multiple choice (Section A) and integer-answer questions (Section B), as in the 2027 pattern. The real paper marks +4 and −1; this pack shows raw marks.",
             instructions="Section B answers are whole numbers. No calculator. Use $g = 10$ m s⁻² where needed.", tags=["physics", "chemistry", "mathematics", "numerical value"], prefix="jee")
    ph = p.section("phy", "Physics", 15, "none")
    ph.mc("A body is projected at 30° to the horizontal with speed 20 m s⁻¹. Its maximum height is ($g = 10$ m s⁻²)", "5 m", ["10 m", "20 m", "2.5 m"], "$H = \\frac{u^2\\sin^2\\theta}{2g} = \\frac{400 \\times 0.25}{20} = 5$ m.")
    ph.mc("Two resistors of 4 Ω and 12 Ω in parallel are connected to a 6 V ideal cell. The current from the cell is", "2 A", ["0.375 A", "1.5 A", "0.5 A"], "$R = 3$ Ω, $I = 6/3 = 2$ A.")
    ph.mc("The de Broglie wavelength of a particle doubles when its kinetic energy", "becomes one quarter", ["halves", "doubles", "becomes four times"], "$\\lambda = h/\\sqrt{2mK}$, so $\\lambda \\propto K^{-1/2}$.")
    ph.num("**Section B.** A 2 kg block is pulled by a 20 N horizontal force on a surface with $\\mu_k = 0.5$ ($g = 10$). Find its acceleration in m s⁻².", int((20 - 0.5 * 2 * 10) / 2),
           explanation=f"Kinetic friction is $\\mu_k mg = 0.5 \\times 2 \\times 10 = 10$ N, so $a = \\frac{{20 - 10}}{{2}} = {int((20 - 0.5 * 2 * 10) / 2)}$ m s⁻².")
    ph.num("**Section B.** A lens of focal length +20 cm forms a real image of an object placed 30 cm in front of it. Find the image distance in cm.", int(1 / (1 / 20 - 1 / 30)), explanation="$\\frac1v - \\frac1u = \\frac1f$ with $u = -30$: $v = 60$ cm.")
    ch = p.section("chem", "Chemistry", 15, "none")
    ch.mc("Which has the highest first ionisation enthalpy?", "N", ["O", "C", "B"], "N has a half-filled 2p subshell, more stable than O's.")
    ch.mc("The hybridisation of the central atom in SF₆ is", "sp³d²", ["sp³", "sp³d", "dsp²"],
          "S forms six bonds and has no lone pair, so it needs six hybrid orbitals: one s, three p and two d, which is sp³d² (octahedral). sp³d gives only five.")
    ch.mc("Which is the strongest acid?", "CF₃COOH", ["CH₃COOH", "CCl₃COOH", "HCOOH"], "Three fluorines withdraw electron density most strongly, stabilising the conjugate base.")
    ch.num("**Section B.** How many moles of electrons are needed to reduce 1 mol of MnO₄⁻ to Mn²⁺?", 5, explanation="Mn goes from oxidation state +7 in MnO₄⁻ to +2 in Mn²⁺, so each ion gains 5 electrons: $\\text{MnO}_4^- + 8\\text{H}^+ + 5e^- \\to \\text{Mn}^{2+} + 4\\text{H}_2\\text{O}$.")
    ch.num("**Section B.** Find the number of structural isomers (alcohols only) with formula C₄H₁₀O.", 4, explanation="Butan-1-ol, butan-2-ol, 2-methylpropan-1-ol and 2-methylpropan-2-ol.")
    ma = p.section("math", "Mathematics", 15, "none")
    ma.mc("If $\\alpha, \\beta$ are roots of $x^2 - 5x + 6 = 0$, then $\\alpha^2 + \\beta^2$ equals", "13", ["25", "11", "19"],
          "By Vieta, $\\alpha + \\beta = 5$ and $\\alpha\\beta = 6$, so $\\alpha^2 + \\beta^2 = (\\alpha + \\beta)^2 - 2\\alpha\\beta = 25 - 12 = 13$. The option 25 forgets the $-2\\alpha\\beta$ term.")
    ma.mc("$\\displaystyle\\lim_{x\\to 0} \\frac{1 - \\cos 2x}{x^2}$ equals", "2", ["1", "4", "0"],
          "Use $1 - \\cos 2x = 2\\sin^2 x$: the limit is $2\\left(\\frac{\\sin x}{x}\\right)^2 \\to 2 \\times 1 = 2$.")
    assert sp.limit((1 - sp.cos(2 * x)) / x**2, x, 0) == 2
    ma.mc("The number of ways to choose a committee of 3 from 5 men and 4 women with at least one woman is", "74", ["84", "60", "10"], "$\\binom93 - \\binom53 = 84 - 10 = 74$.")
    assert math.comb(9, 3) - math.comb(5, 3) == 74
    ma.num("**Section B.** Find the coefficient of $x^3$ in $(1 + x)^{8}$.", math.comb(8, 3),
           explanation=f"By the binomial theorem the $x^3$ term is $\\binom{{8}}{{3}}x^3$, and $\\binom{{8}}{{3}} = \\frac{{8 \\cdot 7 \\cdot 6}}{{3!}} = {math.comb(8, 3)}$.")
    ma.num("**Section B.** If $\\displaystyle\\int_0^{a} 3x^2\\,dx = 64$, find $a$.", 4, explanation="$\\int_0^a 3x^2\\,dx = \\left[x^3\\right]_0^a = a^3$, and $a^3 = 64$ gives $a = 4$.")
    return p


def neet():
    p = Pack("in/neet-ug.en.json", "community.in.neet-ug", "NEET (UG) style: Physics, Chemistry, Biology", "Mixed", "NEET (UG)", "NEET", "admissions",
             syllabus={"body": "National Testing Agency", "name": "NEET (UG) syllabus notified by the National Medical Commission", "version": "NEET (UG) 2026 information bulletin",
                       "url": "https://www.nta.gov.in/cms/uploads/neet_Information_Bulletin_2026_6aee60b758.pdf"},
             description="Single-answer multiple choice across physics, chemistry and biology, with biology weighted double as on the real paper (45 + 45 + 90).",
             instructions="Four options, one correct. No calculator, as on the pen-and-paper test. The real test marks +4 and −1; this pack shows raw marks.", tags=["physics", "chemistry", "botany", "zoology"], prefix="neet")
    ph = p.section("phy", "Physics", 5, "none")
    ph.mc("The SI unit of magnetic flux is", "weber", ["tesla", "henry", "gauss"],
          "Magnetic flux $\\Phi = BA$ is measured in webers ($1$ Wb $= 1$ T m²). The tesla is the unit of the field $B$ itself, the henry is the unit of inductance, and the gauss is not an SI unit.")
    ph.mc("A wire's length is doubled by stretching, keeping its volume constant. Its resistance becomes", "4 times", ["2 times", "half", "the same"], "$R = \\rho L / A$; doubling $L$ halves $A$.")
    ph.mc("Which colour of visible light has the largest frequency?", "Violet", ["Red", "Green", "Yellow"],
          "Violet has the shortest wavelength in the visible spectrum, and since $f = c/\\lambda$ it has the largest frequency. Red is at the other end, with the lowest frequency.")
    ch = p.section("chem", "Chemistry", 5, "none")
    ch.mc("The number of moles in 22 g of CO₂ is", "0.5", ["1", "2", "0.25"],
          "The molar mass of CO₂ is $12 + 2 \\times 16 = 44$ g mol⁻¹, so $n = \\frac{22}{44} = 0.5$ mol.")
    ch.mc("Which is an example of a buffer solution?", "CH₃COOH + CH₃COONa", ["HCl + NaCl", "NaOH + NaCl", "H₂SO₄ + Na₂SO₄"],
          "An acidic buffer is a weak acid mixed with a salt of its conjugate base, here acetic acid and sodium acetate. HCl, NaOH and H₂SO₄ are strong and ionise completely, so their mixtures with salts cannot resist pH changes.")
    ch.mc("The IUPAC name of CH₃–CO–CH₃ is", "propanone", ["propanal", "ethanone", "propan-2-ol"],
          "The chain has three carbons with a C=O group on the middle one, so it is a ketone: propanone (propan-2-one). Propanal has the C=O at the end of the chain (an aldehyde), and propan-2-ol is an alcohol.")
    bio = p.section("bio", "Biology (Botany and Zoology)", 10, "none")
    bio.mc("Which organelle is called the powerhouse of the cell?", "Mitochondrion", ["Golgi body", "Lysosome", "Ribosome"],
          "Mitochondria carry out the Krebs cycle and oxidative phosphorylation of aerobic respiration, which make most of the cell's ATP. The Golgi body packages proteins, lysosomes digest material and ribosomes make proteins.")
    bio.mc("In which phase of meiosis does crossing over occur?", "Pachytene of prophase I", ["Leptotene", "Diakinesis", "Metaphase I"],
          "Homologous chromosomes pair during zygotene, and non-sister chromatids exchange segments at pachytene. The chiasmata that result become visible later, at diplotene.")
    bio.mc("The C₄ pathway first fixes CO₂ into", "oxaloacetate", ["3-phosphoglycerate", "ribulose bisphosphate", "pyruvate"],
          "In mesophyll cells, PEP carboxylase fixes CO₂ onto phosphoenolpyruvate, giving the four-carbon oxaloacetate that names the pathway. 3-phosphoglycerate is the first stable product of the C₃ (Calvin) cycle.")
    bio.mc("Which blood group is the universal donor (red cells)?", "O negative", ["AB positive", "A negative", "B positive"],
          "O negative red cells carry none of the A, B or Rh(D) antigens, so the recipient's antibodies have nothing to attack. AB positive is the universal recipient, not donor.")
    bio.mc("Which hormone is secreted by the posterior pituitary?", "Oxytocin", ["Growth hormone", "Prolactin", "TSH"], "The posterior pituitary releases oxytocin and vasopressin made in the hypothalamus.")
    bio.mc("A cross between two heterozygous tall pea plants gives tall and dwarf offspring in the ratio", "3 : 1", ["1 : 1", "9 : 3 : 3 : 1", "1 : 2 : 1"],
          "$Tt \\times Tt$ gives $TT : Tt : tt = 1 : 2 : 1$. Tall is dominant, so $TT$ and $Tt$ are both tall: 3 tall to 1 dwarf. The ratio 1 : 2 : 1 is for genotypes, not phenotypes.")
    return p


def gaokao():
    p = Pack("cn/gaokao-shuxue.zh.json", "community.cn.gaokao-shuxue", "高考数学（新高考）练习", "数学", "普通高中", "Gaokao", "secondary", language="zh-CN",
             syllabus={"body": "中华人民共和国教育部", "name": "普通高中数学课程标准；教育部关于做好2026年普通高校招生工作的通知", "version": "2026 年考试要求；各省试卷可能不同",
                       "url": "https://www.moe.gov.cn/srcsite/A15/moe_776/s3258/202601/t20260121_1427110.html"},
             description="单选题、多选题、填空题和解答题，覆盖函数、导数、三角、数列、立体几何、概率统计。各省具体试卷以当地公布为准。",
             instructions="不使用计算器。填空题请填写数值。", tags=["函数", "导数", "数列", "三角函数", "概率"], prefix="gk")
    s = p.section("xz", "选择题与填空题", 40, "none")
    s.mc("已知集合 $A = \\{x \\mid x^2 - 3x + 2 < 0\\}$，$B = \\{x \\mid x > 1.5\\}$，则 $A \\cap B =$", "$(1.5, 2)$", ["$(1, 2)$", "$(1, 1.5)$", "$(2, +\\infty)$"],
         "$x^2 - 3x + 2 < 0$ 即 $(x - 1)(x - 2) < 0$，得 $A = (1, 2)$。再与 $B$ 取交集，只保留 $x > 1.5$ 的部分，得 $(1.5, 2)$；$(1, 2)$ 是集合 $A$ 本身。")
    s.mc("复数 $z = \\dfrac{2}{1 + i}$ 的虚部是", "$-1$", ["$1$", "$-i$", "$i$"],
         "分母实数化：$z = \\dfrac{2(1 - i)}{(1 + i)(1 - i)} = \\dfrac{2(1 - i)}{2} = 1 - i$，所以虚部是 $-1$。虚部是实数，不带 $i$，所以不选 $-i$。")
    assert sp.im(sp.simplify(2 / (1 + sp.I))) == -1
    s.num("等差数列 $\\{a_n\\}$ 中，$a_2 = 5$，$a_5 = 14$，求 $a_{10}$。", 5 + 8 * 3,
          explanation=f"公差 $d = \\dfrac{{a_5 - a_2}}{{5 - 2}} = \\dfrac{{14 - 5}}{{3}} = 3$，所以 $a_{{10}} = a_2 + 8d = 5 + 24 = {5 + 8 * 3}$。")
    s.mc("函数 $f(x) = \\sin\\left(2x + \\dfrac{\\pi}{3}\\right)$ 的最小正周期是", "$\\pi$", ["$2\\pi$", "$\\dfrac{\\pi}{2}$", "$\\dfrac{2\\pi}{3}$"],
         "$y = \\sin(\\omega x + \\varphi)$ 的最小正周期是 $T = \\dfrac{2\\pi}{|\\omega|}$，这里 $\\omega = 2$，所以 $T = \\pi$。初相 $\\dfrac{\\pi}{3}$ 只平移图像，不改变周期。")
    s.multi("（多选）关于函数 $f(x) = x^3 - 3x$，下列说法正确的是", ["$f(x)$ 是奇函数", "$f(x)$ 在 $x = 1$ 处取得极小值"], ["$f(x)$ 在 $\\mathbb{R}$ 上单调递增", "$f(x)$ 的极大值为 $-2$"],
            "$f(-x) = -f(x)$；$f'(x) = 3x^2 - 3$，在 $x = -1$ 处极大值 $2$，在 $x = 1$ 处极小值 $-2$。")
    s.num("一个袋中有 3 个红球、2 个白球，从中不放回地任取 2 个，求恰好取到 1 个红球的概率（填小数）。", float(F(3 * 2, math.comb(5, 2))), tolerance=1e-9,
          explanation=f"从 5 个球中任取 2 个共有 $\\mathrm{{C}}_5^2 = 10$ 种取法，恰好 1 红 1 白有 $\\mathrm{{C}}_3^1 \\mathrm{{C}}_2^1 = 6$ 种，所以 $P = \\dfrac{{6}}{{10}} = {float(F(3 * 2, math.comb(5, 2)))}$。")
    s.num("已知向量 $\\vec a = (1, 2)$，$\\vec b = (m, -1)$，若 $\\vec a \\perp \\vec b$，求 $m$。", 2, explanation="$\\vec a \\perp \\vec b \\iff \\vec a \\cdot \\vec b = 1 \\cdot m + 2 \\cdot (-1) = m - 2 = 0$，所以 $m = 2$。")
    j = p.section("jd", "解答题", 20, "none")
    j.long("已知函数 $f(x) = e^x - ax$。\n\n**（1）** 当 $a = 1$ 时，求 $f(x)$ 的最小值；\n\n**（2）** 若 $f(x) \\ge 1$ 对所有 $x \\in \\mathbb{R}$ 恒成立，求 $a$ 的值。",
           [rubric3("（1）最小值", "未作答。", "求导正确但未判断单调性。", "$f'(x) = e^x - 1$，在 $x = 0$ 处取得最小值 $f(0) = 1$。"),
            rubric3("（2）求 $a$", "未作答或方法错误。", "讨论不完整。", "$a \\le 0$ 时不成立；$a > 0$ 时最小值 $a - a\\ln a \\ge 1$，令 $g(a) = a - a\\ln a$，其最大值为 $g(1) = 1$，故 $a = 1$。", pts=(0, 2, 4))],
           model="**（1）** $a = 1$ 时 $f'(x) = e^x - 1$，$x < 0$ 时递减，$x > 0$ 时递增，最小值 $f(0) = 1$。\n\n**（2）** 若 $a < 0$，当 $x \\to -\\infty$ 时 $f(x) \\to -\\infty$，不成立；$a = 0$ 时 $f(x) = e^x$ 可小于 1，不成立。$a > 0$ 时最小值在 $x = \\ln a$ 处，为 $a - a\\ln a$。设 $g(a) = a - a\\ln a$，$g'(a) = -\\ln a$，$g$ 在 $a = 1$ 处取最大值 $1$，所以 $a - a\\ln a \\ge 1$ 当且仅当 $a = 1$。", math=True)
    aa = sp.symbols("a", positive=True)
    g = aa - aa * sp.log(aa)
    assert sp.solve(sp.diff(g, aa), aa) == [1] and g.subs(aa, 1) == 1
    return p


def enem():
    p = Pack("br/enem-matematica.pt-BR.json", "community.br.enem-matematica", "ENEM Matemática: prática", "Matemática", "Ensino médio", "ENEM", "admissions", language="pt-BR",
             syllabus={"body": "Inep", "name": "Matriz de Referência do Enem: Matemática e suas Tecnologias", "version": "matriz vigente em 2026",
                       "url": "https://www.gov.br/inep/pt-br/centrais-de-conteudo/acervo-linha-editorial/publicacoes-institucionais/avaliacoes-e-exames-da-educacao-basica/matrizes-de-referencia-enem"},
             description="Questões contextualizadas de cinco alternativas sobre proporção, porcentagem, geometria, funções, estatística e probabilidade, como no segundo dia do Enem.",
             instructions="Cinco alternativas, uma correta. Sem calculadora. No Enem real, Matemática divide o tempo do segundo dia com Ciências da Natureza.", tags=["porcentagem", "proporção", "geometria", "estatística", "probabilidade"], prefix="enem")
    s = p.section("mat", "Matemática e suas Tecnologias", 30, "none")
    s.mc("Uma receita de bolo usa 3 ovos para 8 porções. Para fazer 20 porções, mantendo a proporção, são necessários", "7,5 ovos, ou seja, 8 ovos na prática", ["6 ovos", "10 ovos", "5 ovos", "12 ovos"],
         "$\\frac{3}{8} \\times 20 = 7{,}5$ ovos.")
    s.mc("Um produto de R\\$ 200,00 sofre um aumento de 10% e, depois, um desconto de 10%. O preço final é", "R\\$ 198,00", ["R\\$ 200,00", "R\\$ 202,00", "R\\$ 180,00", "R\\$ 220,00"],
         "Com o aumento, o preço vai a $200 \\times 1{,}1 = 220$ reais; o desconto de 10% incide sobre esse novo valor: $220 \\times 0{,}9 = 198$ reais. Os dois percentuais não se anulam porque são calculados sobre bases diferentes.")
    assert round(200 * 1.1 * 0.9, 2) == 198
    s.mc("Uma caixa-d'água tem formato de cilindro com raio de 1 m e altura de 2 m. Usando $\\pi \\approx 3$, sua capacidade é de aproximadamente", "6 000 litros", ["600 litros", "3 000 litros", "12 000 litros", "60 000 litros"],
         "$V = \\pi r^2 h \\approx 3 \\cdot 1 \\cdot 2 = 6$ m³ $= 6\\,000$ L.")
    s.mc("Um plano de celular cobra R\\$ 30,00 fixos mais R\\$ 0,50 por minuto. A função que dá o valor $V$ em função dos minutos $m$ é", "$V = 30 + 0{,}5m$", ["$V = 30m + 0{,}5$", "$V = 30{,}5m$", "$V = 0{,}5(30 + m)$", "$V = 30 - 0{,}5m$"],
         "Os R\\$ 30,00 fixos são pagos uma vez, qualquer que seja o uso, e cada minuto acrescenta R\\$ 0,50, ou seja, $0{,}5m$ reais. Assim, $V = 30 + 0{,}5m$. Em $V = 30m + 0{,}5$, os papéis do valor fixo e do preço por minuto estão trocados.")
    notas = [5, 6, 6, 7, 8, 8, 8, 9]
    import statistics as st
    s.mc("As notas de oito alunos foram 5, 6, 6, 7, 8, 8, 8 e 9. A mediana é", "7,5", ["7", "8", "7,125", "6,5"],
         "Com 8 valores em ordem, a mediana é a média do 4º e do 5º: $\\frac{7 + 8}{2} = 7{,}5$. O valor 7,125 é a média aritmética das notas, não a mediana.")
    assert st.median(notas) == 7.5
    s.mc("Em uma urna há 4 bolas azuis e 6 vermelhas. Retirando-se uma bola ao acaso, a probabilidade de ser azul é", "40%", ["4%", "60%", "25%", "66%"],
         "São 10 bolas ao todo, das quais 4 são azuis: $\\frac{4}{10} = 0{,}4 = 40\\%$. A alternativa 60% é a probabilidade de sair uma bola vermelha.")
    s.mc("Um mapa está na escala 1 : 50 000. Uma distância de 4 cm no mapa corresponde, na realidade, a", "2 km", ["200 m", "20 km", "500 m", "4 km"], "$4 \\times 50\\,000 = 200\\,000$ cm $= 2$ km.")
    s.mc("Uma rampa sobe 1 m a cada 12 m de comprimento horizontal. Sua inclinação, em porcentagem, é de aproximadamente", "8,3%", ["12%", "1,2%", "83%", "0,83%"],
         "A inclinação é a razão entre a subida e o avanço horizontal: $\\frac{1}{12} \\approx 0{,}083$, que em porcentagem é cerca de 8,3%. A alternativa 12% usa o comprimento horizontal, 12 m, como se fosse a porcentagem.")
    return p


def build():
    return [pau(), argentina(), bac(), abitur(), cbse(), jee(), neet(), gaokao(), enem()]
