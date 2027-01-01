"""Exámenes de ingreso latinoamericanos, en español: PAES M1 (Chile), Saber 11 Matemáticas (Colombia) y
EXANI-II Pensamiento matemático (México). Preguntas originales; respuestas calculadas aquí."""
import math
import statistics
from fractions import Fraction as F

import sympy as sp

from packlib import Pack, rubric3

x, y = sp.symbols("x y")
CHECKED = "2026-12-27"


def paes():
    p = Pack("cl/paes-m1.es.json", "community.cl.paes-m1", "PAES Competencia Matemática 1 (M1): práctica", "Matemáticas", "PAES M1 (Chile)", "PAES", "admissions", language="es",
             syllabus={"body": "DEMRE (Universidad de Chile)", "name": "Temario PAES Regular, Competencia Matemática 1 (M1)", "version": "Proceso de Admisión 2027 (pruebas de nov.-dic. 2026)",
                       "url": "https://demre.cl/la-prueba/pruebas-y-temarios/presentacion-pruebas-temarios-paes-regular", "checked": CHECKED},
             description="Números, álgebra y funciones, geometría, y probabilidad y estadística (7° básico a 2° medio), con cuatro opciones por pregunta, como en la prueba.",
             instructions="La prueba real tiene 65 preguntas en 2 horas y 20 minutos (60 cuentan para el puntaje). Este ensayo es más corto y mantiene el mismo ritmo. No se permite calculadora.",
             tags=["números", "álgebra", "funciones", "geometría", "probabilidad", "estadística"], prefix="m1")
    s = p.section("ex", "Ensayo", 30, "none")
    s.mc("Una polera cuesta \\$12 000 y tiene un 25% de descuento. ¿Cuánto se paga?", "\\$9000", ["\\$3000", "\\$11 750", "\\$9500"])
    s.mc("¿Cuál es el valor de $\\left(\\tfrac{2}{3}\\right)^{-2} \\cdot \\tfrac{8}{9}$?", "$2$", ["$\\tfrac{32}{81}$", "$\\tfrac{4}{9}$", "$\\tfrac{3}{2}$"])
    assert F(3, 2)**2 * F(8, 9) == 2
    s.mc("¿Cuál expresión es igual a $\\sqrt{75} - \\sqrt{12}$?", "$3\\sqrt{3}$", ["$\\sqrt{63}$", "$7\\sqrt{3}$", "$3\\sqrt{7}$"])
    assert sp.simplify(sp.sqrt(75) - sp.sqrt(12) - 3 * sp.sqrt(3)) == 0
    s.mc("¿Cuál es la factorización de $x^2 - 5x + 6$?", "$(x - 2)(x - 3)$", ["$(x + 2)(x + 3)$", "$(x - 1)(x - 6)$", "$(x + 1)(x - 6)$"])
    assert sp.factor(x**2 - 5 * x + 6) == (x - 2) * (x - 3)
    s.mc("Cuatro máquinas iguales envasan un pedido en 6 horas. ¿Cuántas horas tardan 3 de esas máquinas?", "8 horas", ["4,5 horas", "7 horas", "9 horas"], "Proporción inversa: $4 \\cdot 6 = 3 \\cdot t$.")
    sol = sp.solve([x + y - 30, 2 * x + 4 * y - 84], [x, y])
    s.mc("En un corral hay gallinas y conejos: 30 cabezas y 84 patas. ¿Cuántos conejos hay?", str(sol[y]), [str(sol[x]), "15", "21"])
    s.mc("La función afín $f$ cumple $f(1) = 5$ y $f(3) = 11$. ¿Cuál es $f(0)$?", "$2$", ["$3$", "$5$", "$-1$"], "Pendiente $(11 - 5)/2 = 3$, así que $f(0) = 5 - 3 = 2$.")
    s.mc("¿Cuál es el vértice de la parábola $y = x^2 - 4x + 1$?", "$(2, -3)$", ["$(-2, 13)$", "$(4, 1)$", "$(2, 1)$"])
    assert (x**2 - 4 * x + 1).subs(x, 2) == -3
    s.mc("Un triángulo rectángulo tiene catetos de 9 cm y 12 cm. ¿Cuánto mide su hipotenusa?", "15 cm", ["21 cm", "13 cm", "18 cm"])
    s.mc("Un cilindro tiene radio 3 cm y altura 10 cm. ¿Cuál es su volumen?", "$90\\pi$ cm³", ["$30\\pi$ cm³", "$60\\pi$ cm³", "$900\\pi$ cm³"])
    s.mc("Se refleja el punto $(4, -1)$ respecto del eje $y$. ¿Qué punto se obtiene?", "$(-4, -1)$", ["$(4, 1)$", "$(-4, 1)$", "$(-1, 4)$"])
    data = [3, 5, 5, 6, 8, 9, 10, 12]
    s.mc(f"Los datos, ordenados de menor a mayor, son {', '.join(map(str, data))}. ¿Cuál es su mediana?", "7", ["6", "8", "6,5"])
    assert statistics.median(data) == 7
    s.mc("Se lanzan dos dados comunes. ¿Cuál es la probabilidad de que la suma sea 7?", "$\\tfrac{1}{6}$", ["$\\tfrac{7}{36}$", "$\\tfrac{1}{12}$", "$\\tfrac{1}{36}$"])
    assert sum(1 for a in range(1, 7) for b in range(1, 7) if a + b == 7) == 6
    s.mc("En una urna hay 3 bolitas rojas y 5 azules. Se sacan dos, sin reposición. ¿Cuál es la probabilidad de que ambas sean rojas?", "$\\tfrac{3}{28}$", ["$\\tfrac{9}{64}$", "$\\tfrac{3}{8}$", "$\\tfrac{6}{64}$"])
    assert F(3, 8) * F(2, 7) == F(3, 28)
    return p


def saber():
    p = Pack("co/saber-11-matematicas.es.json", "community.co.saber11-mat", "Saber 11: Matemáticas, práctica", "Matemáticas", "Saber 11.° (Colombia)", "Saber 11", "admissions", language="es",
             syllabus={"body": "Icfes", "name": "Guía de orientación del examen Saber 11.°, prueba de Matemáticas", "version": "2026-1",
                       "url": "https://www.icfes.gov.co/evaluaciones-icfes/saber-11/guia-de-orientacion-examen-saber-11/", "checked": CHECKED},
             description="Interpretación y representación, formulación y ejecución, y argumentación, con preguntas de selección múltiple con única respuesta.",
             instructions="En el examen real, Matemáticas se reparte entre dos sesiones. Este ensayo junta preguntas de las tres competencias. No se permite calculadora.",
             tags=["interpretación", "formulación", "argumentación", "estadística", "geometría", "álgebra"], prefix="s11")
    s = p.section("ex", "Matemáticas", 30, "none")
    p.stimulus("s11-tabla", "| Mes | Enero | Febrero | Marzo | Abril |\n|---|---|---|---|---|\n| Ventas (unidades) | 120 | 150 | 135 | 195 |", "Ventas de una tienda")
    s.mc("¿En qué mes aumentaron más las ventas respecto del mes anterior?", "Abril", ["Febrero", "Marzo", "Enero"], "Febrero +30, marzo −15, abril +60.", stimulus="s11-tabla")
    s.mc("¿Cuál fue el promedio mensual de ventas en esos cuatro meses?", "150", ["135", "142,5", "600"], stimulus="s11-tabla")
    assert (120 + 150 + 135 + 195) / 4 == 150
    s.mc("Un estudiante afirma: «Las ventas de abril fueron más del 50% mayores que las de enero». ¿Es correcta la afirmación?", "Sí, porque 195 es 62,5% mayor que 120", ["No, porque solo aumentaron 75 unidades", "No, porque el aumento fue del 37,5%", "Sí, porque 195 es más que el doble de 120"], stimulus="s11-tabla")
    assert (195 - 120) / 120 == 0.625
    s.mc("Un taxi cobra \\$5000 de arranque más \\$1200 por kilómetro. ¿Qué expresión da el costo $C$ de un viaje de $k$ kilómetros?", "$C = 5000 + 1200k$", ["$C = 6200k$", "$C = 1200 + 5000k$", "$C = 5000k + 1200k$"])
    s.mc("Con esa tarifa, un viaje costó \\$23 000. ¿Cuántos kilómetros recorrió?", "15", ["19", "12", "18"])
    assert (23000 - 5000) / 1200 == 15
    s.mc("Un terreno rectangular mide 40 m por 25 m. Se quiere cercar con tres vueltas de alambre. ¿Cuántos metros de alambre se necesitan?", "390 m", ["130 m", "3000 m", "195 m"])
    s.mc("Para resolver $3(x - 2) = 2x + 5$, un estudiante escribe: $3x - 2 = 2x + 5$, luego $x = 7$. ¿Qué error cometió?", "No multiplicó el 3 por el −2 al eliminar el paréntesis", ["Restó $2x$ en ambos lados", "El resultado es correcto", "Debió dividir entre 3 primero y obtener $x = 5$"],
         "Lo correcto es $3x - 6 = 2x + 5$, de donde $x = 11$.")
    assert sp.solve(3 * (x - 2) - (2 * x + 5), x) == [11]
    s.mc("En un salón de 40 estudiantes, 24 practican fútbol, 18 practican baloncesto y 8 practican ambos. ¿Cuántos no practican ninguno de los dos?", "6", ["2", "14", "0"])
    assert 40 - (24 + 18 - 8) == 6
    s.mc("La sombra de un poste mide 6 m cuando la sombra de una persona de 1,6 m mide 2 m. ¿Cuánto mide el poste?", "4,8 m", ["7,5 m", "3,2 m", "9,6 m"], "Triángulos semejantes: $h/6 = 1{,}6/2$.")
    s.mc("Se escoge al azar un número del 1 al 20. ¿Cuál es la probabilidad de que sea múltiplo de 3 o de 5?", "$\\tfrac{9}{20}$", ["$\\tfrac{10}{20}$", "$\\tfrac{8}{20}$", "$\\tfrac{11}{20}$"])
    assert sum(1 for k in range(1, 21) if k % 3 == 0 or k % 5 == 0) == 9
    s.mc("Una afirmación dice: «Si un número es par, su cuadrado es par». ¿Qué ejemplo sirve para **refutar** la afirmación?", "Ninguno, la afirmación es verdadera", ["$2^2 = 4$", "$3^2 = 9$", "$5^2 = 25$"], "Si $n = 2k$, $n^2 = 4k^2$, que es par.")
    return p


def exani():
    p = Pack("mx/exani-ii-pensamiento-matematico.es.json", "community.mx.exani2-pm", "EXANI-II: Pensamiento matemático, práctica", "Matemáticas", "EXANI-II (México)", "EXANI-II", "admissions", language="es",
             syllabus={"body": "Ceneval", "name": "Guía para el sustentante EXANI-II, área de Pensamiento matemático", "version": "edición de junio de 2025",
                       "url": "https://ceneval.edu.mx/instituciones-guias_ceneval/", "checked": CHECKED},
             description="Comprensión de lo matemático (conexiones, estimación, sentido numérico) y matematización (desarrollo de usos, lenguaje matemático, resignificaciones), con tres opciones por pregunta.",
             instructions="En el examen real, Pensamiento matemático tiene 30 preguntas de tres opciones dentro de una sesión de 4 horas y media. No se permite calculadora.",
             tags=["porcentajes", "exponentes", "polinomios", "sistemas de ecuaciones", "estadística", "trigonometría"], prefix="ex2")
    s = p.section("ex", "Pensamiento matemático", 25, "none")
    s.mc("Una receta usa 3 tazas de harina por cada 2 de azúcar. Si se usan 9 tazas de harina, ¿cuántas de azúcar se necesitan?", "6", ["4", "13,5"])
    s.mc("Simplifica $\\dfrac{a^5 b^{-2}}{a^2 b^3}$.", "$\\dfrac{a^3}{b^5}$", ["$a^3 b$", "$\\dfrac{a^7}{b}$"])
    a, b = sp.symbols("a b", positive=True)
    assert sp.simplify(a**5 * b**-2 / (a**2 * b**3) - a**3 / b**5) == 0
    s.mc("Un celular de \\$8000 sube 15% y después baja 15%. ¿Cuál es su precio final?", "\\$7820", ["\\$8000", "\\$7800"])
    assert round(8000 * 1.15 * 0.85) == 7820
    s.mc("¿Cuál es el conjunto solución de $2x - 7 > 3$?", "$x > 5$", ["$x > -2$", "$x < 5$"])
    s.mc("En un triángulo rectángulo, el cateto opuesto a un ángulo $\\theta$ mide 5 y la hipotenusa 13. ¿Cuánto vale $\\cos\\theta$?", "$\\tfrac{12}{13}$", ["$\\tfrac{5}{12}$", "$\\tfrac{5}{13}$"])
    s.mc("¿Cuál es la media de 4, 7, 7, 10 y 12?", "8", ["7", "10"])
    data = [2, 4, 4, 4, 5, 5, 7, 9]
    s.mc(f"¿Cuál es la desviación estándar poblacional de {', '.join(map(str, data))}?", "2", ["4", "5"])
    assert statistics.pstdev(data) == 2
    s.mc("Se lanza una moneda tres veces. ¿Cuántos elementos tiene el espacio muestral?", "8", ["6", "3"])
    A_, B_ = 2 * x**2 - 3 * x + 1, -x**2 + 5 * x - 4
    s.mc("Si $P = 2x^2 - 3x + 1$ y $Q = -x^2 + 5x - 4$, ¿cuánto es $P - 2Q$?", "$4x^2 - 13x + 9$", ["$4x^2 + 7x - 7$", "$3x^2 - 8x + 5$"])
    assert sp.expand(A_ - 2 * B_ - (4 * x**2 - 13 * x + 9)) == 0
    z = sp.symbols("z")
    sol = sp.solve([x + y + z - 6, 2 * x - y + z - 3, x + 2 * y - z - 2], [x, y, z])
    s.mc("Resuelve el sistema $x + y + z = 6$, $2x - y + z = 3$, $x + 2y - z = 2$. ¿Cuánto vale $z$?", f"${sol[z]}$", [f"${sol[x]}$", f"${sol[y] + 2}$"])
    s.mc("¿Cuál es el eje de simetría de la parábola $y = 2x^2 + 8x - 1$?", "$x = -2$", ["$x = 2$", "$x = -4$"])
    tab = [(0, 7), (1, 10), (2, 13), (3, 16)]
    s.mc("Los valores $x = 0, 1, 2, 3$ corresponden a $y = 7, 10, 13, 16$. ¿Qué valor tiene $y$ cuando $x = 10$?", "37", ["40", "34"])
    assert all(yy == 3 * xx + 7 for xx, yy in tab) and 3 * 10 + 7 == 37
    vals = list(range(1, 21))
    s.mc("En los datos 1, 2, 3, …, 20, ¿cuál es el percentil 50 (la mediana)?", "10,5", ["10", "11"])
    assert statistics.median(vals) == 10.5
    return p


def build():
    return [paes(), saber(), exani()]
