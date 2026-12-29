#!/usr/bin/env python3
"""Exact checks for FOUR_PARTIES.md: the values of the strategies and the operator identities of the proof. Needs SymPy."""
import itertools

import sympy as sp

R, s2 = sp.Rational, sp.sqrt(2)


def require(condition, message):
    if not condition:
        raise SystemExit("[FAIL] " + message)


# --- The strategies, as 16 x 16 matrices ---------------------------------
I, X, Y, Z = sp.eye(2), sp.Matrix([[0, 1], [1, 0]]), sp.Matrix([[0, -sp.I], [sp.I, 0]]), sp.diag(1, -1)
cos, sin = [sp.cos(2*sp.pi*a/3) for a in range(3)], [sp.sin(2*sp.pi*a/3) for a in range(3)]


def on(A=I, B=I, C=I, D=I):
    return sp.kronecker_product(A, B, C, D)


stabilizers = [on(A=Z, C=X, D=X), on(B=Z, C=Z, D=Z), on(A=X, B=Z, C=Z), on(A=Y, B=X, C=Z, D=X)]
require(all(g*h == h*g for g, h in itertools.combinations(stabilizers, 2)), "the stabilizers commute")
state = sp.eye(16)
for g in stabilizers:
    state = state * (sp.eye(16) + g) / 2
require(state.trace() == 1 and state*state == state, "the common eigenspace is one-dimensional")
D = [(Z + X)/s2, (Z - X)/s2]
require(all(sp.simplify(d*d) == I for d in D), "observables of D")
Zp, Xp = sp.simplify((D[0] + D[1])/s2), sp.simplify((D[0] - D[1])/s2)


def values(M):
    """T and S for A0 = B0 = C0 = Z, B1 = C1 = X, the observables D and the effects M."""
    require(sp.simplify(sum(M, sp.zeros(2))) == I, "effects sum to one")
    require(all(sp.simplify(m.det()) >= 0 and sp.simplify(m.trace()) >= 0 for m in M), "effects are positive")
    T = s2 * (state * (on(B=Z, C=Z, D=Zp) + on(A=Z, C=X, D=Xp))).trace()
    S = sum((state * (cos[a]*on(A=M[a], B=Z, C=Z) + sin[a]*on(A=M[a], B=X, C=Z, D=Xp))).trace() for a in range(3))
    return sp.simplify(T), sp.simplify(S)


generalized = values([(I + cos[a]*X + sin[a]*Y)/3 for a in range(3)])
require(generalized == (2*s2, 1), f"generalized measurement gives {generalized}")
projective = values([sp.zeros(2), (I + Y)/2, (I - Y)/2])
require(projective == (2*s2, sp.sqrt(3)/2), f"projective measurement gives {projective}")
print("[PASS] at T = 2 sqrt(2) the generalized measurement has S = 1 and a projective one has S = sqrt(3)/2")


# --- The identities, for arbitrary observables ---------------------------
class Operator:
    """Polynomial in the +-1 observables 0 and 1 of the parties A, B, C, D.

    Observables of different parties commute. For the parties in `anticommuting`
    the two observables of that party anticommute.
    """
    anticommuting = ""

    def __init__(self, terms):
        self.terms = {w: sp.simplify(c) for w, c in terms.items() if sp.simplify(c) != 0}

    def __add__(self, other):
        return Operator({w: self.terms.get(w, 0) + other.terms.get(w, 0) for w in {*self.terms, *other.terms}})

    def __rmul__(self, number):
        return Operator({w: number*c for w, c in self.terms.items()})

    def __sub__(self, other):
        return self + (-1)*other

    def __mul__(self, other):
        result = {}
        for (v, c), (w, d) in itertools.product(self.terms.items(), other.terms.items()):
            key, sign = [], 1
            for party, letters in zip("ABCD", (one + two for one, two in zip(v, w))):
                if party in self.anticommuting:
                    swaps = sum(p > q for p, q in itertools.combinations(letters, 2))
                    sign *= (-1)**swaps
                    letters = "0"*(letters.count("0") % 2) + "1"*(letters.count("1") % 2)
                word = []
                for letter in letters:
                    word.pop() if word and word[-1] == letter else word.append(letter)
                key.append("".join(word))
            result[tuple(key)] = result.get(tuple(key), 0) + sign*c*d
        return Operator(result)

    def __eq__(self, other):
        return not (self - other).terms


def letter(party, index):
    return Operator({tuple(str(index) if p == party else "" for p in "ABCD"): 1})


one, zero = Operator({("",)*4: 1}), Operator({})
A0, B0, B1, C0, C1, D0, D1 = (letter(*name) for name in ("A0", "B0", "B1", "C0", "C1", "D0", "D1"))
Zd, Xd = (1/s2)*(D0 + D1), (1/s2)*(D0 - D1)
first, second = B0*C0 - Zd, A0*C1 - Xd
require((2*s2)*one - s2*(B0*C0*Zd + A0*C1*Xd) == (1/s2)*(first*first + second*second), "sum of squares for T")
require(Zd*Zd == one + R(1, 2)*(D0*D1 + D1*D0) and Zd*Xd + Xd*Zd == zero, "Z'^2 and the anticommutator of Z' and X'")

Operator.anticommuting = "CD"  # after steps 1 and 2
N, L, K1, K2 = C1*Xd, C0*Zd, B0*C0, B1*C0*Xd
require(Zd*Zd == one and Xd*Xd == one and N*N == one and L*L == one, "squares")
require(N*K1 + K1*N == zero and N*K2 + K2*N == zero, "step 3")
require(L*(C0*Xd)*L == (-1)*(C0*Xd), "step 4")
odd = R(1, 2)*(B1 - B0*B1*B0)
require(odd*B0 + B0*odd == zero and K1*(odd*C0*Xd) + (odd*C0*Xd)*K1 == zero, "step 5")
for a, b in itertools.combinations(range(3), 2):
    require(sp.simplify((cos[a] - cos[b])**2 + (sin[a] - sin[b])**2) == 3, "distance of the three directions")
print("[PASS] the operator identities of the proof")
