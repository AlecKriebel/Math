#!/usr/bin/env python3
"""A second proof of the projective bound in THREE_PARTIES.md, by sums of squares.

For each pair of outcomes that the first party's second measurement can have, the script finds
a positive definite rational matrix Q with

    bound - G = sum_ij Q_ij W_i^* W_j,

where W_1, ..., W_64 are the products of 1, A0, A1, A0 A1 with 1, B0, B1, B0 B1 and 1, C0, C1, C0 C1.
The identity uses only that every observable squares to one and that observables of different
parties commute. It needs no angles, covers observables equal to +1 or -1, and holds in any dimension.
NumPy finds Q in floating point. The identity and Q > 0 are then verified with fractions, so the
bounds do not depend on rounding.
"""
from fractions import Fraction
import itertools
import math

import numpy as np

SETTINGS = [(), (0,), (1,), (0, 1)]  # words in the two observables of one party
WORDS = list(itertools.product(SETTINGS, repeat=3))
ONE = ((), (), ())
N = len(WORDS)


def product(u, v):
    """Product of two words. Equal neighbors cancel, because the observables square to one."""
    result = []
    for a, b in zip(u, v):
        word = []
        for letter in a + b:
            word.pop() if word and word[-1] == letter else word.append(letter)
        result.append(tuple(word))
    return tuple(result)


def adjoint(u):
    return tuple(word[::-1] for word in u)


def real_part(u):
    """One name for a word and its adjoint, which have equal coefficients in every sum below."""
    return min(u, adjoint(u))


def functional(first, second):
    """Coefficients of G when the outcomes `first` and `second` have the effects (1 + A1)/2 and (1 - A1)/2."""
    half = Fraction(1, 2)
    effect = [{}, {}, {}]
    effect[first], effect[second] = {(): half, (1,): half}, {(): half, (1,): -half}
    difference = {w: effect[1].get(w, 0) - effect[2].get(w, 0) for w in [(), (1,)]}
    union = {w: effect[1].get(w, 0) + effect[2].get(w, 0) for w in [(), (1,)]}
    a0, b0, b1, one = {(0,): 1}, {(0,): 1}, {(1,): 1}, {(): 1}
    plus, minus = {(0,): 1, (1,): 1}, {(0,): 1, (1,): -1}
    total = {}
    # G = <(A0 B0 + E- B1)(2 - C+) + (5 A0 B1 - 2 E- B0) C- + 7 (E1 + E2) C+ + 2 E0>
    for factor, a, b, c in [(2, a0, b0, one), (-1, a0, b0, plus), (2, difference, b1, one), (-1, difference, b1, plus),
                            (5, a0, b1, minus), (-2, difference, b0, minus), (7, union, one, plus), (2, effect[0], one, one)]:
        for (u, x), (v, y), (w, z) in itertools.product(a.items(), b.items(), c.items()):
            total[u, v, w] = total.get((u, v, w), 0) + Fraction(factor) * x * y * z
    return total


CELLS = {}  # word -> positions (i, j) at which W_i^* W_j is this word or its adjoint
for i, j in itertools.product(range(N), repeat=2):
    CELLS.setdefault(real_part(product(adjoint(WORDS[i]), WORDS[j])), []).append((i, j))
UNKNOWN = [w for w in CELLS if w != ONE]
MASKS = np.zeros((len(UNKNOWN), N, N))
for mask, w in zip(MASKS, UNKNOWN):
    for i, j in CELLS[w]:
        mask[i, j] = 1


def approximate(g, final=1e-5):
    """Barrier method for the moment matrix M(y) = 1 + sum_k y_k MASKS_k. The dual matrix is mu M^-1."""
    target = np.array([float(g.get(w, 0)) for w in UNKNOWN])
    flat, y, mu = MASKS.reshape(len(UNKNOWN), -1), np.zeros(len(UNKNOWN)), 5.0

    def value(y):
        root = np.linalg.cholesky(np.eye(N) + np.tensordot(y, MASKS, 1))
        return target @ y + 2 * mu * np.log(np.diag(root)).sum()

    while True:
        for _ in range(60):  # Newton steps
            inverse = np.linalg.inv(np.eye(N) + np.tensordot(y, MASKS, 1))
            gradient = target + mu * flat @ inverse.ravel()
            moved = np.einsum("ij,kjl->kil", inverse, MASKS, optimize=True)
            step = np.linalg.solve(mu * np.einsum("kij,lji->kl", moved, moved, optimize=True), gradient)
            gain, length, start = gradient @ step, 1.0, value(y)
            while length > 1e-12:
                try:
                    if value(y + length * step) >= start + 0.1 * length * gain:
                        break
                except np.linalg.LinAlgError:
                    pass
                length /= 2
            y = y + length * step
            if gain < 1e-10 * mu:
                break
        if mu <= final:
            return mu * np.linalg.inv(np.eye(N) + np.tensordot(y, MASKS, 1))
        mu = max(mu / 3, final)


def positive_definite(matrix):
    rows = [row[:] for row in matrix]
    for k in range(N):
        if rows[k][k] <= 0:
            return False
        for i in range(k + 1, N):
            factor = rows[i][k] / rows[k][k]
            for j in range(k + 1, N):
                rows[i][j] -= factor * rows[k][j]
    return True


for first, second in itertools.combinations(range(3), 2):
    g = functional(first, second)
    guess = approximate(g)
    q = [[Fraction(round((guess[i, j] + guess[j, i]) / 2 * 10**10), 10**10) for j in range(N)] for i in range(N)]
    for w in UNKNOWN:  # make every coefficient of the identity exact
        rest = -g.get(w, 0) - sum(q[i][j] for i, j in CELLS[w])
        for i, j in CELLS[w]:
            q[i][j] += rest / len(CELLS[w])

    # From here on everything is exact.
    total = {}
    for i, j in itertools.product(range(N), repeat=2):
        assert q[i][j] == q[j][i]
        w = real_part(product(adjoint(WORDS[i]), WORDS[j]))
        total[w] = total.get(w, 0) + q[i][j]
    bound = total.pop(ONE) + g.pop(ONE, 0)
    assert all(real_part(w) == w for w in g) and all(total.get(w, 0) == -g.get(w, 0) for w in {*total, *g})
    assert positive_definite(q)
    print(f"outcomes {first} and {second}: G <= {math.ceil(bound * 10**4) / 10**4}, proved by a sum of {N} squares")
