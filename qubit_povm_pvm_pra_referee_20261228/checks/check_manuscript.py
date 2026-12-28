#!/usr/bin/env python3
"""Check the numbers printed in the manuscript against each other, from the TeX.

The Gram matrix, operator words, Bell operator, pivot floors, strategy values and
figure data are parsed from paper/*.tex. Nothing is imported from the project's
verifiers. The same matrix is then compared with the JSON certificate and with
the literals in the Lean source. Needs SymPy.
"""
from collections import defaultdict
from fractions import Fraction as F
import json
from math import floor
from pathlib import Path
import re

import sympy as sp

PROJECT = Path(__file__).resolve().parents[2] / "qubit_povm_pvm_minimum_settings"
MAIN = (PROJECT / "paper/main.tex").read_text()
APP = (PROJECT / "paper/appendices.tex").read_text()
FIG = (PROJECT / "paper/figures/cglmp.tex").read_text()


def require(condition, message):
    if not condition:
        raise SystemExit("[FAIL] " + message)


def between(text, start, end):
    require(text.count(start) == 1, f"marker {start!r} is not unique")
    return text.split(start, 1)[1].split(end, 1)[0]


def word(text):
    """'A_0B_1' -> ((0,), (1,)); the identity gives ((), ())."""
    letters = re.findall(r"([AB])_?\{?(\d)\}?", text)
    return (tuple(int(n) for p, n in letters if p == "A"),
            tuple(int(n) for p, n in letters if p == "B"))


def reduce(letters):
    out = []
    for letter in letters:
        if out and out[-1] == letter:
            out.pop()
        else:
            out.append(letter)
    return tuple(out)


# --- Gram identity -------------------------------------------------------
rows = between(APP, r"\begin{array}{*{12}{r}}", r"\end{array}").strip().split(r"\\")
G = [[int(x) for x in row.split("&")] for row in rows if row.strip()]
require(len(G) == 12 and all(len(r) == 12 for r in G), "matrix size")
require(all(G[i][j] == G[j][i] for i in range(12) for j in range(12)), "matrix symmetry")

listing = between(MAIN, r"\label{eq:words}", r"\end{equation}")
listing = listing[listing.index("(") + 1:listing.rindex(")")]
words = [word(w) for w in listing.split(",")]
require(len(set(words)) == 12, f"twelve distinct words, found {len(set(words))}")

operator = between(MAIN, r"\widehat{\Bell}_{02}={}&", r"\end{aligned}")
operator = re.sub(r"[\s&]|\\\\", "", operator)
bell = defaultdict(F)
for a, b in ((0, 0), (0, 1), (1, 0), (1, 1)):          # \widehat S = CHSH
    bell[(a,), (b,)] += -1 if a == b == 1 else 1
require(operator.startswith(r"\widehatS+"), "the operator starts with the CHSH term")
for sign, frac, rest in re.findall(r"([+-])\\tfrac(\{?\d+\}?\{?\d+\}?)((?:\\id|[AB]_\d)+)", operator[len(r"\widehatS"):]):
    digits = re.findall(r"\{\d+\}|\d", frac)
    value = F(int(digits[0].strip("{}")), int(digits[1].strip("{}")))
    bell[word(rest)] += value if sign == "+" else -value
expected = {((), ()): F(7, 20), ((), (0,)): F(3, 20), ((), (1,)): F(1, 5), ((2,), ()): F(-1, 20),
            ((2,), (0,)): F(3, 20), ((2,), (1,)): F(-1, 5), ((0,), (0,)): F(1), ((0,), (1,)): F(1),
            ((1,), (0,)): F(1), ((1,), (1,)): F(-1)}
require(dict(bell) == expected, "printed operator equals the expansion of the functional")

gram = defaultdict(F)
for i, (a, b) in enumerate(words):
    for j, (c, d) in enumerate(words):
        gram[reduce(a[::-1] + c), reduce(b[::-1] + d)] += F(G[i][j], 3000)
target = {w: -v for w, v in bell.items()}
target[(), ()] += F(173, 50)
require({w: v for w, v in gram.items() if v} == target, "sum-of-squares identity")
print("[PASS] the printed matrix gives 173/50 - B_02 exactly")

minors = [sp.Matrix(G)[:k, :k].det(method="bareiss") for k in range(1, 13)]
require(all(m > 0 for m in minors), "positive leading minors")
floors = [int(10 * m // p) for m, p in zip(minors, [1] + minors[:-1])]
printed = between(APP, r"\bigr)_{k=1}^{12}", r"\end{aligned}")
require(floors == [int(x) for x in re.findall(r"\d+", printed)], "printed pivot floors")
print("[PASS] printed pivot floors", floors)

certificate = json.loads((PROJECT / "artifacts/unit_weight_separation/gram_certificate.json").read_text())
require(certificate["gram"] == G and certificate["denominator"] == 3000 and certificate["bound"] == "173/50",
        "JSON certificate")
lean = (PROJECT / "bell_lean/Bell/UnitWeightCertificate.lean").read_text()
block = lean.split("def numerator :", 1)[1].split(":=", 1)[1].split("\n\n")[0]
require([int(x) for x in re.findall(r"-?\d+", block)] == [x for r in G for x in r], "Lean literals")
print("[PASS] JSON certificate and Lean literals equal the printed matrix")

# --- Strategies, from states and effects ---------------------------------
I2, X, Z = sp.eye(2), sp.Matrix([[0, 1], [1, 0]]), sp.Matrix([[1, 0], [0, -1]])


def score(rho, A, M, B):
    """Bell value with Alice observables A[0], A[1], effects M and Bob observables B."""
    ev = lambda P, Q: (rho * sp.kronecker_product(P, Q)).trace()
    chsh = ev(A[0], B[0] + B[1]) + ev(A[1], B[0] - B[1])
    return sp.simplify(chsh + sp.Rational(3, 5) * (ev(M[0], (I2 + B[0]) / 2) + ev(M[1], (I2 - B[0]) / 2))
                       + sp.Rational(4, 5) * ev(M[2], (I2 + B[1]) / 2))


def valid(M):
    require(sp.simplify(sum(M, sp.zeros(2)) - I2) == sp.zeros(2), "effects sum to one")
    for effect in M:
        require(sp.simplify(effect.det()) == 0 and sp.simplify(effect.trace()).is_positive, "rank-one effect")


phi = sp.Matrix([1, 0, 0, 1]) / sp.sqrt(2)
M = [(17*I2 - 8*X + 15*Z) / 50, (17*I2 - 8*X - 15*Z) / 50, (16*I2 + 16*X) / 50]
valid(M)
L0 = score(phi * phi.T, [(Z + X) / sp.sqrt(2), (Z - X) / sp.sqrt(2)], M, [Z, X])
require(sp.simplify(L0 - 2*sp.sqrt(2) - sp.Rational(16, 25)) == 0, "L0")

eta = sp.sqrt(sp.Rational(8, 629))
s, k = sp.sqrt(1 - eta**2), sp.Rational(3, 5) * sp.sqrt((1 - eta) / (1 + eta))
psi = sp.Matrix([sp.sqrt((1 + eta) / 2), 0, 0, sp.sqrt((1 - eta) / 2)])
N = [sp.Matrix([[k**2, k], [k, 1]]) / 2, sp.Matrix([[k**2, -k], [-k, 1]]) / 2, sp.diag(1 - k**2, 0)]
valid(N)
A = [(s*X + Z) / sp.sqrt(1 + s**2), (s*X - Z) / sp.sqrt(1 + s**2)]
L1 = (16 + 2*sp.sqrt(1258)) / 25
value = score(psi * psi.T, A, N, [X, Z])
require(sp.minimal_polynomial(value - L1, sp.Symbol("t")) == sp.Symbol("t"), "L1")
noise = sp.simplify(score(sp.eye(4) / 4, A, N, [X, Z]))
require(sp.simplify(noise - (7 - k**2) / 20) == 0, "white-noise value")
critical = (sp.Rational(173, 50) - noise) / (L1 - noise)
require(critical < sp.Rational(9945, 10000) and sp.N(critical, 20) > 0.9944, "visibility 0.9945")
require(L1 - sp.Rational(173, 50) > sp.Rational(174, 10000), "gap 0.0174")
print(f"[PASS] L0 = {sp.N(L0, 10)}, L1 = {sp.N(L1, 10)}, critical visibility {sp.N(critical, 7)}")

# --- Figure data ---------------------------------------------------------
series = [[(int(d), float(v)) for d, v in re.findall(r"\((\d+),([\d.]+)\)", block)]
          for block in re.findall(r"coordinates \{(.*?)\};", FIG, re.S)]
require(len(series) == 3 and all([d for d, _ in t] == list(range(2, 11)) for t in series), "figure series")
for d, v in series[2]:
    require(abs(v - float(2 + (sp.sqrt(2) - 1) * sp.Rational(d, d - 1))) < 6e-6, f"qubit curve at d={d}")
for d, v in series[1]:
    # Collins et al., Eqs. (14)-(16): q_k = 1/(2 d^3 sin^2(pi (k+1/4)/d)).
    q = lambda n: 1 / (2 * d**3 * sp.sin(sp.pi * (n + sp.Rational(1, 4)) / d)**2)
    total = 4*d*sum((1 - sp.Rational(2*n, d - 1)) * (q(n) - q(-n - 1)) for n in range(d // 2))
    require(abs(v - float(total)) < 6e-6, f"maximally entangled curve at d={d}")
limits = [round(float((2 + (sp.sqrt(2) - 1) * sp.Rational(d, d - 1)) / v), 3) for d, v in series[1][1:4]]
require(limits == [0.912, 0.881, 0.865], "visibility thresholds")
print("[PASS] plotted qubit and maximally entangled values, thresholds", limits)
