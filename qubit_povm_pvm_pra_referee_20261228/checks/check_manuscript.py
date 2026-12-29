#!/usr/bin/env python3
"""Recompute the numbers printed in the manuscript from the TeX itself.

Covered: the trine example (Sec. II); the two-setting bound with its lemma, the CGLMP
values, thresholds and figure data (Sec. III, Fig. 1); the 3x2 functional, its projective
certificate, both generalized-measurement strategies and the noise figures (Sec. X,
App. A, abstract, Main Theorem); the fixed-state example; the four-party example, whose
steps are evaluated on the printed state; the functional and the strategy of the three-party
example (Sec. XI). Formulas are read from paper/*.tex and evaluated; nothing is imported
from the project's verifiers. The printed matrix is also compared with the JSON certificate
and the Lean source, the three-party functional, its bounds and its numbers of points with
the program that proves the projective bound, and four numerical results in Secs. X and XI
and the bound of the second proof with their recorded calculations.

The relation signs, ranges and numbers of settings in the main statements are compared
with fixed text.

Not covered: the proofs (Secs. IV to IX, Apps. B to E) and the projective bound for three
parties, which artifacts/three_parties/verify_exact.py proves; the two-angle formula (Sec. III),
the counts for the formal proof (App. F), the numerical optima (3.4567 and the statement
that no value above L_1 was found), values quoted from other papers, other relation signs
and ranges, matrix sizes, numbers written as words, labels, and the layout of the figure.
Needs SymPy.
"""
import ast
from fractions import Fraction
import itertools
import json
from pathlib import Path
import re

import mpmath as mp
import sympy as sp

PROJECT = Path(__file__).resolve().parents[2] / "qubit_povm_pvm_minimum_settings"
MAIN, APP, FIG = (re.sub(r"\s+", " ", (PROJECT / "paper" / name).read_text())
                  for name in ("main.tex", "appendices.tex", "figures/cglmp.tex"))
R = sp.Rational
mp.mp.dps = 60


def require(condition, message):
    if not condition:
        raise SystemExit("[FAIL] " + message)


def printed(pattern, text=MAIN, times=1):
    """What the pattern captures. It must occur the stated number of times."""
    found = re.findall(pattern, text)
    require(len(found) == times, f"{pattern!r} occurs {len(found)} times, not {times}")
    return found[0] if times == 1 else found


def evaluate(tex, names=None):
    """Value of a printed formula: numbers, fractions, roots, powers, products and the given names."""
    names = names or {}
    tex = re.sub(r"\\big[lr]|\\left|\\right|\\cdot|\\[,;!]|\\\\|[&\s]", "", tex.replace(r"\tfrac", r"\frac"))
    place = 0

    def take(text):
        nonlocal place
        found = tex.startswith(text, place)
        place += len(text) if found else 0
        return found

    def argument():
        nonlocal place
        if place < len(tex) and tex[place].isdigit():
            place += 1
            return R(tex[place - 1])
        return atom()

    def atom():
        nonlocal place
        number = re.compile(r"\d+(?:\.\d+)?").match(tex, place)
        name = next((n for n in sorted(names, key=len, reverse=True) if tex.startswith(n, place)), None)
        if number:
            place = number.end()
            value = R(number[0])
        elif name:
            take(name)
            value = names[name]
        elif take(r"\frac"):
            value = argument()
            value = value / argument()
        elif take(r"\sqrt"):
            value = sp.sqrt(argument())
        else:
            closing = next((c for o, c in ("()", "[]", "{}") if take(o)), None)
            require(closing, f"cannot read {tex!r} at {tex[place:]!r}")
            value = total()
            require(take(closing), f"unbalanced brackets in {tex!r}")
        return value ** argument() if take("^") else value

    def product():
        value = atom()
        while place < len(tex) and tex[place] not in "+-)]}":
            value = value / atom() if take("/") else value * atom()
        return value

    def total():
        value = -product() if take("-") else product()
        while place < len(tex) and tex[place] in "+-":
            value = value + product() if take("+") else (take("-"), value - product())[1]
        return value

    result = total()
    require(place == len(tex), f"unread text {tex[place:]!r} in {tex!r}")
    return result


def equal(one, two):
    """Equality of numbers or matrices to 50 digits; exact identities are checked separately."""
    difference = sp.Matrix([one - two]) if not isinstance(one, sp.MatrixBase) else one - two
    return all(abs(sp.N(sp.sympify(entry), 55)) < sp.Float("1e-50") for entry in difference)


def rounded(text, value):
    """The printed decimal is the value, rounded to the printed length."""
    digits = len(text.partition(".")[2])
    return abs(sp.N(value, 30) - R(text)) <= R(1, 2 * 10**digits)


def cut(text, value):
    """The printed decimal is the value, cut off after the printed length."""
    digits = len(text.partition(".")[2])
    return 0 <= sp.N(value, 30) - R(text) < R(1, 10**digits)


# --- The functional and its projective certificate -----------------------
tables = {f"E_{{{x}{y}}}": sp.Symbol(f"E{x}{y}") for x in range(3) for y in range(2)}
events = {f"p({a},{b}|{x},{y})": sp.Symbol(f"p{a}{b}{x}{y}")
          for a in range(3) for b in range(2) for x in range(3) for y in range(2)}
functional = sp.expand(evaluate(printed(r"\\Bell\(p\)=\{\}&(.*?)\. \\end\{aligned\}"), {**tables, **events}))
E = lambda x, y: tables[f"E_{{{x}{y}}}"]
p = lambda a, b, x, y: events[f"p({a},{b}|{x},{y})"]
require(functional == sp.expand(E(0, 0) + E(0, 1) + E(1, 0) - E(1, 1) + R(3, 5)*(p(0, 0, 2, 0) + p(1, 1, 2, 0))
                                + R(4, 5)*p(2, 0, 2, 1)), "the Bell functional")
require(json.loads((PROJECT / "artifacts/unit_weight_separation/gram_certificate.json").read_text())["bound"] == "173/50",
        "bound in the JSON certificate")
bound = R(173, 50)
for number in re.findall(r"(\d{3})(?:/50\b|\}\{50\})", MAIN + APP):
    require(int(number) == 173, f"projective bound printed as {number}/50")
require(not re.search(r"(?<!\d)173(?!/50\b|\}\{50\})", MAIN + APP), "projective bound printed with another denominator")
require(printed(r"take Alice inputs \\\(x=(\S+?)\\\), Bob inputs \\\(y=(\S+?)\\\), Alice labels \\\(a=(\S+?)\\\), and "
                r"Bob labels \\\(b=(\S+?)\\\)") == ("0,1,2", "0,1", "0,1,2", "0,1"), "inputs and labels")
signs = printed(r"\\alpha_0=\\alpha_2=(\S+?),\\quad\\alpha_1=(\S+?),\\qquad \\beta_0=(\S+?),\\quad\\beta_1=(\S+?) ")
alpha, beta = [int(signs[i]) for i in (0, 1, 0)], [int(signs[2]), int(signs[3])]
require(alpha == [1, -1, 1] and beta == [1, -1], "signs in the correlators")
printed(r"E_\{xy\}=\\sum_\{a,b\}\\alpha_a\\beta_b\\,p\(a,b\|x,y\)\.")
coefficients = sp.expand(functional.subs({E(x, y): sum(alpha[a]*beta[b]*p(a, b, x, y) for a in range(3) for b in range(2))
                                          for x in range(2) for y in range(2)}))
alice = [[tuple(coefficients.coeff(p(a, b, x, y)) for b in range(2) for y in range(2)) for a in range(3)] for x in range(3)]
bob = [[tuple(coefficients.coeff(p(a, b, x, y)) for a in range(3) for x in range(3)) for b in range(2)] for y in range(2)]
outcomes = [int(n) for n in printed(r"effectively \\\(\((\d),(\d),(\d)\)\\\) for Alice and \\\(\((\d),(\d)\)\\\) for Bob")]
require(outcomes == [len(set(rows)) for rows in alice + bob], "numbers of outcomes")
first, last, *merged = [int(n) for n in printed(
    r"For \\\(x=(\d),(\d)\\\), Alice's labels \\\((\d)\\\) and \\\((\d)\\\) have identical coefficients")]
require([x for x in range(3) if alice[x][merged[0]] == alice[x][merged[1]]] == [first, last] and merged[0] != merged[1],
        "labels with identical coefficients")

letters = {name: sp.Symbol(name) for name in ("A_0", "A_1", "A_2", "B_0", "B_1")}
A, B = [letters[f"A_{i}"] for i in range(3)], [letters[f"B_{i}"] for i in range(2)]
chsh = evaluate(printed(r"\\\(\\widehat S=(.*?)\\\)"), letters)
require(sp.expand(chsh - functional.subs({E(x, y): A[x]*B[y] for x in range(2) for y in range(2)})
                  .subs({s: 0 for s in events.values()})) == 0, "the CHSH operator")
effects = printed(r"put \\\(M_0=(.*?)\\\), \\\(M_2=(.*?)\\\)\.")
M0, M2 = (evaluate(text, {**letters, r"\id": 1}) for text in effects)
expansion = functional.subs({E(x, y): A[x]*B[y] for x in range(2) for y in range(2)}).subs(
    {p(0, 0, 2, 0): M0*(1 + B[0])/2, p(1, 1, 2, 0): 0, p(2, 0, 2, 1): M2*(1 + B[1])/2})
operator = evaluate(printed(r"\\widehat\{\\Bell\}_\{02\}=\{\}&(.*?)\. \\end\{aligned\}"),
                    {**letters, r"\id": 1, r"\widehatS": chsh})
require(sp.expand(operator - expansion) == 0, "printed operator equals the expansion of the functional")


old, new = printed(r"The substitution \\\[ \((\S+?)\)\\mapsto\((\S+?)\) \\\] preserves")
require(set(old.split(",")) == set(letters), "letters of the substitution")
exchange = {letters[a]: evaluate(b, letters) for a, b in zip(old.split(","), new.split(","), strict=True)}
label1 = functional.subs({E(x, y): A[x]*B[y] for x in range(2) for y in range(2)}).subs(
    {p(0, 0, 2, 0): 0, p(1, 1, 2, 0): (1 + A[2])/2*(1 - B[0])/2, p(2, 0, 2, 1): (1 - A[2])/2*(1 + B[1])/2})
require(sp.expand(chsh.subs(exchange, simultaneous=True) - chsh) == 0
        and sp.expand(operator.subs(exchange, simultaneous=True) - label1) == 0, "operator for the labels 1 and 2")
supports = printed(r"contained in \\\(\\\{(\d),(\d)\\\}\\\), \\\(\\\{(\d),(\d)\\\}\\\), or \\\(\\\{(\d),(\d)\\\}\\\), including")
require({frozenset(supports[i:i + 2]) for i in (0, 2, 4)} == {frozenset(s) for s in itertools.combinations("012", 2)},
        "the three supports")
require(evaluate(printed(r"the auxiliary term is at most \\\((\S+?)\\\)")) == functional.coeff(p(0, 0, 2, 0))
        == functional.coeff(p(1, 1, 2, 0)), "score for the labels 0 and 1")
require(evaluate(printed(r"\\widehat S\\preceq(\S+?)\\,\\id")) == 2*sp.sqrt(2), "Tsirelson's bound")


def word(text):
    """'A_0B_1' -> ((0,), (1,)); the identity gives ((), ())."""
    found = re.fullmatch(r"\\id|((?:[AB]_\d)+)", text.strip(" &\\") if "id" not in text else r"\id")
    require(found, f"operator word {text!r}")
    return tuple(tuple(int(n) for q, n in re.findall(r"([AB])_(\d)", text) if q == party) for party in "AB")


def reduce(string):
    """Cancel neighboring equal involutions."""
    out = []
    for letter in string:
        out.pop() if out and out[-1] == letter else out.append(letter)
    return tuple(out)


rows = printed(r"\\begin\{array\}\{\*\{12\}\{r\}\}(.*?)\\end\{array\}", APP).strip().split(r"\\")
G = [[int(x) for x in row.split("&")] for row in rows if row.strip()]
require(len(G) == 12 and all(len(r) == 12 for r in G) and sp.Matrix(G).is_symmetric(), "matrix shape")
words = [word(w) for w in printed(r"\\label\{eq:words\} \\begin\{aligned\} W=\(&(.*?)\)\. \\end\{aligned\}").split(",")]
require(len(set(words)) == 12, f"twelve distinct words, found {len(set(words))}")
for text in (MAIN, APP):
    left, factor = printed(r"(\\frac\S*?)\\id-\\widehat\{\\Bell\}_\{02\} =(\\frac\S*?)\\sum", text)
    require(evaluate(left) == bound and evaluate(factor) == R(1, 3000), "constants of the sum-of-squares identity")
gram = {}
for i, (a, b) in enumerate(words):
    for j, (c, d) in enumerate(words):
        key = reduce(a[::-1] + c), reduce(b[::-1] + d)
        gram[key] = gram.get(key, 0) + Fraction(G[i][j], 3000)
polynomial = sp.Poly(bound - operator, *A, *B)
target = {tuple(tuple(i for i, power in enumerate(part) if power) for part in (m[:3], m[3:])): Fraction(int(c.p), int(c.q))
          for m, c in polynomial.terms()}
require({w: v for w, v in gram.items() if v} == target, "sum-of-squares identity")
trace, right = printed(r"\\\(\\Tr\(G\)/(\d+)=([\d/+-]+)\\\)", APP)
require(R(sp.trace(sp.Matrix(G)), int(trace)) == evaluate(right) == gram[(), ()], "constant coefficient in App. A")
print("[PASS] the printed matrix gives 173/50 - B_02 exactly")

printed(r"\\sum_\{i,j=1\}\^\{12\}G_\{ij\} W_i\^\\dagger W_j ,", APP)
printed(r"\\\(\\Delta_k=\\det G_\{1:k,1:k\}\\\) and \\\(\\Delta_0=1\\\)\.", APP)
printed(r"\\lfloor 10\\Delta_k/\\Delta_\{k-1\}\\rfloor", APP)
minors = [sp.Matrix(G)[:k, :k].det(method="bareiss") for k in range(1, 13)]
require(all(m > 0 for m in minors), "positive leading minors")
floors = [int(10 * m // q) for m, q in zip(minors, [1] + minors[:-1])]
require(floors == [int(x) for x in re.findall(r"\d+", printed(r"\\bigr\)_\{k=1\}\^\{12\}(.*?)\\end\{aligned\}", APP))],
        "printed pivot floors")
certificate = json.loads((PROJECT / "artifacts/unit_weight_separation/gram_certificate.json").read_text())
require(certificate["gram"] == G and certificate["denominator"] == 3000, "JSON certificate")
lean = (PROJECT / "bell_lean/Bell/UnitWeightCertificate.lean").read_text()
block = lean.split("def numerator :", 1)[1].split(":=", 1)[1].split("\n\n")[0]
require([int(x) for x in re.findall(r"-?\d+", block)] == [x for r in G for x in r], "Lean literals")
print("[PASS] pivot floors; the JSON certificate and the Lean literals equal the printed matrix")

# --- The two generalized-measurement strategies --------------------------
I2, X, Z = sp.eye(2), sp.Matrix([[0, 1], [1, 0]]), sp.diag(1, -1)
pauli = {r"\id": I2, "X": X, "Z": Z}


def probability(rho, effect, B, b):
    return (rho * sp.kronecker_product(effect, (I2 + (-1)**b * B) / 2)).trace()


def score(rho, A, M, B):
    """Value of the printed functional for observables A[0], A[1], B[0], B[1] and Alice's effects M."""
    values = {E(x, y): (rho * sp.kronecker_product(A[x], B[y])).trace() for x in range(2) for y in range(2)}
    values.update({p(a, b, 2, y): probability(rho, M[a], B[y], b) for a in range(3) for b in range(2) for y in range(2)})
    return sum(functional.coeff(symbol) * value for symbol, value in values.items())


def outer(column, row):
    """The printed product of a column and a row, for example \\tbinom14(1,4)."""
    entries = [int(x) for x in re.findall(r"-?\d", column)]
    return sp.Matrix(2, 1, entries) * sp.Matrix(1, 2, [int(x) for x in row.split(",")])


RANK_ONE = r"(\\tfrac\S*?)\\tbinom((?:\{-\d\}|\d){2})\((-?\d,-?\d)\)"
B_text = printed(r"Bob uses \\\(B_0=([XZ])\\\), \\\(B_1=([XZ])\\\)\. Alice uses")
A_text = printed(r"Alice uses \\\[ A_0=(\S+?),\\qquad A_1=(\S+?) \\\]")
A0, B0 = [evaluate(t, pauli) for t in A_text], [pauli[t] for t in B_text]
M = [evaluate(printed(rf"M_{a}&=(\S+?)[,.](?:\\\\)? "), pauli) for a in range(3)]
require(sum(M, sp.zeros(2)) == I2, "effects of the first strategy sum to one")
traces = printed(r"nonzero eigenvalues are \\\((\S+?),(\S+?),(\S+?)\\\)")
for a in range(3):
    factor, column, row = printed(rf"[^-]M_{a}={RANK_ONE}")
    require(evaluate(factor) * outer(column, row) == M[a] and evaluate(traces[a]) == M[a].trace() > 0, f"effect M_{a}")
phi = sp.Matrix([1, 0, 0, 1]) / sp.sqrt(2)
rho = phi * phi.T
printed(r"\|\\Phi\^\+\\rangle=\(\|00\\rangle\+\|11\\rangle\)/\\sqrt2", times=2)
left, right = (sp.Matrix(2, 2, sp.symbols(f"{name}:4")) for name in "rs")
require(sp.expand((phi.T * sp.kronecker_product(left, right) * phi)[0]
                  - evaluate(printed(r"\\Phi\^\+\\rangle =(\S+?)\\Tr\(R\^TS\)")) * (left.T * right).trace()) == 0, "trace identity")
require(evaluate(printed(r"gives CHSH value \\\((\S+?)\\\)")) == sum(
    (-1)**(x*y) * (rho * sp.kronecker_product(A0[x], B0[y])).trace() for x in range(2) for y in range(2)), "CHSH value")
L0 = sp.simplify(score(rho, A0, M, B0))
values = printed(r"2\\sqrt2\+(\\frac\{\d+\}\{\d+\}|\d+/\d+)(<173/50)?", times=4)
require([bool(v[1]) for v in values].count(True) == 1 and evaluate(next(v[0] for v in values if v[1])) == R(3, 5)
        and 2*sp.sqrt(2) + R(3, 5) < bound, "bound for the labels 0 and 1")
require(all(sp.simplify(2*sp.sqrt(2) + evaluate(v[0]) - L0) == 0 for v in values if not v[1]), "L0")
common = evaluate(printed(r"p\(0,0\|2,0\)=p\(1,1\|2,0\)=p\(2,0\|2,1\)=(\\frac\S+?)\. "))
require(common == probability(rho, M[0], B0[0], 0) == probability(rho, M[1], B0[0], 1) == probability(rho, M[2], B0[1], 0),
        "the three equal probabilities")
square = printed(r"equivalent to \\\(8>([\d.]+)\^2\\\)")
require(L0 - 2*sp.sqrt(2) + R(square) == bound and 8 > R(square)**2, "the comparison of squares")

omega = [evaluate(printed(rf" \\omega_{a}=(\S+?)(?:,\\quad|\.) "), pauli) for a in range(3)]
for a, (b, y) in enumerate(((0, 0), (1, 0), (0, 1))):
    require(omega[a] == functional.coeff(p(a, b, 2, y)) / 2 * (I2 + (-1)**b * B0[y]) / 2, f"score operator omega_{a}")
dual = evaluate(printed(r"\\Gamma=(\\frac.*?) \\\]"), pauli)
for a in range(3):
    factor, column, row = printed(rf"\\Gamma-\\omega_{a}={RANK_ONE}")
    require(evaluate(factor) * outer(column, row) == dual - omega[a] and evaluate(factor) > 0
            and (dual - omega[a]) * M[a] == sp.zeros(2), f"dual slack {a}")
printed(r"satisfies \\\(\\Gamma\\ge\\omega_i\\\) and \\\(\(\\Gamma-\\omega_i\)M_i=0\\\), because")
require(evaluate(printed(r"\\\(\\Tr\\Gamma=(\S+?)\\\)")) == dual.trace(), "largest score")
pairs = evaluate(printed(r"the largest score is \\\((\S+?)\\\) for each of the three pairs"))
for a, b in itertools.combinations(range(3), 2):
    positive = sum(m * e for e, m in (omega[a] - omega[b]).eigenvals().items() if e > 0)
    require(sp.simplify(omega[b].trace() + positive - pairs) == 0, f"projective score of the labels {a}, {b}")

eta_symbol = sp.Symbol("eta", positive=True)
printed(r"For \\\(0\\le\\eta<1\\\) let")
s_text = printed(r"\\sqrt\{\\tfrac\{1-\\eta\}\{2\}\}\|11\\rangle,\\quad s=(\S+?)\. ")
k_text = printed(r"\\quad k=(\S+) \. ")
observables = printed(r"Bob measures \\\(B_0=([XZ])\\\), \\\(B_1=([XZ])\\\), and Alice's first two observables are "
                      r"\\\((.*?)\\\)")
matrices = [printed(rf"M_{a}=((?:\\tfrac12)?)\\begin\{{pmatrix\}}(.*?)\\end\{{pmatrix\}}") for a in range(3)]


def second(eta):
    """The second strategy as printed, at one value of eta."""
    n = {r"\eta": eta}
    n["s"], n["k"] = evaluate(s_text, n), evaluate(k_text, n)
    psi = sp.Matrix([evaluate(printed(r"= (\\sqrt\{\S*?\})\|00\\rangle\+ \\sqrt"), n), 0, 0,
                     evaluate(printed(r"\|00\\rangle\+ (\\sqrt\S*?)\|11\\rangle,\\quad s"), n)])
    effects = [(evaluate(f) if f else 1) * sp.Matrix([[evaluate(x, n) for x in row.split("&")] for row in body.split(r"\\")])
               for f, body in matrices]
    require(equal(sum(effects, sp.zeros(2)), I2), "effects of the second strategy sum to one")
    require(all(equal(m.det(), 0) and sp.N(m.trace()) > 0 for m in effects), "rank-one effects")
    sides = [evaluate(observables[2].replace(r"\pm", sign), {**n, **pauli}) for sign in "+-"]
    require(all(equal(side * side, I2) for side in sides), "Alice's observables square to one")
    bob = [pauli[observables[0]], pauli[observables[1]]]
    return n, psi * psi.T, sides, effects, bob


total_text = printed(r"so that \\\[ \\Bell=(2\\sqrt.*?)\. \\\]")
stationary = evaluate(printed(r"is stationary at \\\(\\eta\^2=(\S+?)\\\)"))
printed(r"\\\(v\\psi_\\eta\+\(1-v\)\\id/4\\\)")
xx, zz, xz = printed(r"\\langle X\\otimes X\\rangle=(\S+?)\\\), \\\(\\langle Z\\otimes Z\\rangle=(\S+?)\\\), and "
                     r"\\\(\\langle X\\otimes Z\\rangle=\\langle Z\\otimes X\\rangle=(\S+?)\\\)")
noise_text = printed(r"\\\(\\Bell=vL_1\+\(1-v\)(\S+?)\\\)\. At the optimal")
for eta in (R(3, 5), R(1, 10), R(7, 9), sp.sqrt(stationary)):
    n, state, sides, effects, bob = second(eta)
    require(all(equal((state * sp.kronecker_product(one, two)).trace(), evaluate(text, n))
                for one, two, text in ((X, X, xx), (Z, Z, zz), (X, Z, xz), (Z, X, xz))), "correlations of the second state")
    chsh_texts = printed(r"the CHSH value is \\\((2\\sqrt\S+?)=(2\\sqrt\S+?)\\\)")
    chsh_value = sum((-1)**(x*y) * (state * sp.kronecker_product(sides[x], bob[y])).trace() for x in range(2) for y in range(2))
    require(all(equal(evaluate(t, n), chsh_value) for t in chsh_texts), "CHSH value of the second strategy")
    first = printed(r"\\\(p\(0,0\|2,0\)=p\(1,1\|2,0\)=(8\S+?)\\\) and")
    third = printed(r"\\\(p\(2,0\|2,1\)=(\S+?)=(\S+?)\\\), so that")
    require(equal(evaluate(first, n), probability(state, effects[0], bob[0], 0))
            and equal(evaluate(first, n), probability(state, effects[1], bob[0], 1))
            and all(equal(evaluate(t, n), probability(state, effects[2], bob[1], 0)) for t in third), "probabilities")
    value = score(state, sides, effects, bob)
    require(equal(evaluate(total_text, n), value), "value of the second strategy")
    noise = score(sp.eye(4) / 4, sides, effects, bob)
    require(equal(evaluate(noise_text, n), noise), "white-noise value")
curve = evaluate(total_text, {r"\eta": eta_symbol})
require(sp.simplify(sp.diff(curve, eta_symbol).subs(eta_symbol, sp.sqrt(stationary))) == 0
        and sp.diff(curve, eta_symbol, 2).subs(eta_symbol, sp.sqrt(stationary)).is_negative, "stationary point")
root, half = printed(r"where \\\((\\sqrt\S+?)=(\S+?)\\\) and")
require(equal(evaluate(root, n), evaluate(half, n)), "relation at the optimum")
L1 = evaluate(printed(r"\\\(\\Bell=L_1=(\S+?)\\\)"))
require(equal(evaluate(printed(r"and \\\(\\Bell=(\(16\S+?)=L_1\\\)"), n), L1), "closed form at the optimum")
require(sp.minimal_polynomial(sp.nsimplify(curve.subs(eta_symbol, sp.sqrt(stationary))) - L1, sp.Symbol("t")) == sp.Symbol("t"),
        "L1 exactly")
approximate = printed(r"\\\(L_0\\approx([\d.]+)\\\) and \\\(L_1\\approx([\d.]+)\\\)")
require(rounded(approximate[0], L0) and rounded(approximate[1], L1), "decimals of L0 and L1")
require(cut(printed(r"\\beta_\{\\POVM\}\(\\Bell\)-\\beta_\{\\PVM\}\(\\Bell\) \\ \\ge\\ L_1-\\frac\{173\}\{50\}>([\d.]+?)\. "),
            L1 - bound), "size of the gap")
require(cut(printed(r"raises above \\\(([\d.]+)\\\)"), L1) and
        R(printed(r"bounds all projective qubit strategies by \\\(([\d.]+)\\\)")) == bound, "values in the abstract")
critical = (bound - noise) / (L1 - noise)
visibility = printed(r"for \\\(v>([\d.]+)\\\)")
require(sp.N(critical, 30) < R(visibility) and rounded(visibility, critical + R(1, 2 * 10**(len(visibility) - 2))),
        "critical visibility")
for tolerance in printed(r"certified advantage (?:survives up to|therefore tolerates) \\\(([\d.]+)\\%\\\) of white noise", times=2):
    require(cut(tolerance, 100 * (1 - critical)), "noise tolerance")
optimum = R(printed(r"and none above \\\(([\d.]+)\\\) for PVMs"))
require(cut(printed(r"tolerance would be \\\(([\d.]+)\\%\\\)"), 100 * (1 - (optimum - noise) / (L1 - noise))),
        "tolerance against the numerical optimum")
recorded = re.findall(r"all states, .*?, noise ([\d.]+)%", (Path(__file__).parents[1] / "evidence/vertesi_bene_noise.txt").read_text())
require(recorded and rounded(printed(r"\(numerically, about \\\(([\d.]+)\\%\\\) compared with those on all two-qubit states\)"),
                             max(map(R, recorded))), "recorded noise tolerance of the inequality of Vertesi and Bene")
print(f"[PASS] both strategies: L0 = {sp.N(L0, 10)}, L1 = {sp.N(L1, 10)}, critical visibility {sp.N(critical, 7)}")

# --- The trine example and the bound for two settings --------------------
parts, angle = printed(r"planar trine POVM \\\(E_i=\(\\id\+\\bm n_i\\cdot\\bm\\sigma\)/(\d+)\\\), where the three unit Bloch vectors "
                       r"are \\\((\d+)\^\\circ\\\) apart")
axes = [(sp.cos(i * sp.pi * R(angle) / 180), sp.sin(i * sp.pi * R(angle) / 180)) for i in range(3)]
trine = [(I2 + u*Z + v*X) / int(parts) for u, v in axes]
singlet = sp.Matrix([0, 1, -1, 0]) / sp.sqrt(2)
table = sp.Matrix(3, 3, lambda i, j: (singlet.T * sp.kronecker_product(trine[i], trine[j]) * singlet)[0])
divisor, entry, determinant = printed(r"\\\(p\(i,j\)=\(1-\\bm n_i\\cdot\\bm n_j\)/(\d+)\\\), with zero diagonal and off-diagonal "
                                      r"entries \\\((\S+?)\\\), whose determinant is \\\((\S+?)\\\)")
require(equal(sum(trine, sp.zeros(2)), I2) and equal(table.det(), evaluate(determinant))
        and equal(table, sp.Matrix(3, 3, lambda i, j: evaluate(entry) if i != j else 0))
        and equal(table, sp.Matrix(3, 3, lambda i, j: (1 - axes[i][0]*axes[j][0] - axes[i][1]*axes[j][1]) / int(divisor))),
        "the trine example")

# Correlators (E_00, E_01, E_10, E_11) of the PR boxes and of the deterministic behaviors.
quadruples = list(itertools.product((1, -1), repeat=4))
boxes = [q for q in quadruples if q.count(-1) % 2]
deterministic = {(a*b, a*d, c*b, c*d) for a, b, c, d in quadruples}
algebraic, sign, negative, others = [int(n) for n in printed(
    r"attains the algebraic value \\\((\S+?)\\\) of exactly one of the eight signed CHSH expressions "
    r"\\\(\\sum_\{x,y\}s_\{xy\}E_\{xy\}\\\), denoted \\\(S_D\\\)\. Here \\\(E_\{xy\}\\\) is the correlator of the two outcomes, "
    r"and the signs \\\(s_\{xy\}=\\pm1\\\) have product \\\((\S+?)\\\)\. The box gives \\\((\S+?)\\\) for \\\(-S_D\\\) and "
    r"\\\((\S+?)\\\) for the other six\.")]
expressions = [q for q in quadruples if q[0] * q[1] * q[2] * q[3] == sign]
chsh_of = lambda signs, table: sum(s * e for s, e in zip(signs, table))
require(len(boxes) == len(expressions) == 8 and all(
    sorted(chsh_of(s, D) for s in expressions) == sorted([algebraic, negative] + 6 * [others]) for D in boxes), "values of the PR boxes")
exceeds = int(printed(r"if none of the eight signed CHSH expressions exceeds \\\((\S+?)\\\)\."))
upper, lower, mixture, size = printed(r"satisfies \\\(S_D\(v\)=(\S+?)\\\)\. Otherwise \\\(S_D\(v\)=(\S+?)\\\), and \\\((\S+?)\\\) gives "
                                      r"\\\(\\pm(\S+?)\\\) for all signed CHSH expressions")
require({chsh_of(s, v) for s in expressions for v in deterministic} == {int(upper), int(lower)} == {exceeds, -exceeds},
        "values of the deterministic behaviors")
require(all(chsh_of(s, D) + chsh_of(s, other) <= 2 * exceeds for D, other in itertools.combinations(boxes, 2) for s in expressions),
        "mixtures of two PR boxes")
for D, v in itertools.product(boxes, deterministic):
    if chsh_of(D, v) == int(lower):
        mixed = [evaluate(mixture, {"D": e, "v": f}) for e, f in zip(D, v)]
        require(all(abs(chsh_of(s, mixed)) == int(size) for s in expressions), "mixture of a PR box and a deterministic behavior")

letter = {name: sp.Symbol(name) for name in ("s", "D", "p_L", "L", "R")}
s, L, largest = letter["s"], letter["L"], letter["R"]
for text in printed(r"\\\(p=(sD\S+?)\\\)", times=2):
    require(sp.expand(evaluate(text, letter) - s * letter["D"] - (1 - s) * letter["p_L"]) == 0, "the PR-box decomposition")
for text in (printed(r"is local, and \\\(S_D\(p\)=(\S+?)\\\)\. \\end\{lemma\}"), printed(r"Hence \\\(S_D\(p\)=(\S+?)\\\)\. \\end\{proof\}")):
    require(sp.expand(evaluate(text, letter) - s * algebraic - (1 - s) * int(upper)) == 0, "CHSH value of the decomposition")
tsirelson, weight = [evaluate(text) for text in printed(r"Tsirelson's bound \\\(S_D\(p\)\\le(\S+?)\\\) \\cite\{tsirelson1980\} gives \\\(s\\le(\S+?)\\\)")]
require(tsirelson == 2 * sp.sqrt(2) and sp.expand(algebraic * weight + int(upper) * (1 - weight) - tsirelson) == 0, "largest weight of the PR box")
for text in printed(r"\\langle c,\\ell\(p\)\\rangle\\le (\S+?)=(\S+?)\.\\qedhere"):
    require(sp.expand(evaluate(text, letter) - s * largest - (1 - s) * L) == 0, "value of the decomposition")
two_settings = evaluate(printed(r"\\beta_\{\\POVM\}\(c\)\\le (\S+?)\. \\\] \\end\{theorem\}"), letter)
require(sp.expand(two_settings - weight * largest - (1 - weight) * L) == 0, "the two-setting bound")

# The inequality for binary correlations: every relabeled PR box and, with equal labels, every deterministic behavior.
at_most = int(printed(r"\\sum_\{k,x,y=0,1\}\(-1\)\^\{k\+x\+y\}p\(k,k\|x,y\)\\le(\d+) \. \\\]"))
sign_of = lambda k, x, y: (-1)**(k + x + y) if k < 2 else 0
binary = {sum(sign_of(shown[x][a], x, y) for x in range(2) for y in range(2) for a in range(2)
              if shown[x][a] == shown[2 + y][a if D[2*x + y] == 1 else 1 - a])
          for shown in itertools.product(itertools.product(range(3), repeat=2), repeat=4) for D in boxes}
local = {sum(sign_of(shown[x], x, y) for x in range(2) for y in range(2) if shown[x] == shown[2 + y])
         for shown in itertools.product(range(3), repeat=4)}
require(max(binary) == 2 * at_most and max(local) == at_most, "the inequality for binary correlations")
print("[PASS] the trine example, the PR-box decomposition, the two-setting bound and the inequality for binary correlations")

# --- CGLMP ---------------------------------------------------------------
d_symbol = sp.Symbol("d", positive=True)
qubit = 2 + (sp.sqrt(2) - 1) * d_symbol / (d_symbol - 1)
formulas = [printed(r"\\label\{eq:cglmp-intro\} \\beta_\{\\POVM\}\(I_d\)=(.*?)\\qquad"),
            printed(r"\\beta_\{\\POVM\}\(I_d\)=\\beta_\{\\PVM\}\(I_d\)=(.*?)\. "),
            printed(r"expression is exactly \\\((.*?)\\\)"), printed(r"v>\\frac\{(.*?)\}\{I_d\(\\Phi_d\)\}"),
            printed(r"gives \\\((\S+?)\\\), which equals the stated value")]
for text in formulas:
    require(sp.simplify(evaluate(text, {"d": d_symbol}) - qubit) == 0, f"qubit maximum printed as {text}")
relabeled, simplified = (evaluate(text, {"d": d_symbol}) for text in printed(r"\\\[ R\\le(.*?)=(.*?)\. \\\]"))
require(sp.simplify(relabeled - simplified) == 0, "the two forms of the PR-box value")
require(sp.simplify(two_settings.subs({L: 2, largest: relabeled}) - qubit) == 0, "PR-box value")
for text, decimal, value in ((*printed(r"At \\\(d=3\\\) the maximum is \\\((\S+?)\\approx([\d.]+)\\\)"), qubit.subs(d_symbol, 3)),
                             (*printed(r"the qubit maximum is \\\((\S+?)\\approx([\d.]+)\\\)"), (sp.sqrt(2) - 1) / 2)):
    require(sp.simplify(evaluate(text) - value) == 0 and rounded(decimal, value), "decimals of the qubit maximum")

require(evaluate(printed(r"equals Tsirelson's bound \\\((\S+?)\\\) at \\\(d=2\\\)")) == qubit.subs(d_symbol, 2)
        and evaluate(printed(r"decreases toward \\\((\S+?)\\\)")) == sp.limit(qubit, d_symbol, sp.oo), "ends of the qubit curve")
other = printed(r"In the equivalent form \\\((\S+?)\\\), whose local bound is zero")
require(evaluate(other, {"d": d_symbol, "I_d": 2}) == 0
        and sp.simplify(evaluate(other, {"d": d_symbol, "I_d": qubit}) - (sp.sqrt(2) - 1) / 2) == 0, "the equivalent form")

settings = dict(re.findall(r"\\\(([AB]_\d)=(\S+?)\\\)", printed(r"and measure (.*?), with outcomes \\\(\+1,-1\\\) displayed as \\\(0,1\\\)")))
CGLMP = (("A_1", "B_1", lambda a, b: a - b), ("A_2", "B_1", lambda a, b: b - a - 1),
         ("A_2", "B_2", lambda a, b: a - b), ("A_1", "B_2", lambda a, b: b - a))
require(set(settings) == {"A_1", "A_2", "B_1", "B_2"}, "the four settings of the CGLMP strategy")
terms = printed(r"I_d=4-\\frac\{2\}\{d-1\}\\bigl\\langle&(.*?)\\bigr\\rangle").replace("\\\\", "").replace("&", "").replace(" ", "")
require(terms == "[A_1-B_1]+[B_1-A_2-1]+[A_2-B_2]+[B_2-A_1]", "the CGLMP expression")
t_symbol = sp.Symbol("t")
printed(r"modulo \\\(d\\\) in \\\(\\\{0,\\ldots,d-1\\\}\\\)\.")
coefficient = evaluate(printed(r"in which the residue \\\(t\\\) has the coefficient \\\((\S+?)\\\)\."), {"t": t_symbol, "d": d_symbol})
require(sp.simplify(4 * coefficient - 4 + 2 / (d_symbol - 1) * 4 * t_symbol) == 0, "coefficient of a residue")
same, listed, opposite, last = printed(r"agree with probability \\\((\S+?)\\\) for the pairs (.*?) and \\\((\S+?)\\\) for \\\((\S+?)\\\)\.")
correlated = re.findall(r"\\\((\S+?)\\\)", listed)
epsilon = evaluate(printed(r"With \\\(\\epsilon=(\S+?)\\\)"))
three = printed(r"three correlated pairs averages to \\\((\S+?)\\\)")
fourth = printed(r"\\langle\[B_1-A_2-1\]\\rangle= (.*?)\. \\\]")
total_residue = printed(r"The sum is \\\((\S+?)\\\), and \\cref\{eq:cglmp\} gives")
for d in range(2, 11):
    names, average = {"d": d, r"\epsilon": epsilon}, 0
    for x, y, residue in CGLMP:
        joint = {(a, b): probability(rho, (I2 + (-1)**a * evaluate(settings[x], pauli)) / 2, evaluate(settings[y], pauli), b)
                 for a in range(2) for b in range(2)}
        require((x + y in correlated) != (x + y == last)
                and sp.simplify(joint[0, 0] + joint[1, 1] - evaluate(same if x + y in correlated else opposite)) == 0,
                f"probability of agreement for {x}{y}")
        term = sum(value * (residue(*key) % d) for key, value in joint.items())
        require(sp.simplify(term - evaluate(three if x + y in correlated else fourth, names)) == 0, f"average residue for {x}{y}, d={d}")
        average += term
    require(sp.simplify(average - evaluate(total_residue, names)) == 0
            and sp.simplify(4 - R(2, d - 1) * average - qubit.subs(d_symbol, d)) == 0, f"qubit strategy at d={d}")

# Local and relabeled PR-box values by enumeration.
for d in (2, 3):
    residues = lambda label: sum(residue(label[x], label[y]) % d for x, y, residue in CGLMP)
    names = ("A_1", "A_2", "B_1", "B_2")
    sums = {residues(dict(zip(names, labels))) for labels in itertools.product(range(d), repeat=4)}
    least = min(sums)
    require({s % d for s in sums} == {int(printed(r"integers whose sum is \\\((-\d)\\\) modulo")) % d}
            and least == evaluate(printed(r"modulo \\\(d\\\), hence at least \\\((\S+?)\\\)"), {"d": d})
            and 4 - R(2, d - 1) * least == evaluate(printed(r"Thus \\\(L\\le(\S+?)\\\)")), f"local bound at d={d}")
    sums = set()
    for labels in itertools.product(itertools.product(range(d), repeat=2), repeat=4):
        shown = dict(zip(names, labels))
        for flips in itertools.product(range(2), repeat=4):
            if sum(flips) % 2:
                sums.add(sum(residue(shown[x][a], shown[y][(a + f) % 2]) % d
                             for (x, y, residue), f in zip(CGLMP, flips) for a in range(2)))
    smallest = min(sums)
    require({s % d for s in sums} == {int(printed(r"eight residues have sum \\\((-\d)\\\) modulo")) % d}
            and smallest == evaluate(printed(r"they sum to at least \\\((\S+?)\\\)"), {"d": d})
            and 4 - R(2, d - 1) * R(smallest, 2) == simplified.subs(d_symbol, d), f"PR-box value at d={d}")


def qudit(d):
    """Value of the maximally entangled state and largest eigenvalue for the settings of Collins et al.

    With phases 0, 1/2 for Alice and 1/4, -1/4 for Bob, the Bell operator conserves k - j modulo d.
    """
    phase = lambda t: mp.expjpi(2 * mp.mpf(t))
    alice, bob = {"A_1": mp.mpf(0), "A_2": mp.mpf(1) / 2}, {"B_1": mp.mpf(1) / 4, "B_2": -mp.mpf(1) / 4}
    largest, entangled = [], None
    for shift in range(d):
        block = mp.matrix(d)
        for j, l in itertools.product(range(d), repeat=2):
            k, m = (j + shift) % d, (l + shift) % d
            block[j, l] = sum((1 - mp.mpf(2 * (residue(t, 0) % d)) / (d - 1))
                              * phase((j - l) * (t + alice[x]) / d) * phase((k - m) * bob[y] / d)
                              for x, y, residue in CGLMP for t in range(d)) / d
        largest.append(max(mp.re(e) for e in mp.eighe(block, eigvals_only=True)))
        if shift == 0:
            entangled = mp.re(mp.fsum(block)) / d
    return entangled, max(largest)


mp.mp.dps = 20
exact = {d: qudit(d) for d in range(2, 11)}
series = [[(int(d), v) for d, v in re.findall(r"\((\d+),([\d.]+)\)", block)]
          for block in re.findall(r"coordinates \{(.*?)\};", FIG)]
require(printed(r"\\addplot\[dashed[^\]]*\] \{(\S+?)\};", FIG) == "2", "local bound in the figure")
require(len(series) == 3 and all([d for d, _ in t] == list(range(2, 11)) for t in series), "figure series")
for name, points, value in (("largest eigenvalue", series[0], lambda d: exact[d][1]),
                            ("maximally entangled state", series[1], lambda d: exact[d][0]),
                            ("qubits", series[2], lambda d: qubit.subs(d_symbol, d))):
    for d, text in points:
        require(rounded(text, sp.Float(str(sp.N(value(d), 18)), 18)), f"figure, {name}, d={d}")
require(int(printed(r"Uniformly random outcomes give \\\(I_d=(\S+?)\\\)")) == sp.simplify(
    4 - 2 / (d_symbol - 1) * 4 * (d_symbol - 1) / 2), "uniformly random outcomes")
printed(r"\\\(v\\,\\Phi_d\+\(1-v\)\\id/d\^2\\\)")
number = r"\\\(([\d.]+)\\\)"
entangled = printed(rf"is {number}, {number}, and {number} for \\\(d=3,4,5\\\) \\cite")
thresholds = printed(rf"This threshold is {number}, {number}, and {number} for \\\(d=3,4,5\\\)")
for d, value, threshold in zip((3, 4, 5), entangled, thresholds):
    state = sp.Float(str(exact[d][0]), 18)
    require(rounded(value, state) and rounded(threshold, qubit.subs(d_symbol, d) / state), f"threshold at d={d}")
limit = 32 * sp.Catalan / sp.pi**2
require(printed(r"tends to \\\(32G/\\pi\^2\\approx([\d.]+)\\\)") and rounded(printed(r"32G/\\pi\^2\\approx([\d.]+)"), limit)
        and rounded(printed(r"tends to \\\(([\d.]+)\\\) for large"), (1 + sp.sqrt(2)) / limit), "limits for large d")
print("[PASS] CGLMP formulas, the qubit strategy for d = 2 to 10, all figure points and the thresholds", *thresholds)

# --- Relation signs, ranges and numbers of settings (fixed text) ----------
require((len(alice), len(bob)) == (3, 2) and bound < L0 < L1, "order of the values")
for statement in (r"\beta_{\POVM}(\Bell)\ \ge\ 2\sqrt2+\frac{16}{25} \ >\ \frac{173}{50}\ \ge\ \beta_{\PVM}(\Bell).",
                  r"Every qubit PVM strategy has \(\Bell\le173/50\).", r"because \(L_0>173/50\) is equivalent to",
                  r"relabeled PR boxes \(\ell(D)\). Then \(R\ge L\) and", r"include all deterministic ones and \(R\ge L\).",
                  r"\frac{d}{d-1}\qquad(d\ge2).", r"For every \(d\ge2\), the maximum of", r"For \(d>2\) this value was known",
                  r"G_{ij}W_i^\dagger W_j\succeq0 .", r"All the ratios are positive, so \(G>0\) by",
                  r"{\(3\times2\)}{3-by-2} separation}", r"can separate \(\Qset^{\POVM}_2\) from \(\Qset^{\PVM}_2\).",
                  r"admits a Bell functional \(c\) with \(\beta_{\POVM}(c)>\beta_{\PVM}(c)\)."):
    require((MAIN + APP).count(statement) == 1, f"{statement!r} is not printed exactly once")
require((MAIN + APP).count(r"3\times2") == 9, "number of places that name three settings against two")
require(r"\Phi^-" not in MAIN + APP, "one name for the maximally entangled state")
print("[PASS] relation signs, ranges and numbers of settings in the main statements")


# --- The four-party example ----------------------------------------------
PROOF = printed(r"\\label\{prop:four-parties\} (.*?) \\end\{proof\}").replace(r"\mathcal T", "T").replace(r"\mathcal S", "S")
paulis = {"X": X, "Y": sp.Matrix([[0, -sp.I], [sp.I, 0]]), "Z": Z}


def at(party, matrix):
    """The operator of one party as a 16 x 16 matrix."""
    return sp.kronecker_product(*(matrix if q == party else I2 for q in "ABCD"))


def operators(**local):
    """The printed names for given 2 x 2 observables such as A0=..., with Z_D, X_D, K_1 and K_2 as defined in the text."""
    named = {f"{name[0]}_{name[1]}": at(name[0], matrix) for name, matrix in local.items()}
    for name, end in (("Z_D", r"\\\)"), ("X_D", r"\\\)"), ("K_1", r"\\\)"), ("K_2", r"\\\)")):
        named[name] = evaluate(printed(rf"\\\({name}=(\S+?){end}", PROOF), named)
    return {**named, r"\id": sp.eye(16)}


angle = [evaluate(printed(r"\\\(\\phi_a=(.*?)\\\)", PROOF), {r"\pi": sp.pi, "a": sp.Integer(a)}) for a in range(3)]
direction = [{r"\cos\phi_a": sp.cos(t), r"\sin\phi_a": sp.sin(t)} for t in angle]
first, other, plus, minus = printed(
    r"Take \\\(A_0=B_0=C_0=([XYZ])\\\), \\\(B_1=C_1=([XYZ])\\\), \\\(D_\{0,1\}=\(([XYZ])\\pm ([XYZ])\)/\\sqrt2\\\)", PROOF)
strategy = operators(A0=paulis[first], B0=paulis[first], C0=paulis[first], B1=paulis[other], C1=paulis[other],
                       D0=(paulis[plus] + paulis[minus]) / sp.sqrt(2), D1=(paulis[plus] - paulis[minus]) / sp.sqrt(2))
effect = printed(r"\\\(M_a=(\(\\id.*?)\\\)", PROOF)
trine = [evaluate(effect, {r"\id": I2, **paulis, **d}) for d in direction]
require(sp.simplify(sum(trine, sp.zeros(2))) == I2 and all(sp.simplify(m.det()) == 0 < m.trace() for m in trine),
        "the three-outcome measurement of the four-party example")
state = sp.eye(16)
for text in printed(r"the common \\\(\+1\\\) eigenvector of " + ", ".join([r"\\\((\S+?)\\\)"] * 3) + r", and \\\((\S+?)\\\)\.", PROOF):
    generator = evaluate(text, {f"{name}_{q}": at(q, matrix) for name, matrix in paulis.items() for q in "ABCD"})
    require(generator * state == state * generator, "the four operators commute")
    state = state * (sp.eye(16) + generator) / 2
require(state.trace() == 1, "the four operators fix one state")
weight, inside = printed(r"T&=(\S+?)\\,\\langle (.*?)\\rangle", PROOF)
terms = printed(r"S&=\\textstyle\\sum_a\\langle (.*?)\\rangle", PROOF)
T_value = sp.simplify(evaluate(weight) * (state * evaluate(inside, strategy)).trace())
S_value = sp.simplify(sum((state * evaluate(terms, {**strategy, **d, "M_a": at("A", m)})).trace() for d, m in zip(direction, trine)))
for name in ("K_1", "K_2"):
    text = printed(rf"\\\(\\langle M_a{name}\\rangle=(\S+?)\\\)", PROOF)
    require(all(equal((state * at("A", m) * strategy[name]).trace(), evaluate(text, d)) for d, m in zip(direction, trine)),
            f"correlation of the three outcomes with {name}")
claimed = printed(r"This strategy gives \\\(T=(\S+?)\\\) and \\\(S=(\S+?)\\\)\.", PROOF)
require([T_value, S_value] == [evaluate(t) for t in claimed], f"four-party values {T_value}, {S_value}")

# The identities, at observables without special relations except those that the proof derives.
turn = lambda c, s: sp.Matrix([[c, s], [s, -c]])
generic = dict(A0=turn(R(3, 5), R(4, 5)), B0=turn(R(5, 13), R(12, 13)), B1=turn(R(-8, 17), R(15, 17)),
               C0=turn(R(7, 25), R(24, 25)), C1=turn(R(20, 29), R(-21, 29)), D0=turn(R(9, 41), R(40, 41)), D1=turn(R(-3, 5), R(4, 5)))
one_side, other_side = printed(r"the identity \\\[ \\begin\{aligned\} (.*?)=(.*?) \\end\{aligned\}", PROOF)
names = operators(**generic)
require(equal(evaluate(one_side, names), evaluate(other_side, names)), "sum of squares for T")
require(equal(evaluate(one_side, names), evaluate(printed(r"gives \\\(T\\le(\S+?)\\\)", PROOF)) * sp.eye(16)
              - evaluate(weight) * evaluate(inside, names)), "the bound for T")
names = operators(**{**generic, "C1": turn(R(-24, 25), R(7, 25)), "D1": turn(R(-40, 41), R(9, 41))})
N = evaluate(printed(r"The operator \\\(N=(\S+?)\\\)", PROOF), names)
require(equal(N * N, sp.eye(16)) and all(equal(N * names[k], -names[k] * N) for k in ("K_1", "K_2")), "the operator N")
P = at("A", (I2 + (2*X + 3*paulis["Y"] + 6*Z) / 7) / 2)
odd_effect = evaluate(printed(r"\\widetilde M_a=(\(M_a.*?)\\\)", PROOF), {**names, "M_a": P})
odd_B = evaluate(printed(r"\\widetilde B_1=(\(B_1.*?)\\\)", PROOF), names)
second_part = evaluate(printed(r"\\widetilde K_2=(\S+? B_1\S+?)\\\)", PROOF), {**names, r"\widetildeB_1": odd_B})
require(equal(names["A_0"] * odd_effect * names["A_0"], -odd_effect)
        and equal(names["K_1"] * second_part, -second_part * names["K_1"]), "the parts that contribute to S")
size = evaluate(printed(r"\\\(\\\|\\widetilde M_a\\\|\\le(\S+?)\\\)", PROOF))
require(size == R(1, 2) and all(abs(e) <= size for e in odd_effect.eigenvals()), "norm of the odd part")
differences = printed(r"\\\(\\kappa=(\S+?)\\\) and \\\(\\tau=(\S+?)\\\)", PROOF)
final = printed(r"\\\] ?S?.*?\\le(\\tfrac12\\sqrt\{\\kappa\^2\+\\tau\^2\})=(\\tfrac\{\\sqrt3\}2) ", PROOF)
for a, b in itertools.combinations(range(3), 2):
    pair = {**direction[a], r"\cos\phi_b": direction[b][r"\cos\phi_a"], r"\sin\phi_b": direction[b][r"\sin\phi_a"]}
    kappa_tau = [evaluate(t, pair) for t in differences]
    require(equal(evaluate(final[0], {r"\kappa": kappa_tau[0], r"\tau": kappa_tau[1]}), evaluate(final[1])), "projective bound for S")
require(equal(evaluate(printed(r"thus have \\\(S\\le(\S+?)<1\\\)", PROOF)), evaluate(final[1])) and evaluate(final[1]) < S_value, "four-party gap")

# The intermediate steps, evaluated on the printed state, for a projector P of party A.
def side(text, names):
    """One side of a relation between vectors; an anticommutator is printed as \\{a,b\\}."""
    text = re.sub(r"\\\{(\w+),(\w+)\\\}", r"(\1\2+\2\1)", text)
    vector = text.endswith(r"\psi")
    text = text.removesuffix(r"\psi")
    if text == "0":
        return sp.zeros(16)
    value = evaluate(text, names) if text else 1
    value = value if isinstance(value, sp.MatrixBase) else value * sp.eye(16)
    return value * state if vector else value


mean = lambda operator: (state * operator).trace()
strategy["N"] = evaluate(printed(r"The operator \\\(N=(\S+?)\\\)", PROOF), strategy)
relations = re.findall(r"\\\((\S*?\\psi=\S*?|(?:Z_D|N)\^2=\S*?)\\\)", PROOF)
require(len(relations) == 9, f"{len(relations)} relations, not 9")
for text in relations:
    sides = [side(t, strategy) for t in text.split("=")]
    require(all(equal(sides[0], other_side) for other_side in sides[1:]), f"the relation {text}")
odd = lambda effect: evaluate(printed(r"\\widetilde M_a=(\(M_a.*?)\\\)", PROOF), {**strategy, "M_a": effect})
strategy[r"\widetildeB_1"] = evaluate(printed(r"\\widetilde B_1=(\(B_1.*?)\\\)", PROOF), strategy)
strategy[r"\widetildeK_2"] = evaluate(printed(r"\\widetilde K_2=(\S+? B_1\S+?)\\\)", PROOF), strategy)
rest = evaluate(printed(r"\\\(M_b=(\S+?)\\\)", PROOF), {**strategy, "M_a": P})
require(rest == sp.eye(16) - P and equal(odd(rest), evaluate(printed(r"\\\(\\widetilde M_b=(\S+? M_a)\\\)", PROOF),
                                                             {r"\widetildeM_a": odd(P)})), "the second effect")
chain = [re.sub(r"\\langle|\\rangle", "", t) for t in printed(r"Therefore \\\[ (.*?), \\\]", PROOF).split("=")]
for effect, i in itertools.product((P, *(at("A", m) for m in trine)), "12"):
    means = [mean(evaluate(t, {**strategy, "M_a": effect, "K_i": strategy["K_" + i]})) for t in chain]
    require(len(means) == 3 and all(equal(means[0], m) for m in means[1:]), "the three expectation values")
short = printed(r"\\\[ S=\\bigl\\langle(.*?)\\bigr\\rangle", PROOF)
score_of = lambda effects: sum(mean(evaluate(terms, {**strategy, **d, "M_a": m})) for d, m in zip(direction, effects))
for a, b in itertools.combinations(range(3), 2):
    effects = [sp.zeros(16)] * 3
    effects[a], effects[b] = P, rest
    values = {r"\kappa": sp.cos(angle[a]) - sp.cos(angle[b]), r"\tau": sp.sin(angle[a]) - sp.sin(angle[b])}
    require(equal(score_of(effects), mean(evaluate(short, {**strategy, **values, r"\widetildeM_a": odd(P)}))), "S for two outcomes")
    effects[a], effects[b] = sp.eye(16), sp.zeros(16)
    require(equal(score_of(effects), evaluate(printed(r"is \\\(\\id\\\), then \\\(S=(\S+?)\\\)", PROOF))), "S for one outcome")
require(all(equal(evaluate(t), T_value) for t in printed(r"with \\\(T=(\S+?)\\\)", PROOF, times=2)), "value of T in the text")
limit_point = printed(r"a limit of points of the hull would have \\\(T=(\S+?)\\\) and \\\(S\\ge(\S+?)\\\)\.", PROOF)
require([evaluate(t) for t in limit_point] == [T_value, S_value], "values of a limit of projective behaviors")
for statement in (r"Let the parties \(A,B,C,D\) measure observables \(A_0,B_y,C_y,D_y\) with outcomes \(\pm1\), and let the second measurement of "
                  r"\(A\) have effects \(M_0,M_1,M_2\).", r"Let \(X,Y,Z\) be the Pauli matrices",
                  r"The last two correlate \(X_A\) with \(K_1\) and \(Y_A\) with \(K_2\), so that",
                  r"The anticommutator of two qubit observables with eigenvalues \(\pm1\) is a multiple of \(\id\), or invertible when one of them is \(\pm\id\). "
                  r"Hence \(D_0,D_1\) anticommute and", r"so \(C_0,C_1\) anticommute.", r"and it anticommutes with \(K_1\) and \(K_2\).",
                  r"and \(M_a\) can be replaced in \(S\) by", r"the same argument replaces \(B_1\) in \(K_2\) by \(\widetilde B_1",
                  r"The operators \(K_1\) and \(\widetilde K_2="):
    require(PROOF.count(statement) == 1, f"{statement!r} is not printed exactly once")
weight, exact, decimal, limit = printed(
    r"\\end\{proof\} At \\\(w=(\S+?)\\\) the strategy gives \\\((\S+?)\\approx([\d.]+)\\\), while projective strategies give at most "
    r"\\\(([\d.]+)\\\)\.")
value = evaluate(printed(r"the Bell functional \\\((\S+?)\\\) separates", PROOF), {"w": R(weight), "T": T_value, "S": S_value})
require(equal(evaluate(exact), value) and rounded(decimal, value), "value of the strategy at the weight w")
record = lambda name, pattern: re.search(rf"^w = {weight}: {pattern}", (Path(__file__).parents[1] / "evidence" / name).read_text(), re.M)
bounded = record("four_parties_bound.txt", r"projective at most (\S+) \(\d+ cells, largest bound (\S+)\)")
found = record("four_parties_search.txt", r"projective (\S+) and (\S+),")
require(bounded and found and limit == bounded[1] and max(map(float, found.groups())) <= float(bounded[2]) < float(limit) < value,
        "the recorded projective bound for the weight w")
print("[PASS] the four-party example: T =", T_value, "with S =", S_value, "against", evaluate(final[1]), "for projective measurements")


# --- The fixed-state example ----------------------------------------------
FIXED = printed(r"\\label\{prop:fixed-state\} (.*?) \\subsection\{More").replace(r"\mathcal F", "F")
pauli_basis = {r"\id": I2, **paulis}
branches = lambda text, names: [evaluate(text.replace(r"\pm", sign), names) for sign in "+-"]  # upper and lower signs
rank_one = lambda effects: sum(effects, sp.zeros(2)) == I2 and all(m.det() == 0 < m.trace() for m in effects)
fixed_functional = printed(r"F=\\bigl\\langle (.*?)\\bigr\\rangle", FIXED)


def fixed_score(A0, M, B0, B1, on=rho):
    """The printed functional on a state, by default the maximally entangled one."""
    alice = {"A_0": A0, **{f"M_{a}": m for a, m in enumerate(M)}}
    names = {**{n: sp.kronecker_product(m, I2) for n, m in alice.items()}, "B_0": sp.kronecker_product(I2, B0), "B_1": sp.kronecker_product(I2, B1)}
    return sp.simplify((on * evaluate(fixed_functional, names)).trace())


a0, b01, m0, m12 = printed(r"Take \\\(A_0=([XYZ])\\\), \\\(B_\{0,1\}=(\S+? \S+?)\\\), \\\(M_0=(\S+?)\\\), and \\\(M_\{1,2\}=(\S+?)\\\)\.", FIXED)
effects, bob = [evaluate(m0, pauli_basis), *branches(m12, pauli_basis)], branches(b01, pauli_basis)
require(rank_one(effects) and all((b * b).applyfunc(sp.simplify) == I2 for b in bob), "the strategy on the fixed state")
one_side, other_side = printed(r"Since \\\(M_0-M_1-M_2=(\S+?)\\\) and \\\(M_1-M_2=(\S+?)\\\),", FIXED)
require(evaluate(one_side, pauli_basis) == effects[0] - effects[1] - effects[2] and evaluate(other_side, pauli_basis) == effects[1] - effects[2],
        "the two differences of effects")
expanded, short, decimal = printed(r"\\\[ F=(\S+) =(\S+?)\\approx([\d.]+) \. \\\]", FIXED)
reached = fixed_score(paulis[a0], effects, *bob)
repeated = printed(r"reach the value \\\((\S+?)\\\) as well", FIXED)
require(all(equal(evaluate(t), reached) for t in (expanded, short, repeated)) and rounded(decimal, reached), f"value {reached} on the fixed state")
sure = lambda k: [I2 if a == k else sp.zeros(2) for a in range(3)]
fixed_outcomes = lambda sign: max(fixed_score(s*I2, sure(k), t*I2, sign*t*I2) for k in range(3) for s, t in itertools.product((1, -1), repeat=2))
halves = printed(r"Fixed outcomes give at most \\\((\S+?)\\\) if \\\(B_0=B_1\\\) and at most \\\((\S+?)\\\) if \\\(B_0=-B_1\\\), so that", FIXED)
local = max(fixed_outcomes(1), fixed_outcomes(-1))
require([evaluate(t) for t in halves] == [fixed_outcomes(1), fixed_outcomes(-1)], "values of fixed outcomes")
require(all(evaluate(t) == local for t in printed(r"\\le(\d+/\d+)\\\)", FIXED, times=3)), f"local bound {local}")

# Projective measurements: the printed scalar products against the functional, at rational Bloch vectors.
for statement in (r"Let Alice's first measurement be an observable \(A_0\) with outcomes \(\pm1\), let her second one have effects "
                  r"\(M_0,M_1,M_2\), let Bob measure observables \(B_0,B_1\) with outcomes \(\pm1\), and put",
                  r"On the state \(v|\Phi^+\rangle\langle\Phi^+|+(1-v)\id/4\) the strategy above",
                  r"Otherwise \(A_0=\bm a\cdot\bm\sigma\), and the two nonzero effects of Alice's second measurement are "
                  r"\((\id\pm\bm m\cdot\bm\sigma)/2\), with unit vectors \(\bm a\) and \(\bm m\). On \(|\Phi^+\rangle\) the means of such observables "
                  r"vanish, and \(\langle(\bm a\cdot\bm\sigma)B_y\rangle=\bm a\cdot\bm b_y\), where the unit vector \(\bm b_y\) is the Bloch vector "
                  r"of \(B_y\) with the sign of its \(Y\) component reversed.",
                  r"\(\bm b_\pm=\bm b_0\pm\bm b_1\) are orthogonal and have lengths \(2\cos\chi\) and \(2\sin\chi\) with \(0\le\chi\le\pi/2\)",
                  r"If \(M_1=0\) or \(M_2=0\), let \(M_0=(\id+\bm m\cdot\bm\sigma)/2\)."):
    require(FIXED.count(statement) == 1, f"{statement!r} is not printed exactly once")
observable = lambda v: v[0]*X + v[1]*paulis["Y"] + v[2]*Z
reversed_y = lambda v: sp.Matrix([v[0], -v[1], v[2]])
vector = {rf"\bm{name}": sp.Symbol(name) for name in ("a", "m", "b_+", "b_-")}
products = {(p, r): sp.Symbol(p) * sp.Symbol(r) for p in "am" for r in ("b_+", "b_-")}
case_0 = [sp.expand(t) for t in branches(printed(r"If \\\(M_0=0\\\), then \\\(F=(.*?)\\le\S+?\\\)\.", FIXED), vector)]
case_12 = [sp.expand(t) for t in branches(printed(r"Then \\\[ \\begin\{aligned\} F&=(.*?)\\\\ &\\le", FIXED), vector)]
for a, m, b0, b1 in itertools.permutations([sp.Matrix(v) / 7 for v in ((2, 3, 6), (-6, 2, 3), (3, 6, -2), (6, -2, 3))]):
    values = {"a": a, "m": m, "b_+": reversed_y(b0) + reversed_y(b1), "b_-": reversed_y(b0) - reversed_y(b1)}
    scalar = lambda t: sum(t.coeff(symbol) * values[p].dot(values[r]) for (p, r), symbol in products.items())
    up, down, none = (I2 + observable(m)) / 2, (I2 - observable(m)) / 2, sp.zeros(2)
    value_of = lambda *effects: fixed_score(observable(a), effects, observable(b0), observable(b1))
    require([scalar(t) for t in case_0] == [value_of(none, up, down), value_of(none, down, up)], "the case M_0=0")
    require([scalar(t) for t in case_12] == [value_of(up, none, down), value_of(up, down, none)], "the cases M_1=0 and M_2=0")
chi = sp.Symbol("chi", real=True)
length = {"b_+": 2*sp.cos(chi), "b_-": 2*sp.sin(chi)}
require(all(sum(abs(t.coeff(symbol)) for symbol in products.values()) * 2 == local for t in case_0), "bound in the case M_0=0")
curve, ceiling, decimal = printed(r"&\\le(2\\cos.*?) \\le(\\frac\S+?)\\approx([\d.]+) ,", FIXED)
curve = evaluate(curve.replace(r"\cos^2\chi", r"(\cos\chi)^2"), {r"\cos\chi": sp.cos(chi)})
for t in case_12:  # the two parts of each vector are orthogonal, so squares of lengths add
    squares = {p: sum((t.coeff(products[p, r]) * length[r])**2 for r in ("b_+", "b_-")) for p in "am"}
    require(squares["a"] == 4*sp.cos(chi)**2 and sp.simplify((curve - 2*sp.cos(chi))**2 - squares["m"]) == 0
            and curve.subs(chi, sp.pi/2) == 2, "the lengths of the two vectors")
ceiling = evaluate(ceiling)
q = sp.simplify((1 - (curve - 2*sp.cos(chi))**2 / 4) / sp.cos(chi)**2)  # curve = 2 (cos + sqrt(1 - q cos^2)) <= 2 sqrt(1/q + 1)
require(q.is_number and equal(ceiling, 2*sp.sqrt(1/q + 1)) and rounded(decimal, ceiling) and local < ceiling < reached, "projective bound on the fixed state")
require(fixed_score(paulis[a0], effects, *bob, on=sp.eye(4) / 4) == 0, "value of white noise")
noisy, *largest, same_state, pure_state = printed(
    r"contributes nothing to \\\(F\\\) if \\\(B_0\\\) and \\\(B_1\\\) are traceless\. .*? the strategy above thus gives \\\((\S+?)\\\), and projective "
    r"measurements give at most \\\(\\max\((\S+?),(\S+?)\)\\\)\. The advantage on this noisy state survives up to \\\(([\d.]+)\\%\\\) of white noise\. "
    r"Compared with projective measurements on \\\(\|\\Phi\^\+\\rangle\\\) it survives up to \\\(([\d.]+)\\%\\\)\.", FIXED)
weight = sp.Symbol("v", positive=True)
require(equal(evaluate(noisy, {"v": 1}), reached) and sp.diff(evaluate(noisy, {"v": weight}), weight, 2) == 0 == evaluate(noisy, {"v": 0})
        and evaluate(largest[0]) == local and equal(evaluate(largest[1], {"v": 1}), ceiling) and evaluate(largest[1], {"v": 0}) == 0
        and sp.diff(evaluate(largest[1], {"v": weight}), weight, 2) == 0, "values on the noisy state")
require(cut(same_state, 100*(1 - local/reached)) and cut(pure_state, 100*(1 - ceiling/reached)), "tolerated noise on the fixed state")
print("[PASS] the fixed-state example:", reached, "against at most", ceiling, "for projective measurements on the same state")


# --- The three-party example ----------------------------------------------
THREE = printed(r"for all angles\. (For three parties .*?) \\section\{Discussion\}").replace(r"\mathcal G", "G")
program = (PROJECT / "artifacts/three_parties/verify_exact.py").read_text()
lower, upper = (R(int(p), int(r)) for p, r in re.findall(r"sp\.Rational\((\d+), (\d+)\)", re.search(r"^LOWER, UPPER = .*$", program, re.M)[0]))
arcs = int(re.search(r"^ARCS = (\d+)$", program, re.M)[1])
listed = ast.literal_eval(re.search(r"^TERMS = (\[.*?\])$", program, re.M | re.S)[1])
three_functional = re.sub(r"\((\d+)([+-])", r"(\1\\id\2", printed(r"G=\\bigl\\langle(.*?)\\bigr\\rangle", THREE))
printed(r"With \\\(E_-=E_1-E_2\\\) and \\\(C_\\pm=C_0\\pm C_1\\\) put", THREE)


def three_operator(A0, E, B, C):
    """The Bell operator of the printed functional; it must equal that of the terms in the program."""
    parties = ({"A0": A0, "E0": E[0], "E1": E[1], "E2": E[2], "E-": E[1] - E[2]}, {"B0": B[0], "B1": B[1]}, {"C+": C[0] + C[1], "C-": C[0] - C[1]})
    names = {f"{name[0]}_{name[1]}": sp.kronecker_product(*(m if i == j else I2 for j in range(3)))
             for i, local in enumerate(parties) for name, m in local.items()}
    operator = evaluate(three_functional, {**names, r"\id": sp.eye(8)})
    require(operator == sum((c * sp.kronecker_product(*(local.get(n, I2) for n, local in zip(term, parties))) for c, *term in listed),
                            sp.zeros(8)), "the terms in the program")
    return operator


free = [sp.Matrix(2, 2, [R(n + 3*k, 2*k + n + 5) for k in range(4)]) for n in range(8)]
three_operator(free[0], free[1:4], free[4:6], free[6:])
both, b1, c01, e0, e12 = printed(r"take \\\(A_0=B_0=([XYZ])\\\), \\\(B_1=([XYZ])\\\), \\\(C_\{0,1\}=(\S+?)\\\), \\\(E_0=(\S+?)\\\), and "
                                 r"\\\(E_\{1,2\}=(\S+?)\\\)\.", THREE)
effects, charlie = [evaluate(e0, pauli_basis), *branches(e12, pauli_basis)], branches(c01, pauli_basis)
require(rank_one(effects) and all(c * c == I2 for c in charlie), "the strategy for three parties")
operator = three_operator(paulis[both], effects, (paulis[both], paulis[b1]), charlie)
require(operator == operator.H, "a Hermitian Bell operator")
top = max(mp.eighe(mp.matrix(8, 8) + mp.matrix([[mp.mpmathify(sp.N(x, 60)) for x in operator.row(i)] for i in range(8)]), eigvals_only=True))
decimal = printed(r"The largest eigenvalue of the Bell operator is \\\((\d+\.\d{4})\\\) to four decimals", THREE)
amplitudes, quotient, exceeded = printed(r"In the basis \\\(\|000\\rangle,\|001\\rangle,\\dots,\|111\\rangle\\\) the state proportional to "
                                         r"\\\[ \((\S+?)\) \\\] gives \\\(G=(\d+/\d+)>([\d.]+)\\\)\.", THREE)
ket = sp.Matrix([evaluate(t, {"i": sp.I}) for t in amplitudes.split(",")])
require(ket.shape == (8, 1) and sp.expand((ket.H * operator * ket)[0]) == evaluate(quotient) * sp.expand((ket.H * ket)[0])
        and top >= mp.mpf(evaluate(quotient).p) / evaluate(quotient).q and evaluate(quotient) > R(exceeded) == lower, "the value of the printed state")
less, more = printed(r"Every projective strategy on three qubits has \\\(G<([\d.]+)\\\), whereas a strategy with a three-outcome measurement has "
                     r"\\\(G>([\d.]+)\\\)\.", THREE)
require(abs(top - mp.mpf(decimal)) <= mp.mpf("5e-5") and R(less) == upper < lower == R(more) < R(decimal), "the two bounds for three parties")
for statement in (r"let the observables be \(A_0,B_y,C_y\), and let the second measurement of \(A\) have effects \(E_0,E_1,E_2\)",
                  r"are \(\cos\theta\,Z\pm\sin\theta\,X\) with \(0\le\theta\le\pi/2\)", r"occurs for \(\theta=0\) or \(\theta=\pi/2\)",
                  r"is affine in each of the three vectors \((\cos\theta,\sin\theta)\)",
                  r"the effects \((\id\pm A_1)/2\) for two of its outcomes and zero for the third, which gives three cases"):
    require(THREE.count(statement) == 1, f"{statement!r} is not printed exactly once")
number, angle_1, angle_2, last, corners, cases, power, again = printed(
    r"two endpoints and the \\\((\d+)\\\) points in which the tangents at the angles \\\(2\\arctan\(j/(\d+)\)\\\) and "
    r"\\\(2\\arctan\(\(j\+1\)/(\d+)\)\\\) meet, \\\(j=0,\\dots,(\d+)\\\)\. It is thus enough to consider these \\\((\d+)\\\) points for each party\. "
    r"They are rational, and at all \\\((\d+)\\cdot(\d+\^3)\\\) combinations .*? that \\\(([\d.]+)\\,\\id\\\) minus the Bell operator is positive definite", THREE)
require([int(number), int(angle_1), int(angle_2), int(last) + 1, int(corners) - 2] == [arcs] * 5
        and (cases, power, again) == ("3", f"{corners}^3", less), "the numbers of points and matrices")
recorded = (Path(__file__).parents[1] / "evidence/three_parties_search.txt").read_text()
searched = [R(x) for line in re.findall(r"^projective.*$", recorded, re.M) for x in re.findall(r"\d+\.\d+", line)]
general, tolerated = map(R, re.search(r"^generalized: ([\d.]+), tolerated white noise ([\d.]+)%$", recorded, re.M).groups())
squares = [R(x) for x in re.findall(r"^outcomes \d and \d: G <= ([\d.]+), proved by a sum of \d+ squares$",
                                    (Path(__file__).parents[1] / "evidence/three_parties_sos.txt").read_text(), re.M)]
second, projective, generalized, noise = printed(
    r"A second proof, by a sum-of-squares certificate in rational arithmetic, gives \\\(G\\le([\d.]+)\\\) for projective strategies \\cite\{kriebel2026verification\}\. "
    r"Numerical searches find \\\(([\d.]+)\\\) for projective and \\\(([\d.]+)\\\) for generalized measurements, and the advantage survives up to "
    r"\\\(([\d.]+)\\%\\\) of white noise", THREE)
require(len(squares) == 3 and R(second) == max(squares) and max(searched) <= max(squares) < upper, "the bound of the second proof")
require(rounded(projective, max(searched)) and rounded(generalized, general) and rounded(noise, tolerated) and max(searched) < upper < top < general,
        "the recorded search for three parties")
print("[PASS] the three-party example: largest eigenvalue", decimal, "against less than", less, "for projective strategies")
