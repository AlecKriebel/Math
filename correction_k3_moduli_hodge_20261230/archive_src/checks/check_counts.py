#!/usr/bin/env python3
"""Exact finite checks for version 2. Standard library only; runs in seconds.

These are consistency checks of counting statements used in the paper. They
prove nothing about algebraic cycles.

1. hilbert_T_counts. By the known description of H^*(S^[n]) as a sum over
   partitions of n of the cohomology of products of symmetric powers of S
   (Goettsche; de Cataldo-Migliorini), count how many factors T(S) can occur in
   H^{2p}(S^[n]). Expected maximum: min(p, 2n-p). This is the range of a in
   Theorem 1 for one factor M = S^[n].
2. invariant_dimensions. dim of the SO(r)-invariants of V^{(x) b}, V the
   standard representation, from exact weight counting. Expected for b < r:
   (b-1)!! for even b and 0 for odd b, that is, only products of the form.
   Expected at b = r: one more class than the products of the form give (the
   determinant). This is the bound mu < rk T(S) in Proposition 6(d).
3. doubled_family. Arithmetic only: if c_1(W) = 0, then c_2 of four copies of W
   is 4 c_2(W). This is the factor 4 in Remark 5. That c_1(W) = 0 and
   c_2(W) = [Delta_S] is taken from Markman, not tested here.
4. very_general_range. With rk T(S) = 21, which even dimensions d satisfy
   floor(d/2) < 21. Expected: d <= 40.
5. cm_surfaces. Let K be a quartic CM field whose Galois closure has group D4, the
   symmetries of a square. The embeddings of K are the vertices, those of the
   reflex field the edges, and complex conjugation is the half turn. A CM type is
   a pair of adjacent vertices or edges. Up to isogeny this gives four simple CM
   abelian surfaces. The rank of the Mumford-Tate group of a product is the rank
   of the span of the Galois orbit of the joint type (Hodge group: one less).
   A set of 2p embeddings is a Hodge class in H^{2p} if every conjugate of the
   type contains exactly p of them. Expected Hodge group dimensions: 2, 4 for all
   pairs, 4 (not 6) for all triples and for all four; and in H^4 of a triple 19
   Hodge classes, 15 of them products of divisor classes.
"""
import itertools
import json
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path


def partitions(n, largest=None):
    if n == 0:
        yield ()
        return
    for k in range(min(n, largest or n), 0, -1):
        for rest in partitions(n - k, k):
            yield (k,) + rest


def hilbert_T_counts(nmax):
    """Max number of T-factors in H^{2p}(S^[n]) for all p; returns cases checked."""
    cases = 0
    for n in range(1, nmax + 1):
        best = {}
        for lam in partitions(n):
            length = len(lam)
            shift = n - length            # H^{2c}(S^(lam)) sits in H^{2(c+shift)}
            for t in range(length + 1):   # t factors T (codim 1), rest in C (codim 0..2)
                for c in range(t, t + 2 * (length - t) + 1):
                    p = c + shift
                    best[p] = max(best.get(p, -1), t)
        for p in range(2 * n + 1):
            if best[p] != min(p, 2 * n - p):
                raise SystemExit(f"T-count mismatch n={n} p={p}: {best[p]}")
            cases += 1
    return cases


def so_invariants(r, b):
    """dim (V^{(x)b})^{SO(r)} by the alternating sum over the Weyl group."""
    l = r // 2
    weights = [tuple(s if i == j else 0 for j in range(l)) for i in range(l) for s in (1, -1)]
    if r % 2:
        weights.append((0,) * l)
        rho2 = [2 * (l - i) - 1 for i in range(l)]      # 2*rho, type B
    else:
        rho2 = [2 * (l - i - 1) for i in range(l)]      # 2*rho, type D
    mult = Counter({(0,) * l: 1})
    for _ in range(b):
        new = Counter()
        for w, m in mult.items():
            for v in weights:
                new[tuple(x + y for x, y in zip(w, v))] += m
        mult = new
    total = 0
    for perm in itertools.permutations(range(l)):
        inv = sum(perm[i] > perm[j] for i in range(l) for j in range(i + 1, l))
        for signs in itertools.product((1, -1), repeat=l):
            neg = signs.count(-1)
            if r % 2 == 0 and neg % 2:
                continue
            det = (-1) ** (inv + (neg if r % 2 else 0))
            shift = tuple(signs[i] * rho2[perm[i]] - rho2[i] for i in range(l))
            total += det * mult[tuple(x // 2 for x in shift)]
    return total


def double_factorial(b):
    out = 1
    while b > 1:
        out *= b
        b -= 2
    return out


def invariant_dimensions(rmax):
    table = {}
    for r in range(3, rmax + 1):
        row = []
        for b in range(r + 1):
            dim = so_invariants(r, b)
            forms = 0 if b % 2 else double_factorial(b - 1)
            if dim != forms + (1 if b == r else 0):
                raise SystemExit(f"Invariant mismatch r={r} b={b}: {dim}")
            row.append(dim)
        table[str(r)] = row
    return table


def doubled_family():
    # total Chern class in degrees 0,1,2 with c_1 = 0 and c_2 = D: (1, 0, D)^4
    c = (1, 0, 0)
    for _ in range(4):
        c = (c[0], c[1], c[2] + c[0] * 1)
    return c[2]


def rank(rows):
    rows = [[Fraction(x) for x in r] for r in rows]
    rk = 0
    for col in range(len(rows[0])):
        piv = next((i for i in range(rk, len(rows)) if rows[i][col]), None)
        if piv is None:
            continue
        rows[rk], rows[piv] = rows[piv], rows[rk]
        for i in range(rk + 1, len(rows)):
            f = rows[i][col] / rows[rk][col]
            rows[i] = [x - f * y for x, y in zip(rows[i], rows[rk])]
        rk += 1
    return rk


def cm_surfaces():
    vertex = [tuple((s * i + t) % 4 for i in range(4)) for s in (1, -1) for t in range(4)]
    index = {frozenset((i, (i + 1) % 4)): i for i in range(4)}   # edge {i, i+1}
    group = [(g, tuple(index[frozenset((g[i], g[(i + 1) % 4]))] for i in range(4))) for g in vertex]
    surfaces = {"A": (0, (0, 1)), "A'": (0, (1, 2)), "B": (1, (0, 1)), "B'": (1, (1, 2))}
    dims, h4 = {}, {}
    for size in range(1, 5):
        for names in itertools.combinations(surfaces, size):
            types = [frozenset((k, g[surfaces[n][0]][x]) for k, n in enumerate(names)
                               for x in surfaces[n][1]) for g in group]
            points = [(k, x) for k in range(size) for x in range(4)]
            dims[" x ".join(names)] = rank([[int(q in t) for q in points] for t in types]) - 1
            if size == 3:
                def hodge(p):
                    return {frozenset(d) for d in itertools.combinations(points, 2 * p)
                            if all(len(t & set(d)) == p for t in types)}
                products = {a | b for a in hodge(1) for b in hodge(1) if not a & b}
                h4[" x ".join(names)] = [len(hodge(2)), len(products)]
    for name, d in dims.items():
        if d != (2 if name.count("x") == 0 else 4):
            raise SystemExit(f"Hodge group mismatch {name}: {d}")
    if any(v != [19, 15] for v in h4.values()):
        raise SystemExit(f"H^4 count mismatch: {h4}")
    return {"hodge_group_dimensions": dims, "h4_hodge_classes_and_divisor_products": h4}


def main():
    result = {
        "hilbert_T_count_cases": hilbert_T_counts(14),
        "so_invariant_dimensions_b_0_to_r": invariant_dimensions(8),
        "c2_of_four_copies": doubled_family(),
        "largest_even_dimension_for_rank_21": max(d for d in range(0, 200, 2) if d // 2 < 21),
        "cm_surfaces": cm_surfaces(),
    }
    if result["c2_of_four_copies"] != 4 or result["largest_even_dimension_for_rank_21"] != 40:
        raise SystemExit("Constant mismatch")
    text = json.dumps(result, indent=2) + "\n"
    target = Path(__file__).with_name("counts_results.json")
    if "--write" in sys.argv:
        target.write_text(text)
    elif json.loads(target.read_text()) != result:
        raise SystemExit("Result differs from counts_results.json")
    print(text, end="")


if __name__ == "__main__":
    main()
