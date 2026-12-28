#!/usr/bin/env python3
"""Exact checks of the 3-by-2 separation stated in the paper.

All decisions use rational or algebraic arithmetic:
  1. the coefficient table equals the Bell functional of the paper;
  2. both qubit strategies are valid and attain the stated values;
  3. the Gram matrix is positive definite and gives the operator identity for
     projective measurements supported on labels {0,2}, for every choice of
     Hermitian involutions in any dimension;
  4. the substitution for labels {1,2} and the Tsirelson bound for {0,1};
  5. the white-noise threshold quoted in the paper.
"""
from __future__ import annotations

import csv
import json
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from pathlib import Path

import sympy as sp

HERE = Path(__file__).resolve().parent
ID = sp.eye(2)


def require(condition, message):
    if not condition:
        raise SystemExit(f"[FAIL] {message}")


def is_zero(matrix):
    return all(sp.simplify(entry) == 0 for entry in matrix)


def load_functional():
    table = {}
    with (HERE / "bell_coefficients.csv").open(newline="") as stream:
        for row in csv.DictReader(stream):
            key = tuple(int(row[name]) for name in ("x", "y", "a", "b"))
            require(key not in table, f"duplicate coefficient {key}")
            table[key] = F(row["c_abxy"])
    require(set(table) == set(product(range(3), range(2), range(3), range(2))), "coefficient alphabet")
    alpha, beta = (1, -1, 1), (1, -1)
    task = {(2, 0, 0, 0): F(3, 5), (2, 0, 1, 1): F(3, 5), (2, 1, 2, 0): F(4, 5)}
    for (x, y, a, b), value in table.items():
        sign = -1 if x == y == 1 else 1
        expected = sign * alpha[a] * beta[b] if x < 2 else task.get((x, y, a, b), 0)
        require(value == expected, f"coefficient {(x, y, a, b)}")
    print("[PASS] coefficient table equals the functional")
    return table


def check_strategy(name, data, table):
    names = {"sqrt": sp.sqrt}
    for symbol, formula in data["definitions"].items():
        names[symbol] = sp.sympify(formula, locals=names)
    matrix = lambda rows: sp.Matrix([[sp.sympify(v, locals=names) for v in row] for row in rows])
    binary = lambda observable: [(ID + observable) / 2, (ID - observable) / 2]
    observables = {key: [matrix(m) for m in data[key]] for key in ("alice_observables", "bob_observables")}
    for observable in sum(observables.values(), []):
        require(is_zero(observable - observable.H) and is_zero(observable**2 - ID), "observable")
    alice = [binary(m) + [sp.zeros(2)] for m in observables["alice_observables"]]
    alice.append([matrix(m) for m in data["alice_x2"]])
    bob = [binary(m) for m in observables["bob_observables"]]
    require(is_zero(sum(alice[2], sp.zeros(2)) - ID), "third measurement is not normalized")
    for effect in alice[2]:
        require(is_zero(effect - effect.H) and sp.simplify(effect.det()) == 0, "rank-one effect")
        require(sp.simplify(effect.trace()).is_positive, "effect trace")
        require(not is_zero(effect**2 - effect), "effect should not be projective")
    # psi reshaped to a matrix C: <M x N> = Tr(C^dagger M C N^T)
    state = sp.Matrix(2, 2, [sp.sympify(v, locals=names) for v in data["state"]])
    require(sp.simplify((state.H * state).trace() - 1) == 0, "state norm")
    value, noise = 0, 0
    for (x, y, a, b), coefficient in table.items():
        weight = sp.Rational(coefficient.numerator, coefficient.denominator)
        value += weight * (state.H * alice[x][a] * state * bob[y][b].T).trace()
        noise += weight * alice[x][a].trace() * bob[y][b].trace() / 4
    stated = sp.sympify(data["value"])
    require(sp.simplify(value - stated) == 0, f"value of {name}")
    print(f"[PASS] {name}: value {stated} = {sp.N(stated, 12)}")
    return stated, sp.simplify(noise)


def reduce_word(letters):
    word = []
    for letter in letters:
        if word and word[-1] == letter:
            word.pop()
        else:
            word.append(letter)
    return tuple(word)


def two_label_operator(first, second):
    """Coefficients of the Bell operator with M_first=(1+A2)/2, M_second=(1-A2)/2."""
    operator = defaultdict(F)
    for x, y in product(range(2), range(2)):
        operator[(x,), (y,)] += -1 if x == y == 1 else 1
    for label, weight, y, sign_b in ((0, F(3, 5), 0, 1), (1, F(3, 5), 0, -1), (2, F(4, 5), 1, 1)):
        if label not in (first, second):
            continue
        sign_a = 1 if label == first else -1
        operator[(), ()] += weight / 4
        operator[(2,), ()] += sign_a * weight / 4
        operator[(), (y,)] += sign_b * weight / 4
        operator[(2,), (y,)] += sign_a * sign_b * weight / 4
    return {word: value for word, value in operator.items() if value}


def check_projective_bound():
    data = json.loads((HERE / "gram_certificate.json").read_text())
    gram, denominator, bound = data["gram"], data["denominator"], F(data["bound"])
    require(bound == F(173, 50), "stated bound")
    size = range(12)
    require(all(gram[i][j] == gram[j][i] for i, j in product(size, size)), "Gram symmetry")
    words = []
    for text in data["words"]:
        letters = text.split()
        words.append((tuple(int(w[1]) for w in letters if w[0] == "A"),
                      tuple(int(w[1]) for w in letters if w[0] == "B")))
    expansion = defaultdict(F)
    for i, j in product(size, size):
        word = tuple(reduce_word(words[i][party][::-1] + words[j][party]) for party in (0, 1))
        expansion[word] += F(gram[i][j], denominator)
    target = defaultdict(F, {((), ()): bound})
    for word, value in two_label_operator(0, 2).items():
        target[word] -= value
    require(all(expansion[w] == target[w] for w in set(expansion) | set(target)), "operator identity")
    rest, pivots = [[F(v) for v in row] for row in gram], []
    for k in size:
        pivots.append(rest[k][k])
        require(pivots[-1] > 0, f"pivot {k + 1}")
        for i in range(k + 1, 12):
            factor = rest[i][k] / rest[k][k]
            rest[i] = [rest[i][j] - factor * rest[k][j] for j in size]
    print("[PASS] operator identity and positive pivots;",
          "floors of 10*ratios:", [int(10 * p) for p in pivots])

    # (A0,A1,A2,B0,B1) -> (-A1,-A0,A2,-B0,B1) maps the {0,2} operator to {1,2}.
    image = defaultdict(F)
    alice_map, bob_map = {0: (1, -1), 1: (0, -1), 2: (2, 1)}, {0: (0, -1), 1: (1, 1)}
    for (alice, bob), value in two_label_operator(0, 2).items():
        for letter in alice:
            value *= alice_map[letter][1]
        for letter in bob:
            value *= bob_map[letter][1]
        image[tuple(alice_map[a][0] for a in alice), tuple(bob_map[b][0] for b in bob)] += value
    require(dict(image) == two_label_operator(1, 2), "substitution for labels {1,2}")
    require(8 < (bound - F(3, 5))**2, "bound for labels {0,1}: 2 sqrt(2) + 3/5 < 173/50")
    print("[PASS] the remaining supports obey the same bound")
    return sp.Rational(173, 50)


def main():
    table = load_functional()
    strategies = json.loads((HERE / "strategies.json").read_text())
    simple, _ = check_strategy("maximally_entangled", strategies["maximally_entangled"], table)
    better, noise = check_strategy("partially_entangled", strategies["partially_entangled"], table)
    bound = check_projective_bound()
    require(8 > F(282, 100)**2, "2 sqrt(2) + 16/25 > 173/50")
    require(better > simple > bound, "order of the values")
    require(better - bound > sp.Rational(174, 10000), "gap 0.0174")
    e = sp.symbols("e", positive=True)
    family = 2 * sp.sqrt(2 - e**2) + (16 + 4 * e) / 25
    require(sp.simplify(sp.diff(family, e).subs(e, sp.sqrt(sp.Rational(8, 629)))) == 0, "stationary point")
    v = sp.Rational(9945, 10000)
    require(v * better + (1 - v) * noise > bound, "visibility 0.9945")
    print("[PASS] gap above 0.0174 and advantage at visibility 0.9945")


if __name__ == "__main__":
    main()
