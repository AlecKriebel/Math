#!/usr/bin/env python3
"""Exact proof of the two bounds for three parties that Sec. XI of the paper quotes.

Three parties hold one qubit each and have two settings each. For the Bell functional G,
whose terms are listed below,

1. a strategy with one three-outcome measurement reaches G > 14.79, and
2. every projective strategy has G < 14.77.

For statement 2, the two observables of each party are written as cos(t) Z + sin(t) X and
cos(t) Z - sin(t) X with 0 <= t <= pi/2. The Bell operator is affine in each of the three
vectors (cos(t), sin(t)), so its largest eigenvalue is a convex function of each of them.
It is therefore at most the largest value at the corners of polygons that contain the
quarter circle. The corners are rational. At every combination of corners the script checks
that 14.77 minus the Bell operator is positive definite. It uses only integers, so nothing
depends on rounding. THREE_PARTIES.md in the folder qubit_povm_pvm_pra_referee_20261228
gives the argument in full.
"""
import itertools

import sympy as sp

LOWER, UPPER = sp.Rational(1479, 100), sp.Rational(1477, 100)
ARCS = 20
# G = <(A0 B0 + E- B1)(2 - C+) + (5 A0 B1 - 2 E- B0) C- + 7 (E1 + E2) C+ + 2 E0>,
# E- = E1 - E2, C+ = C0 + C1, C- = C0 - C1. Each entry: coefficient and one operator per party.
TERMS = [(2, "A0", "B0", "1"), (-1, "A0", "B0", "C+"), (2, "E-", "B1", "1"), (-1, "E-", "B1", "C+"),
         (5, "A0", "B1", "C-"), (-2, "E-", "B0", "C-"), (7, "E1", "1", "C+"), (7, "E2", "1", "C+"), (2, "E0", "1", "1")]


def require(condition, message):
    if not condition:
        raise SystemExit("[FAIL] " + message)


# --- 1. The strategy with a three-outcome measurement ---------------------
one, X, Y, Z = sp.eye(2), sp.Matrix([[0, 1], [1, 0]]), sp.Matrix([[0, -sp.I], [sp.I, 0]]), sp.diag(1, -1)
C0, C1 = (3*Z + 4*X) / 5, (3*Z - 4*X) / 5
E = [3*(one + X) / 8, (5*one - 3*X + 4*Y) / 16, (5*one - 3*X - 4*Y) / 16]
require(sum(E, sp.zeros(2)) == one and all(e.is_hermitian and e.det() == 0 < e.trace() for e in E),
        "the effects are positive and sum to one")
require(all(o.is_hermitian and o * o == one for o in (Z, X, C0, C1)), "the observables square to one")
A = {"A0": Z, "E0": E[0], "E1": E[1], "E2": E[2], "E-": E[1] - E[2]}
B = {"1": one, "B0": Z, "B1": X}
C = {"1": one, "C+": C0 + C1, "C-": C0 - C1}
bell = sum((c * sp.kronecker_product(A[a], B[b], C[g]) for c, a, b, g in TERMS), sp.zeros(8))
# Amplitudes of |000>, |001>, ..., |111>, close to the eigenvector with the largest eigenvalue.
state = sp.Matrix([-34, 28*sp.I, 35*sp.I, -18, 35, 18*sp.I, -34*sp.I, -28])
value = sp.expand((state.H * bell * state)[0]) / (state.H * state)[0]
require(value > LOWER, f"value {value}")
print(f"[PASS] the strategy with a three-outcome measurement has G >= {value} = {float(value):.6f}")


# --- 2. The projective bound ----------------------------------------------
def combine(*terms):
    """Sum of coefficient times matrix; matrices are lists of rows."""
    return [[sum(c * m[i][j] for c, m in terms) for j in range(len(terms[0][1]))] for i in range(len(terms[0][1]))]


def kron(a, b):
    return [[x * y for x in row for y in line] for row in a for line in b]


def positive_definite(matrix):
    """Sylvester's criterion. Fraction-free elimination leaves the leading principal minors on the diagonal."""
    m, previous = [row[:] for row in matrix], 1
    for k in range(len(m)):
        pivot = m[k][k]
        if pivot <= 0:
            return False
        for i in range(k + 1, len(m)):
            for j in range(i, len(m)):
                quotient, rest = divmod(m[i][j]*pivot - m[i][k]*m[k][j], previous)
                require(rest == 0, "exact division")
                m[i][j] = m[j][i] = quotient
        previous = pivot
    return True


def corner(p, q):
    """Where the tangents to the unit circle at the angles 2 arctan(p/ARCS) and 2 arctan(q/ARCS) meet.

    (d, c, s) stands for the point (c/d, s/d). For p = q it is the point of the circle itself.
    """
    return ARCS**2 + p*q, ARCS**2 - p*q, ARCS*(p + q)


points = [corner(p, p) for p in range(ARCS + 1)]
corners = [points[0]] + [corner(p, p + 1) for p in range(ARCS)] + [points[-1]]
require(all(c*c + s*s == d*d for d, c, s in points) and points[0][2] == 0 == points[-1][1], "points from (1,0) to (0,1)")
require(all(c*x + s*y == d*r for p, (d, c, s) in enumerate(corners[1:-1]) for r, x, y in points[p:p + 2]), "tangents")

I, X, Z = [[1, 0], [0, 1]], [[0, 1], [1, 0]], [[1, 0], [0, -1]]
for first, second in itertools.combinations(range(3), 2):
    for (da, ca, sa), (db, cb, sb) in itertools.product(corners, repeat=2):
        # The first party's operators times 2 da: A0, and the two nonzero effects (1 + A1)/2 and (1 - A1)/2.
        effect = [[[0, 0], [0, 0]]] * 3
        effect[first], effect[second] = combine((da, I), (ca, Z), (-sa, X)), combine((da, I), (-ca, Z), (sa, X))
        A = {"A0": combine((2*ca, Z), (2*sa, X)), "E0": effect[0], "E1": effect[1], "E2": effect[2],
             "E-": combine((1, effect[1]), (-1, effect[2]))}
        # The second party's operators times db.
        B = {"1": combine((db, I)), "B0": combine((cb, Z), (sb, X)), "B1": combine((cb, Z), (-sb, X))}
        part = {name: combine(*((c, kron(A[a], B[b])) for c, a, b, g in TERMS if g == name)) for name in ("1", "C+", "C-")}
        for dc, cc, sc in corners:
            # The third party's operators times dc: C+ = 2 cc Z and C- = 2 sc X.
            scaled = combine(*((1, kron(part[name], m)) for name, m in
                               (("1", combine((dc, I))), ("C+", combine((2*cc, Z))), ("C-", combine((2*sc, X))))))
            scale = 2 * da * db * dc
            gap = [[int(UPPER.p)*scale*(i == j) - int(UPPER.q)*scaled[i][j] for j in range(8)] for i in range(8)]
            require(positive_definite(gap), f"outcomes {first}, {second} at {(da, ca, sa)}, {(db, cb, sb)}, {(dc, cc, sc)}")
    print(f"[PASS] projective strategies with outcomes {first} and {second} have G < {float(UPPER)}: "
          f"{len(corners)**3} positive definite matrices")
