#!/usr/bin/env python3
"""Exact checks for the two-setting qubit bound applied to the CGLMP expressions.

For each d the script checks, in exact arithmetic,
  1. the residue form of I_d against the original definition of Collins et al.
     (Phys. Rev. Lett. 88, 040404), coefficient by coefficient;
  2. the local bound 2 over all deterministic strategies;
  3. the largest value 2 + d/(d-1) on relabeled Popescu-Rohrlich boxes, over all
     label assignments and all eight boxes;
  4. the value 2 + (sqrt(2)-1) d/(d-1) of the explicit two-qubit strategy.
Steps 2-4 and Tsirelson's bound give the qubit maximum. The proof for every d is
in the paper; steps 2 and 3 enumerate strategies only up to the sizes below.
It then prints the values plotted in the figure of the paper.
"""
from fractions import Fraction
from itertools import product

import mpmath as mp
import sympy as sp

LOCAL_MAX_D = 8
BOX_MAX_D = 6
STRATEGY_MAX_D = 10


def require(condition, message):
    if not condition:
        raise SystemExit(f"[FAIL] {message}")


def original_coefficients(d):
    """Collins et al.; settings 1,2 are indexed 0,1. Keys are (x, y, a, b)."""
    c = {key: Fraction(0) for key in product((0, 1), (0, 1), range(d), range(d))}
    for k in range(d // 2):
        weight = 1 - Fraction(2 * k, d - 1)
        for a, b in product(range(d), repeat=2):
            c[0, 0, a, b] += weight * (((a - b - k) % d == 0) - ((a - b + k + 1) % d == 0))
            c[1, 0, a, b] += weight * (((b - a - k - 1) % d == 0) - ((b - a + k) % d == 0))
            c[1, 1, a, b] += weight * (((a - b - k) % d == 0) - ((a - b + k + 1) % d == 0))
            c[0, 1, a, b] += weight * (((b - a - k) % d == 0) - ((b - a + k + 1) % d == 0))
    return c


def residue_coefficients(d):
    """I_d = 4 - 2/(d-1) <[A1-B1] + [B1-A2-1] + [A2-B2] + [B2-A1]>."""
    difference = {(0, 0): lambda a, b: a - b, (1, 0): lambda a, b: b - a - 1,
                  (1, 1): lambda a, b: a - b, (0, 1): lambda a, b: b - a}
    return {(x, y, a, b): 1 - Fraction(2 * (difference[x, y](a, b) % d), d - 1)
            for x, y, a, b in product((0, 1), (0, 1), range(d), range(d))}


def local_bound(c, d):
    def bob(y, a0, a1):
        return max(c[0, y, a0, b] + c[1, y, a1, b] for b in range(d))
    return max(bob(0, a0, a1) + bob(1, a0, a1) for a0, a1 in product(range(d), repeat=2))


def box_bound(c, d):
    """Maximum over label pairs and over the eight boxes a xor b = f(x,y), f odd."""
    pairs = list(product(range(d), repeat=2))
    table = {(x, y, f, u, v): (c[x, y, u[0], v[f]] + c[x, y, u[1], v[1 - f]]) / 2
             for x, y, f in product((0, 1), repeat=3) for u in pairs for v in pairs}
    best = None
    for f in product((0, 1), repeat=4):
        if sum(f) % 2 == 0:
            continue
        for v0, v1 in product(pairs, repeat=2):
            value = sum(max(table[x, 0, f[2 * x], u, v0] + table[x, 1, f[2 * x + 1], u, v1]
                            for u in pairs) for x in (0, 1))
            best = value if best is None else max(best, value)
    return best


def strategy_value(c):
    """|Phi+>, A1=Z, A2=X, B1=(Z-X)/sqrt2, B2=(Z+X)/sqrt2; outcomes +1,-1 shown as 0,1."""
    x_op, z_op, one = sp.Matrix([[0, 1], [1, 0]]), sp.diag(1, -1), sp.eye(2)
    alice = (z_op, x_op)
    bob = ((z_op - x_op) / sp.sqrt(2), (z_op + x_op) / sp.sqrt(2))
    total = 0
    for x, y, a, b in product((0, 1), repeat=4):
        effect_a = (one + (-1) ** a * alice[x]) / 2
        effect_b = (one + (-1) ** b * bob[y]) / 2
        probability = (effect_a.T * effect_b).trace() / 2   # <Phi+|R x S|Phi+> = Tr(R^T S)/2
        weight = c[x, y, a, b]
        total += sp.Rational(weight.numerator, weight.denominator) * probability
    return sp.simplify(total)


def qudit_values(c, d):
    """Value on the maximally entangled state and largest eigenvalue, Fourier settings."""
    alpha, beta = (mp.mpf(0), mp.mpf(1) / 2), (mp.mpf(1) / 4, -mp.mpf(1) / 4)

    def entry(shift, j, m):
        # <j, j+shift| B |m, m+shift>; other matrix elements vanish.
        k, n = (j + shift) % d, (m + shift) % d
        total = mp.mpc(0)
        for x, y in product((0, 1), repeat=2):
            for t in range(d):
                weight = c[x, y, t, 0]
                phase = (j - m) * (t + alpha[x]) + (k - n) * beta[y]
                total += mp.mpf(weight.numerator) / weight.denominator * mp.expjpi(2 * phase / d)
        return total / d
    blocks = [mp.matrix(d, d) for _ in range(d)]
    for shift, j, m in product(range(d), repeat=3):
        blocks[shift][j, m] = entry(shift, j, m)
    maximally_entangled = mp.re(sum(blocks[0][j, m] for j in range(d) for m in range(d))) / d
    largest = max(max(mp.eigh(block, eigvals_only=True)) for block in blocks)
    return maximally_entangled, largest


def main():
    for d in range(2, STRATEGY_MAX_D + 1):
        c = residue_coefficients(d)
        require(c == original_coefficients(d), f"definition of I_{d}")
        checked = ["definition"]
        if d <= LOCAL_MAX_D:
            require(local_bound(c, d) == 2, f"local bound at d={d}")
            checked.append("local bound")
        if d <= BOX_MAX_D:
            require(box_bound(c, d) == 2 + Fraction(d, d - 1), f"box value at d={d}")
            checked.append("box value")
        target = 2 + (sp.sqrt(2) - 1) * sp.Rational(d, d - 1)
        require(sp.simplify(strategy_value(c) - target) == 0, f"qubit strategy at d={d}")
        checked.append("qubit strategy")
        entangled, largest = qudit_values(c, d)
        print(f"[PASS] d={d}: {', '.join(checked)}; qubit {float(target):.5f}, "
              f"maximally entangled {float(entangled):.5f}, largest eigenvalue {float(largest):.5f}, "
              f"threshold visibility {float(target) / float(entangled):.4f}")
    limit = 32 * mp.catalan / mp.pi ** 2
    print(f"Large-d limits: maximally entangled {float(limit):.4f}, "
          f"threshold visibility {float((1 + mp.sqrt(2)) / limit):.4f}")


if __name__ == "__main__":
    main()
