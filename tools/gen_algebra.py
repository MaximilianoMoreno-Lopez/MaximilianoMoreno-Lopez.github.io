"""Builds the three fractions-and-exponents practice pages in _pages/:

  resource-fractions-exponents-starter.html   numbers only: fractions, powers, roots
  resource-fractions-exponents-intermediate.html   letters: simplifying, single powers, equations
  resource-fractions-exponents-upper.html   derivatives of fractions and powers, then economics

Statements and the intermediate steps are hand-written so they read like a worked
answer on paper. Every step is checked with sympy before a page is written: in a
calculation each step must equal the starting expression, in an equation each step
must have the same solution, in a derivative each step must equal f or f'. If any
check fails, nothing is written.

Run:  pip install sympy && python tools/gen_algebra.py
"""
import os, sys
import sympy as sp

x, y, a, b, c, d, m, p, q, r, t = sp.symbols("x y a b c d m p q r t", positive=True)
alpha, beta = sp.symbols("alpha beta", positive=True)
p1, p2, px, py, K, L, Q = sp.symbols("p_1 p_2 p_x p_y K L Q", positive=True)
NS = {"x": x, "y": y, "a": a, "b": b, "c": c, "d": d, "m": m, "p": p, "q": q, "r": r, "t": t,
      "alpha": alpha, "beta": beta, "p1": p1, "p2": p2, "px": px, "py": py, "K": K, "L": L, "Q": Q,
      "sqrt": sp.sqrt, "Rational": sp.Rational, "log": sp.log}

def S(s):
    return sp.sympify(s, locals=NS, rational=True)

def same(u, v):
    return sp.simplify(S(u) - S(v)) == 0

# Each section: (page, heading, instruction, kind, items). Kinds:
#   "calc"  item = (question tex, question expr, [(step tex, step expr), ...], tip)
#   "solve" item = (equation tex, lhs, rhs, var, [(step tex, lhs, rhs), ...], tip)
#           the last step must read  var = value
#   "diff"  item = (function tex, expr, [(step tex, step expr, "f" | "d"), ...], tip)
#   "long"  item = (statement html, solution html, check function)
SECTIONS = []

def section(page, heading, instruction, kind, items):
    SECTIONS.append(dict(page=page, heading=heading, instruction=instruction, kind=kind, items=items))

F = r"\frac"

# ============================================================== Starter: numbers only
section("starter", "Fractions with numbers",
        "Calculate, and give the answer as a fraction in lowest terms.", "calc", [
    (r"\frac{18}{24}", "18/24", [(r"\frac{6 \cdot 3}{6 \cdot 4}", "18/24"), (r"\frac{3}{4}", "3/4")],
     "Simplifying means dividing top and bottom by the same number. Here 6 divides both."),
    (r"\frac{35}{84}", "35/84", [(r"\frac{7 \cdot 5}{7 \cdot 12}", "35/84"), (r"\frac{5}{12}", "5/12")], ""),
    (r"\frac{2}{3} + \frac{1}{4}", "2/3 + 1/4", [(r"\frac{8}{12} + \frac{3}{12}", "8/12 + 3/12"), (r"\frac{11}{12}", "11/12")],
     "To add, first write both fractions over a common denominator, then add the numerators only."),
    (r"\frac{5}{6} - \frac{3}{8}", "5/6 - 3/8", [(r"\frac{20}{24} - \frac{9}{24}", "20/24 - 9/24"), (r"\frac{11}{24}", "11/24")],
     "The smallest common denominator of 6 and 8 is 24, not 48. Either works, 24 just keeps the numbers small."),
    (r"\frac{7}{10} - \frac{1}{4}", "7/10 - 1/4", [(r"\frac{14}{20} - \frac{5}{20}", "14/20 - 5/20"), (r"\frac{9}{20}", "9/20")], ""),
    (r"\frac{1}{2} + \frac{1}{3} + \frac{1}{6}", "1/2 + 1/3 + 1/6", [(r"\frac{3}{6} + \frac{2}{6} + \frac{1}{6}", "3/6 + 2/6 + 1/6"), (r"\frac{6}{6}", "6/6"), (r"1", "1")], ""),
    (r"3 - \frac{2}{5}", "3 - 2/5", [(r"\frac{15}{5} - \frac{2}{5}", "15/5 - 2/5"), (r"\frac{13}{5}", "13/5")],
     "A whole number is a fraction with denominator 1: \\( 3 = \\frac{15}{5} \\)."),
    (r"-\frac{2}{3} + \frac{1}{2}", "-2/3 + 1/2", [(r"-\frac{4}{6} + \frac{3}{6}", "-4/6 + 3/6"), (r"-\frac{1}{6}", "-1/6")], ""),
    (r"\frac{3}{4} \cdot \frac{8}{9}", "3/4 * 8/9", [(r"\frac{3 \cdot 8}{4 \cdot 9}", "24/36"), (r"\frac{24}{36}", "24/36"), (r"\frac{2}{3}", "2/3")],
     "To multiply, multiply tops together and bottoms together. No common denominator needed."),
    (r"\frac{5}{6} \cdot \frac{9}{10}", "5/6 * 9/10", [(r"\frac{45}{60}", "45/60"), (r"\frac{3}{4}", "3/4")], ""),
    (r"4 \cdot \frac{3}{8}", "4 * 3/8", [(r"\frac{4 \cdot 3}{8}", "12/8"), (r"\frac{12}{8}", "12/8"), (r"\frac{3}{2}", "3/2")],
     "Only the numerator gets multiplied: \\( 4 \\cdot \\frac{3}{8} = \\frac{12}{8} \\), not \\( \\frac{12}{32} \\)."),
    (r"\frac{2}{3} \cdot \frac{9}{4} \cdot \frac{1}{6}", "2/3 * 9/4 * 1/6", [(r"\frac{18}{72}", "18/72"), (r"\frac{1}{4}", "1/4")], ""),
    (r"\frac{2}{3} \div \frac{4}{5}", "(2/3) / (4/5)", [(r"\frac{2}{3} \cdot \frac{5}{4}", "2/3 * 5/4"), (r"\frac{10}{12}", "10/12"), (r"\frac{5}{6}", "5/6")],
     "Dividing by a fraction is multiplying by its reciprocal: flip the second fraction and multiply."),
    (r"\frac{3/4}{6}", "(3/4) / 6", [(r"\frac{3}{4} \cdot \frac{1}{6}", "3/4 * 1/6"), (r"\frac{3}{24}", "3/24"), (r"\frac{1}{8}", "1/8")],
     "Dividing by 6 is multiplying by \\( \\frac16 \\)."),
    (r"\frac{6}{3/4}", "6 / (3/4)", [(r"6 \cdot \frac{4}{3}", "6 * 4/3"), (r"\frac{24}{3}", "24/3"), (r"8", "8")],
     "How many quarters of three fit in 6? Eight. Dividing by a number smaller than 1 makes things bigger."),
    (r"\frac{1/2}{1/4}", "(1/2) / (1/4)", [(r"\frac{1}{2} \cdot 4", "1/2 * 4"), (r"2", "2")], ""),
    (r"\frac{1}{3} + \frac{1}{3} \cdot \frac{1}{2}", "1/3 + 1/3 * 1/2", [(r"\frac{1}{3} + \frac{1}{6}", "1/3 + 1/6"), (r"\frac{2}{6} + \frac{1}{6}", "2/6 + 1/6"), (r"\frac{1}{2}", "1/2")],
     "Multiplication before addition, as with whole numbers."),
    (r"\frac{3}{5} \cdot \frac{10}{9} - \frac{1}{3}", "3/5 * 10/9 - 1/3", [(r"\frac{30}{45} - \frac{1}{3}", "30/45 - 1/3"), (r"\frac{2}{3} - \frac{1}{3}", "2/3 - 1/3"), (r"\frac{1}{3}", "1/3")], ""),
    (r"\frac{2}{5} \text{ of } 30", "2/5 * 30", [(r"\frac{2}{5} \cdot 30", "2/5 * 30"), (r"\frac{60}{5}", "60/5"), (r"12", "12")],
     "\"Of\" means multiply."),
    (r"\left(\frac{2}{3}\right)^2", "(2/3)**2", [(r"\frac{2^2}{3^2}", "4/9"), (r"\frac{4}{9}", "4/9")],
     "A power of a fraction is the power of the top over the power of the bottom."),
    (r"0.25 + \frac{3}{8}", "0.25 + 3/8", [(r"\frac{1}{4} + \frac{3}{8}", "1/4 + 3/8"), (r"\frac{2}{8} + \frac{3}{8}", "2/8 + 3/8"), (r"\frac{5}{8}", "5/8")],
     "Turn decimals into fractions first: \\( 0.25 = \\frac14 \\), \\( 0.5 = \\frac12 \\), \\( 0.2 = \\frac15 \\)."),
    (r"\frac{1}{\frac12 + \frac13}", "1 / (1/2 + 1/3)", [(r"\frac{1}{\frac{5}{6}}", "1 / (5/6)"), (r"\frac{6}{5}", "6/5")],
     "Work out the bottom first, then flip it."),
    (r"\frac{\frac12 + \frac13}{\frac14}", "(1/2 + 1/3) / (1/4)", [(r"\frac{5/6}{1/4}", "(5/6) / (1/4)"), (r"\frac{5}{6} \cdot 4", "5/6 * 4"), (r"\frac{20}{6}", "20/6"), (r"\frac{10}{3}", "10/3")], ""),
    (r"\frac{1 - \frac13}{1 + \frac13}", "(1 - 1/3) / (1 + 1/3)", [(r"\frac{2/3}{4/3}", "(2/3) / (4/3)"), (r"\frac{2}{3} \cdot \frac{3}{4}", "2/3 * 3/4"), (r"\frac{1}{2}", "1/2")], ""),
])

section("starter", "Powers and roots with numbers",
        "Calculate without a calculator. Use the rules first, then compute.", "calc", [
    (r"2^3 \cdot 2^4", "2**3 * 2**4", [(r"2^{3+4}", "2**7"), (r"2^7", "2**7"), (r"128", "128")],
     "Same base, multiplying: add the exponents."),
    (r"\frac{3^5}{3^3}", "3**5 / 3**3", [(r"3^{5-3}", "3**2"), (r"3^2", "9"), (r"9", "9")],
     "Same base, dividing: subtract the exponents."),
    (r"\left(2^3\right)^2", "(2**3)**2", [(r"2^{3 \cdot 2}", "2**6"), (r"2^6", "64"), (r"64", "64")],
     "A power of a power: multiply the exponents."),
    (r"5^0", "5**0", [(r"1", "1")], "Anything (except 0) to the power 0 is 1, because \\( \\frac{5^2}{5^2} = 5^{2-2} = 5^0 \\) and also equals 1."),
    (r"2^{-3}", "2**(-3)", [(r"\frac{1}{2^3}", "1/2**3"), (r"\frac{1}{8}", "1/8")],
     "A negative exponent means \"one over\": \\( a^{-n} = \\frac{1}{a^n} \\). It does not make the number negative."),
    (r"10^{-2}", "10**(-2)", [(r"\frac{1}{10^2}", "1/100"), (r"\frac{1}{100}", "1/100")], ""),
    (r"2^5 \cdot 2^{-3}", "2**5 * 2**(-3)", [(r"2^{5-3}", "2**2"), (r"2^2", "4"), (r"4", "4")], ""),
    (r"\frac{2^{10}}{2^{12}}", "2**10 / 2**12", [(r"2^{-2}", "2**(-2)"), (r"\frac{1}{4}", "1/4")], ""),
    (r"\frac{\left(3^2\right)^3}{3^5}", "(3**2)**3 / 3**5", [(r"\frac{3^6}{3^5}", "3**6/3**5"), (r"3^1", "3"), (r"3", "3")], ""),
    (r"\left(\tfrac{1}{2}\right)^{-2}", "(1/2)**(-2)", [(r"2^2", "2**2"), (r"4", "4")],
     "A negative exponent on a fraction flips the fraction: \\( \\left(\\frac{a}{b}\\right)^{-n} = \\left(\\frac{b}{a}\\right)^{n} \\)."),
    (r"\left(\tfrac{2}{3}\right)^{-1}", "(2/3)**(-1)", [(r"\frac{3}{2}", "3/2")], ""),
    (r"2^3 \cdot 5^3", "2**3 * 5**3", [(r"(2 \cdot 5)^3", "10**3"), (r"10^3", "1000"), (r"1000", "1000")],
     "Different bases, same exponent: \\( a^n b^n = (ab)^n \\)."),
    (r"\frac{6^2}{2^2}", "6**2 / 2**2", [(r"\left(\frac{6}{2}\right)^2", "3**2"), (r"3^2", "9"), (r"9", "9")], ""),
    (r"16^{1/2}", "16**(1/2)", [(r"\sqrt{16}", "4"), (r"4", "4")],
     "The exponent \\( \\frac12 \\) is the square root, \\( \\frac13 \\) the cube root, \\( \\frac1n \\) the n-th root."),
    (r"27^{1/3}", "27**(1/3)", [(r"\sqrt[3]{27}", "3"), (r"3", "3")], ""),
    (r"8^{2/3}", "8**(2/3)", [(r"\left(8^{1/3}\right)^2", "2**2"), (r"2^2", "4"), (r"4", "4")],
     "Read \\( a^{m/n} \\) as: take the n-th root, then raise to the power m. Root first keeps the numbers small."),
    (r"4^{3/2}", "4**(3/2)", [(r"\left(\sqrt{4}\right)^3", "2**3"), (r"2^3", "8"), (r"8", "8")], ""),
    (r"100^{3/2}", "100**(3/2)", [(r"\left(\sqrt{100}\right)^3", "10**3"), (r"10^3", "1000"), (r"1000", "1000")], ""),
    (r"9^{-1/2}", "9**(-1/2)", [(r"\frac{1}{9^{1/2}}", "1/3"), (r"\frac{1}{3}", "1/3")],
     "Two things at once: the minus sign means \"one over\", the \\( \\frac12 \\) means square root."),
    (r"32^{-2/5}", "32**(-2/5)", [(r"\frac{1}{\left(32^{1/5}\right)^2}", "1/2**2"), (r"\frac{1}{2^2}", "1/4"), (r"\frac{1}{4}", "1/4")], ""),
    (r"\left(\tfrac{1}{4}\right)^{1/2}", "(1/4)**(1/2)", [(r"\frac{\sqrt 1}{\sqrt 4}", "1/2"), (r"\frac{1}{2}", "1/2")], ""),
    (r"\left(\tfrac{8}{27}\right)^{2/3}", "(8/27)**(2/3)", [(r"\left(\frac{2}{3}\right)^2", "(2/3)**2"), (r"\frac{4}{9}", "4/9")], ""),
    (r"25^{1/2} \cdot 25^{-3/2}", "25**(1/2) * 25**(-3/2)", [(r"25^{\frac12 - \frac32}", "25**(-1)"), (r"25^{-1}", "1/25"), (r"\frac{1}{25}", "1/25")],
     "The exponent rules work exactly the same with fractional exponents."),
    (r"\sqrt{2} \cdot \sqrt{8}", "sqrt(2) * sqrt(8)", [(r"\sqrt{16}", "4"), (r"4", "4")],
     "\\( \\sqrt a \\cdot \\sqrt b = \\sqrt{ab} \\), because it is \\( a^{1/2} b^{1/2} = (ab)^{1/2} \\)."),
    (r"2^{-1} + 2^{-2}", "2**(-1) + 2**(-2)", [(r"\frac{1}{2} + \frac{1}{4}", "1/2 + 1/4"), (r"\frac{3}{4}", "3/4")],
     "No exponent rule for sums: compute each power, then add."),
    (r"\left(2^{-1} + 3^{-1}\right)^{-1}", "(2**(-1) + 3**(-1))**(-1)", [(r"\left(\frac12 + \frac13\right)^{-1}", "(1/2 + 1/3)**(-1)"), (r"\left(\frac56\right)^{-1}", "(5/6)**(-1)"), (r"\frac{6}{5}", "6/5")],
     "The exponent \\( -1 \\) applies to the whole bracket, so add first and flip at the end. It is not \\( 2 + 3 \\)."),
])

# ============================================================== Intermediate: letters
section("intermediate", "Fractions with letters",
        "Simplify. Every letter stands for a positive number, so no denominator is zero.", "calc", [
    (r"\frac{6x^2}{3x}", "6*x**2/(3*x)", [(r"\frac{6}{3} \cdot \frac{x^2}{x}", "6/3 * x**2/x"), (r"2x", "2*x")], ""),
    (r"\frac{x^2 y}{x y^3}", "x**2*y/(x*y**3)", [(r"\frac{x}{y^2}", "x/y**2")], "Cancel one \\( x \\) and one \\( y \\) from top and bottom."),
    (r"\frac{3x + 6}{3}", "(3*x + 6)/3", [(r"\frac{3(x + 2)}{3}", "3*(x+2)/3"), (r"x + 2", "x + 2")],
     "Factor the top first, then cancel. Every term on top must be divided, not just the first one."),
    (r"\frac{2xy + 4x}{2x}", "(2*x*y + 4*x)/(2*x)", [(r"\frac{2x(y + 2)}{2x}", "2*x*(y+2)/(2*x)"), (r"y + 2", "y + 2")], ""),
    (r"\frac{x + 3}{x}", "(x + 3)/x", [(r"\frac{x}{x} + \frac{3}{x}", "x/x + 3/x"), (r"1 + \frac{3}{x}", "1 + 3/x")],
     "A classic trap: this is not 3. You can cancel a factor of the whole top, never a single term of a sum. Splitting the fraction is allowed."),
    (r"\frac{x^2 - 4}{x - 2}", "(x**2 - 4)/(x - 2)", [(r"\frac{(x - 2)(x + 2)}{x - 2}", "(x-2)*(x+2)/(x-2)"), (r"x + 2", "x + 2")],
     "Factor first: \\( x^2 - 4 = (x-2)(x+2) \\). Then the bracket \\( x - 2 \\) is a factor and can be cancelled (for \\( x \\neq 2 \\))."),
    (r"\frac{a}{2} + \frac{a}{3}", "a/2 + a/3", [(r"\frac{3a}{6} + \frac{2a}{6}", "3*a/6 + 2*a/6"), (r"\frac{5a}{6}", "5*a/6")], ""),
    (r"\frac{1}{x} + \frac{1}{y}", "1/x + 1/y", [(r"\frac{y}{xy} + \frac{x}{xy}", "y/(x*y) + x/(x*y)"), (r"\frac{x + y}{xy}", "(x+y)/(x*y)")],
     "The common denominator of \\( x \\) and \\( y \\) is \\( xy \\). It is not \\( \\frac{2}{x+y} \\)."),
    (r"\frac{2}{x} - \frac{1}{x^2}", "2/x - 1/x**2", [(r"\frac{2x}{x^2} - \frac{1}{x^2}", "2*x/x**2 - 1/x**2"), (r"\frac{2x - 1}{x^2}", "(2*x-1)/x**2")], ""),
    (r"\frac{x}{2} - \frac{x - 1}{3}", "x/2 - (x-1)/3", [(r"\frac{3x}{6} - \frac{2(x - 1)}{6}", "3*x/6 - 2*(x-1)/6"), (r"\frac{3x - 2x + 2}{6}", "(3*x-2*x+2)/6"), (r"\frac{x + 2}{6}", "(x+2)/6")],
     "The minus sign applies to the whole numerator \\( 2(x - 1) \\), so \\( -2(x-1) = -2x + 2 \\)."),
    (r"\frac{1}{x} - \frac{1}{x + 1}", "1/x - 1/(x+1)", [(r"\frac{x + 1}{x(x + 1)} - \frac{x}{x(x + 1)}", "(x+1)/(x*(x+1)) - x/(x*(x+1))"), (r"\frac{1}{x(x + 1)}", "1/(x*(x+1))")], ""),
    (r"\frac{x}{x + 1} + \frac{1}{x + 1}", "x/(x+1) + 1/(x+1)", [(r"\frac{x + 1}{x + 1}", "(x+1)/(x+1)"), (r"1", "1")], "Same denominator already: just add the tops."),
    (r"1 - \frac{a}{a + b}", "1 - a/(a+b)", [(r"\frac{a + b}{a + b} - \frac{a}{a + b}", "(a+b)/(a+b) - a/(a+b)"), (r"\frac{b}{a + b}", "b/(a+b)")], ""),
    (r"\frac{x}{y} \cdot \frac{y^2}{x^3}", "x/y * y**2/x**3", [(r"\frac{x y^2}{x^3 y}", "x*y**2/(x**3*y)"), (r"\frac{y}{x^2}", "y/x**2")], ""),
    (r"\frac{\alpha}{1 - \alpha} \cdot \frac{1 - \alpha}{\beta}", "alpha/(1-alpha) * (1-alpha)/beta", [(r"\frac{\alpha}{\beta}", "alpha/beta")],
     "Here \\( 1 - \\alpha \\) is a factor (the whole bracket), so it cancels."),
    (r"\frac{a/b}{c/d}", "(a/b)/(c/d)", [(r"\frac{a}{b} \cdot \frac{d}{c}", "a/b * d/c"), (r"\frac{ad}{bc}", "a*d/(b*c)")], ""),
    (r"\frac{m/p}{m/q}", "(m/p)/(m/q)", [(r"\frac{m}{p} \cdot \frac{q}{m}", "m/p * q/m"), (r"\frac{q}{p}", "q/p")], ""),
    (r"\frac{p_1}{p_2} \div \frac{p_1}{2p_2}", "(p1/p2) / (p1/(2*p2))", [(r"\frac{p_1}{p_2} \cdot \frac{2p_2}{p_1}", "p1/p2 * 2*p2/p1"), (r"2", "2")], ""),
    (r"\frac{1/x}{\frac1x + \frac1y}", "(1/x)/(1/x + 1/y)", [(r"\frac{1/x}{(x + y)/(xy)}", "(1/x)/((x+y)/(x*y))"), (r"\frac{1}{x} \cdot \frac{xy}{x + y}", "1/x * x*y/(x+y)"), (r"\frac{y}{x + y}", "y/(x+y)")],
     "Simplify the bottom into one fraction, then divide by flipping it."),
])

section("intermediate", "Exponent rules with letters",
        "Simplify, and write the answer with positive exponents or as a single power, whichever is asked.", "calc", [
    (r"x^3 \cdot x^5", "x**3 * x**5", [(r"x^{3+5}", "x**8"), (r"x^8", "x**8")], ""),
    (r"\frac{x^7}{x^3}", "x**7/x**3", [(r"x^{7-3}", "x**4"), (r"x^4", "x**4")], ""),
    (r"\left(x^2\right)^4", "(x**2)**4", [(r"x^{2 \cdot 4}", "x**8"), (r"x^8", "x**8")], ""),
    (r"\left(2x^3\right)^2", "(2*x**3)**2", [(r"2^2 \left(x^3\right)^2", "4*x**6"), (r"4x^6", "4*x**6")],
     "The power applies to every factor in the bracket, including the number 2."),
    (r"\frac{x^2 y^5}{x^4 y^2}", "x**2*y**5/(x**4*y**2)", [(r"x^{2-4} y^{5-2}", "x**(-2)*y**3"), (r"x^{-2} y^3", "x**(-2)*y**3"), (r"\frac{y^3}{x^2}", "y**3/x**2")], ""),
    (r"\frac{(xy)^3}{x^2 y}", "(x*y)**3/(x**2*y)", [(r"\frac{x^3 y^3}{x^2 y}", "x**3*y**3/(x**2*y)"), (r"x y^2", "x*y**2")], ""),
    (r"x^{1/2} \cdot x^{1/3}", "x**(1/2) * x**(1/3)", [(r"x^{\frac12 + \frac13}", "x**(5/6)"), (r"x^{5/6}", "x**(5/6)")],
     "Adding the exponents means adding fractions: \\( \\frac12 + \\frac13 = \\frac36 + \\frac26 = \\frac56 \\)."),
    (r"\frac{x^{1/2}}{x^{-1/2}}", "x**(1/2)/x**(-1/2)", [(r"x^{\frac12 - \left(-\frac12\right)}", "x**1"), (r"x", "x")], ""),
    (r"\left(x^{2/3}\right)^{3/2}", "(x**(2/3))**(3/2)", [(r"x^{\frac23 \cdot \frac32}", "x"), (r"x", "x")], "Raising to \\( \\frac32 \\) undoes raising to \\( \\frac23 \\)."),
    (r"\left(x^{1/2} y^{1/2}\right)^2", "(x**(1/2)*y**(1/2))**2", [(r"x^{1} y^{1}", "x*y"), (r"xy", "x*y")], ""),
    (r"\left(4x^2\right)^{1/2}", "(4*x**2)**(1/2)", [(r"4^{1/2} \left(x^2\right)^{1/2}", "2*x"), (r"2x", "2*x")], ""),
    (r"\left(8x^3 y^6\right)^{1/3}", "(8*x**3*y**6)**(1/3)", [(r"8^{1/3} x^{1} y^{2}", "2*x*y**2"), (r"2xy^2", "2*x*y**2")], ""),
    (r"\frac{1}{x^3} \text{ as a single power}", "1/x**3", [(r"x^{-3}", "x**(-3)")], ""),
    (r"\frac{1}{\sqrt{x}} \text{ as a single power}", "1/sqrt(x)", [(r"\frac{1}{x^{1/2}}", "1/x**(1/2)"), (r"x^{-1/2}", "x**(-1/2)")],
     "Rewriting roots and fractions as powers like this is the first step of almost every derivative on the next sheet."),
    (r"x\sqrt{x} \text{ as a single power}", "x*sqrt(x)", [(r"x^1 \cdot x^{1/2}", "x*x**(1/2)"), (r"x^{3/2}", "x**(3/2)")], ""),
    (r"\frac{3}{x^2} \text{ as a number times a power}", "3/x**2", [(r"3x^{-2}", "3*x**(-2)")], "Only \\( x^2 \\) moves; the 3 was already on top and stays there."),
    (r"\frac{1}{2x} \text{ as a number times a power}", "1/(2*x)", [(r"\frac{1}{2} \cdot \frac{1}{x}", "1/2 * 1/x"), (r"\frac{1}{2}x^{-1}", "x**(-1)/2")],
     "Careful: \\( \\frac{1}{2x} \\) is \\( \\frac12 x^{-1} \\), not \\( 2x^{-1} \\)."),
    (r"\frac{\sqrt[3]{x^2}}{x} \text{ as a single power}", "x**(2/3)/x", [(r"\frac{x^{2/3}}{x^1}", "x**(2/3)/x"), (r"x^{-1/3}", "x**(-1/3)")], ""),
    (r"(tx)^{a}\,(ty)^{1-a}", "(t*x)**a * (t*y)**(1-a)", [(r"t^{a} x^{a}\, t^{1-a} y^{1-a}", "t**a*x**a*t**(1-a)*y**(1-a)"), (r"t^{a + 1 - a} x^{a} y^{1-a}", "t*x**a*y**(1-a)"), (r"t\, x^{a} y^{1-a}", "t*x**a*y**(1-a)")],
     "Doubling both inputs (\\( t = 2 \\)) doubles the output: this Cobb-Douglas function has constant returns to scale."),
    (r"\frac{\tfrac13 x^{-2/3} y^{2/3}}{\tfrac23 x^{1/3} y^{-1/3}}", "(Rational(1,3)*x**(-2/3)*y**(2/3))/(Rational(2,3)*x**(1/3)*y**(-1/3))",
     [(r"\frac{1/3}{2/3} \cdot x^{-\frac23 - \frac13}\, y^{\frac23 + \frac13}", "Rational(1,2)*x**(-1)*y"), (r"\frac12\, x^{-1} y", "Rational(1,2)*x**(-1)*y"), (r"\frac{y}{2x}", "y/(2*x)")],
     "This is the MRS of \\( U = x^{1/3} y^{2/3} \\). Numbers with numbers, \\( x \\) with \\( x \\), \\( y \\) with \\( y \\)."),
    (r"\frac{a\, x^{a-1} y^{b}}{b\, x^{a} y^{b-1}}", "a*x**(a-1)*y**b/(b*x**a*y**(b-1))",
     [(r"\frac{a}{b}\, x^{(a-1) - a}\, y^{b - (b-1)}", "a/b*x**(-1)*y"), (r"\frac{a}{b}\, x^{-1} y", "a/b*x**(-1)*y"), (r"\frac{a\,y}{b\,x}", "a*y/(b*x)")],
     "The general Cobb-Douglas MRS. Subtracting exponents that contain letters: \\( (a - 1) - a = -1 \\) and \\( b - (b - 1) = 1 \\)."),
])

section("intermediate", "Solving equations",
        "Solve for the letter shown. Letters are positive unless the equation says otherwise.", "solve", [
    (r"\frac{x}{3} + \frac{x}{6} = 5", "x/3 + x/6", "5", "x",
     [(r"2x + x = 30", "2*x + x", "30"), (r"3x = 30", "3*x", "30"), (r"x = 10", "x", "10")],
     "Multiply every term by the common denominator 6 to clear all the fractions at once."),
    (r"\frac{2}{x} = \frac{1}{4}", "2/x", "1/4", "x",
     [(r"2 \cdot 4 = 1 \cdot x", "8", "x"), (r"x = 8", "x", "8")],
     "Cross-multiply: \\( \\frac{a}{b} = \\frac{c}{d} \\) becomes \\( ad = bc \\)."),
    (r"\frac{3}{x + 1} = 1", "3/(x+1)", "1", "x",
     [(r"3 = x + 1", "3", "x + 1"), (r"x = 2", "x", "2")], ""),
    (r"\frac{x - 1}{2} = \frac{x + 2}{5}", "(x-1)/2", "(x+2)/5", "x",
     [(r"5(x - 1) = 2(x + 2)", "5*(x-1)", "2*(x+2)"), (r"5x - 5 = 2x + 4", "5*x - 5", "2*x + 4"), (r"3x = 9", "3*x", "9"), (r"x = 3", "x", "3")],
     "Brackets matter when you cross-multiply: the whole numerator gets multiplied."),
    (r"\frac{10}{1 + r} = 8", "10/(1+r)", "8", "r",
     [(r"10 = 8(1 + r)", "10", "8*(1+r)"), (r"1 + r = \frac{10}{8} = \frac54", "1 + r", "5/4"), (r"r = \frac14", "r", "1/4")],
     "A present-value equation: 10 euros next year are worth 8 today when the interest rate is 25%."),
    (r"x^2 = 49", "x**2", "49", "x",
     [(r"x = 49^{1/2}", "x", "49**(1/2)"), (r"x = 7", "x", "7")], "With \\( x > 0 \\) only the positive root counts."),
    (r"x^{1/2} = 6", "x**(1/2)", "6", "x",
     [(r"\left(x^{1/2}\right)^2 = 6^2", "x", "36"), (r"x = 36", "x", "36")],
     "To undo an exponent, raise both sides to the reciprocal exponent: the reciprocal of \\( \\frac12 \\) is 2."),
    (r"x^{1/3} = 2", "x**(1/3)", "2", "x",
     [(r"x = 2^3", "x", "2**3"), (r"x = 8", "x", "8")], ""),
    (r"x^{-1} = 4", "x**(-1)", "4", "x",
     [(r"\frac{1}{x} = 4", "1/x", "4"), (r"x = \frac14", "x", "1/4")], ""),
    (r"2x^3 = 54", "2*x**3", "54", "x",
     [(r"x^3 = 27", "x**3", "27"), (r"x = 27^{1/3}", "x", "27**(1/3)"), (r"x = 3", "x", "3")], "Divide by 2 first, then undo the cube."),
    (r"x^{-1/2} = \frac{1}{5}", "x**(-1/2)", "1/5", "x",
     [(r"\frac{1}{x^{1/2}} = \frac15", "1/x**(1/2)", "1/5"), (r"x^{1/2} = 5", "x**(1/2)", "5"), (r"x = 25", "x", "25")], ""),
    (r"\tfrac{1}{2}\, x^{-1/2} = \tfrac{1}{4}", "x**(-1/2)/2", "1/4", "x",
     [(r"x^{-1/2} = \frac12", "x**(-1/2)", "1/2"), (r"x^{1/2} = 2", "x**(1/2)", "2"), (r"x = 4", "x", "4")],
     "This is what a first-order condition looks like: the derivative of \\( \\sqrt x \\) set equal to a price of \\( \\frac14 \\)."),
    (r"x^{2/3} = 9", "x**(2/3)", "9", "x",
     [(r"x = 9^{3/2}", "x", "9**(3/2)"), (r"x = \left(\sqrt 9\right)^3 = 27", "x", "27")], "Raise both sides to \\( \\frac32 \\), the reciprocal of \\( \\frac23 \\)."),
    (r"2^x = 32", "2**x", "32", "x",
     [(r"2^x = 2^5", "2**x", "2**5"), (r"x = 5", "x", "5")],
     "When the unknown is in the exponent, write both sides as powers of the same base (or take logs: \\( x = \\frac{\\ln 32}{\\ln 2} \\))."),
    (r"\frac{y}{2x} = \frac34", "y/(2*x)", "3/4", "y",
     [(r"y = \frac34 \cdot 2x", "y", "3*2*x/4"), (r"y = \frac{3x}{2}", "y", "3*x/2")],
     "Solving for \\( y \\) in terms of \\( x \\): \\( x \\) is treated like a number. This is MRS = price ratio in a consumer problem."),
    (r"x^{1/2} y^{1/2} = 10", "x**(1/2)*y**(1/2)", "10", "y",
     [(r"y^{1/2} = \frac{10}{x^{1/2}}", "y**(1/2)", "10/x**(1/2)"), (r"y = \frac{100}{x}", "y", "100/x")],
     "The indifference curve at utility 10, written as \\( y \\) in terms of \\( x \\). Square both sides: \\( \\left(\\frac{10}{x^{1/2}}\\right)^2 = \\frac{100}{x} \\)."),
    (r"3x + 2y = 12 \text{ with } y = \tfrac32 x", "3*x + 2*(3*x/2)", "12", "x",
     [(r"3x + 2 \cdot \frac{3x}{2} = 12", "3*x + 3*x", "12"), (r"6x = 12", "6*x", "12"), (r"x = 2 \text{ and } y = 3", "x", "2")],
     "Substitute the expression for \\( y \\) into the budget line. The 2 cancels with the denominator 2."),
    (r"p_x x = \frac{a}{1 - a}\, p_y y \text{ and } p_x x + p_y y = m", "a/(1-a)*p_y_y + p_y_y", "m", "p_y_y",
     [(r"\frac{a}{1 - a}\,p_y y + p_y y = m", "p_y_y*(a/(1-a) + 1)", "m"), (r"\frac{a + 1 - a}{1 - a}\, p_y y = m", "p_y_y/(1-a)", "m"), (r"p_y y = (1 - a)\, m", "p_y_y", "(1-a)*m")],
     "Solve for the spending \\( p_y y \\) as one block. Then \\( y = \\frac{(1-a)m}{p_y} \\) and \\( x = \\frac{a m}{p_x} \\): the Cobb-Douglas demands."),
])

# ============================================================== Upper intermediate
section("upper", "Differentiating fractions and powers",
        "Find \\( f'(x) \\). Rewrite as powers first, differentiate with \\( (x^n)' = n x^{n-1} \\), then rewrite the answer without negative exponents.", "diff", [
    (r"f(x) = \frac{1}{x}", "1/x", [(r"x^{-1}", "x**(-1)", "f"), (r"-x^{-2}", "-x**(-2)", "d"), (r"-\frac{1}{x^2}", "-1/x**2", "d")], ""),
    (r"f(x) = \frac{3}{x^2}", "3/x**2", [(r"3x^{-2}", "3*x**(-2)", "f"), (r"3 \cdot (-2)\, x^{-3}", "-6*x**(-3)", "d"), (r"-\frac{6}{x^3}", "-6/x**3", "d")],
     "The exponent goes down by one: \\( -2 - 1 = -3 \\), not \\( -1 \\)."),
    (r"f(x) = \frac{5}{x^4}", "5/x**4", [(r"5x^{-4}", "5*x**(-4)", "f"), (r"-20x^{-5}", "-20*x**(-5)", "d"), (r"-\frac{20}{x^5}", "-20/x**5", "d")], ""),
    (r"f(x) = \frac{1}{2x^3}", "1/(2*x**3)", [(r"\frac12 x^{-3}", "x**(-3)/2", "f"), (r"\frac12 \cdot (-3)\, x^{-4}", "-3*x**(-4)/2", "d"), (r"-\frac{3}{2x^4}", "-3/(2*x**4)", "d")], ""),
    (r"f(x) = \sqrt{x}", "sqrt(x)", [(r"x^{1/2}", "x**(1/2)", "f"), (r"\frac12 x^{-1/2}", "x**(-1/2)/2", "d"), (r"\frac{1}{2\sqrt x}", "1/(2*sqrt(x))", "d")],
     "Exponent minus one: \\( \\frac12 - 1 = -\\frac12 \\)."),
    (r"f(x) = 6\sqrt[3]{x}", "6*x**(1/3)", [(r"6x^{1/3}", "6*x**(1/3)", "f"), (r"6 \cdot \frac13\, x^{-2/3}", "2*x**(-2/3)", "d"), (r"\frac{2}{x^{2/3}}", "2/x**(2/3)", "d")], ""),
    (r"f(x) = \frac{4}{\sqrt{x}}", "4/sqrt(x)", [(r"4x^{-1/2}", "4*x**(-1/2)", "f"), (r"4 \cdot \left(-\frac12\right) x^{-3/2}", "-2*x**(-3/2)", "d"), (r"-\frac{2}{x^{3/2}}", "-2/x**(3/2)", "d")],
     "\\( -\\frac12 - 1 = -\\frac32 \\). Subtracting 1 from a negative fraction makes it more negative."),
    (r"f(x) = x\sqrt{x}", "x*sqrt(x)", [(r"x^{3/2}", "x**(3/2)", "f"), (r"\frac32 x^{1/2}", "3*x**(1/2)/2", "d"), (r"\frac{3\sqrt x}{2}", "3*sqrt(x)/2", "d")],
     "Combining into one power first avoids the product rule."),
    (r"f(x) = \frac{\sqrt{x}}{x^2}", "sqrt(x)/x**2", [(r"x^{\frac12 - 2}", "x**(-3/2)", "f"), (r"x^{-3/2}", "x**(-3/2)", "f"), (r"-\frac32 x^{-5/2}", "-3*x**(-5/2)/2", "d"), (r"-\frac{3}{2x^{5/2}}", "-3/(2*x**(5/2))", "d")], ""),
    (r"f(x) = \left(x^{1/3}\right)^2 \cdot x", "(x**(1/3))**2*x", [(r"x^{2/3} \cdot x^{1}", "x**(2/3)*x", "f"), (r"x^{5/3}", "x**(5/3)", "f"), (r"\frac53 x^{2/3}", "5*x**(2/3)/3", "d")], ""),
    (r"f(x) = \frac{x}{2} + \frac{2}{x}", "x/2 + 2/x", [(r"\frac12 x + 2x^{-1}", "x/2 + 2*x**(-1)", "f"), (r"\frac12 - 2x^{-2}", "1/2 - 2*x**(-2)", "d"), (r"\frac12 - \frac{2}{x^2}", "1/2 - 2/x**2", "d")], ""),
    (r"f(x) = \frac{x^2 + 1}{x}", "(x**2 + 1)/x", [(r"\frac{x^2}{x} + \frac{1}{x}", "x + 1/x", "f"), (r"x + x^{-1}", "x + x**(-1)", "f"), (r"1 - x^{-2}", "1 - x**(-2)", "d"), (r"1 - \frac{1}{x^2}", "1 - 1/x**2", "d")],
     "Split the fraction term by term (the denominator is a single term), then each piece is a power."),
    (r"f(x) = \frac{x^3 - 2x}{x^2}", "(x**3 - 2*x)/x**2", [(r"x - 2x^{-1}", "x - 2*x**(-1)", "f"), (r"1 + 2x^{-2}", "1 + 2*x**(-2)", "d"), (r"1 + \frac{2}{x^2}", "1 + 2/x**2", "d")],
     "Minus times minus: the derivative of \\( -2x^{-1} \\) is \\( (-2)(-1)x^{-2} = +2x^{-2} \\)."),
    (r"f(x) = \frac{2x + 3}{\sqrt{x}}", "(2*x + 3)/sqrt(x)", [(r"2x^{1/2} + 3x^{-1/2}", "2*x**(1/2) + 3*x**(-1/2)", "f"), (r"x^{-1/2} - \frac32 x^{-3/2}", "x**(-1/2) - 3*x**(-3/2)/2", "d"), (r"\frac{2x - 3}{2x^{3/2}}", "(2*x - 3)/(2*x**(3/2))", "d")],
     "To write the answer as one fraction, put both terms over \\( 2x^{3/2} \\): \\( x^{-1/2} = \\frac{2x}{2x^{3/2}} \\)."),
    (r"f(x) = \frac{1}{1 + x}", "1/(1 + x)", [(r"(1 + x)^{-1}", "(1+x)**(-1)", "f"), (r"-(1 + x)^{-2} \cdot 1", "-(1+x)**(-2)", "d"), (r"-\frac{1}{(1 + x)^2}", "-1/(1+x)**2", "d")],
     "When the bottom is a sum you cannot split the fraction. Treat the bracket as one block and use the chain rule (its inside has derivative 1 here)."),
    (r"f(x) = \frac{3}{(2x + 1)^2}", "3/(2*x + 1)**2", [(r"3(2x + 1)^{-2}", "3*(2*x+1)**(-2)", "f"), (r"3 \cdot (-2)(2x + 1)^{-3} \cdot 2", "-12*(2*x+1)**(-3)", "d"), (r"-\frac{12}{(2x + 1)^3}", "-12/(2*x+1)**3", "d")],
     "The final \\( \\cdot 2 \\) is the derivative of the inside, \\( 2x + 1 \\)."),
    (r"f(x) = \sqrt{1 + 2x}", "sqrt(1 + 2*x)", [(r"(1 + 2x)^{1/2}", "(1+2*x)**(1/2)", "f"), (r"\frac12 (1 + 2x)^{-1/2} \cdot 2", "(1+2*x)**(-1/2)", "d"), (r"\frac{1}{\sqrt{1 + 2x}}", "1/sqrt(1+2*x)", "d")], ""),
    (r"f(x) = \frac{x}{x + 1}", "x/(x + 1)", [(r"\frac{1 \cdot (x + 1) - x \cdot 1}{(x + 1)^2}", "((x+1) - x)/(x+1)**2", "d"), (r"\frac{1}{(x + 1)^2}", "1/(x+1)**2", "d")],
     "Variable on top and on the bottom: quotient rule, \\( \\left(\\frac{u}{v}\\right)' = \\frac{u'v - uv'}{v^2} \\)."),
    (r"f(x) = \frac{x^2}{x + 1}", "x**2/(x + 1)", [(r"\frac{2x(x + 1) - x^2 \cdot 1}{(x + 1)^2}", "(2*x*(x+1) - x**2)/(x+1)**2", "d"), (r"\frac{x^2 + 2x}{(x + 1)^2}", "(x**2 + 2*x)/(x+1)**2", "d")],
     "Expand the top and collect: \\( 2x^2 + 2x - x^2 = x^2 + 2x \\). Leave the bottom squared; do not expand it."),
    (r"f(x) = \frac{x^2 + 3}{x - 1}", "(x**2 + 3)/(x - 1)", [(r"\frac{2x(x - 1) - (x^2 + 3)}{(x - 1)^2}", "(2*x*(x-1) - (x**2+3))/(x-1)**2", "d"), (r"\frac{x^2 - 2x - 3}{(x - 1)^2}", "(x**2 - 2*x - 3)/(x-1)**2", "d")],
     "Bracket \\( (x^2 + 3) \\) before subtracting it: the minus applies to the 3 as well."),
])

def long_check_E1():
    U = x**sp.Rational(1, 2)*y**sp.Rational(1, 2)
    mrs = sp.diff(U, x)/sp.diff(U, y)
    return same(mrs, "y/x") and mrs.subs({x: 4, y: 9}) == sp.Rational(9, 4)

def long_check_E2():
    U = x**sp.Rational(1, 3)*y**sp.Rational(2, 3)
    lam = sp.Symbol("lam", positive=True)
    Lg = U + lam*(60 - 2*x - 4*y)
    sol = sp.solve([sp.diff(Lg, v) for v in (x, y, lam)], [x, y, lam], dict=True)
    return len(sol) == 1 and sol[0][x] == 10 and sol[0][y] == 10

def long_check_E3():
    U = a*sp.log(x) + (1 - a)*sp.log(y)  # same preferences as x^a y^(1-a)
    lam = sp.Symbol("lam", positive=True)
    Lg = U + lam*(m - px*x - py*y)
    sol = sp.solve([sp.diff(Lg, v) for v in (x, y, lam)], [x, y, lam], dict=True)[0]
    U2 = x**a*y**(1 - a)
    mrs = sp.simplify(sp.diff(U2, x)/sp.diff(U2, y))
    return same(sol[x], "a*m/px") and same(sol[y], "(1-a)*m/py") and same(mrs, "a*y/((1-a)*x)")

def long_check_E4():
    mpl = sp.diff(K**sp.Rational(1, 2)*L**sp.Rational(1, 2), L).subs(K, 16)
    return sp.solve(sp.Eq(mpl, 1), L) == [4]

def long_check_E5():
    pi = 20*L**sp.Rational(1, 2) - 5*L
    sol = sp.solve(sp.diff(pi, L), L)
    return sol == [4] and pi.subs(L, 4) == 20 and sp.diff(pi, L, 2).subs(L, 4) < 0

def long_check_E6():
    C = 50 + 2*q**2
    AC = C/q
    sol = sp.solve(sp.diff(AC, q), q)
    return sol == [5] and AC.subs(q, 5) == 20 and same(sp.diff(AC, q), "-50/q**2 + 2")

def long_check_E7():
    Qd = 100*p**sp.Rational(-3, 2)
    return same(sp.diff(Qd, p)*p/Qd, "-3/2")

def long_check_E8():
    R = 12*Q**sp.Rational(1, 2)
    sol = sp.solve(sp.Eq(sp.diff(R, Q), 1), Q)
    return sol == [36] and 12/sp.sqrt(36) == 2

def long_check_E9():
    sol = sp.solve(sp.Eq(100/(1 + r)**2, 81), r)
    return sol == [sp.Rational(1, 9)]

def long_check_E10():
    yi, ybar = sp.Rational(1, 5), sp.Rational(1, 2)
    tau = sp.Rational(1, 2)*(1 - yi/ybar)
    ym = sp.Rational(2, 5)
    return tau == sp.Rational(3, 10) and sp.Rational(1, 2)*(1 - ym/ybar) == sp.Rational(1, 10)

def long_check_E11():
    U = x**sp.Rational(1, 4)*y**sp.Rational(3, 4)
    mrs = sp.simplify(sp.diff(U, x)/sp.diff(U, y))
    sol = sp.solve([sp.Eq(mrs, 3), sp.Eq(3*x + y, 40)], [x, y], dict=True)
    return same(mrs, "y/(3*x)") and sol == [{x: sp.Rational(10, 3), y: 30}]

section("upper", "Fractions and exponents in economics",
        "The same algebra inside the problems you meet in the course. Every step is shown.", "long", [
    (r"""For \( U(x, y) = x^{1/2} y^{1/2} \), compute the marginal utilities, simplify the marginal rate of substitution \( MRS = U_x / U_y \), and evaluate it at \( (x, y) = (4, 9) \).""",
     r"""\[ U_x = \tfrac12 x^{-1/2} y^{1/2}, \qquad U_y = \tfrac12 x^{1/2} y^{-1/2} \]
<p>Divide, grouping numbers with numbers and each letter with itself:</p>
\[ MRS = \frac{\tfrac12}{\tfrac12} \cdot \frac{x^{-1/2}}{x^{1/2}} \cdot \frac{y^{1/2}}{y^{-1/2}} = 1 \cdot x^{-\frac12 - \frac12} \cdot y^{\frac12 + \frac12} = x^{-1} y = \frac{y}{x} \]
<p>At \( (4, 9) \): \( MRS = \frac94 \). Subtracting a negative exponent is where most mistakes happen: \( \frac12 - \left(-\frac12\right) = 1 \).</p>""",
     long_check_E1),
    (r"""For \( U(x, y) = x^{1/4} y^{3/4} \), show that \( MRS = \frac{y}{3x} \). A consumer with income 40 faces \( p_x = 3 \) and \( p_y = 1 \). Set the MRS equal to the price ratio and use the budget to find the optimal bundle.""",
     r"""\[ MRS = \frac{\tfrac14 x^{-3/4} y^{3/4}}{\tfrac34 x^{1/4} y^{-1/4}} = \frac{1/4}{3/4} \cdot x^{-\frac34 - \frac14} \cdot y^{\frac34 + \frac14} = \frac13\, x^{-1} y = \frac{y}{3x} \]
<p>The fraction of fractions: \( \frac{1/4}{3/4} = \frac14 \cdot \frac43 = \frac13 \). Now the tangency condition:</p>
\[ \frac{y}{3x} = \frac{p_x}{p_y} = \frac31 \quad\Longrightarrow\quad y = 9x \]
<p>Into the budget \( 3x + y = 40 \): \( 3x + 9x = 40 \), so \( x = \frac{40}{12} = \frac{10}{3} \) and \( y = 9 \cdot \frac{10}{3} = 30 \). Check: spending on \( x \) is \( 3 \cdot \frac{10}{3} = 10 \), a quarter of income, the exponent on \( x \).</p>""",
     long_check_E11),
    (r"""A consumer has \( U(x, y) = x^{1/3} y^{2/3} \), income 60 and prices \( p_x = 2 \), \( p_y = 4 \). Find the optimal bundle.""",
     r"""<p>The MRS was simplified on the Intermediate sheet: \( MRS = \frac{y}{2x} \). Tangency:</p>
\[ \frac{y}{2x} = \frac{2}{4} = \frac12 \quad\Longrightarrow\quad y = \frac12 \cdot 2x = x \]
<p>Budget: \( 2x + 4y = 60 \) with \( y = x \) gives \( 6x = 60 \), so \( x = 10 \) and \( y = 10 \). Spending: \( 2 \cdot 10 = 20 \) on \( x \), one third of 60, and \( 40 \) on \( y \), two thirds. The exponents are the budget shares.</p>""",
     long_check_E2),
    (r"""The general case. Show that \( U = x^{a} y^{1-a} \) with budget \( p_x x + p_y y = m \) gives the demands \( x^* = \frac{a\,m}{p_x} \) and \( y^* = \frac{(1-a)\,m}{p_y} \).""",
     r"""<p>First the MRS, subtracting exponents that contain letters:</p>
\[ MRS = \frac{a\, x^{a-1} y^{1-a}}{(1-a)\, x^{a} y^{-a}} = \frac{a}{1-a}\, x^{(a-1) - a}\, y^{(1-a) + a} = \frac{a}{1-a} \cdot \frac{y}{x} \]
<p>Tangency, \( MRS = \frac{p_x}{p_y} \), then multiply both sides by \( x\, p_y \) (cross-multiplying):</p>
\[ \frac{a\,y}{(1-a)\,x} = \frac{p_x}{p_y} \quad\Longrightarrow\quad a\, p_y y = (1-a)\, p_x x \quad\Longrightarrow\quad p_y y = \frac{1-a}{a}\, p_x x \]
<p>Into the budget:</p>
\[ p_x x + \frac{1-a}{a}\, p_x x = m \quad\Longrightarrow\quad p_x x\left(\frac{a}{a} + \frac{1-a}{a}\right) = m \quad\Longrightarrow\quad p_x x \cdot \frac{1}{a} = m \]
<p>so \( x^* = \frac{a\,m}{p_x} \), and then \( p_y y = m - a\,m = (1-a)\,m \) gives \( y^* = \frac{(1-a)\,m}{p_y} \). The key fraction step: \( 1 + \frac{1-a}{a} = \frac{a + 1 - a}{a} = \frac1a \).</p>""",
     long_check_E3),
    (r"""A firm has \( Q(K, L) = K^{1/2} L^{1/2} \) and \( K = 16 \) machines. Find the marginal product of labour, and the amount of labour at which it equals 1.""",
     r"""\[ MP_L = \frac{\partial Q}{\partial L} = \tfrac12 K^{1/2} L^{-1/2} = \frac12 \cdot 16^{1/2} \cdot L^{-1/2} = \frac12 \cdot 4 \cdot L^{-1/2} = \frac{2}{\sqrt L} \]
<p>Set it equal to 1:</p>
\[ \frac{2}{\sqrt L} = 1 \quad\Longrightarrow\quad \sqrt L = 2 \quad\Longrightarrow\quad L = 4 \]
<p>Squaring undoes the square root. The marginal product falls as \( L \) grows, because \( L \) sits under a root in the denominator.</p>""",
     long_check_E4),
    (r"""A firm's profit from hiring \( L \) workers is \( \pi(L) = 20\sqrt{L} - 5L \). Find the profit-maximising \( L \), check it is a maximum, and compute the profit.""",
     r"""<p>Rewrite the root as a power, then differentiate:</p>
\[ \pi(L) = 20 L^{1/2} - 5L, \qquad \pi'(L) = 10 L^{-1/2} - 5 = \frac{10}{\sqrt L} - 5 \]
\[ \frac{10}{\sqrt L} = 5 \quad\Longrightarrow\quad \sqrt L = 2 \quad\Longrightarrow\quad L^* = 4 \]
<p>Second derivative: \( \pi''(L) = 10 \cdot \left(-\tfrac12\right) L^{-3/2} = -\frac{5}{L^{3/2}} < 0 \), a maximum. Profit: \( \pi(4) = 20 \cdot 2 - 20 = 20 \).</p>""",
     long_check_E5),
    (r"""A firm has cost \( C(q) = 50 + 2q^2 \). Write average cost \( AC(q) = C(q)/q \) as a sum of powers of \( q \), find the output that minimises it, and the minimum average cost.""",
     r"""<p>Split the fraction term by term (the denominator \( q \) is a single term):</p>
\[ AC(q) = \frac{50}{q} + \frac{2q^2}{q} = 50 q^{-1} + 2q \]
\[ AC'(q) = -50 q^{-2} + 2 = -\frac{50}{q^2} + 2 = 0 \quad\Longrightarrow\quad q^2 = 25 \quad\Longrightarrow\quad q^* = 5 \]
<p>Minimum average cost: \( AC(5) = \frac{50}{5} + 10 = 20 \). The fixed cost 50 is spread over more units as \( q \) grows (the \( \frac{50}{q} \) term falls), while the \( 2q \) term rises: the minimum balances the two.</p>""",
     long_check_E6),
    (r"""Demand is \( Q(p) = 100\, p^{-3/2} \). Show that the price elasticity \( \varepsilon = Q'(p) \cdot \frac{p}{Q} \) is the same at every price.""",
     r"""\[ Q'(p) = 100 \cdot \left(-\tfrac32\right) p^{-5/2} = -150\, p^{-5/2} \]
\[ \varepsilon = -150\, p^{-5/2} \cdot \frac{p}{100\, p^{-3/2}} = -\frac{150}{100} \cdot p^{-\frac52 + 1 + \frac32} = -\frac32 \cdot p^{0} = -\frac32 \]
<p>Collect all the powers of \( p \) into one exponent: \( -\frac52 + 1 + \frac32 = 0 \). Dividing by \( p^{-3/2} \) is multiplying by \( p^{3/2} \). The elasticity equals the exponent: that is why this is called constant-elasticity demand.</p>""",
     long_check_E7),
    (r"""A monopolist faces inverse demand \( p(Q) = \frac{12}{\sqrt{Q}} \) and has marginal cost 1. Find revenue as a power of \( Q \), marginal revenue, and the profit-maximising quantity and price.""",
     r"""\[ R(Q) = p(Q)\cdot Q = \frac{12}{Q^{1/2}} \cdot Q = 12\, Q^{1 - \frac12} = 12\, Q^{1/2} \]
\[ MR(Q) = 6\, Q^{-1/2} = \frac{6}{\sqrt Q} \]
<p>Set \( MR = MC \): \( \frac{6}{\sqrt Q} = 1 \), so \( \sqrt Q = 6 \) and \( Q^* = 36 \). Price: \( p = \frac{12}{\sqrt{36}} = \frac{12}{6} = 2 \).</p>""",
     long_check_E8),
    (r"""A bond pays 100 in two years and costs 81 today. Find the interest rate \( r \) that solves \( \frac{100}{(1 + r)^2} = 81 \).""",
     r"""\[ \frac{100}{(1 + r)^2} = 81 \quad\Longrightarrow\quad (1 + r)^2 = \frac{100}{81} \quad\Longrightarrow\quad 1 + r = \left(\frac{100}{81}\right)^{1/2} = \frac{10}{9} \]
<p>so \( r = \frac{10}{9} - 1 = \frac19 \approx 11.1\% \). Swapping \( (1 + r)^2 \) and 81 is cross-multiplying; the square root of a fraction is the root of the top over the root of the bottom.</p>""",
     long_check_E9),
    (r"""Problem Set 1 with numbers. An agent's preferred tax rate is \( \tau_i^* = \frac12\left(1 - \frac{y_i}{\bar y}\right) \). With average income \( \bar y = \frac12 \), compute \( \tau_i^* \) for an agent with income \( y_i = \frac15 \), and for the median voter if median income is \( \frac25 \).""",
     r"""<p>The fraction inside the bracket first, dividing by a fraction by flipping it:</p>
\[ \frac{y_i}{\bar y} = \frac{1/5}{1/2} = \frac15 \cdot 2 = \frac25, \qquad \tau_i^* = \frac12\left(1 - \frac25\right) = \frac12 \cdot \frac35 = \frac{3}{10} \]
<p>Median voter: \( \frac{2/5}{1/2} = \frac45 \), so \( \tau^* = \frac12 \cdot \frac15 = \frac{1}{10} \). Poorer agents want higher taxes, and the majority chooses a 10% tax because the median is below the mean.</p>""",
     long_check_E10),
])

# ------------------------------------------------------------------------------- checks
def check_calc(item):
    qtex, qexpr, steps, _ = item
    return [s for s, e in steps if not same(e, qexpr)]

def solset(lhs, rhs, var):
    v = sp.Symbol(var, positive=True)
    loc = dict(NS); loc[var] = v
    expr = sp.sympify(lhs, locals=loc, rational=True) - sp.sympify(rhs, locals=loc, rational=True)
    return set(sp.simplify(s) for s in sp.solve(expr, v))

def check_solve(item):
    _, lhs, rhs, var, steps, _ = item
    target = solset(lhs, rhs, var)
    bad = [s for s, l, r_ in steps if solset(l, r_, var) != target]
    if len(target) != 1:
        bad.append("not a unique solution: %s" % target)
    return bad

def check_diff(item):
    _, expr, steps, _ = item
    f = S(expr)
    fp = sp.diff(f, x)
    return [s for s, e, k in steps if sp.simplify(S(e) - (f if k == "f" else fp)) != 0]

def verify():
    failures = []
    for sec in SECTIONS:
        for i, it in enumerate(sec["items"], 1):
            k = sec["kind"]
            bad = (check_calc(it) if k == "calc" else check_solve(it) if k == "solve"
                   else check_diff(it) if k == "diff" else ([] if it[2]() else ["check"]))
            if bad:
                failures.append("%s / %s #%d: %s" % (sec["page"], sec["heading"], i, bad))
    if failures:
        sys.exit("sympy disagrees with these steps, nothing written:\n  " + "\n  ".join(failures))

# ------------------------------------------------------------------------------- render
def tip_html(tip):
    return '<p class="practice-tip">%s</p>' % tip if tip else ""

def render_item(kind, it, n):
    if kind == "calc":
        qtex, _, steps, tip = it
        q = r"\( \displaystyle %s \)" % qtex
        a = "<br>".join(r"\( \displaystyle = %s \)" % s for s, _ in steps)
    elif kind == "solve":
        qtex, _, _, var, steps, tip = it
        q = r"\( \displaystyle %s \)" % qtex + r'<span class="practice-var">solve for \( %s \)</span>' % var.replace("p_y_y", "p_y y")
        a = "<br>".join(r"\( \displaystyle %s%s \)" % ("" if i == 0 else r"\Rightarrow\; ", s)
                        for i, (s, _, _) in enumerate(steps))
    elif kind == "diff":
        qtex, _, steps, tip = it
        q = r"\( \displaystyle %s \)" % qtex
        fs = [s for s, _, k in steps if k == "f"]
        ds = [s for s, _, k in steps if k == "d"]
        # one step per line, so a long chain never runs past the card
        lines = []
        for head, chain in (("f(x)", fs), ("f'(x)", ds)):
            for i, step in enumerate(chain):
                lines.append(r"\( \displaystyle %s= %s \)" % (head + " " if i == 0 else "", step))
        a = "<br>".join(lines)
    else:
        q, a, _ = it
        tip = ""
    return ('    <li class="practice-item">\n'
            '      <span class="practice-n">%d.</span>\n'
            '      <div class="practice-q">%s</div>\n'
            '      <details class="practice-sol"><summary>Solution</summary>\n'
            '        <div class="practice-a tex2jax_ignore">%s%s</div>\n'
            '      </details>\n'
            '    </li>\n' % (n, q, a, tip_html(tip)))

NOTE = '<a href="/resources/fractions-exponents/">fractions and exponents note</a>'
PAGES = {
    "starter": dict(
        fname="resource-fractions-exponents-starter.html",
        title="Fractions and Exponents Practice: Starter",
        permalink="/resources/fractions-exponents-starter/",
        intro="Numbers only: adding, multiplying and dividing fractions, then powers, negative exponents "
              "and roots. No calculator. If these are automatic, everything with letters gets much easier."),
    "intermediate": dict(
        fname="resource-fractions-exponents-intermediate.html",
        title="Fractions and Exponents Practice: Intermediate",
        permalink="/resources/fractions-exponents-intermediate/",
        intro="The same rules with letters: simplifying algebraic fractions, combining powers, rewriting "
              "roots and fractions as single powers, and solving equations with fractions and exponents. "
              "The last ones in each section are pieces of a consumer problem."),
    "upper": dict(
        fname="resource-fractions-exponents-upper.html",
        title="Fractions and Exponents Practice: Upper Intermediate",
        permalink="/resources/fractions-exponents-upper/",
        intro="Derivatives of fractions and roots, done the reliable way: rewrite as powers, differentiate, "
              "rewrite back. Then eleven economics problems (MRS, demand, marginal products, average cost, "
              "elasticity, interest rates) where every fraction and exponent step is written out."),
}

HEAD = """---
layout: archive
title: "%(title)s"
permalink: %(permalink)s
---

<p class="resource-intro">%(intro)s</p>

<p class="resource-intro">Work each one on paper first, then open the solution: it shows the steps, and many have a tip on the rule being used.
The rules themselves are in the %(note)s; the other sheets are on the <a href="/resources/">resources page</a>.</p>

<div class="practice" id="practice">
  <div class="practice-bar">
    <button type="button" class="practice-btn" data-all="open">Show all solutions</button>
    <button type="button" class="practice-btn" data-all="close">Hide all</button>
  </div>
  {%% raw %%}
"""

TAIL = """  {% endraw %}
</div>

{% include practice-reveal.html %}
"""

def build():
    verify()
    outdir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "_pages")
    for key, meta in PAGES.items():
        parts = [HEAD % dict(meta, note=NOTE)]
        n = 0
        for sec in (s for s in SECTIONS if s["page"] == key):
            cls = "practice-list practice-list--long" if sec["kind"] == "long" else "practice-list practice-list--wide"
            parts.append('  <h2 class="eyebrow practice-level">%s</h2>\n' % sec["heading"])
            parts.append('  <p class="practice-instruction">%s</p>\n' % sec["instruction"])
            parts.append('  <ol class="%s">\n' % cls)
            for it in sec["items"]:
                n += 1
                parts.append(render_item(sec["kind"], it, n))
            parts.append("  </ol>\n")
        parts.append(TAIL)
        html = "".join(parts)
        assert "{{" not in html.replace("{% raw %}", "").replace("{% endraw %}", ""), "Liquid clash"
        path = os.path.join(outdir, meta["fname"])
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(html)
        print("wrote %s with %d exercises" % (path, n))
    print("all steps verified")

if __name__ == "__main__":
    build()
