#!/usr/bin/env python3
"""Exact checks for FIXED_STATE.md: the generalized strategy, the local bound and the projective bound. Needs SymPy."""
import itertools

import sympy as sp

R, s2 = sp.Rational, sp.sqrt(2)
WEIGHT = R(2, 5)


def require(condition, message):
    if not condition:
        raise SystemExit("[FAIL] " + message)


I, X, Y, Z = sp.eye(2), sp.Matrix([[0, 1], [1, 0]]), sp.Matrix([[0, -sp.I], [sp.I, 0]]), sp.diag(1, -1)
phi = sp.Matrix([1, 0, 0, 1]) / s2


def mean(a, b):
    """Expectation value of a (Alice) times b (Bob) on the maximally entangled state."""
    return sp.expand((phi.T * sp.kronecker_product(a, b) * phi)[0])


def functional(A0, M, B0, B1):
    return sp.expand(mean(A0, B0 + B1) + mean(M[0] - M[1] - M[2], B0 - B1) + WEIGHT * mean(M[1] - M[2], B0 + B1))


# --- The generalized measurement -----------------------------------------
B = (Z + X) / s2, (Z - X) / s2
M = [R(12, 25) * (I + X), (13*I - 12*X + 5*Z) / 50, (13*I - 12*X - 5*Z) / 50]
require(sum(M, sp.zeros(2)) == I and all(m.det() == 0 < m.trace() for m in M), "three rank-one effects that sum to one")
require(all((b * b).applyfunc(sp.simplify) == I for b in B), "Bob's observables square to one")
generalized = functional(Z, M, *B)
require(sp.simplify(generalized - 51 * s2 / 25) == 0, f"value {generalized}")

# --- Local behaviors: all outcomes fixed ----------------------------------
score = lambda m, b0, b1: {0: b0 - b1, 1: WEIGHT*(b0 + b1) - (b0 - b1), 2: -WEIGHT*(b0 + b1) - (b0 - b1)}[m]
local = max(a*(b0 + b1) + score(m, b0, b1) for a, b0, b1 in itertools.product((1, -1), repeat=3) for m in range(3))
require(local == R(14, 5), f"local bound {local}")
print("[PASS] the generalized strategy gives", generalized, "and local behaviors at most", local)

# --- Projective measurements, all four nontrivial -------------------------
a, m, b0, b1 = (sp.Matrix(sp.symbols(f"{name}_x {name}_y {name}_z", real=True)) for name in ("a", "m", "b0", "b1"))
observable = lambda v: v[0]*X + v[1]*Y + v[2]*Z
reflect = lambda v: sp.Matrix([v[0], -v[1], v[2]])
c0, c1 = reflect(b0), reflect(b1)
P, zero = (I + observable(m)) / 2, sp.zeros(2)
bob = observable(b0), observable(b1)
for effects, vector in (([zero, P, I - P], WEIGHT * (c0 + c1)),
                        ([P, I - P, zero], c0 - c1 - (c0 + c1) / 5),
                        ([P, zero, I - P], c0 - c1 + (c0 + c1) / 5)):
    require(sp.expand(functional(observable(a), effects, *bob) - a.dot(c0 + c1) - m.dot(vector)) == 0,
            "the value in terms of Bloch vectors")
# For unit vectors, c0 + c1 and c0 - c1 are orthogonal with lengths 2 cos(chi) and 2 sin(chi).
require(sp.expand((c0 + c1).dot(c0 - c1) - c0.dot(c0) + c1.dot(c1)) == 0, "orthogonality")
chi = sp.Symbol("chi", real=True)
require(sp.simplify(4*sp.sin(chi)**2 + R(4, 25)*sp.cos(chi)**2 - 4*(1 - R(24, 25)*sp.cos(chi)**2)) == 0, "length of the second vector")
u, v, p = sp.symbols("u v p", real=True)  # u = sqrt(24/25) cos(chi), v = sqrt(1 - u^2), p = sqrt(25/24)
require(sp.expand((p*u + v)**2 + (u - p*v)**2 - (p**2 + 1)*(u**2 + v**2)) == 0, "the Cauchy-Schwarz step")
projective = 7 / sp.sqrt(6)
require(sp.simplify(projective**2 - 4*(R(25, 24) + 1)) == 0 and (1 + WEIGHT) * 2 == local, "the two projective bounds")
require(local**2 < projective**2 < sp.expand(generalized**2), "order of the values")

# The bound is attained.
cosine = 25 / (14 * sp.sqrt(6))
sine = sp.sqrt(1 - cosine**2)
direction = sp.Matrix([sine, 0, -cosine / 5])
direction = direction / sp.sqrt(direction.dot(direction))
Q = (I + observable(direction)) / 2
value = functional(Z, [Q, I - Q, zero], cosine*Z + sine*X, cosine*Z - sine*X)
require(sp.simplify(value - projective) == 0, f"projective value {sp.simplify(value)}")
print("[PASS] projective measurements on this state give at most", projective, "and attain it;",
      f"{float(projective):.6f} < {float(generalized):.6f}")

# --- White noise ----------------------------------------------------------
# On the maximally mixed state the mean of a times b is tr(a) tr(b) / 4, which is zero for traceless observables of Bob.
require(all(b.trace() == 0 for b in (*B, *bob)), "traceless observables")
# At visibility v the strategy gives v times 51 sqrt(2)/25, and projective measurements give at most max(14/5, 7 v/sqrt(6)).
print("[PASS] tolerated white noise:", f"{100 * (1 - float(local / generalized)):.3f}% against projective measurements on the same noisy state,",
      f"{100 * (1 - float(projective / generalized)):.3f}% against those on the maximally entangled state")
