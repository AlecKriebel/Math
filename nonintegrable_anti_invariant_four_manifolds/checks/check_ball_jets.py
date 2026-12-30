"""Jet computation for the deformation inside a ball (Section 3 of the paper).

In coordinates (u, v, x, t) the anti-invariant forms of the deformed structure
are delta = a alpha + b beta_R with functions a, b and

    alpha  = du^dx - dv^dt,
    beta_R = du^dt + dv^dx + d(R dv).

For a polynomial R with random coefficients of degree <= 7 we look for all
Taylor polynomials a, b of degree <= N such that d(delta) vanishes up to order
N - 1 at the origin, and project the solutions to their Taylor polynomials of
degree <= K.  For every N the projections contain the jets of all closed
anti-invariant forms near the origin.  The forms alpha, beta_R and
u alpha - v beta_R are always closed.  The expected dimension is therefore 2
for K = 0 and at least 3 for K >= 1, with equality if nothing else survives.
For R = 0 the solutions are the forms Re(f Omega_0) with f holomorphic, and the
expected dimension is (K+1)(K+2).

The linear algebra is exact, over the field with 2147483629 elements.

Run:  python3 check_ball_jets.py        (a few seconds)
"""
import itertools
import math
import random

import numpy as np

PRIME = 2147483629
KMAX = 4


def monomials(n):
    return [m for m in itertools.product(range(n + 1), repeat=4) if sum(m) <= n]


def diff(poly, i):
    out = {}
    for m, c in poly.items():
        if m[i]:
            e = m[:i] + (m[i] - 1,) + m[i + 1:]
            out[e] = (out.get(e, 0) + m[i] * c) % PRIME
    return out


def d_of_product(m, form):
    """Yield (triple, exponent, coefficient) for d(x^m) ^ form."""
    for i in range(4):
        if m[i] == 0:
            continue
        e = m[:i] + (m[i] - 1,) + m[i + 1:]
        for (j, k), poly in form.items():
            if i in (j, k):
                continue
            sign = 1 if i < j or i > k else -1
            for q, c in poly.items():
                yield tuple(sorted((i, j, k))), tuple(map(sum, zip(e, q))), sign * m[i] * c


def pivots(M):
    """Pivot columns of a matrix modulo PRIME."""
    M, r, out = M % PRIME, 0, []
    for c in range(M.shape[1]):
        nz = np.flatnonzero(M[r:, c])
        if len(nz) == 0:
            continue
        M[[r, r + nz[0]]] = M[[r + nz[0], r]]
        M[r] = M[r] * pow(int(M[r, c]), -1, PRIME) % PRIME
        below = r + 1 + np.flatnonzero(M[r + 1:, c])
        M[below] = (M[below] - M[below, c][:, None] * M[r][None, :] % PRIME) % PRIME
        out.append(c)
        r += 1
        if r == M.shape[0]:
            break
    return set(out)


def dimensions(R, N):
    """Dimension of the solution space projected to degree <= K, K = 0..KMAX."""
    one = {(0, 0, 0, 0): 1}
    minus = {(0, 0, 0, 0): -1}
    one_minus_Rx = {m: -c % PRIME for m, c in diff(R, 2).items()}
    one_minus_Rx[(0, 0, 0, 0)] = (one_minus_Rx.get((0, 0, 0, 0), 0) + 1) % PRIME
    alpha = {(0, 2): one, (1, 3): minus}
    beta = {(0, 3): one, (1, 2): one_minus_Rx, (0, 1): diff(R, 0),
            (1, 3): {m: -c % PRIME for m, c in diff(R, 3).items()}}
    rows = {key: i for i, key in enumerate(itertools.product(
        itertools.combinations(range(4), 3), monomials(N - 1)))}
    # columns in order of decreasing degree: the number of non-pivot columns of
    # degree <= K is then the dimension of the projection to degree <= K
    cols = sorted(itertools.product((0, 1), monomials(N)), key=lambda c: -sum(c[1]))
    M = np.zeros((len(rows), len(cols)), dtype=np.int64)
    for j, (which, m) in enumerate(cols):
        for triple, e, c in d_of_product(m, beta if which else alpha):
            if (triple, e) in rows:
                i = rows[triple, e]
                M[i, j] = (M[i, j] + c) % PRIME

    # alpha, beta_R and u alpha - v beta_R solve the system
    index = {c: j for j, c in enumerate(cols)}
    zero, eu, ev = (0, 0, 0, 0), (1, 0, 0, 0), (0, 1, 0, 0)
    for sol in ({(0, zero): 1}, {(1, zero): 1}, {(0, eu): 1, (1, ev): -1}):
        if (sum(c * M[:, index[key]] for key, c in sol.items()) % PRIME).any():
            raise SystemExit("FAILED: one of the three known solutions is not a solution")

    piv = pivots(M)
    free = [sum(m) for j, (_, m) in enumerate(cols) if j not in piv]
    return [sum(1 for deg in free if deg <= K) for K in range(KMAX + 1)]


if __name__ == "__main__":
    holo = [(K + 1) * (K + 2) for K in range(KMAX + 1)]
    got = dimensions({}, 6)
    print("R = 0,             N = 6: dimensions for K = 0..%d: %s   expected %s" % (KMAX, got, holo))
    if got != holo:
        raise SystemExit("FAILED")
    assert holo == [2 * math.comb(K + 2, 2) for K in range(KMAX + 1)]
    want = [2, 3, 3, 3, 3]
    for seed in (1, 2, 3):
        rng = random.Random(seed)
        R = {m: rng.randrange(1, PRIME) for m in monomials(7)}
        got = [dimensions(R, N) for N in (6, 7, 8)]
        for N, dims in zip((6, 7, 8), got):
            print("R random, seed %d,  N = %d: dimensions for K = 0..%d: %s" % (seed, N, KMAX, dims))
        if got[-1] != want:
            raise SystemExit("FAILED: expected %s for N = 8" % want)
    print("random R: only the three known forms survive")
